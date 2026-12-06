"""Live market snapshot fetcher for USD, Global & Saudi Stocks, Crypto, Gold, and Oil."""

from __future__ import annotations

import concurrent.futures
import csv
import io
import logging
import time
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from .http_client import fetch_json, fetch_text
from .models import MarketQuote

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class YahooInstrument:
    category: str
    name: str
    symbol: str
    currency_hint: str
    stooq_symbol: str | None = None


YAHOO_INSTRUMENTS: tuple[YahooInstrument, ...] = (
    # USD
    YahooInstrument("USD", "US Dollar Index (DXY)", "DX-Y.NYB", "pts", "dx.f"),
    YahooInstrument("USD", "EUR/USD", "EURUSD=X", "USD", "eurusd"),
    YahooInstrument("USD", "USD/SAR", "SAR=X", "SAR", "usdsar"),
    # Global Stocks
    YahooInstrument("Global Stocks", "S&P 500", "^GSPC", "pts", "^spx"),
    YahooInstrument("Global Stocks", "Nasdaq Composite", "^IXIC", "pts", "^ndq"),
    YahooInstrument("Global Stocks", "FTSE 100", "^FTSE", "pts", "^ukx"),
    YahooInstrument("Global Stocks", "Nikkei 225", "^N225", "pts", "^nkx"),
    # Saudi / Tadawul Stocks
    YahooInstrument("Saudi Stocks", "Tadawul All Share (TASI)", "^TASI.SR", "pts", None),
    YahooInstrument("Saudi Stocks", "Saudi Aramco", "2222.SR", "SAR", None),
    YahooInstrument("Saudi Stocks", "Al Rajhi Bank", "1120.SR", "SAR", None),
    YahooInstrument("Saudi Stocks", "iShares MSCI Saudi ETF", "KSA", "USD", "ksa.us"),
    # Gold
    YahooInstrument("Gold", "Gold Futures (COMEX)", "GC=F", "USD/oz", "xauusd"),
    YahooInstrument("Gold", "SPDR Gold ETF (GLD)", "GLD", "USD", "gld.us"),
    # Oil
    YahooInstrument("Oil", "Brent Crude", "BZ=F", "USD/bbl", "cb.f"),
    YahooInstrument("Oil", "WTI Crude", "CL=F", "USD/bbl", "cl.f"),
)

CRYPTO_YAHOO_FALLBACKS: tuple[YahooInstrument, ...] = (
    YahooInstrument("Crypto", "Bitcoin (BTC)", "BTC-USD", "USD", "btcusd"),
    YahooInstrument("Crypto", "Ethereum (ETH)", "ETH-USD", "USD", "ethusd"),
    YahooInstrument("Crypto", "Solana (SOL)", "SOL-USD", "USD", None),
)

COINGECKO_IDS: tuple[tuple[str, str, str], ...] = (
    ("bitcoin", "Bitcoin (BTC)", "BTC-USD"),
    ("ethereum", "Ethereum (ETH)", "ETH-USD"),
    ("solana", "Solana (SOL)", "SOL-USD"),
)


