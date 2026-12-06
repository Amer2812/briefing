"""Executive HTML and plain-text email renderers for the intelligence briefing."""

from __future__ import annotations

import html
import urllib.parse

from .models import (
    AnalystTakeaway,
    BriefingArticle,
    BriefingReport,
    MarketOutlookItem,
    MarketQuote,
    SourceAttribution,
    UrgentAlert,
)


def _esc(text: str) -> str:
    return html.escape(text or "", quote=True)


def _safe_url(url: str) -> str:
    candidate = (url or "").strip()
    if not candidate:
        return ""
    parsed = urllib.parse.urlparse(candidate)
    if parsed.scheme.lower() in {"http", "https"} and parsed.netloc:
        return html.escape(candidate, quote=True)
    return ""


def render_subject(report: BriefingReport) -> str:
    """Build a crisp, scan-friendly email subject line anchored in Riyadh time."""
    return f"Intel Briefing · {report.edition} — {report.generated_at_riyadh}"


def _urgency_colors(urgency: str) -> tuple[str, str, str]:
    """Return (bg, fg, border) hex colors for an alert urgency badge."""
    level = urgency.upper()
    if level == "CRITICAL":
        return "#FEF2F2", "#991B1B", "#DC2626"
    if level == "HIGH":
        return "#FFFBEB", "#92400E", "#D97706"
    return "#EFF6FF", "#1E40AF", "#3B82F6"


def _direction_colors(direction: str) -> tuple[str, str]:
    """Return (bg, fg) hex colors for Bullish / Bearish / Neutral badges."""
    val = direction.lower()
    if val == "bullish":
        return "#DCFCE7", "#166534"
    if val == "bearish":
        return "#FEE2E2", "#991B1B"
    return "#F1F5F9", "#334155"


def _render_source_link(name: str, url: str) -> str:
    safe_href = _safe_url(url)
    label = _esc(name or "Source")
    if safe_href:
        return (
            f'<a href="{safe_href}" target="_blank" rel="noopener noreferrer" '
            f'style="color:#1D4ED8;text-decoration:none;font-weight:600;">{label}</a>'
        )
    return f'<span style="color:#475569;font-weight:600;">{label}</span>'


def _render_ticker_strip(quotes: list[MarketQuote]) -> str:
    if not quotes:
        return ""
    # Pick 1 key benchmark per category for a compact top strip (up to 6 items).
    picked: list[MarketQuote] = []
    seen_cats: set[str] = set()
    for q in quotes:
        if q.category not in seen_cats:
            seen_cats.add(q.category)
            picked.append(q)
    if not picked:
        return ""

    cells: list[str] = []
    for q in picked[:6]:
        pct_str = q.formatted_change_pct()
        if q.change_pct is not None and q.change_pct > 0:
            pct_color = "#15803D"
        elif q.change_pct is not None and q.change_pct < 0:
            pct_color = "#B91C1C"
        else:
            pct_color = "#475569"
        cells.append(
            f'<td style="padding:8px 10px;border:1px solid #E2E8F0;background-color:#F8FAFC;'
            f'border-radius:6px;vertical-align:top;width:33.3%;">'
            f'<div style="font-size:10px;font-weight:700;letter-spacing:0.6px;'
            f'text-transform:uppercase;color:#64748B;">{_esc(q.category)}</div>'
            f'<div style="font-size:12px;font-weight:700;color:#0F172A;margin-top:2px;">'
            f'{_esc(q.name)}</div>'
            f'<div style="font-size:13px;font-weight:700;color:#0F172A;margin-top:2px;">'
            f'{_esc(q.formatted_price())} '
            f'<span style="font-size:11px;font-weight:700;color:{pct_color};">{_esc(pct_str)}</span>'
            f"</div></td>"
        )

    rows_html: list[str] = []
    for idx in range(0, len(cells), 3):
        chunk = cells[idx : idx + 3]
        while len(chunk) < 3:
            chunk.append('<td style="padding:8px 10px;width:33.3%;"></td>')
        rows_html.append(f"<tr>{''.join(chunk)}</tr>")

    return (
        '<table role="presentation" width="100%" cellspacing="6" cellpadding="0" '
        'style="border-collapse:separate;margin:0 0 22px 0;">'
        f"{''.join(rows_html)}"
        "</table>"
    )


