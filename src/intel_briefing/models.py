"""Data models for news items, market snapshots, and synthesized briefings."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class NewsItem:
    """A single normalized news headline fetched from an RSS/Atom feed."""

    title: str
    link: str
    source: str
    published: str
    summary: str
    region: str  # "regional" or "global"
    published_ts: float = 0.0

    def to_prompt_dict(self) -> dict[str, str]:
        return {
            "title": self.title,
            "source": self.source,
            "published": self.published,
            "summary": self.summary,
            "link": self.link,
        }


@dataclass(slots=True)
class MarketQuote:
    """A single live market benchmark quote."""

    category: str  # USD, Global Stocks, Saudi Stocks, Crypto, Gold, Oil
    name: str
    symbol: str
    price: float
    currency: str
    change: float | None = None
    change_pct: float | None = None
    five_day_pct: float | None = None
    as_of: str = ""
    provider: str = ""

    def formatted_price(self) -> str:
        if self.price >= 1000:
            return f"{self.price:,.2f}"
        if self.price >= 10:
            return f"{self.price:,.2f}"
        return f"{self.price:,.4f}"

    def formatted_change_pct(self) -> str:
        if self.change_pct is None:
            return "N/A"
        sign = "+" if self.change_pct >= 0 else ""
        return f"{sign}{self.change_pct:.2f}%"

    def formatted_five_day_pct(self) -> str:
        if self.five_day_pct is None:
            return "N/A"
        sign = "+" if self.five_day_pct >= 0 else ""
        return f"{sign}{self.five_day_pct:.2f}%"


@dataclass(slots=True)
class UrgentAlert:
    """One of the top 5 ranked urgent news alerts."""

    rank: int
    urgency: str  # CRITICAL, HIGH, ELEVATED
    headline: str
    summary: str
    impact: str
    source_name: str
    source_url: str = ""


@dataclass(slots=True)
class SourceAttribution:
    """Named source with optional URL."""

    name: str
    url: str = ""


@dataclass(slots=True)
class BriefingArticle:
    """A deep-dive political and economic article."""

    section_label: str
    headline: str
    subheadline: str
    paragraphs: list[str] = field(default_factory=list)
    key_points: list[str] = field(default_factory=list)
    sources: list[SourceAttribution] = field(default_factory=list)


@dataclass(slots=True)
class MarketOutlookItem:
    """Structured outlook for a single asset class."""

    asset_class: str
    benchmark: str
    main_driver: str
    direction: str  # Bullish, Bearish, Neutral
    watch_next: str


@dataclass(slots=True)
class AnalystTakeaway:
    """An independent analyst takeaway and hidden risk."""

    title: str
    analysis: str
    hidden_risk: str


@dataclass(slots=True)
class BriefingReport:
    """Complete synthesized intelligence briefing."""

    edition: str
    generated_at_riyadh: str
    generated_at_utc: str
    executive_summary: str
    urgent_alerts: list[UrgentAlert]
    regional_article: BriefingArticle
    global_article: BriefingArticle
    market_outlook: list[MarketOutlookItem]
    analyst_takeaways: list[AnalystTakeaway]
    provider_used: str
    grounding_sources: list[SourceAttribution] = field(default_factory=list)
    raw_market_quotes: list[MarketQuote] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
