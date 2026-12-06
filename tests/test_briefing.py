"""Zero-dependency unittest suite covering news, markets, synthesis, rendering, and SMTP SSL."""

from __future__ import annotations

import json
import os
import pathlib
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock
from zoneinfo import ZoneInfo

from intel_briefing.config import AppConfig, get_edition_label
from intel_briefing.mailer import build_mime_message, send_gmail_ssl
from intel_briefing.main import run_pipeline
from intel_briefing.markets import (
    BenchmarkSpec,
    format_market_snapshot_table,
    parse_cnbc_quote_payload,
    parse_yahoo_chart_payload,
)
from intel_briefing.models import MarketQuote, NewsItem
from intel_briefing.news import FeedSource, parse_feed_xml
from intel_briefing.renderer import render_html, render_plain_text, render_subject
from intel_briefing.synthesizer import (
    build_mock_briefing,
    build_report_from_payload,
    extract_json_object,
    synthesize_briefing,
)


SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Google News</title>
    <item>
      <title>Saudi Aramco expands gas capacity under Vision 2030 - Arab News</title>
      <link>https://example.com/aramco-gas</link>
      <pubDate>Sun, 06 Dec 2026 06:30:00 GMT</pubDate>
      <description>&lt;p&gt;Aramco announced new upstream gas milestones in Riyadh.&lt;/p&gt;</description>
      <source url="https://arabnews.com">Arab News</source>
    </item>
  </channel>
</rss>
"""

SAMPLE_ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Global Feed</title>
  <entry>
    <title>Central banks signal cautious rate path into 2027</title>
    <link rel="alternate" href="https://example.com/rates" />
    <updated>2026-12-06T07:15:00Z</updated>
    <summary>Policymakers emphasized data dependence amid sticky services inflation.</summary>
  </entry>
</feed>
"""