def _render_alert_html(alert: UrgentAlert) -> str:
    bg, fg, border = _urgency_colors(alert.urgency)
    src_html = _render_source_link(alert.source_name, alert.source_url)
    return (
        f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" '
        f'style="border-collapse:collapse;margin-bottom:12px;border:1px solid #E2E8F0;'
        f'border-left:4px solid {border};border-radius:6px;background-color:#FFFFFF;">'
        "<tr><td style=\"padding:14px 16px;\">"
        '<div style="margin-bottom:6px;">'
        f'<span style="display:inline-block;background-color:#0F172A;color:#FFFFFF;'
        f'font-size:11px;font-weight:700;padding:2px 7px;border-radius:4px;margin-right:6px;">'
        f"#{alert.rank}</span>"
        f'<span style="display:inline-block;background-color:{bg};color:{fg};'
        f'font-size:10px;font-weight:700;letter-spacing:0.6px;padding:2px 8px;'
        f'border-radius:999px;text-transform:uppercase;">{_esc(alert.urgency)}</span>'
        "</div>"
        f'<div style="font-size:15px;font-weight:700;color:#0F172A;line-height:1.35;margin-bottom:6px;">'
        f"{_esc(alert.headline)}</div>"
        f'<div style="font-size:13.5px;color:#334155;line-height:1.55;margin-bottom:6px;">'
        f"{_esc(alert.summary)}</div>"
        + (
            f'<div style="font-size:12.5px;color:#475569;line-height:1.5;margin-bottom:8px;">'
            f'<strong style="color:#0F172A;">Impact:</strong> {_esc(alert.impact)}</div>'
            if alert.impact
            else ""
        )
        + f'<div style="font-size:11.5px;color:#64748B;">Source: {src_html}</div>'
        "</td></tr></table>"
    )


def _render_article_html(article: BriefingArticle) -> str:
    paragraphs_html = "".join(
        f'<p style="margin:0 0 12px 0;font-size:14.5px;line-height:1.68;color:#1E293B;">'
        f"{_esc(p)}</p>"
        for p in article.paragraphs
    )

    key_points_html = ""
    if article.key_points:
        li_items = "".join(
            f'<li style="margin:0 0 6px 0;font-size:13.5px;line-height:1.5;color:#1E293B;">'
            f"{_esc(pt)}</li>"
            for pt in article.key_points
        )
        key_points_html = (
            '<div style="background-color:#F8FAFC;border:1px solid #E2E8F0;border-radius:6px;'
            'padding:12px 16px;margin:14px 0;">'
            '<div style="font-size:11px;font-weight:700;letter-spacing:0.7px;'
            'text-transform:uppercase;color:#475569;margin-bottom:8px;">Key Developments</div>'
            f'<ul style="margin:0;padding-left:18px;">{li_items}</ul>'
            "</div>"
        )

    sources_html = ""
    if article.sources:
        links = " &middot; ".join(
            _render_source_link(s.name, s.url) for s in article.sources[:6]
        )
        sources_html = (
            f'<div style="font-size:11.5px;color:#64748B;margin-top:10px;">'
            f"Sources: {links}</div>"
        )

    return (
        '<div style="margin:26px 0;padding-top:22px;border-top:1px solid #E2E8F0;">'
        f'<div style="font-size:11px;font-weight:700;letter-spacing:1px;'
        f'text-transform:uppercase;color:#B45309;margin-bottom:6px;">'
        f"{_esc(article.section_label)}</div>"
        f'<h2 style="margin:0 0 6px 0;font-size:20px;line-height:1.3;color:#0F172A;'
        f'font-weight:800;">{_esc(article.headline)}</h2>'
        + (
            f'<div style="font-size:14px;color:#475569;line-height:1.45;margin-bottom:14px;'
            f'font-style:italic;">{_esc(article.subheadline)}</div>'
            if article.subheadline
            else '<div style="margin-bottom:12px;"></div>'
        )
        + paragraphs_html
        + key_points_html
        + sources_html
        + "</div>"
    )


