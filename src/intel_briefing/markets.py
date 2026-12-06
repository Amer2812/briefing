"""Live market snapshot fetcher for USD, Global & Saudi Stocks, Crypto, Gold, and Oil."""

from __future__ import annotations

import concurrent.futures
import logging
import re
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from .http_client import fetch_json
from .models import MarketQuote

LOGGER = logging.getLogger(__name__)

_NUM_RE = re.compile(r"[^0-9.\-+]+")


@dataclass(frozen=True, slots=True)
class BenchmarkSpec:
    category: str
    name: str
    symbol: str
    cnbc_symbol: str
    yahoo_symbol: str
    currency_hint: str


BENCHMARKS: tuple[BenchmarkSpec, ...] = (
    # USD
    BenchmarkSpec("USD", "US Dollar Index (DXY)", "DXY", ".DXY", "DX-Y.NYB", "pts"),
    BenchmarkSpec("USD", "EUR/USD", "EUR/USD", "EUR=", "EURUSD=X", "USD"),
    BenchmarkSpec("USD", "USD/SAR", "USD/SAR", "SAR=", "SAR=X", "SAR"),
    # Global Stocks
    BenchmarkSpec("Global Stocks", "S&P 500", "^GSPC", ".SPX", "^GSPC", "pts"),
    BenchmarkSpec("Global Stocks", "Nasdaq Composite", "^IXIC", ".IXIC", "^IXIC", "pts"),
    BenchmarkSpec("Global Stocks", "FTSE 100", "^FTSE", ".FTSE", "^FTSE", "pts"),
    BenchmarkSpec("Global Stocks", "Nikkei 225", "^N225", ".N225", "^N225", "pts"),
    # Saudi / Tadawul Stocks
    BenchmarkSpec("Saudi Stocks", "Tadawul All Share (TASI)", "^TASI.SR", ".TASI", "^TASI.SR", "pts"),
    BenchmarkSpec("Saudi Stocks", "Saudi Aramco", "2222.SR", "2222-SA", "2222.SR", "SAR"),
    BenchmarkSpec("Saudi Stocks", "Al Rajhi Bank", "1120.SR", "1120-SA", "1120.SR", "SAR"),
    BenchmarkSpec("Saudi Stocks", "iShares MSCI Saudi ETF", "KSA", "KSA", "KSA", "USD"),
    # Gold
    BenchmarkSpec("Gold", "Gold Futures (COMEX)", "GC=F", "@GC.1", "GC=F", "USD/oz"),
    # Oil
    BenchmarkSpec("Oil", "Brent Crude", "BZ=F", "@LCO.1", "BZ=F", "USD/bbl"),
    BenchmarkSpec("Oil", "WTI Crude", "CL=F", "@CL.1", "CL=F", "USD/bbl"),
)

COINGECKO_IDS: tuple[tuple[str, str, str], ...] = (
    ("bitcoin", "Bitcoin (BTC)", "BTC-USD"),
    ("ethereum", "Ethereum (ETH)", "ETH-USD"),
    ("solana", "Solana (SOL)", "SOL-USD"),
)


def _to_float(raw: Any) -> float | None:
    if isinstance(raw, (int, float)):
        return float(raw)
    if not isinstance(raw, str):
        return None
    cleaned = _NUM_RE.sub("", raw.strip())
    if not cleaned or cleaned in {"-", "+", "."}:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_cnbc_quote_payload(
    payload: dict[str, Any],
    specs: tuple[BenchmarkSpec, ...] = BENCHMARKS,
) -> list[MarketQuote]:
    """Parse CNBC batched restQuote JSON payload into MarketQuote objects."""
    formatted_result = payload.get("FormattedQuoteResult") or {}
    raw_quotes = formatted_result.get("FormattedQuote") or []
    if isinstance(raw_quotes, dict):
        raw_quotes = [raw_quotes]

    by_cnbc = {spec.cnbc_symbol.upper(): spec for spec in specs}
    quotes: list[MarketQuote] = []

    for item in raw_quotes:
        if not isinstance(item, dict):
            continue
        sym_key = str(item.get("symbol") or "").strip().upper()
        spec = by_cnbc.get(sym_key)
        if spec is None:
            continue
        price = _to_float(item.get("last"))
        if price is None or price <= 0:
            continue
        change = _to_float(item.get("change"))
        change_pct = _to_float(item.get("change_pct"))
        as_of = str(item.get("last_time") or "").strip()
        currency = str(item.get("curmktstatus") or "")  # unused, keep currency_hint
        _ = currency
        quotes.append(
            MarketQuote(
                category=spec.category,
                name=spec.name,
                symbol=spec.symbol,
                price=price,
                currency=spec.currency_hint,
                change=change,
                change_pct=change_pct,
                as_of=as_of,
                provider="CNBC",
            )
        )
    return quotes


