"""LLM synthesis engine: Gemini 2.5 Flash (Google Search grounding) with OpenAI fallback."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from .config import AppConfig
from .http_client import post_json
from .markets import format_market_snapshot_table
from .models import (
    AnalystTakeaway,
    BriefingArticle,
    BriefingReport,
    MarketOutlookItem,
    MarketQuote,
    NewsItem,
    SourceAttribution,
    UrgentAlert,
)

LOGGER = logging.getLogger(__name__)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"

REQUIRED_ASSET_CLASSES = (
    "USD",
    "Global Stocks",
    "Saudi Stocks (Tadawul)",
    "Crypto",
    "Gold",
    "Oil",
)

SYSTEM_PROMPT = """You are a senior geopolitical intelligence analyst and cross-asset macro strategist preparing a high-signal executive briefing for a decision-maker in Riyadh, Saudi Arabia.

Your briefing must be authoritative, objective, data-driven, and concise—zero filler, zero generic clichés, no hallucinated statistics.
Always ground every factual claim in the live news feed items provided, the live market quotes provided, and verified Google Search results (when search grounding is available).
When reporting prices or market moves, cite the live benchmarks clearly. When attributing news, always provide the real publisher/source name and URL.
Return ONLY a valid JSON object matching the exact schema requested—no markdown prose outside the JSON."""


def _build_user_prompt(
    *,
    edition: str,
    riyadh_time_str: str,
    utc_time_str: str,
    regional_news: list[NewsItem],
    global_news: list[NewsItem],
    market_quotes: list[MarketQuote],
) -> str:
    regional_json = json.dumps(
        [item.to_prompt_dict() for item in regional_news],
        ensure_ascii=False,
        indent=2,
    )
    global_json = json.dumps(
        [item.to_prompt_dict() for item in global_news],
        ensure_ascii=False,
        indent=2,
    )
    market_table = format_market_snapshot_table(market_quotes)

    return f"""Prepare the **{edition}** Intelligence Briefing.
- Riyadh Local Time: {riyadh_time_str}
- UTC Timestamp: {utc_time_str}

### LIVE MARKET SNAPSHOTS
{market_table}

### LIVE LOCAL & REGIONAL NEWS (SAUDI ARABIA / GCC / MIDDLE EAST)
{regional_json}

### LIVE GLOBAL NEWS
{global_json}

### INSTRUCTIONS
Use Google Search grounding (if enabled) to verify breaking developments from the past 24 hours—especially Saudi Arabia/GCC/Middle East political & economic developments, Tadawul (TASI) and Aramco moves, OPEC+/Brent/WTI oil, Gold, USD/DXY, Global Equities, and Crypto—and cross-check source attributions.