SAMPLE_LLM_PAYLOAD = {
    "executive_summary": "Saudi fiscal resilience and oil supply discipline anchor Gulf markets while global equities digest central bank guidance.",
    "urgent_alerts": [
        {
            "rank": 1,
            "urgency": "CRITICAL",
            "headline": "OPEC+ reaffirms output discipline ahead of Q1",
            "summary": "Core producers signaled continued voluntary adjustments to stabilize inventories.",
            "impact": "Supports Brent floor and Saudi fiscal revenue trajectory.",
            "source_name": "Reuters",
            "source_url": "https://example.com/opec",
        },
        {
            "rank": 2,
            "urgency": "HIGH",
            "headline": "Tadawul banking heavyweights lead Riyadh session gains",
            "summary": "Al Rajhi and SNB saw foreign institutional inflows on resilient net interest margins.",
            "impact": "Lifts TASI breadth alongside steady SAR liquidity.",
            "source_name": "Arab News",
            "source_url": "https://example.com/tasi",
        },
        {
            "rank": 3,
            "urgency": "HIGH",
            "headline": "US Treasury yields edge higher after services data",
            "summary": "Stronger-than-expected activity trimmed near-term easing bets.",
            "impact": "Strengthens DXY and tightens global financial conditions.",
            "source_name": "BBC Business",
            "source_url": "https://example.com/ust",
        },
        {
            "rank": 4,
            "urgency": "ELEVATED",
            "headline": "Red Sea maritime insurance premiums stay elevated",
            "summary": "Shipping reroutes continue to extend Asia-Europe transit times.",
            "impact": "Adds modest upward pressure on freight and refined product spreads.",
            "source_name": "CNBC",
            "source_url": "https://example.com/redsea",
        },
        {
            "rank": 5,
            "urgency": "ELEVATED",
            "headline": "Gold consolidates near record territory on sovereign buying",
            "summary": "Central bank reserve diversification continues to cushion real-yield headwinds.",
            "impact": "Keeps bullion bid as a geopolitical hedge.",
            "source_name": "The Guardian",
            "source_url": "https://example.com/gold",
        },
    ],
    "regional_article": {
        "headline": "Riyadh Balances Vision 2030 Capex With Energy Discipline",
        "subheadline": "Non-oil momentum and disciplined OPEC+ policy define the Gulf macro backdrop.",
        "paragraphs": [
            "Saudi Arabia's non-oil private sector continued to expand as mega-project execution and tourism inflows offset conservative oil output targets.",
            "Across the GCC, sovereign wealth funds accelerated bilateral AI, logistics, and renewable energy agreements while maintaining strong dollar-peg reserves.",
        ],
        "key_points": [
            "TASI heavyweight banks attract net foreign inflows.",
            "OPEC+ cohesion remains the primary anchor for Brent pricing.",
        ],
        "sources": [{"name": "Arab News", "url": "https://example.com/aramco-gas"}],
    },
    "global_article": {
        "headline": "Major Central Banks Walk a Narrow Disinflation Tightrope",
        "subheadline": "Diverging growth trajectories in the US, Europe, and Asia reshape capital flows.",
        "paragraphs": [
            "Global bond markets repriced the pace of policy normalization after resilient US services inflation contrasted with softer European industrial indicators.",
            "Trade friction and industrial subsidies remain central themes for multinationals reallocating supply chains across Asia and the Middle East.",
        ],
        "key_points": [
            "DXY strength reflects widening US-Eurozone rate differentials.",
            "Global equities rotate toward cash-generative quality names.",
        ],
        "sources": [{"name": "BBC Business", "url": "https://example.com/rates"}],
    },
    "market_outlook": [
        {
            "asset_class": "USD",
            "benchmark": "DXY 104.50 (+0.30%)",
            "main_driver": "Firm US yields and cautious Fed commentary.",
            "direction": "Bullish",
            "watch_next": "Upcoming US CPI and FOMC speakers.",
        },
        {
            "asset_class": "Global Stocks",
            "benchmark": "S&P 500 5,980 (+0.45%)",
            "main_driver": "Resilient corporate earnings offsetting rate volatility.",
            "direction": "Neutral",
            "watch_next": "10-year Treasury yield reaction near resistance.",
        },
        {
            "asset_class": "Saudi Stocks (Tadawul)",
            "benchmark": "TASI 12,150 (+0.60%) | Aramco 28.40 SAR",
            "main_driver": "Stable Brent crude and foreign inflows into banks.",
            "direction": "Bullish",
            "watch_next": "Weekly Tadawul foreign ownership flows and OPEC+ commentary.",
        },
        {
            "asset_class": "Crypto",
            "benchmark": "BTC $96,200 (+1.80%) | ETH $3,650 (+1.20%)",
            "main_driver": "Spot ETF demand and macro liquidity expectations.",
            "direction": "Bullish",
            "watch_next": "US ETF net inflow data and dollar trajectory.",
        },
        {
            "asset_class": "Gold",
            "benchmark": "COMEX Gold $2,680/oz (+0.40%)",
            "main_driver": "Geopolitical hedging and central bank accumulation.",
            "direction": "Bullish",
            "watch_next": "US real yields and Middle East diplomatic headlines.",
        },
        {
            "asset_class": "Oil",
            "benchmark": "Brent $74.20/bbl (-0.50%) | WTI $70.10/bbl (-0.45%)",
            "main_driver": "OPEC+ discipline balanced against softer Chinese import demand.",
            "direction": "Neutral",
            "watch_next": "EIA inventory drawdowns and OPEC monthly demand revisions.",
        },
    ],
    "analyst_takeaways": [
        {
            "title": "Higher-for-Longer USD Tests GCC Funding Mix",
            "analysis": "With SAR pegged to USD, sustained US rate rigidity raises marginal borrowing costs for Vision 2030 contractors.",
            "hidden_risk": "Secondary refinancing pressure among mid-tier regional corporates if credit spreads widen simultaneously.",
        },
        {
            "title": "Complacency in Maritime Energy Transit",
            "analysis": "Markets have largely priced out immediate supply disruption despite persistent Red Sea rerouting.",
            "hidden_risk": "Any sudden escalation near key chokepoints could trigger an abrupt spike in Brent volatility and freight rates.",
        },
    ],
}


