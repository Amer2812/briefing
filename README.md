# intel-briefing-automation · Riyadh Intel Desk

Zero-dependency Python 3.12 geopolitical and cross-asset intelligence platform with an auto-updating static web dashboard (`web/`) and optional Gmail SMTP SSL delivery on a 3x daily Riyadh schedule.

## Schedule (Asia/Riyadh · AST / UTC+3)

Configured in [`.github/workflows/briefing.yml`](.github/workflows/briefing.yml):

| Riyadh Time (AST) | UTC Cron (`0 5,11,17 * * *`) | Edition |
| --- | --- | --- |
| 08:00 AM | 05:00 UTC | Morning Edition |
| 02:00 PM | 11:00 UTC | Midday Edition |
| 08:00 PM | 17:00 UTC | Evening Edition |

On every run, GitHub Actions fetches live news & markets, synthesizes the intelligence briefing via Gemini, updates `web/data/` (`latest.json`, `history/*.json`, `index.json`, and `market_series.json`), and commits it back to `main` so your static host redeploys automatically.

## Web Dashboard Features (`web/`)

Zero build step (pure HTML5, Vanilla CSS, and ES2022 JS):

- **AI Geopolitical & Market Risk Radar**: Composite 0–100 risk gauge + 4 scored sub-dimensions (Saudi & GCC Stability, Middle East Geopolitics, Global Macro & Rates, Energy & Commodity Volatility).
- **What Changed Since Last Briefing**: Automatic AI delta comparison against the previous Riyadh edition.
- **Saudi Arabia & GCC Strategic Pulse**: Dedicated oil/fiscal, SAR/SAMA liquidity, Tadawul flow bias, and Vision 2030 macro strip.
- **Top 5 Urgent News Alerts**: Filterable by `CRITICAL` / `HIGH` / `ELEVATED`, with source links and personal Save/Pin drawer.
- **Regional & Global Deep-Dive Articles**: Side-by-side or single-column editorial reading mode with key developments and source links.
- **Cross-Asset Market Outlook & Multi-Run SVG Trend Chart**: Tracks USD, Global Stocks, Saudi Stocks (Tadawul/KSA), Crypto, Gold, and Oil with conviction meters, key levels, direction filters, and rolling multi-edition trend lines.
- **Independent Analyst Takeaways & Hidden Risks** + **Upcoming 24–72h Catalyst Calendar**.
- **Edition Archive & Searchable Live Wire Explorer**: Browse historical editions, search across all ~48 live RSS headlines, copy Markdown briefs, print/export PDF, and toggle Editorial Light / Executive Dark themes.

## Free Private Hosting Setup (Cloudflare Pages — Recommended)

1. Go to [Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git](https://dash.cloudflare.com/) and select `Amer2812/intel-briefing-automation`.
2. Configure build settings:
   - **Production branch:** `main`
   - **Build command:** *(leave empty)*
   - **Build output directory:** `web`
3. Deploy — every scheduled GitHub Actions run pushes `web/data/` and Cloudflare Pages auto-updates in ~10 seconds.
4. *(Optional privacy lock)* Enable **Cloudflare Zero Trust → Access** on your Pages domain to require Google or one-time email passcode login for yourself and invited readers (free for up to 50 users).

*(Alternative: Vercel or Netlify with Output / Publish Directory set to `web` and Build Command left empty.)*

## Local Usage & Testing

Run the zero-dependency unit test suite:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Preview the dashboard locally with live or mock data:

```bash
PYTHONPATH=src python3 -m intel_briefing --skip-email --mock-llm --publish-dir web/data
python3 -m http.server 8000 --directory web
```