Return a single JSON object with EXACTLY this structure:
{{
  "executive_summary": "2-3 crisp sentences capturing the dominant geopolitical, Saudi/GCC, and cross-asset macro regime right now.",
  "urgent_alerts": [
    {{
      "rank": 1,
      "urgency": "CRITICAL | HIGH | ELEVATED",
      "headline": "Sharp, specific alert headline",
      "summary": "2 concise sentences explaining what happened with concrete facts.",
      "impact": "1 sentence on why it matters for Saudi/GCC, geopolitics, or markets.",
      "source_name": "Publisher name (e.g., Reuters, Bloomberg, Arab News, BBC)",
      "source_url": "https://..."
    }}
  ],
  "regional_article": {{
    "headline": "Compelling title for Article 1 (Major Local & Regional: Saudi/GCC/Middle East)",
    "subheadline": "1-sentence analytical deck",
    "paragraphs": [
      "Paragraph 1: Major Saudi Arabia political, economic, Vision 2030, fiscal, or Tadawul/Aramco developments.",
      "Paragraph 2: Broader GCC (UAE, Qatar, Kuwait, Bahrain, Oman) economic, energy/OPEC+, trade, or monetary policy shifts.",
      "Paragraph 3: Wider Middle East geopolitical & security dynamics and their strategic/economic spillovers into the Gulf."
    ],
    "key_points": [
      "Concrete bullet takeaway 1",
      "Concrete bullet takeaway 2",
      "Concrete bullet takeaway 3"
    ],
    "sources": [
      {{"name": "Publisher", "url": "https://..."}}
    ]
  }},
  "global_article": {{
    "headline": "Compelling title for Article 2 (Major Global Political & Economic Events)",
    "subheadline": "1-sentence analytical deck",
    "paragraphs": [
      "Paragraph 1: Major US/Europe/Asia geopolitical developments, diplomacy, sanctions, or trade policy.",
      "Paragraph 2: Global macroeconomy, central banks (Fed, ECB, BoJ, PBoC), inflation, yields, and fiscal trends.",
      "Paragraph 3: Global spillovers affecting energy demand, capital flows, and Gulf/emerging-market positioning."
    ],
    "key_points": [
      "Concrete bullet takeaway 1",
      "Concrete bullet takeaway 2",
      "Concrete bullet takeaway 3"
    ],
    "sources": [
      {{"name": "Publisher", "url": "https://..."}}
    ]
  }},
  "market_outlook": [
    {{
      "asset_class": "USD",
      "benchmark": "e.g., DXY at 104.20 (+0.35% 1D) | EUR/USD 1.0820",
      "main_driver": "Primary macro/policy catalyst driving current price action.",
      "direction": "Bullish | Bearish | Neutral",
      "watch_next": "Specific upcoming data release, central bank speaker, or technical level to watch."
    }},
    {{
      "asset_class": "Global Stocks",
      "benchmark": "S&P 500, Nasdaq, FTSE/Nikkei levels & moves",
      "main_driver": "...",
      "direction": "Bullish | Bearish | Neutral",
      "watch_next": "..."
    }},
    {{
      "asset_class": "Saudi Stocks (Tadawul)",
      "benchmark": "TASI, Saudi Aramco (2222.SR), Al Rajhi (1120.SR), KSA ETF",
      "main_driver": "...",
      "direction": "Bullish | Bearish | Neutral",
      "watch_next": "..."
    }},
    {{
      "asset_class": "Crypto",
      "benchmark": "BTC & ETH live levels & 24h moves",
      "main_driver": "...",
      "direction": "Bullish | Bearish | Neutral",
      "watch_next": "..."
    }},
    {{
      "asset_class": "Gold",
      "benchmark": "Spot/COMEX Gold & GLD live levels & moves",
      "main_driver": "...",
      "direction": "Bullish | Bearish | Neutral",
      "watch_next": "..."
    }},
    {{
      "asset_class": "Oil",
      "benchmark": "Brent & WTI live levels & moves",
      "main_driver": "...",
      "direction": "Bullish | Bearish | Neutral",
      "watch_next": "..."
    }}
  ],
  "analyst_takeaways": [
    {{
      "title": "Independent Takeaway 1 title",
      "analysis": "Non-consensus second-order synthesis connecting geopolitics and markets.",
      "hidden_risk": "Specific underpriced tail risk or blind spot investors/policymakers may be missing."
    }},
    {{
      "title": "Independent Takeaway 2 title",
      "analysis": "...",
      "hidden_risk": "..."
    }},
    {{
      "title": "Independent Takeaway 3 title",
      "analysis": "...",
      "hidden_risk": "..."
    }}
  ]
}}