def _render_market_outlook_html(items: list[MarketOutlookItem]) -> str:
    cards: list[str] = []
    for item in items:
        badge_bg, badge_fg = _direction_colors(item.direction)
        cards.append(
            '<table role="presentation" width="100%" cellspacing="0" cellpadding="0" '
            'style="border-collapse:collapse;margin-bottom:10px;border:1px solid #E2E8F0;'
            'border-radius:6px;background-color:#FFFFFF;">'
            "<tr><td style=\"padding:12px 15px;\">"
            '<table role="presentation" width="100%" cellspacing="0" cellpadding="0">'
            "<tr>"
            f'<td style="font-size:14.5px;font-weight:800;color:#0F172A;">'
            f"{_esc(item.asset_class)}</td>"
            '<td align="right">'
            f'<span style="display:inline-block;background-color:{badge_bg};color:{badge_fg};'
            f'font-size:11px;font-weight:700;padding:3px 10px;border-radius:999px;'
            f'letter-spacing:0.4px;">{_esc(item.direction)}</span>'
            "</td></tr></table>"
            f'<div style="font-size:12.5px;font-weight:700;color:#1E3A8A;margin-top:6px;">'
            f"Benchmark: {_esc(item.benchmark)}</div>"
            f'<div style="font-size:13px;color:#334155;line-height:1.5;margin-top:6px;">'
            f'<strong style="color:#0F172A;">Main driver:</strong> {_esc(item.main_driver)}</div>'
            f'<div style="font-size:13px;color:#334155;line-height:1.5;margin-top:4px;">'
            f'<strong style="color:#0F172A;">Watch next:</strong> {_esc(item.watch_next)}</div>'
            "</td></tr></table>"
        )
    return "".join(cards)


def _render_takeaways_html(takeaways: list[AnalystTakeaway]) -> str:
    blocks: list[str] = []
    for idx, item in enumerate(takeaways, start=1):
        blocks.append(
            '<div style="background-color:#0F172A;color:#F8FAFC;border-radius:8px;'
            'padding:16px 18px;margin-bottom:12px;border-left:4px solid #F59E0B;">'
            f'<div style="font-size:11px;font-weight:700;letter-spacing:0.8px;'
            f'text-transform:uppercase;color:#FBBF24;margin-bottom:4px;">'
            f"Analyst Note #{idx}</div>"
            f'<div style="font-size:15px;font-weight:700;color:#FFFFFF;margin-bottom:6px;">'
            f"{_esc(item.title)}</div>"
            f'<div style="font-size:13.5px;line-height:1.55;color:#E2E8F0;margin-bottom:8px;">'
            f"{_esc(item.analysis)}</div>"
            f'<div style="font-size:12.5px;line-height:1.5;color:#FDE68A;'
            f'background-color:#1E293B;padding:8px 10px;border-radius:4px;">'
            f"<strong>Hidden Risk:</strong> {_esc(item.hidden_risk)}</div>"
            "</div>"
        )
    return "".join(blocks)


def _render_grounding_footer(sources: list[SourceAttribution]) -> str:
    if not sources:
        return ""
    links = " &middot; ".join(_render_source_link(s.name, s.url) for s in sources[:10])
    return (
        '<div style="margin-top:12px;padding-top:12px;border-top:1px solid #E2E8F0;'
        'font-size:11px;line-height:1.6;color:#64748B;">'
        f"<strong>Verified Grounding Sources:</strong> {links}</div>"
    )