class ConfigTests(unittest.TestCase):
    def test_edition_labels_riyadh_schedule(self) -> None:
        tz = ZoneInfo("Asia/Riyadh")
        self.assertEqual(get_edition_label(datetime(2026, 12, 6, 8, 0, tzinfo=tz)), "Morning Edition")
        self.assertEqual(get_edition_label(datetime(2026, 12, 6, 14, 0, tzinfo=tz)), "Midday Edition")
        self.assertEqual(get_edition_label(datetime(2026, 12, 6, 20, 0, tzinfo=tz)), "Evening Edition")

    def test_app_password_spaces_stripped_and_multi_recipient(self) -> None:
        env = {
            "GEMINI_API_KEY": "test-gemini",
            "GMAIL_SENDER": "sender@gmail.com",
            "GMAIL_APP_PASSWORD": "abcd efgh ijkl mnop",
            "GMAIL_RECIPIENT": "a@example.com, b@example.com",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            cfg = AppConfig.from_env()
        self.assertEqual(cfg.gmail_app_password, "abcdefghijklmnop")
        self.assertEqual(cfg.gmail_recipients, ["a@example.com", "b@example.com"])
        self.assertEqual(cfg.missing_email_secrets(), [])
        self.assertTrue(cfg.has_llm_credentials())


class NewsAndMarketsTests(unittest.TestCase):
    def test_parse_rss_and_atom(self) -> None:
        rss_items = parse_feed_xml(SAMPLE_RSS, FeedSource("Google News (Saudi Arabia)", "https://example.com", "regional"))
        self.assertEqual(len(rss_items), 1)
        self.assertEqual(rss_items[0].title, "Saudi Aramco expands gas capacity under Vision 2030")
        self.assertEqual(rss_items[0].source, "Arab News")
        self.assertIn("upstream gas milestones", rss_items[0].summary)

        atom_items = parse_feed_xml(SAMPLE_ATOM, FeedSource("Global Feed", "https://example.com", "global"))
        self.assertEqual(len(atom_items), 1)
        self.assertEqual(atom_items[0].link, "https://example.com/rates")
        self.assertGreater(atom_items[0].published_ts, 0)

    def test_parse_cnbc_quote_payload(self) -> None:
        payload = {
            "FormattedQuoteResult": {
                "FormattedQuote": [
                    {
                        "symbol": ".TASI",
                        "last": "12,150.50",
                        "change": "+72.30",
                        "change_pct": "+0.60%",
                        "last_time": "2026-12-06T12:00:00",
                    },
                    {
                        "symbol": "@LCO.1",
                        "last": "74.20",
                        "change": "-0.37",
                        "change_pct": "-0.50%",
                        "last_time": "2026-12-06T12:00:00",
                    },
                ]
            }
        }
        quotes = parse_cnbc_quote_payload(payload)
        self.assertEqual(len(quotes), 2)
        self.assertEqual(quotes[0].category, "Saudi Stocks")
        self.assertAlmostEqual(quotes[0].price, 12150.50)
        self.assertAlmostEqual(quotes[0].change_pct or 0.0, 0.60)
        self.assertEqual(quotes[1].category, "Oil")
        self.assertAlmostEqual(quotes[1].price, 74.20)

    def test_parse_yahoo_chart_payload(self) -> None:
        spec = BenchmarkSpec(
            "Saudi Stocks", "Tadawul All Share (TASI)", "^TASI.SR", ".TASI", "^TASI.SR", "pts"
        )
        payload = {
            "chart": {
                "result": [
                    {
                        "meta": {
                            "regularMarketPrice": 12150.5,
                            "previousClose": 12000.0,
                            "currency": "SAR",
                            "regularMarketTime": 1796544000,
                        },
                        "indicators": {
                            "quote": [{"close": [11900.0, 12010.0, 12050.0, 12150.5]}]
                        },
                    }
                ]
            }
        }
        quote = parse_yahoo_chart_payload(payload, spec)
        self.assertIsNotNone(quote)
        assert quote is not None
        self.assertAlmostEqual(quote.price, 12150.5)
        self.assertIsNotNone(quote.change_pct)
        self.assertAlmostEqual(quote.change_pct or 0.0, ((12150.5 - 12050.0) / 12050.0) * 100.0, places=3)
        table = format_market_snapshot_table([quote])
        self.assertIn("^TASI.SR", table)


class SynthesizerTests(unittest.TestCase):
    def test_extract_json_object_handles_fences_and_prose(self) -> None:
        wrapped = 'Here is the JSON:\n```json\n{"executive_summary": "ok"}\n```\nDone.'
        self.assertEqual(extract_json_object(wrapped), {"executive_summary": "ok"})

    def test_gemini_primary_with_grounding_and_thought_skipping(self) -> None:
        gemini_response = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"thought": True, "text": "Internal reasoning..."},
                            {"text": json.dumps(SAMPLE_LLM_PAYLOAD)},
                        ]
                    },
                    "groundingMetadata": {
                        "groundingChunks": [
                            {"web": {"title": "Reuters", "uri": "https://reuters.com/world"}}
                        ]
                    },
                }
            ]
        }
        cfg = AppConfig(
            gemini_api_key="gem-key",
            gemini_model="gemini-2.5-flash",
            openai_api_key="oai-key",
            openai_model="gpt-4o-mini",
            gmail_sender="s@gmail.com",
            gmail_app_password="pass",
            gmail_recipients=["r@gmail.com"],
        )
        with mock.patch("intel_briefing.synthesizer.post_json", return_value=gemini_response) as mock_post:
            report = synthesize_briefing(
                config=cfg,
                edition="Morning Edition",
                generated_at_riyadh="06 Dec 2026, 08:00 AST",
                generated_at_utc="2026-12-06 05:00 UTC",
                regional_news=[],
                global_news=[],
                market_quotes=[],
            )
        self.assertIn("Google Search grounding", report.provider_used)
        self.assertEqual(len(report.urgent_alerts), 5)
        self.assertEqual(len(report.market_outlook), 6)
        self.assertEqual(len(report.grounding_sources), 1)
        # Verify API key passed in header (never in URL query string).
        called_url = mock_post.call_args.args[0]
        self.assertNotIn("gem-key", called_url)
        self.assertEqual(mock_post.call_args.kwargs["headers"]["x-goog-api-key"], "gem-key")

    def test_openai_fallback_when_gemini_fails(self) -> None:
        openai_response = {
            "choices": [{"message": {"content": json.dumps(SAMPLE_LLM_PAYLOAD)}}]
        }
        cfg = AppConfig(
            gemini_api_key="gem-key",
            gemini_model="gemini-2.5-flash",
            openai_api_key="oai-key",
            openai_model="gpt-4o-mini",
            gmail_sender="s@gmail.com",
            gmail_app_password="pass",
            gmail_recipients=["r@gmail.com"],
        )

        def side_effect(url: str, *args: object, **kwargs: object) -> dict[str, object]:
            if "generativelanguage" in url:
                raise RuntimeError("Gemini temporary outage")
            return openai_response

        with mock.patch("intel_briefing.synthesizer.post_json", side_effect=side_effect):
            report = synthesize_briefing(
                config=cfg,
                edition="Midday Edition",
                generated_at_riyadh="06 Dec 2026, 14:00 AST",
                generated_at_utc="2026-12-06 11:00 UTC",
                regional_news=[],
                global_news=[],
                market_quotes=[],
            )
        self.assertIn("OpenAI", report.provider_used)
        self.assertEqual(len(report.urgent_alerts), 5)