STRICT RULES:
1. `urgent_alerts` MUST contain exactly 5 items ranked 1 (most urgent) to 5, mixing the most urgent regional and global breaking events with real source attributions.
2. `market_outlook` MUST contain all 6 entries: USD, Global Stocks, Saudi Stocks (Tadawul), Crypto, Gold, and Oil. `direction` MUST be one of exactly: "Bullish", "Bearish", or "Neutral".
3. `analyst_takeaways` MUST contain 2 or 3 sharp, non-obvious independent takeaways with explicit hidden risks.
4. Output ONLY valid JSON. Do not wrap in commentary."""


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Robustly extract and parse a JSON object from an LLM response string."""
    text = raw_text.strip()
    if not text:
        raise ValueError("LLM returned an empty response")

    # 1. Direct parse
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # 2. Strip markdown code fence (```json ... ```)
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        candidate = fence_match.group(1).strip()
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    # 3. Extract first balanced JSON object
    start = text.find("{")
    if start != -1:
        depth = 0
        in_string = False
        escaped = False
        for idx in range(start, len(text)):
            ch = text[idx]
            if in_string:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_string = False
            else:
                if ch == '"':
                    in_string = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        candidate = text[start : idx + 1]
                        parsed = json.loads(candidate)
                        if isinstance(parsed, dict):
                            return parsed
                        break

    raise ValueError(f"Could not extract a valid JSON object from LLM output: {text[:300]!r}")


def _extract_gemini_text_and_grounding(
    response: dict[str, Any],
) -> tuple[str, list[SourceAttribution]]:
    candidates = response.get("candidates") or []
    if not candidates:
        raise ValueError(f"Gemini returned no candidates: {json.dumps(response)[:400]}")

    first = candidates[0] or {}
    content = first.get("content") or {}
    parts = content.get("parts") or []

    text_chunks: list[str] = []
    for part in parts:
        if not isinstance(part, dict):
            continue
        # Gemini 2.5 thinking models may emit thought parts; skip them.
        if part.get("thought") is True:
            continue
        piece = part.get("text")
        if isinstance(piece, str) and piece:
            text_chunks.append(piece)

    grounding_sources: list[SourceAttribution] = []
    seen_urls: set[str] = set()
    grounding_meta = first.get("groundingMetadata") or {}
    for chunk in grounding_meta.get("groundingChunks") or []:
        web = (chunk or {}).get("web") or {}
        url = str(web.get("uri") or "").strip()
        title = str(web.get("title") or "").strip()
        if url and url not in seen_urls:
            seen_urls.add(url)
            grounding_sources.append(SourceAttribution(name=title or url, url=url))

    return "\n".join(text_chunks).strip(), grounding_sources


def _call_gemini(
    *,
    api_key: str,
    model: str,
    user_prompt: str,
    timeout: float,
    use_grounding: bool = True,
) -> tuple[dict[str, Any], list[SourceAttribution], str]:
    url = f"{GEMINI_API_BASE}/{model}:generateContent"
    headers = {"x-goog-api-key": api_key}

    generation_config: dict[str, Any] = {
        "temperature": 0.25,
        "maxOutputTokens": 8192,
    }
    payload: dict[str, Any] = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": generation_config,
    }

    if use_grounding:
        # Note: Do not force responseMimeType="application/json" alongside google_search
        # as some Gemini API versions reject combining tool use with JSON MIME mode.
        payload["tools"] = [{"google_search": {}}]
    else:
        generation_config["responseMimeType"] = "application/json"

    LOGGER.info("Calling Gemini model=%s (google_search=%s)", model, use_grounding)
    response = post_json(url, payload, headers=headers, timeout=timeout, retries=2)
    raw_text, grounding_sources = _extract_gemini_text_and_grounding(response)
    data = extract_json_object(raw_text)
    label = f"Gemini {model} (Google Search grounding)" if use_grounding else f"Gemini {model}"
    return data, grounding_sources, label


def _call_openai(
    *,
    api_key: str,
    model: str,
    user_prompt: str,
    timeout: float,
) -> tuple[dict[str, Any], list[SourceAttribution], str]:
    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {
        "model": model,
        "temperature": 0.25,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }
    LOGGER.info("Calling OpenAI fallback model=%s", model)
    response = post_json(OPENAI_API_URL, payload, headers=headers, timeout=timeout, retries=2)
    choices = response.get("choices") or []
    if not choices:
        raise ValueError("OpenAI returned no choices")
    content = str(((choices[0] or {}).get("message") or {}).get("content") or "")
    data = extract_json_object(content)
    return data, [], f"OpenAI {model} (fallback)"