def parse_yahoo_chart_payload(payload: dict[str, Any], inst: YahooInstrument) -> MarketQuote | None:
    """Parse Yahoo Finance v8 chart JSON into a MarketQuote."""
    chart = payload.get("chart") or {}
    results = chart.get("result") or []
    if not results:
        return None

    result = results[0] or {}
    meta = result.get("meta") or {}
    indicators = (result.get("indicators") or {}).get("quote") or []
    raw_closes = (indicators[0].get("close") if indicators else None) or []
    valid_closes = [float(v) for v in raw_closes if isinstance(v, (int, float))]

    raw_price = meta.get("regularMarketPrice")
    price: float | None = float(raw_price) if isinstance(raw_price, (int, float)) else None
    if price is None and valid_closes:
        price = valid_closes[-1]
    if price is None or price <= 0:
        return None

    prev_close: float | None = None
    if len(valid_closes) >= 2:
        if abs(valid_closes[-1] - price) / max(price, 1e-9) < 0.0005:
            prev_close = valid_closes[-2]
        else:
            prev_close = valid_closes[-1]
    if prev_close is None:
        raw_prev = meta.get("previousClose") or meta.get("chartPreviousClose")
        if isinstance(raw_prev, (int, float)) and raw_prev > 0:
            prev_close = float(raw_prev)

    change: float | None = None
    change_pct: float | None = None
    if prev_close and prev_close > 0:
        change = price - prev_close
        change_pct = (change / prev_close) * 100.0

    five_day_pct: float | None = None
    if len(valid_closes) >= 2 and valid_closes[0] > 0:
        five_day_pct = ((price - valid_closes[0]) / valid_closes[0]) * 100.0

    as_of = ""
    market_ts = meta.get("regularMarketTime")
    if isinstance(market_ts, (int, float)) and market_ts > 0:
        as_of = datetime.fromtimestamp(market_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    currency = str(meta.get("currency") or inst.currency_hint or "").strip()

    return MarketQuote(
        category=inst.category,
        name=inst.name,
        symbol=inst.symbol,
        price=price,
        currency=currency,
        change=change,
        change_pct=change_pct,
        five_day_pct=five_day_pct,
        as_of=as_of,
        provider="Yahoo Finance",
    )


def _fetch_yahoo_quote(inst: YahooInstrument, timeout: float) -> MarketQuote | None:
    encoded = urllib.parse.quote(inst.symbol, safe="")
    urls = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?range=5d&interval=1d",
        f"https://query2.finance.yahoo.com/v8/finance/chart/{encoded}?range=5d&interval=1d",
    )
    headers = {
        "Accept": "application/json",
        "Referer": "https://finance.yahoo.com/",
    }
    for url in urls:
        try:
            payload = fetch_json(url, headers=headers, timeout=timeout, retries=1)
            quote = parse_yahoo_chart_payload(payload, inst)
            if quote is not None:
                return quote
        except Exception as exc:
            LOGGER.debug("Yahoo fetch failed for %s: %s", inst.symbol, exc)
    return None


def _fetch_stooq_quote(inst: YahooInstrument, timeout: float) -> MarketQuote | None:
    if not inst.stooq_symbol:
        return None
    encoded = urllib.parse.quote(inst.stooq_symbol, safe="")
    # Prefer historical daily CSV (last 5 sessions) so we get accurate 1D & 5D % changes.
    hist_url = f"https://stooq.com/q/d/l/?s={encoded}&i=d"
    try:
        csv_text = fetch_text(hist_url, timeout=timeout, retries=1)
        rows = [
            r
            for r in csv.DictReader(io.StringIO(csv_text))
            if (r.get("Close") or "").strip() not in {"", "N/D"}
        ]
        if rows:
            latest = rows[-1]
            price = float(latest["Close"])
            prev_close = float(rows[-2]["Close"]) if len(rows) >= 2 else None
            five_day_base = float(rows[-6]["Close"]) if len(rows) >= 6 else (
                float(rows[0]["Close"]) if len(rows) >= 2 else None
            )
            change = (price - prev_close) if prev_close else None
            change_pct = ((change / prev_close) * 100.0) if (change is not None and prev_close) else None
            five_day_pct = (
                ((price - five_day_base) / five_day_base) * 100.0
                if (five_day_base and five_day_base > 0)
                else None
            )
            return MarketQuote(
                category=inst.category,
                name=inst.name,
                symbol=inst.symbol,
                price=price,
                currency=inst.currency_hint,
                change=change,
                change_pct=change_pct,
                five_day_pct=five_day_pct,
                as_of=(latest.get("Date") or "").strip(),
                provider="Stooq",
            )
    except Exception as exc:
        LOGGER.debug("Stooq daily history failed for %s: %s", inst.symbol, exc)

    spot_url = f"https://stooq.com/q/l/?s={encoded}&f=sd2t2ohlcv&h&e=csv"
    try:
        csv_text = fetch_text(spot_url, timeout=timeout, retries=1)
        rows = list(csv.DictReader(io.StringIO(csv_text)))
        if not rows:
            return None
        row = rows[0]
        close_str = (row.get("Close") or "").strip()
        open_str = (row.get("Open") or "").strip()
        if not close_str or close_str.upper() == "N/D":
            return None
        price = float(close_str)
        change = None
        change_pct = None
        if open_str and open_str.upper() != "N/D":
            open_val = float(open_str)
            if open_val > 0:
                change = price - open_val
                change_pct = (change / open_val) * 100.0
        as_of = f"{(row.get('Date') or '').strip()} {(row.get('Time') or '').strip()}".strip()
        return MarketQuote(
            category=inst.category,
            name=inst.name,
            symbol=inst.symbol,
            price=price,
            currency=inst.currency_hint,
            change=change,
            change_pct=change_pct,
            as_of=as_of,
            provider="Stooq",
        )
    except Exception as exc:
        LOGGER.debug("Stooq spot fallback failed for %s: %s", inst.symbol, exc)
        return None