class RendererAndMailerTests(unittest.TestCase):
    def test_render_html_and_plain_text_and_xss_safety(self) -> None:
        payload = json.loads(json.dumps(SAMPLE_LLM_PAYLOAD))
        payload["urgent_alerts"][0]["headline"] = "<script>alert(1)</script> OPEC+ update"
        payload["urgent_alerts"][0]["source_url"] = "javascript:alert(1)"

        report = build_report_from_payload(
            payload,
            edition="Evening Edition",
            generated_at_riyadh="06 Dec 2026, 20:00 AST",
            generated_at_utc="2026-12-06 17:00 UTC",
            provider_used="Gemini gemini-2.5-flash (Google Search grounding)",
            grounding_sources=[],
            raw_market_quotes=[
                MarketQuote("Oil", "Brent Crude", "BZ=F", 74.2, "USD/bbl", -0.37, -0.50)
            ],
        )

        subject = render_subject(report)
        html_doc = render_html(report)
        plain_doc = render_plain_text(report)

        self.assertIn("Evening Edition", subject)
        self.assertNotIn("<script>", html_doc)
        self.assertNotIn("javascript:alert", html_doc)
        self.assertIn("Top 5 Urgent News Alerts", html_doc)
        self.assertIn("Saudi Stocks (Tadawul)", html_doc)
        self.assertIn("Independent Analyst Takeaways", html_doc)
        self.assertIn("TOP 5 URGENT NEWS ALERTS", plain_doc)
        self.assertIn("HIDDEN RISKS", plain_doc)

    def test_mailer_uses_smtp_ssl_port_465(self) -> None:
        msg = build_mime_message(
            sender="sender@gmail.com",
            recipients=["dest@gmail.com"],
            subject="Test Subject",
            plain_text="Hello plain",
            html_body="<p>Hello html</p>",
        )
        self.assertEqual(msg.get_content_subtype(), "alternative")

        fake_server = mock.MagicMock()
        fake_cm = mock.MagicMock()
        fake_cm.__enter__.return_value = fake_server
        with mock.patch("intel_briefing.mailer.smtplib.SMTP_SSL", return_value=fake_cm) as smtp_cls:
            send_gmail_ssl(
                sender="sender@gmail.com",
                app_password="secretpassword",
                recipients=["dest@gmail.com"],
                subject="Test Subject",
                plain_text="Hello plain",
                html_body="<p>Hello html</p>",
            )
        smtp_cls.assert_called_once()
        self.assertEqual(smtp_cls.call_args.args[:2], ("smtp.gmail.com", 465))
        fake_server.login.assert_called_once_with("sender@gmail.com", "secretpassword")
        fake_server.sendmail.assert_called_once()

    def test_pipeline_dry_run_mock_llm_writes_outputs(self) -> None:
        cfg = AppConfig(
            gemini_api_key="",
            gemini_model="gemini-2.5-flash",
            openai_api_key="",
            openai_model="gpt-4o-mini",
            gmail_sender="",
            gmail_app_password="",
            gmail_recipients=[],
        )
        sample_news = [
            NewsItem(
                title="Riyadh announces industrial investment wave",
                link="https://example.com/riyadh",
                source="Arab News",
                published="2026-12-06 05:00 UTC",
                summary="New logistics zones unveiled.",
                region="regional",
                published_ts=1796533200.0,
            )
        ]
        sample_quotes = [
            MarketQuote("USD", "US Dollar Index (DXY)", "DX-Y.NYB", 104.2, "pts", 0.3, 0.29)
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = pathlib.Path(tmpdir)
            with (
                mock.patch("intel_briefing.main.fetch_all_news", return_value=(sample_news, [])),
                mock.patch("intel_briefing.main.fetch_market_snapshots", return_value=sample_quotes),
            ):
                rc = run_pipeline(config=cfg, dry_run=True, mock_llm=True, output_dir=out_path)
            self.assertEqual(rc, 0)
            self.assertTrue((out_path / "briefing.html").exists())
            self.assertTrue((out_path / "briefing.txt").exists())
            self.assertTrue((out_path / "briefing.json").exists())

            # Without dry_run / mock_llm and without secrets, returns exit code 2.
            with (
                mock.patch("intel_briefing.main.fetch_all_news", return_value=(sample_news, [])),
                mock.patch("intel_briefing.main.fetch_market_snapshots", return_value=sample_quotes),
            ):
                rc_missing = run_pipeline(config=cfg, dry_run=False, mock_llm=False, output_dir=out_path)
            self.assertEqual(rc_missing, 2)

    def test_publish_dashboard_data_and_delta_loading(self) -> None:
        from intel_briefing.publisher import load_previous_briefing, publish_dashboard_data

        sample_news = [
            NewsItem(
                title="Riyadh expands Vision 2030 logistics corridors",
                link="https://example.com/riyadh-logistics",
                source="Arab News",
                published="2026-12-06 05:00 UTC",
                summary="Port and rail investments announced.",
                region="regional",
                published_ts=1796533200.0,
            )
        ]
        quote_run1 = [MarketQuote("Oil", "Brent Crude", "BZ=F", 91.50, "USD/bbl", 0.5, 0.55)]
        quote_run2 = [MarketQuote("Oil", "Brent Crude", "BZ=F", 92.40, "USD/bbl", 0.9, 0.98)]

        report1 = build_mock_briefing(
            edition="Morning Edition",
            generated_at_riyadh="06 Dec 2026, 08:00 AST",
            generated_at_utc="2026-12-06 05:00 UTC",
            regional_news=sample_news,
            global_news=[],
            market_quotes=quote_run1,
        )
        report2 = build_mock_briefing(
            edition="Midday Edition",
            generated_at_riyadh="06 Dec 2026, 14:00 AST",
            generated_at_utc="2026-12-06 11:00 UTC",
            regional_news=sample_news,
            global_news=[],
            market_quotes=quote_run2,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            pub_dir = pathlib.Path(tmpdir) / "web" / "data"
            self.assertIsNone(load_previous_briefing(pub_dir))

            publish_dashboard_data(report1, pub_dir)
            prev = load_previous_briefing(pub_dir)
            self.assertIsNotNone(prev)
            assert prev is not None
            self.assertEqual(prev["edition"], "Morning Edition")

            publish_dashboard_data(report2, pub_dir)
            index_data = json.loads((pub_dir / "index.json").read_text(encoding="utf-8"))
            series_data = json.loads((pub_dir / "market_series.json").read_text(encoding="utf-8"))

            self.assertEqual(index_data["total_editions"], 2)
            self.assertEqual(index_data["editions"][0]["edition"], "Midday Edition")
            self.assertEqual(len(series_data["symbols"]["BZ=F"]["points"]), 2)
            self.assertAlmostEqual(series_data["symbols"]["BZ=F"]["points"][-1]["price"], 92.40)

    def test_pipeline_skip_email_publishes_dashboard_without_gmail_secrets(self) -> None:
        cfg = AppConfig(
            gemini_api_key="",
            gemini_model="gemini-3.5-flash-lite",
            openai_api_key="",
            openai_model="gpt-4o-mini",
            gmail_sender="",
            gmail_app_password="",
            gmail_recipients=[],
        )
        sample_quotes = [MarketQuote("USD", "DXY", "DXY", 104.9, "pts", -0.1, -0.09)]
        with tempfile.TemporaryDirectory() as tmpdir:
            pub_dir = pathlib.Path(tmpdir) / "data"
            with (
                mock.patch("intel_briefing.main.fetch_all_news", return_value=([], [])),
                mock.patch("intel_briefing.main.fetch_market_snapshots", return_value=sample_quotes),
            ):
                rc = run_pipeline(
                    config=cfg,
                    dry_run=False,
                    skip_email=True,
                    mock_llm=True,
                    output_dir=None,
                    publish_dir=pub_dir,
                )
            self.assertEqual(rc, 0)
            self.assertTrue((pub_dir / "latest.json").is_file())
            self.assertTrue((pub_dir / "index.json").is_file())
            self.assertTrue((pub_dir / "market_series.json").is_file())


if __name__ == "__main__":
    unittest.main()