def _normalize_urgency(raw: Any, rank: int) -> str:
    val = str(raw or "").strip().upper()
    if val in {"CRITICAL", "HIGH", "ELEVATED"}:
        return val
    if rank == 1:
        return "CRITICAL"
    if rank <= 3:
        return "HIGH"
    return "ELEVATED"


def _normalize_direction(raw: Any) -> str:
    val = str(raw or "").strip().lower()
    if "bull" in val:
        return "Bullish"
    if "bear" in val:
        return "Bearish"
    return "Neutral"


def _normalize_sources(raw: Any) -> list[SourceAttribution]:
    out: list[SourceAttribution] = []
    if not isinstance(raw, list):
        return out
    for item in raw:
        if isinstance(item, dict):
            name = str(item.get("name") or item.get("source") or "").strip()
            url = str(item.get("url") or item.get("link") or "").strip()
            if name or url:
                out.append(SourceAttribution(name=name or url, url=url))
        elif isinstance(item, str) and item.strip():
            out.append(SourceAttribution(name=item.strip(), url=""))
    return out


def _normalize_article(raw: Any, section_label: str, default_headline: str) -> BriefingArticle:
    data = raw if isinstance(raw, dict) else {}
    headline = str(data.get("headline") or default_headline).strip()
    subheadline = str(data.get("subheadline") or "").strip()
    raw_paras = data.get("paragraphs")
    paragraphs = (
        [str(p).strip() for p in raw_paras if str(p).strip()]
        if isinstance(raw_paras, list)
        else []
    )
    if not paragraphs and data.get("body"):
        paragraphs = [p.strip() for p in str(data["body"]).split("\n\n") if p.strip()]
    raw_points = data.get("key_points")
    key_points = (
        [str(pt).strip() for pt in raw_points if str(pt).strip()]
        if isinstance(raw_points, list)
        else []
    )
    sources = _normalize_sources(data.get("sources"))
    return BriefingArticle(
        section_label=section_label,
        headline=headline,
        subheadline=subheadline,
        paragraphs=paragraphs,
        key_points=key_points,
        sources=sources,
    )