def render_html(report: BriefingReport) -> str:
    """Render a responsive, email-client-safe HTML briefing with inline styles."""
    alerts_html = "".join(_render_alert_html(a) for a in report.urgent_alerts)
    ticker_strip = _render_ticker_strip(report.raw_market_quotes)
    regional_html = _render_article_html(report.regional_article)
    global_html = _render_article_html(report.global_article)
    market_html = _render_market_outlook_html(report.market_outlook)
    takeaways_html = _render_takeaways_html(report.analyst_takeaways)
    grounding_html = _render_grounding_footer(report.grounding_sources)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{_esc(render_subject(report))}</title>
</head>
<body style="margin:0;padding:0;background-color:#F1F5F9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#0F172A;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color:#F1F5F9;padding:20px 10px;">
    <tr>
      <td align="center">
        <table role="presentation" width="680" cellspacing="0" cellpadding="0" style="max-width:680px;width:100%;background-color:#FFFFFF;border-radius:10px;overflow:hidden;border:1px solid #E2E8F0;">
          <!-- Header -->
          <tr>
            <td style="background-color:#0F172A;padding:24px 28px;border-bottom:4px solid #D97706;">
              <div style="font-size:11px;font-weight:700;letter-spacing:1.6px;text-transform:uppercase;color:#FBBF24;">
                INTELLIGENCE BRIEFING · SAUDI / GCC &amp; GLOBAL MARKETS
              </div>
              <h1 style="margin:6px 0 6px 0;font-size:24px;font-weight:800;color:#FFFFFF;line-height:1.25;">
                {_esc(report.edition)}
              </h1>
              <div style="font-size:12.5px;color:#CBD5E1;">
                {_esc(report.generated_at_riyadh)} &nbsp;|&nbsp; {_esc(report.generated_at_utc)}
              </div>
            </td>
          </tr>

          <!-- Main Body -->
          <tr>
            <td style="padding:24px 28px;">
              <!-- Executive Summary -->
              <div style="background-color:#F8FAFC;border:1px solid #CBD5E1;border-radius:8px;padding:15px 18px;margin-bottom:20px;">
                <div style="font-size:11px;font-weight:700;letter-spacing:0.9px;text-transform:uppercase;color:#475569;margin-bottom:6px;">
                  Executive Overview
                </div>
                <div style="font-size:14.5px;line-height:1.6;color:#0F172A;">
                  {_esc(report.executive_summary)}
                </div>
              </div>

              <!-- Live Market Strip -->
              {ticker_strip}

              <!-- Top 5 Urgent Alerts -->
              <div style="margin-bottom:22px;">
                <div style="font-size:11px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#DC2626;margin-bottom:4px;">
                  PRIORITY DISPATCH
                </div>
                <h2 style="margin:0 0 14px 0;font-size:19px;font-weight:800;color:#0F172A;">
                  Top 5 Urgent News Alerts
                </h2>
                {alerts_html}
              </div>

              <!-- Article 1: Local & Regional -->
              {regional_html}

              <!-- Article 2: Global -->
              {global_html}

              <!-- Market Outlook -->
              <div style="margin:26px 0;padding-top:22px;border-top:1px solid #E2E8F0;">
                <div style="font-size:11px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#1D4ED8;margin-bottom:4px;">
                  CROSS-ASSET DESK
                </div>
                <h2 style="margin:0 0 14px 0;font-size:19px;font-weight:800;color:#0F172A;">
                  Market Outlook: USD, Global &amp; Saudi Stocks, Crypto, Gold &amp; Oil
                </h2>
                {market_html}
              </div>

              <!-- Independent Analyst Takeaways & Hidden Risks -->
              <div style="margin:26px 0 8px 0;padding-top:22px;border-top:1px solid #E2E8F0;">
                <div style="font-size:11px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#B45309;margin-bottom:4px;">
                  SECOND-ORDER ANALYSIS
                </div>
                <h2 style="margin:0 0 14px 0;font-size:19px;font-weight:800;color:#0F172A;">
                  Independent Analyst Takeaways &amp; Hidden Risks
                </h2>
                {takeaways_html}
              </div>

              <!-- Footer -->
              <div style="margin-top:24px;padding-top:14px;border-top:1px solid #E2E8F0;font-size:11.5px;color:#64748B;line-height:1.55;">
                <div>
                  <strong>Synthesis Engine:</strong> {_esc(report.provider_used)} &nbsp;|&nbsp;
                  <strong>Schedule:</strong> 08:00, 14:00, 20:00 Asia/Riyadh (AST)
                </div>
                {grounding_html}
              </div>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


