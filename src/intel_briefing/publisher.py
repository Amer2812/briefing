"""Static web dashboard data publisher: latest.json, archive history, index, and market time-series."""

from __future__ import annotations

import json
import logging
import pathlib
import re
from typing import Any

from .models import BriefingReport

LOGGER = logging.getLogger(__name__)

_SAFE_ID_RE = re.compile(r"[^a-z0-9-]+")


def build_edition_id(generated_at_utc: str, edition: str) -> str:
    """Build a deterministic, URL-safe edition identifier (e.g., 2026-12-06-1926-evening)."""
    # generated_at_utc format: "2026-12-06 19:26 UTC"
    parts = generated_at_utc.replace(":", "").split()
    date_part = parts[0] if len(parts) >= 1 else "edition"
    time_part = parts[1] if len(parts) >= 2 else "0000"
    edition_slug = edition.lower().replace("edition", "").strip() or "brief"
    raw = f"{date_part}-{time_part}-{edition_slug}"
    return _SAFE_ID_RE.sub("-", raw.lower()).strip("-")


def load_previous_briefing(publish_dir: pathlib.Path) -> dict[str, Any] | None:
    """Load the previously published latest.json if available for delta comparison."""
    latest_path = publish_dir / "latest.json"
    if not latest_path.is_file():
        return None
    try:
        data = json.loads(latest_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError) as exc:
        LOGGER.warning("Could not read previous briefing from %s: %s", latest_path, exc)
        return None


def _load_json_or_default(path: pathlib.Path, default: Any) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _write_json(path: pathlib.Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _build_index_entry(report: BriefingReport, history_rel_path: str) -> dict[str, Any]:
    top_headline = report.urgent_alerts[0].headline if report.urgent_alerts else report.regional_article.headline
    risk_score = report.risk_radar.overall_score if report.risk_radar else None
    regime = report.risk_radar.regime_label if report.risk_radar else ""
    critical_count = sum(1 for a in report.urgent_alerts if a.urgency.upper() == "CRITICAL")
    bullish_count = sum(1 for m in report.market_outlook if m.direction == "Bullish")
    bearish_count = sum(1 for m in report.market_outlook if m.direction == "Bearish")

    return {
        "edition_id": report.edition_id,
        "edition": report.edition,
        "generated_at_riyadh": report.generated_at_riyadh,
        "generated_at_utc": report.generated_at_utc,
        "executive_summary": report.executive_summary,
        "top_headline": top_headline,
        "risk_score": risk_score,
        "regime_label": regime,
        "critical_alerts": critical_count,
        "bullish_markets": bullish_count,
        "bearish_markets": bearish_count,
        "provider_used": report.provider_used,
        "path": history_rel_path,
    }


def _update_market_series(
    series_path: pathlib.Path,
    report: BriefingReport,
    max_points: int = 120,
) -> None:
    existing = _load_json_or_default(series_path, {"updated_at_utc": "", "symbols": {}})
    if not isinstance(existing, dict):
        existing = {"updated_at_utc": "", "symbols": {}}
    symbols_map = existing.get("symbols")
    if not isinstance(symbols_map, dict):
        symbols_map = {}

    for quote in report.raw_market_quotes:
        sym = quote.symbol
        entry = symbols_map.get(sym)
        if not isinstance(entry, dict):
            entry = {
                "symbol": sym,
                "name": quote.name,
                "category": quote.category,
                "currency": quote.currency,
                "points": [],
            }
        else:
            entry["name"] = quote.name
            entry["category"] = quote.category
            entry["currency"] = quote.currency

        points = entry.get("points")
        if not isinstance(points, list):
            points = []

        new_point = {
            "edition_id": report.edition_id,
            "riyadh": report.generated_at_riyadh,
            "utc": report.generated_at_utc,
            "price": round(quote.price, 6),
            "change_pct": round(quote.change_pct, 4) if quote.change_pct is not None else None,
        }

        # Replace existing point if same edition_id, otherwise append.
        points = [p for p in points if isinstance(p, dict) and p.get("edition_id") != report.edition_id]
        points.append(new_point)
        entry["points"] = points[-max_points:]
        symbols_map[sym] = entry

    _write_json(
        series_path,
        {
            "updated_at_utc": report.generated_at_utc,
            "updated_at_riyadh": report.generated_at_riyadh,
            "symbols": symbols_map,
        },
    )


def publish_dashboard_data(
    report: BriefingReport,
    publish_dir: pathlib.Path,
    *,
    max_history: int = 90,
) -> dict[str, pathlib.Path]:
    """Write latest.json, timestamped archive entry, index.json, and market_series.json."""
    if not report.edition_id:
        report.edition_id = build_edition_id(report.generated_at_utc, report.edition)

    publish_dir.mkdir(parents=True, exist_ok=True)
    history_dir = publish_dir / "history"
    history_dir.mkdir(parents=True, exist_ok=True)

    payload = report.to_dict()
    latest_path = publish_dir / "latest.json"
    history_rel = f"history/{report.edition_id}.json"
    history_path = publish_dir / history_rel
    index_path = publish_dir / "index.json"
    series_path = publish_dir / "market_series.json"

    _write_json(latest_path, payload)
    _write_json(history_path, payload)

    # Update index.json (newest first, deduped by edition_id, pruned to max_history).
    existing_index = _load_json_or_default(index_path, {"editions": []})
    editions = existing_index.get("editions") if isinstance(existing_index, dict) else []
    if not isinstance(editions, list):
        editions = []

    new_entry = _build_index_entry(report, history_rel)
    filtered = [
        item for item in editions if isinstance(item, dict) and item.get("edition_id") != report.edition_id
    ]
    updated_editions = [new_entry, *filtered]

    # Prune old history files beyond max_history so the git repo stays lightweight.
    overflow = updated_editions[max_history:]
    updated_editions = updated_editions[:max_history]
    for old_item in overflow:
        old_rel = old_item.get("path")
        if isinstance(old_rel, str):
            old_file = publish_dir / old_rel
            if old_file.is_file():
                try:
                    old_file.unlink()
                except OSError:
                    pass

    _write_json(
        index_path,
        {
            "updated_at_riyadh": report.generated_at_riyadh,
            "updated_at_utc": report.generated_at_utc,
            "total_editions": len(updated_editions),
            "editions": updated_editions,
        },
    )

    _update_market_series(series_path, report)

    LOGGER.info(
        "Published dashboard dataset to %s (edition_id=%s, archive_size=%d)",
        publish_dir.resolve(),
        report.edition_id,
        len(updated_editions),
    )
    return {
        "latest": latest_path,
        "history": history_path,
        "index": index_path,
        "market_series": series_path,
    }