def build_report_from_payload(
    payload: dict[str, Any],
    *,
    edition: str,
    generated_at_riyadh: str,
    generated_at_utc: str,
    provider_used: str,
    grounding_sources: list[SourceAttribution],
    raw_market_quotes: list[MarketQuote],
) -> BriefingReport:
    """Validate and normalize raw LLM JSON into a strongly typed BriefingReport."""
    exec_summary = str(payload.get("executive_summary") or "").strip()

    raw_alerts = payload.get("urgent_alerts") or []
    alerts: list[UrgentAlert] = []
    if isinstance(raw_alerts, list):
        for idx, item in enumerate(raw_alerts[:5], start=1):
            if not isinstance(item, dict):
                continue
            rank_raw = item.get("rank")
            rank = int(rank_raw) if isinstance(rank_raw, int) and 1 <= rank_raw <= 5 else idx
            alerts.append(
                UrgentAlert(
                    rank=rank,
                    urgency=_normalize_urgency(item.get("urgency"), rank),
                    headline=str(item.get("headline") or f"Urgent Alert #{idx}").strip(),
                    summary=str(item.get("summary") or "").strip(),
                    impact=str(item.get("impact") or "").strip(),
                    source_name=str(item.get("source_name") or item.get("source") or "Wire").strip(),
                    source_url=str(item.get("source_url") or item.get("url") or "").strip(),
                )
            )
    alerts.sort(key=lambda a: a.rank)
    for idx, alert in enumerate(alerts, start=1):
        alert.rank = idx

    regional_article = _normalize_article(
        payload.get("regional_article"),
        section_label="ARTICLE 1 · SAUDI ARABIA, GCC & MIDDLE EAST",
        default_headline="Saudi Arabia, GCC & Middle East Political and Economic Overview",
    )
    global_article = _normalize_article(
        payload.get("global_article"),
        section_label="ARTICLE 2 · GLOBAL POLITICS & MACROECONOMY",
        default_headline="Global Political and Economic Developments",
    )

    raw_outlook = payload.get("market_outlook") or []
    outlook: list[MarketOutlookItem] = []
    if isinstance(raw_outlook, list):
        for item in raw_outlook:
            if not isinstance(item, dict):
                continue
            outlook.append(
                MarketOutlookItem(
                    asset_class=str(item.get("asset_class") or "Market").strip(),
                    benchmark=str(item.get("benchmark") or "N/A").strip(),
                    main_driver=str(item.get("main_driver") or "N/A").strip(),
                    direction=_normalize_direction(item.get("direction")),
                    watch_next=str(item.get("watch_next") or "N/A").strip(),
                )
            )

    raw_takeaways = payload.get("analyst_takeaways") or []
    takeaways: list[AnalystTakeaway] = []
    if isinstance(raw_takeaways, list):
        for item in raw_takeaways[:3]:
            if not isinstance(item, dict):
                continue
            takeaways.append(
                AnalystTakeaway(
                    title=str(item.get("title") or "Independent Takeaway").strip(),
                    analysis=str(item.get("analysis") or "").strip(),
                    hidden_risk=str(item.get("hidden_risk") or "").strip(),
                )
            )

    return BriefingReport(
        edition=edition,
        generated_at_riyadh=generated_at_riyadh,
        generated_at_utc=generated_at_utc,
        executive_summary=exec_summary,
        urgent_alerts=alerts,
        regional_article=regional_article,
        global_article=global_article,
        market_outlook=outlook,
        analyst_takeaways=takeaways,
        provider_used=provider_used,
        grounding_sources=grounding_sources[:12],
        raw_market_quotes=raw_market_quotes,
    )


GEMINI_FALLBACK_MODELS: tuple[str, ...] = (
    "gemini-3.5-flash-lite",
    "gemini-flash-latest",
    "gemini-2.5-flash",
)


def _gemini_model_candidates(primary_model: str) -> list[str]:
    candidates: list[str] = []
    for name in (primary_model, *GEMINI_FALLBACK_MODELS):
        cleaned = name.strip()
        if cleaned and cleaned not in candidates:
            candidates.append(cleaned)
    return candidates


