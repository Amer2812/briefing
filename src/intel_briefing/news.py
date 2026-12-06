"""Live RSS/Atom news aggregator for Saudi/GCC/Middle East and global coverage."""

from __future__ import annotations

import concurrent.futures
import email.utils
import html
import logging
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone

from .http_client import fetch_text
from .models import NewsItem

LOGGER = logging.getLogger(__name__)

_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")
_NORM_RE = re.compile(r"[^a-z0-9]+")


@dataclass(frozen=True, slots=True)
class FeedSource:
    name: str
    url: str
    region: str  # "regional" or "global"
    max_items: int = 10


REGIONAL_FEEDS: tuple[FeedSource, ...] = (
    FeedSource(
        name="Google News (Saudi Arabia)",
        url=(
            "https://news.google.com/rss/search?"
            "q=%22Saudi+Arabia%22+OR+Riyadh+OR+Aramco+OR+Tadawul+OR+PIF+when:1d"
            "&hl=en-US&gl=SA&ceid=SA:en"
        ),
        region="regional",
        max_items=10,
    ),
    FeedSource(
        name="Google News (GCC Economy & Policy)",
        url=(
            "https://news.google.com/rss/search?"
            "q=(GCC+OR+UAE+OR+Qatar+OR+Kuwait+OR+Bahrain+OR+Oman+OR+OPEC)+AND+(economy+OR+politics+OR+oil+OR+central+bank)+when:1d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
        region="regional",
        max_items=8,
    ),
    FeedSource(
        name="Google News (Middle East Geopolitics)",
        url=(
            "https://news.google.com/rss/search?"
            "q=%22Middle+East%22+AND+(geopolitics+OR+diplomacy+OR+security+OR+energy+OR+trade)+when:1d"
            "&hl=en-US&gl=US&ceid=US:en"
        ),
        region="regional",
        max_items=8,
    ),
    FeedSource(
        name="BBC Middle East",
        url="https://feeds.bbci.co.uk/news/world/middle_east/rss.xml",
        region="regional",
        max_items=8,
    ),
    FeedSource(
        name="Google News (Saudi Business & Tadawul)",
        url=(
            "https://news.google.com/rss/search?"
            "q=(site:arabnews.com+OR+site:zawya.com+OR+site:argaam.com)+AND+(Saudi+OR+Tadawul+OR+Aramco+OR+GCC)+when:2d"
            "&hl=en-US&gl=SA&ceid=SA:en"
        ),
        region="regional",
        max_items=8,
    ),
    FeedSource(
        name="Al Jazeera",
        url="https://www.aljazeera.com/xml/rss/all.xml",
        region="regional",
        max_items=8,
    ),
)

GLOBAL_FEEDS: tuple[FeedSource, ...] = (
    FeedSource(
        name="BBC World",
        url="https://feeds.bbci.co.uk/news/world/rss.xml",
        region="global",
        max_items=10,
    ),
    FeedSource(
        name="BBC Business",
        url="https://feeds.bbci.co.uk/news/business/rss.xml",
        region="global",
        max_items=8,
    ),
    FeedSource(
        name="Google News (World)",
        url="https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-US&gl=US&ceid=US:en",
        region="global",
        max_items=10,
    ),
    FeedSource(
        name="Google News (Business & Markets)",
        url="https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-US&gl=US&ceid=US:en",
        region="global",
        max_items=10,
    ),
    FeedSource(
        name="CNBC Top News",
        url="https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
        region="global",
        max_items=8,
    ),
    FeedSource(
        name="The Guardian World",
        url="https://www.theguardian.com/world/rss",
        region="global",
        max_items=8,
    ),
)


def _clean_text(raw: str | None, max_len: int = 360) -> str:
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    stripped = _TAG_RE.sub(" ", unescaped)
    normalized = _SPACE_RE.sub(" ", stripped).strip()
    if len(normalized) > max_len:
        return normalized[: max_len - 1].rstrip() + "…"
    return normalized


def _parse_timestamp(raw_date: str) -> tuple[str, float]:
    raw_date = raw_date.strip()
    if not raw_date:
        return "", 0.0
    try:
        dt = email.utils.parsedate_to_datetime(raw_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt_utc = dt.astimezone(timezone.utc)
        return dt_utc.strftime("%Y-%m-%d %H:%M UTC"), dt_utc.timestamp()
    except (TypeError, ValueError):
        pass

    try:
        iso = raw_date.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt_utc = dt.astimezone(timezone.utc)
        return dt_utc.strftime("%Y-%m-%d %H:%M UTC"), dt_utc.timestamp()
    except ValueError:
        return raw_date, 0.0


def _local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1].lower()
    return tag.lower()


def _child_text(elem: ET.Element, *names: str) -> str:
    targets = {name.lower() for name in names}
    for child in elem:
        if _local_tag(child.tag) in targets:
            text = "".join(child.itertext()).strip()
            if text:
                return text
    return ""


def _atom_link(entry: ET.Element) -> str:
    fallback = ""
    for child in entry:
        if _local_tag(child.tag) == "link":
            href = (child.attrib.get("href") or "").strip()
            rel = (child.attrib.get("rel") or "alternate").lower()
            if href and rel == "alternate":
                return href
            if href and not fallback:
                fallback = href
            if not href and child.text and child.text.strip():
                fallback = child.text.strip()
    return fallback


def parse_feed_xml(xml_text: str, feed: FeedSource) -> list[NewsItem]:
    """Parse RSS 2.0 or Atom XML text into normalized NewsItem entries."""
    items: list[NewsItem] = []
    if not xml_text.strip():
        return items

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        LOGGER.warning("XML parse failed for %s: %s", feed.name, exc)
        return items

    root_tag = _local_tag(root.tag)
    raw_entries: list[ET.Element] = []
    is_atom = root_tag == "feed"

    if is_atom:
        raw_entries = [child for child in root if _local_tag(child.tag) == "entry"]
    else:
        for elem in root.iter():
            if _local_tag(elem.tag) == "item":
                raw_entries.append(elem)

    for entry in raw_entries[: feed.max_items]:
        raw_title = _clean_text(_child_text(entry, "title"), max_len=240)
        if not raw_title:
            continue

        link = _atom_link(entry) if is_atom else _child_text(entry, "link")
        link = link.strip()

        source_name = _clean_text(_child_text(entry, "source"), max_len=80) or feed.name
        title = raw_title

        # Google News appends " - Publisher" to headlines; strip duplicate suffix cleanly.
        if source_name and title.endswith(f" - {source_name}"):
            title = title[: -(len(source_name) + 3)].strip()
        elif "Google News" in feed.name and " - " in title:
            maybe_title, maybe_source = title.rsplit(" - ", 1)
            if 2 <= len(maybe_source) <= 60 and len(maybe_title) >= 15:
                title = maybe_title.strip()
                source_name = maybe_source.strip()

        raw_date = _child_text(entry, "pubDate", "published", "updated", "date")
        published, published_ts = _parse_timestamp(raw_date)

        summary = _clean_text(
            _child_text(entry, "description", "summary", "content"),
            max_len=320,
        )
        # Google News descriptions often repeat the headline verbatim; omit redundant copies.
        if summary and _normalize_key(summary).startswith(_normalize_key(title)[:40]):
            summary = ""

        items.append(
            NewsItem(
                title=title,
                link=link,
                source=source_name,
                published=published,
                summary=summary,
                region=feed.region,
                published_ts=published_ts,
            )
        )
    return items


def _normalize_key(text: str) -> str:
    return _NORM_RE.sub("", text.lower())[:90]


def _fetch_single_feed(feed: FeedSource, timeout: float) -> list[NewsItem]:
    try:
        xml_text = fetch_text(feed.url, timeout=timeout, retries=1)
        parsed = parse_feed_xml(xml_text, feed)
        LOGGER.info("Fetched %d items from %s", len(parsed), feed.name)
        return parsed
    except Exception as exc:
        LOGGER.warning("Feed failed (%s): %s", feed.name, exc)
        return []


def _dedupe_and_sort(items: list[NewsItem], limit: int) -> list[NewsItem]:
    sorted_items = sorted(items, key=lambda x: x.published_ts, reverse=True)
    seen_titles: set[str] = set()
    seen_links: set[str] = set()
    deduped: list[NewsItem] = []

    for item in sorted_items:
        title_key = _normalize_key(item.title)
        link_key = item.link.strip().lower()
        if not title_key or title_key in seen_titles:
            continue
        if link_key and link_key in seen_links:
            continue
        seen_titles.add(title_key)
        if link_key:
            seen_links.add(link_key)
        deduped.append(item)
        if len(deduped) >= limit:
            break
    return deduped


def fetch_all_news(
    *,
    timeout: float = 15.0,
    max_regional: int = 24,
    max_global: int = 24,
) -> tuple[list[NewsItem], list[NewsItem]]:
    """Concurrently fetch and deduplicate live regional (Saudi/GCC/ME) and global news."""
    all_feeds = list(REGIONAL_FEEDS) + list(GLOBAL_FEEDS)
    regional_raw: list[NewsItem] = []
    global_raw: list[NewsItem] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {
            pool.submit(_fetch_single_feed, feed, timeout): feed for feed in all_feeds
        }
        for future in concurrent.futures.as_completed(future_map):
            feed = future_map[future]
            items = future.result()
            if feed.region == "regional":
                regional_raw.extend(items)
            else:
                global_raw.extend(items)

    regional = _dedupe_and_sort(regional_raw, max_regional)
    global_items = _dedupe_and_sort(global_raw, max_global)
    return regional, global_items