def _fetch_usd_fx_fallback(timeout: float) -> list[MarketQuote]:
    """Compute live DXY (ICE basket formula), EUR/USD, and USD/SAR via open.er-api.com."""
    url = "https://open.er-api.com/v6/latest/USD"
    try:
        payload = fetch_json(url, timeout=timeout, retries=1)
        rates = payload.get("rates") if isinstance(payload, dict) else None
        if not isinstance(rates, dict):
            return []
        as_of = str(payload.get("time_last_update_utc") or "").strip()
        quotes: list[MarketQuote] = []

        eur = rates.get("EUR")
        jpy = rates.get("JPY")
        gbp = rates.get("GBP")
        cad = rates.get("CAD")
        sek = rates.get("SEK")
        chf = rates.get("CHF")
        sar = rates.get("SAR")

        if all(isinstance(v, (int, float)) and v > 0 for v in (eur, jpy, gbp, cad, sek, chf)):
            eurusd = 1.0 / float(eur)
            gbpusd = 1.0 / float(gbp)
            dxy = (
                50.14348112
                * (eurusd ** -0.576)
                * (float(jpy) ** 0.136)
                * (gbpusd ** -0.119)
                * (float(cad) ** 0.091)
                * (float(sek) ** 0.042)
                * (float(chf) ** 0.036)
            )
            quotes.append(
                MarketQuote(
                    category="USD",
                    name="US Dollar Index (DXY)",
                    symbol="DX-Y.NYB",
                    price=dxy,
                    currency="pts",
                    as_of=as_of,
                    provider="OpenER-API (ICE basket)",
                )
            )
            quotes.append(
                MarketQuote(
                    category="USD",
                    name="EUR/USD",
                    symbol="EURUSD=X",
                    price=eurusd,
                    currency="USD",
                    as_of=as_of,
                    provider="OpenER-API",
                )
            )
        if isinstance(sar, (int, float)) and sar > 0:
            quotes.append(
                MarketQuote(
                    category="USD",
                    name="USD/SAR",
                    symbol="SAR=X",
                    price=float(sar),
                    currency="SAR",
                    as_of=as_of,
                    provider="OpenER-API",
                )
            )
        return quotes
    except Exception as exc:
        LOGGER.warning("OpenER-API FX fallback failed: %s", exc)
        return []


def _fetch_gold_api_fallback(timeout: float) -> MarketQuote | None:
    """Fetch live spot Gold (XAU/USD) from gold-api.com if Yahoo/Stooq fail."""
    url = "https://api.gold-api.com/price/XAU"
    try:
        payload = fetch_json(url, timeout=timeout, retries=1)
        price = payload.get("price") if isinstance(payload, dict) else None
        if isinstance(price, (int, float)) and price > 0:
            as_of = str(payload.get("updatedAt") or "").strip()
            return MarketQuote(
                category="Gold",
                name="Spot Gold (XAU/USD)",
                symbol="GC=F",
                price=float(price),
                currency="USD/oz",
                as_of=as_of,
                provider="Gold-API",
            )
    except Exception as exc:
        LOGGER.debug("Gold-API fallback failed: %s", exc)
    return None