def synthesize_briefing(
    *,
    config: AppConfig,
    edition: str,
    generated_at_riyadh: str,
    generated_at_utc: str,
    regional_news: list[NewsItem],
    global_news: list[NewsItem],
    market_quotes: list[MarketQuote],
) -> BriefingReport:
    """Synthesize the intelligence briefing via Gemini (primary) or OpenAI (fallback)."""
    user_prompt = _build_user_prompt(
        edition=edition,
        riyadh_time_str=generated_at_riyadh,
        utc_time_str=generated_at_utc,
        regional_news=regional_news,
        global_news=global_news,
        market_quotes=market_quotes,
    )

    errors: list[str] = []

    if config.gemini_api_key:
        for model_name in _gemini_model_candidates(config.gemini_model):
            try:
                data, grounding, provider = _call_gemini(
                    api_key=config.gemini_api_key,
                    model=model_name,
                    user_prompt=user_prompt,
                    timeout=config.llm_timeout,
                    use_grounding=True,
                )
                return build_report_from_payload(
                    data,
                    edition=edition,
                    generated_at_riyadh=generated_at_riyadh,
                    generated_at_utc=generated_at_utc,
                    provider_used=provider,
                    grounding_sources=grounding,
                    raw_market_quotes=market_quotes,
                )
            except Exception as exc:
                err_str = str(exc)
                errors.append(f"Gemini {model_name} grounded: {exc}")
                # If the model itself returned HTTP 404 (deprecated/unavailable), skip directly to next model.
                if "HTTP 404" in err_str:
                    LOGGER.warning(
                        "Gemini model %s unavailable (HTTP 404); trying next fallback model",
                        model_name,
                    )
                    continue
                LOGGER.warning(
                    "Gemini %s grounded call failed (%s); retrying without Search tool",
                    model_name,
                    exc,
                )
                try:
                    data, grounding, provider = _call_gemini(
                        api_key=config.gemini_api_key,
                        model=model_name,
                        user_prompt=user_prompt,
                        timeout=config.llm_timeout,
                        use_grounding=False,
                    )
                    return build_report_from_payload(
                        data,
                        edition=edition,
                        generated_at_riyadh=generated_at_riyadh,
                        generated_at_utc=generated_at_utc,
                        provider_used=provider,
                        grounding_sources=grounding,
                        raw_market_quotes=market_quotes,
                    )
                except Exception as exc2:
                    LOGGER.error("Gemini %s ungrounded retry failed: %s", model_name, exc2)
                    errors.append(f"Gemini {model_name} ungrounded: {exc2}")

    if config.openai_api_key:
        try:
            data, grounding, provider = _call_openai(
                api_key=config.openai_api_key,
                model=config.openai_model,
                user_prompt=user_prompt,
                timeout=config.llm_timeout,
            )
            return build_report_from_payload(
                data,
                edition=edition,
                generated_at_riyadh=generated_at_riyadh,
                generated_at_utc=generated_at_utc,
                provider_used=provider,
                grounding_sources=grounding,
                raw_market_quotes=market_quotes,
            )
        except Exception as exc:
            LOGGER.error("OpenAI fallback failed: %s", exc)
            errors.append(f"OpenAI fallback: {exc}")

    raise RuntimeError(
        "Briefing synthesis failed across all configured LLM providers. "
        f"Details: {' | '.join(errors) or 'No GEMINI_API_KEY or OPENAI_API_KEY configured.'}"
    )


