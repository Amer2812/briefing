"""CLI entry point and end-to-end orchestration for the intelligence briefing & web dashboard."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import logging
import pathlib
import sys

from .config import AppConfig, get_edition_label
from .mailer import send_gmail_ssl
from .markets import fetch_market_snapshots, format_market_snapshot_table
from .news import fetch_all_news
from .publisher import load_previous_briefing, publish_dashboard_data
from .renderer import render_html, render_plain_text, render_subject
from .synthesizer import build_mock_briefing, synthesize_arabic_translation, synthesize_briefing

LOGGER = logging.getLogger("intel_briefing")


def _configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="intel-briefing",
        description="Fetch live Saudi/GCC/Global news & markets, synthesize via Gemini/OpenAI, publish to web dashboard, and optionally email via Gmail SMTP SSL.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate the briefing without sending email or updating --publish-dir unless explicitly requested.",
    )
    parser.add_argument(
        "--skip-email",
        action="store_true",
        help="Skip Gmail SMTP email delivery while still running synthesis and publishing dashboard JSON data.",
    )
    parser.add_argument(
        "--mock-llm",
        action="store_true",
        help="Assemble a deterministic preview briefing from live feeds without calling Gemini or OpenAI.",
    )
    parser.add_argument(
        "--output-dir",
        type=pathlib.Path,
        default=pathlib.Path("out"),
        help="Directory to write briefing.html, briefing.txt, and briefing.json (default: ./out).",
    )
    parser.add_argument(
        "--publish-dir",
        type=pathlib.Path,
        default=None,
        help="Optional static web dashboard data directory (e.g., web/data) to update latest.json, archive history, index.json, and market_series.json.",
    )
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Skip writing rendered files to --output-dir.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose debug logging.",
    )
    return parser.parse_args(argv)


def run_pipeline(
    *,
    config: AppConfig,
    dry_run: bool = False,
    skip_email: bool = False,
    mock_llm: bool = False,
    output_dir: pathlib.Path | None = None,
    publish_dir: pathlib.Path | None = None,
) -> int:
    """Execute the full live fetch -> synthesize -> publish dashboard -> optional email pipeline."""
    local_dt, utc_dt = config.now_pair()
    edition = get_edition_label(local_dt)
    riyadh_str = local_dt.strftime("%d %b %Y, %H:%M AST")
    utc_str = utc_dt.strftime("%Y-%m-%d %H:%M UTC")

    LOGGER.info("Starting Intelligence Briefing | %s | %s (%s)", edition, riyadh_str, utc_str)

    previous_briefing = load_previous_briefing(publish_dir) if publish_dir is not None else None
    if previous_briefing is not None:
        LOGGER.info(
            "Loaded previous edition (%s) for delta comparison",
            previous_briefing.get("generated_at_riyadh", "unknown"),
        )

    # 1. Fetch live regional/global news and live market snapshots concurrently.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        news_future = pool.submit(
            fetch_all_news,
            timeout=config.http_timeout,
            max_regional=config.max_regional_news,
            max_global=config.max_global_news,
        )
        markets_future = pool.submit(
            fetch_market_snapshots,
            timeout=config.http_timeout,
        )
        regional_news, global_news = news_future.result()
        market_quotes = markets_future.result()

    LOGGER.info(
        "Live data collected: %d regional headlines, %d global headlines, %d market quotes",
        len(regional_news),
        len(global_news),
        len(market_quotes),
    )
    LOGGER.info("Live market snapshot:\n%s", format_market_snapshot_table(market_quotes))

    # 2. Validate required secrets cleanly after live data collection.
    should_send_email = not (dry_run or skip_email)
    missing_secrets: list[str] = []
    if not mock_llm and not config.has_llm_credentials():
        missing_secrets.append("GEMINI_API_KEY (or fallback OPENAI_API_KEY)")
    if should_send_email:
        missing_secrets.extend(config.missing_email_secrets())

    if missing_secrets:
        LOGGER.error(
            "Missing required secrets: %s. Add them in your repository's "
            "Settings -> Secrets and variables -> Actions, then re-run the workflow.",
            ", ".join(missing_secrets),
        )
        return 2

    # 3. Synthesize briefing via Gemini (with grounding & fallback) or OpenAI fallback.
    if mock_llm:
        report = build_mock_briefing(
            edition=edition,
            generated_at_riyadh=riyadh_str,
            generated_at_utc=utc_str,
            regional_news=regional_news,
            global_news=global_news,
            market_quotes=market_quotes,
        )
    else:
        report = synthesize_briefing(
            config=config,
            edition=edition,
            generated_at_riyadh=riyadh_str,
            generated_at_utc=utc_str,
            regional_news=regional_news,
            global_news=global_news,
            market_quotes=market_quotes,
            previous_briefing=previous_briefing,
        )
        report.ar = synthesize_arabic_translation(report=report, config=config)

    # 4. Publish structured JSON archive & rolling market time-series to web dashboard directory.
    if publish_dir is not None:
        publish_dashboard_data(report, publish_dir)

    # 5. Render email subject, HTML, and plain-text bodies.
    subject = render_subject(report)
    html_body = render_html(report)
    plain_text = render_plain_text(report)

    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "briefing.html").write_text(html_body, encoding="utf-8")
        (output_dir / "briefing.txt").write_text(plain_text, encoding="utf-8")
        (output_dir / "briefing.json").write_text(
            json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        LOGGER.info("Saved rendered briefing files to %s", output_dir.resolve())

    # 6. Send via Gmail SMTP SSL unless dry-run or skip-email mode is requested.
    if not should_send_email:
        LOGGER.info("Email delivery skipped; dashboard data ready. Subject: %s", subject)
        return 0

    send_gmail_ssl(
        sender=config.gmail_sender,
        app_password=config.gmail_app_password,
        recipients=config.gmail_recipients,
        subject=subject,
        plain_text=plain_text,
        html_body=html_body,
    )
    LOGGER.info("Briefing completed and emailed: %s", subject)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    _configure_logging(args.verbose)
    config = AppConfig.from_env()
    out_dir = None if args.no_write else args.output_dir
    try:
        return run_pipeline(
            config=config,
            dry_run=args.dry_run,
            skip_email=args.skip_email,
            mock_llm=args.mock_llm,
            output_dir=out_dir,
            publish_dir=args.publish_dir,
        )
    except Exception:
        LOGGER.exception("Intelligence briefing pipeline failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
