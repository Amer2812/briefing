# intel-briefing-automation

Zero-dependency Python 3.12 geopolitical and cross-asset intelligence briefing automation delivered via Gmail SMTP SSL on a 3x daily Riyadh schedule.

## Schedule (Asia/Riyadh · AST / UTC+3)

Configured in [`.github/workflows/briefing.yml`](.github/workflows/briefing.yml):

| Riyadh Time (AST) | UTC Cron (`0 5,11,17 * * *`) | Edition |
| --- | --- | --- |
| 08:00 AM | 05:00 UTC | Morning Edition |
| 02:00 PM | 11:00 UTC | Midday Edition |
| 08:00 PM | 17:00 UTC | Evening Edition |

Manual execution is also enabled via **`workflow_dispatch`** (with optional `dry_run` and `mock_llm` toggles for testing).

## What Each Briefing Includes

1. **Top 5 Urgent News Alerts** ranked by urgency (`CRITICAL` / `HIGH` / `ELEVATED`) with source attributions and links.
2. **Article 1 — Local & Regional Deep Dive**: Major Saudi Arabia, GCC, and Middle East political & economic events.
3. **Article 2 — Global Deep Dive**: Major global political, diplomatic, central bank, and macroeconomic events.
4. **Market Outlook**: Structured coverage of **USD**, **Global Stocks**, **Saudi Stocks (Tadawul / TASI)**, **Crypto**, **Gold**, and **Oil** — each with live benchmark, main driver, `Bullish` / `Bearish` / `Neutral` direction, and what to watch next.
5. **Independent Analyst Takeaways & Hidden Risks**: 2–3 non-consensus second-order takeaways and underpriced tail risks.

Delivered as a multipart email (**responsive HTML + clean plain text**) over **Gmail SMTP SSL (`smtp.gmail.com:465`)**.

## Architecture (Zero External Dependencies)

Runs exclusively on the Python 3.12 standard library (`urllib.request`, `xml.etree.ElementTree`, `concurrent.futures`, `zoneinfo`, `smtplib`, `ssl`, `email.mime`):

- `src/intel_briefing/news.py`: Concurrent RSS/Atom aggregator for Saudi/GCC/Middle East and global feeds with HTML stripping and deduplication.
- `src/intel_briefing/markets.py`: Concurrent live market snapshot fetcher (Yahoo Finance chart API, CoinGecko crypto API, and Stooq CSV fallback) across USD, Global Stocks, Saudi/Tadawul (`^TASI.SR`, `2222.SR`, `1120.SR`, `KSA`), Crypto, Gold, and Oil.
- `src/intel_briefing/synthesizer.py`: Gemini REST API (`gemini-2.5-flash` with `google_search` grounding) + automatic OpenAI Chat Completions fallback (`OPENAI_API_KEY`).
- `src/intel_briefing/renderer.py`: Inline-styled HTML and plain-text email renderer.
- `src/intel_briefing/mailer.py`: Gmail SMTP SSL sender (`smtp.gmail.com:465`).

## Required GitHub Actions Secrets

Add these 4 repository secrets under **Settings → Secrets and variables → Actions**:

| Secret | Description |
| --- | --- |
| `GEMINI_API_KEY` | Google AI Studio API key for `gemini-2.5-flash` with Google Search grounding |
| `GMAIL_SENDER` | Gmail address sending the briefing (e.g., `you@gmail.com`) |
| `GMAIL_APP_PASSWORD` | 16-character Google App Password (spaces are stripped automatically) |
| `GMAIL_RECIPIENT` | Recipient email address (or comma-separated list of recipients) |

Optional fallback secret:
- `OPENAI_API_KEY`: Used automatically if `GEMINI_API_KEY` is unavailable or fails.

## Local Usage & Testing

Run the zero-dependency test suite:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Generate a local dry-run preview without sending email:

```bash
PYTHONPATH=src python3 -m intel_briefing --dry-run --mock-llm --output-dir out
```

Run end-to-end locally with your environment variables exported:

```bash
export GEMINI_API_KEY="..."
export GMAIL_SENDER="sender@gmail.com"
export GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"
export GMAIL_RECIPIENT="recipient@gmail.com"
PYTHONPATH=src python3 -m intel_briefing
```