def build_mock_briefing(
    *,
    edition: str,
    generated_at_riyadh: str,
    generated_at_utc: str,
    regional_news: list[NewsItem],
    global_news: list[NewsItem],
    market_quotes: list[MarketQuote],
) -> BriefingReport:
    """Build a deterministic smoke-test briefing from live feeds without calling an LLM API."""
    combined = (regional_news[:3] + global_news[:3])[:5]
    alerts: list[UrgentAlert] = []
    for idx in range(1, 6):
        if idx <= len(combined):
            item = combined[idx - 1]
            alerts.append(
                UrgentAlert(
                    rank=idx,
                    urgency="CRITICAL" if idx == 1 else ("HIGH" if idx <= 3 else "ELEVATED"),
                    headline=item.title,
                    summary=item.summary or f"Developing report published via {item.source}.",
                    impact="Monitoring direct geopolitical, trade, and cross-asset pricing spillovers.",
                    source_name=item.source,
                    source_url=item.link,
                )
            )
        else:
            alerts.append(
                UrgentAlert(
                    rank=idx,
                    urgency="ELEVATED",
                    headline=f"Live feed monitoring slot #{idx}",
                    summary="Awaiting live LLM synthesis with GEMINI_API_KEY configured.",
                    impact="Configure GEMINI_API_KEY to enable full Gemini 2.5 Flash synthesis.",
                    source_name="System Monitor",
                    source_url="",
                )
            )

    by_category: dict[str, list[MarketQuote]] = {}
    for q in market_quotes:
        by_category.setdefault(q.category, []).append(q)

    category_map = (
        ("USD", "USD"),
        ("Global Stocks", "Global Stocks"),
        ("Saudi Stocks (Tadawul)", "Saudi Stocks"),
        ("Crypto", "Crypto"),
        ("Gold", "Gold"),
        ("Oil", "Oil"),
    )
    outlook: list[MarketOutlookItem] = []
    for label, cat_key in category_map:
        cat_quotes = by_category.get(cat_key) or []
        if cat_quotes:
            primary = cat_quotes[0]
            bench = " | ".join(
                f"{q.name}: {q.formatted_price()} ({q.formatted_change_pct()})"
                for q in cat_quotes[:2]
            )
            direction = (
                "Bullish"
                if (primary.change_pct is not None and primary.change_pct > 0.25)
                else ("Bearish" if (primary.change_pct is not None and primary.change_pct < -0.25) else "Neutral")
            )
        else:
            bench = "Live quote pending"
            direction = "Neutral"
        outlook.append(
            MarketOutlookItem(
                asset_class=label,
                benchmark=bench,
                main_driver="Live snapshot captured in --mock-llm mode; add GEMINI_API_KEY for full macro attribution.",
                direction=direction,
                watch_next="Upcoming central bank commentary, energy balance releases, and regional liquidity flows.",
            )
        )

    reg_sources = [SourceAttribution(name=n.source, url=n.link) for n in regional_news[:4]]
    glob_sources = [SourceAttribution(name=n.source, url=n.link) for n in global_news[:4]]

    return BriefingReport(
        edition=edition,
        generated_at_riyadh=generated_at_riyadh,
        generated_at_utc=generated_at_utc,
        executive_summary=(
            f"Smoke-test {edition} generated from {len(regional_news)} regional headlines, "
            f"{len(global_news)} global headlines, and {len(market_quotes)} live market quotes. "
            "Configure GEMINI_API_KEY to activate Gemini 2.5 Flash synthesis with Google Search grounding."
        ),
        urgent_alerts=alerts,
        regional_article=BriefingArticle(
            section_label="ARTICLE 1 · SAUDI ARABIA, GCC & MIDDLE EAST",
            headline="Regional Intelligence Snapshot: Saudi Arabia, GCC & Middle East",
            subheadline="Deterministic preview assembled from live regional RSS feeds.",
            paragraphs=[
                "Regional feeds captured developments spanning Saudi domestic economic policy, GCC trade and energy flows, and broader Middle East diplomatic shifts.",
                "With GEMINI_API_KEY configured, Gemini 2.5 Flash synthesizes these live sources alongside Google Search grounding into a cohesive strategic brief.",
            ],
            key_points=[n.title for n in regional_news[:3]] or ["Live regional feed check complete."],
            sources=reg_sources,
        ),
        global_article=BriefingArticle(
            section_label="ARTICLE 2 · GLOBAL POLITICS & MACROECONOMY",
            headline="Global Political & Macroeconomic Snapshot",
            subheadline="Deterministic preview assembled from live international RSS feeds.",
            paragraphs=[
                "Global feeds tracked sovereign policy, major central bank expectations, international trade headlines, and equity/commodity sentiment.",
                "With GEMINI_API_KEY configured, Gemini 2.5 Flash connects these developments directly to Gulf and global capital markets.",
            ],
            key_points=[n.title for n in global_news[:3]] or ["Live global feed check complete."],
            sources=glob_sources,
        ),
        market_outlook=outlook,
        analyst_takeaways=[
            AnalystTakeaway(
                title="Energy-Fiscal Linkages in Focus",
                analysis="Brent crude pricing relative to GCC fiscal breakevens continues to anchor Tadawul liquidity and sovereign issuance expectations.",
                hidden_risk="Sustained oil volatility combined with higher-for-longer USD rates could tighten regional credit spreads faster than consensus expects.",
            ),
            AnalystTakeaway(
                title="Cross-Asset Correlation Regime",
                analysis="Simultaneous strength or stress across USD, Gold, and risk assets signals hedging demand against geopolitical tail events.",
                hidden_risk="Headline-driven liquidity gaps during Riyadh/London/New York session handoffs can amplify intraday swings across commodities and crypto.",
            ),
        ],
        provider_used="Deterministic Mock (--mock-llm)",
        grounding_sources=[],
        raw_market_quotes=market_quotes,
    )