def _fetch_cnbc_batch(timeout: float) -> list[MarketQuote]:
    symbols = "|".join(spec.cnbc_symbol for spec in BENCHMARKS)
    encoded = urllib.parse.quote(symbols, safe="|")
    url = (
        "https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol"
        f"?symbols={encoded}&requestMethod=itv&noform=1&partnerId=2&fund=1"
        "&exthrs=1&output=json&events=1"
    )
    try:
        payload = fetch_json(url, timeout=timeout, retries=1)
        if isinstance(payload, dict):
            quotes = parse_cnbc_quote_payload(payload)
            LOGGER.info("CNBC batch returned %d live quotes", len(quotes))
            return quotes
    except Exception as exc:
        LOGGER.warning("CNBC batch quote fetch failed: %s", exc)
    return []


def parse_yahoo_chart_payload(payload: dict[str, Any], spec: BenchmarkSpec) -> MarketQuote | None:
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

    currency = str(meta.get("currency") or spec.currency_hint or "").strip()

    return MarketQuote(
        category=spec.category,
        name=spec.name,
        symbol=spec.symbol,
        price=price,
        currency=currency,
        change=change,
        change_pct=change_pct,
        five_day_pct=five_day_pct,
        as_of=as_of,
        provider="Yahoo Finance",
    )


def _fetch_yahoo_quote(spec: BenchmarkSpec, timeout: float) -> MarketQuote | None:
    encoded = urllib.parse.quote(spec.yahoo_symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?range=5d&interval=1d"
    try:
        payload = fetch_json(url, timeout=min(timeout, 8.0), retries=0)
        if isinstance(payload, dict):
            return parse_yahoo_chart_payload(payload, spec)
    except Exception as exc:
        LOGGER.debug("Yahoo fallback failed for %s: %s", spec.yahoo_symbol, exc)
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
                    symbol="DXY",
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
                    symbol="EUR/USD",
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
                    symbol="USD/SAR",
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
    """Fetch live spot Gold (XAU/USD) from gold-api.com if primary quote is unavailable."""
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
        LOGGER.warning("CoinGecko fetch failed: %s", exc)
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
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        cnbc_future = pool.submit(_fetch_cnbc_batch, timeout)
        crypto_future = pool.submit(_fetch_crypto_quotes, timeout)
        fx_future = pool.submit(_fetch_usd_fx_fallback, timeout)
        gold_future = pool.submit(_fetch_gold_api_fallback, timeout)

        quotes = cnbc_future.result()
        quotes.extend(crypto_future.result())
        fx_quotes = fx_future.result()
        gold_quote = gold_future.result()

    existing_symbols = {q.symbol for q in quotes}
    for fx_q in fx_quotes:
        if fx_q.symbol not in existing_symbols:
            quotes.append(fx_q)
            existing_symbols.add(fx_q.symbol)

    if gold_quote is not None and not any(q.category == "Gold" for q in quotes):
        quotes.append(gold_quote)
        existing_symbols.add(gold_quote.symbol)

    # Attempt fast single-shot Yahoo fallback only for any still-missing benchmark.
    missing_specs = [spec for spec in BENCHMARKS if spec.symbol not in existing_symbols]
    if missing_specs:
        for spec in missing_specs:
            q = _fetch_yahoo_quote(spec, timeout)
            if q is not None:
                quotes.append(q)
                existing_symbols.add(q.symbol)

    symbol_order = {spec.symbol: idx for idx, spec in enumerate(BENCHMARKS)}
    for idx, (_, _, sym) in enumerate(COINGECKO_IDS, start=len(BENCHMARKS)):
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