def _fetch_crypto_quotes(timeout: float) -> list[MarketQuote]:
    ids_param = ",".join(item[0] for item in COINGECKO_IDS)
    url = (
        "https://api.coingecko.com/api/v3/simple/price"
        f"?ids={ids_param}&vs_currencies=usd&include_24hr_change=true&include_last_updated_at=true"
    )
    quotes: list[MarketQuote] = []
    try:
        payload = fetch_json(url, timeout=timeout, retries=1)
        if isinstance(payload, dict):
            for cg_id, name, symbol in COINGECKO_IDS:
                entry = payload.get(cg_id)
                if not isinstance(entry, dict):
                    continue
                price = entry.get("usd")
                if not isinstance(price, (int, float)) or price <= 0:
                    continue
                pct = entry.get("usd_24h_change")
                pct_val = float(pct) if isinstance(pct, (int, float)) else None
                updated_at = entry.get("last_updated_at")
                as_of = ""
                if isinstance(updated_at, (int, float)) and updated_at > 0:
                    as_of = datetime.fromtimestamp(updated_at, tz=timezone.utc).strftime(
                        "%Y-%m-%d %H:%M UTC"
                    )
                quotes.append(
                    MarketQuote(
                        category="Crypto",
                        name=name,
                        symbol=symbol,
                        price=float(price),
                        currency="USD",
                        change_pct=pct_val,
                        as_of=as_of,
                        provider="CoinGecko",
                    )
                )
    except Exception as exc:
        LOGGER.warning("CoinGecko fetch failed, falling back to Yahoo Finance: %s", exc)

    if quotes:
        return quotes

    fallback_quotes: list[MarketQuote] = []
    for inst in CRYPTO_YAHOO_FALLBACKS:
        q = _fetch_yahoo_quote(inst, timeout) or _fetch_stooq_quote(inst, timeout)
        if q is not None:
            fallback_quotes.append(q)
    return fallback_quotes


def _fetch_paced_instruments(timeout: float) -> list[MarketQuote]:
    """Fetch Yahoo/Stooq instruments gently paced to avoid datacenter burst rate limits."""
    quotes: list[MarketQuote] = []
    for idx, inst in enumerate(YAHOO_INSTRUMENTS):
        if idx > 0:
            time.sleep(0.35)
        quote = _fetch_yahoo_quote(inst, timeout)
        if quote is None:
            quote = _fetch_stooq_quote(inst, timeout)
        if quote is not None:
            quotes.append(quote)
        else:
            LOGGER.warning("No live quote returned for %s (%s)", inst.name, inst.symbol)
    return quotes


CATEGORY_ORDER: dict[str, int] = {
    "USD": 0,
    "Global Stocks": 1,
    "Saudi Stocks": 2,
    "Crypto": 3,
    "Gold": 4,
    "Oil": 5,
}


def fetch_market_snapshots(*, timeout: float = 15.0) -> list[MarketQuote]:
    """Fetch live quotes across USD, Global Stocks, Saudi/Tadawul Stocks, Crypto, Gold, and Oil."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        inst_future = pool.submit(_fetch_paced_instruments, timeout)
        crypto_future = pool.submit(_fetch_crypto_quotes, timeout)
        fx_future = pool.submit(_fetch_usd_fx_fallback, timeout)

        quotes = inst_future.result()
        quotes.extend(crypto_future.result())
        fx_quotes = fx_future.result()

    existing_symbols = {q.symbol for q in quotes}
    for fx_q in fx_quotes:
        if fx_q.symbol not in existing_symbols:
            quotes.append(fx_q)
            existing_symbols.add(fx_q.symbol)

    if not any(q.category == "Gold" for q in quotes):
        gold_q = _fetch_gold_api_fallback(timeout)
        if gold_q is not None:
            quotes.append(gold_q)

    symbol_order = {inst.symbol: idx for idx, inst in enumerate(YAHOO_INSTRUMENTS)}
    for idx, (_, _, sym) in enumerate(COINGECKO_IDS, start=len(YAHOO_INSTRUMENTS)):
        symbol_order[sym] = idx

    quotes.sort(key=lambda q: (CATEGORY_ORDER.get(q.category, 99), symbol_order.get(q.symbol, 999)))
    covered = len({q.category for q in quotes})
    LOGGER.info("Fetched %d live market quotes across %d/6 categories", len(quotes), covered)
    return quotes


def format_market_snapshot_table(quotes: list[MarketQuote]) -> str:
    """Format fetched quotes as a concise plain-text table for logging and LLM prompting."""
    if not quotes:
        return "No live market quotes were retrieved from direct quote endpoints; verify latest live benchmarks via Google Search."

    lines = [
        "Category | Benchmark | Symbol | Price | 1D/24h % | 5D % | As Of",
        "---|---|---|---|---|---|---",
    ]
    for q in quotes:
        lines.append(
            f"{q.category} | {q.name} | {q.symbol} | "
            f"{q.formatted_price()} {q.currency} | {q.formatted_change_pct()} | "
            f"{q.formatted_five_day_pct()} | {q.as_of or 'live'}"
        )
    return "\n".join(lines)