def _render_article_text(article: BriefingArticle) -> str:
    lines = [
        "=" * 72,
        article.section_label,
        article.headline,
    ]
    if article.subheadline:
        lines.append(article.subheadline)
    lines.append("-" * 72)
    for para in article.paragraphs:
        lines.append(para)
        lines.append("")
    if article.key_points:
        lines.append("Key Developments:")
        for pt in article.key_points:
            lines.append(f"  * {pt}")
        lines.append("")
    if article.sources:
        src_parts = [f"{s.name} ({s.url})" if s.url else s.name for s in article.sources]
        lines.append("Sources: " + " | ".join(src_parts))
    return "\n".join(lines).rstrip()


def render_plain_text(report: BriefingReport) -> str:
    """Render a clean, readable plain-text version of the briefing."""
    lines: list[str] = [
        f"INTELLIGENCE BRIEFING — {report.edition.upper()}",
        f"Riyadh: {report.generated_at_riyadh} | UTC: {report.generated_at_utc}",
        "=" * 72,
        "",
        "EXECUTIVE OVERVIEW",
        report.executive_summary,
        "",
        "=" * 72,
        "TOP 5 URGENT NEWS ALERTS (RANKED BY URGENCY)",
        "-" * 72,
    ]

    for alert in report.urgent_alerts:
        src = f"{alert.source_name} ({alert.source_url})" if alert.source_url else alert.source_name
        lines.append(f"#{alert.rank} [{alert.urgency}] {alert.headline}")
        if alert.summary:
            lines.append(f"   {alert.summary}")
        if alert.impact:
            lines.append(f"   Impact: {alert.impact}")
        lines.append(f"   Source: {src}")
        lines.append("")

    lines.append(_render_article_text(report.regional_article))
    lines.append("")
    lines.append(_render_article_text(report.global_article))
    lines.append("")
    lines.append("=" * 72)
    lines.append("MARKET OUTLOOK (USD, GLOBAL & SAUDI STOCKS, CRYPTO, GOLD, OIL)")
    lines.append("-" * 72)
    for item in report.market_outlook:
        lines.append(f"[{item.asset_class}] Direction: {item.direction.upper()}")
        lines.append(f"  Benchmark  : {item.benchmark}")
        lines.append(f"  Main Driver: {item.main_driver}")
        lines.append(f"  Watch Next : {item.watch_next}")
        lines.append("")

    lines.append("=" * 72)
    lines.append("INDEPENDENT ANALYST TAKEAWAYS & HIDDEN RISKS")
    lines.append("-" * 72)
    for idx, takeaway in enumerate(report.analyst_takeaways, start=1):
        lines.append(f"{idx}. {takeaway.title}")
        lines.append(f"   Analysis   : {takeaway.analysis}")
        lines.append(f"   Hidden Risk: {takeaway.hidden_risk}")
        lines.append("")

    lines.append("-" * 72)
    lines.append(f"Synthesis Engine: {report.provider_used}")
    if report.grounding_sources:
        lines.append("Verified Grounding Sources:")
        for s in report.grounding_sources[:10]:
            lines.append(f"  - {s.name}: {s.url}" if s.url else f"  - {s.name}")

    return "\n".join(lines).rstrip() + "\n"
