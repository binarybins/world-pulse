"""US stock themes: which are trending, and how a "sell at +15%" plan has worked on each.

  python stock_ideas.py   -> fetch prices only and print the tables (writes nothing)

  fetch_prices(symbols)   -> {symbol: [(iso_date, close)]}, ~10 years, one call per 20 symbols
  summarise(prices)       -> what raw.json keeps: per-theme stats, per-stock moves, ETF closes
  payload_lines(...)      -> the analyst's inputs (run.build_payload)
  track(...)              -> every past "consider" call, followed until it hits the target
  section(...)            -> Markdown for the report

Measured here: trend, returns, +15% odds, track record. Judged by the analyst: the calls
(`stock_ideas` in analysis.json). Prices are split-adjusted closes without dividends.
"""
import json
import statistics
from datetime import datetime, timezone
from pathlib import Path

import sources
from config import STOCK_BENCHMARK, STOCK_THEMES, TAKE_PROFIT

ROOT = Path(__file__).parent
YEAR = 252  # trading days
TRACK_FROM = "2027-01-01"  # ETF closes kept in raw.json from here, for the track record
THEME = {t["key"]: t for t in STOCK_THEMES}
TARGET = f"+{TAKE_PROFIT * 100:.0f}%"


def all_symbols():
    return list(dict.fromkeys([STOCK_BENCHMARK] + [t["etf"] for t in STOCK_THEMES]
                              + [s for t in STOCK_THEMES for s in t["stocks"]]))


def fetch_prices(symbols):
    """Yahoo's multi-symbol endpoint (unofficial, max 20). Symbols it skips are just absent."""
    data = sources._get("https://query1.finance.yahoo.com/v8/finance/spark",
                        params={"symbols": ",".join(symbols), "range": "10y", "interval": "1d"}).json()
    out = {}
    for sym in symbols:
        d = data.get(sym) or {}
        pts = [(datetime.fromtimestamp(t, timezone.utc).date().isoformat(), c)
               for t, c in zip(d.get("timestamp") or [], d.get("close") or []) if c]
        if len(pts) > YEAR // 2:
            out[sym] = pts
    if not out:
        raise ValueError("no usable price series in the response")
    return out


def _ret(c, days):
    return (c[-1] / c[-1 - days] - 1) * 100 if len(c) > days else None


def moves(c):
    return {"last": c[-1], "m1": _ret(c, 21), "m3": _ret(c, 63), "m6": _ret(c, 126),
            "off_high": (c[-1] / max(c[-YEAR:]) - 1) * 100,
            "vs_200d": (c[-1] / statistics.mean(c[-200:]) - 1) * 100}


def target_odds(c):
    """Buy at every past close that has a full year after it; sell at the target or look again
    after 12 months. Entry days overlap, so this is a rough base rate, not independent trials."""
    waits, misses, dips = [], [], []
    for i in range(len(c) - YEAR):
        buy, low = c[i], 0.0
        for d in range(1, YEAR + 1):
            r = c[i + d] / buy - 1
            low = min(low, r)
            if r >= TAKE_PROFIT:
                waits.append(d)
                break
        else:
            misses.append(r)
        dips.append(low)
    n = len(waits) + len(misses)
    if n < YEAR:
        return None
    return {"entries": n, "hit": 100 * len(waits) / n,
            "wait_months": statistics.median(waits) / 21 if waits else None,
            "miss_result": statistics.median(misses) * 100 if misses else None,
            "bad_dip": sorted(dips)[n // 10] * 100}  # 1 entry in 10 fell at least this far


def trend_label(s, bench):
    """Describes, doesn't predict. Checked 2027-01-01 on these ETFs over 10 years: reached +15% in
    12 months from leading 60%, lagging 60%, weak 66%, stretched 83% of (overlapping) entry days."""
    if s["vs_200d"] < 0:
        return "weak"            # below its 200-day average
    if s["vs_200d"] >= 20:
        return "stretched"       # far above it
    return "leading" if s["m3"] > bench["m3"] else "lagging"


def summarise(prices):
    bench = prices.get(STOCK_BENCHMARK)
    if not bench:
        raise ValueError(f"benchmark {STOCK_BENCHMARK} missing, cannot rank themes")
    bench_c = [p for _, p in bench]
    b = moves(bench_c) | {"odds": target_odds(bench_c), "date": bench[-1][0]}
    themes, closes = {}, {}
    for t in STOCK_THEMES:
        etf = prices.get(t["etf"])
        if not etf:
            themes[t["key"]] = None
            continue
        c = [p for _, p in etf]
        s = moves(c)
        themes[t["key"]] = s | {"trend": trend_label(s, b), "odds": target_odds(c),
                                "stocks": {k: moves([p for _, p in prices[k]]) if k in prices else None
                                           for k in t["stocks"]}}
        closes[t["key"]] = [p for p in etf if p[0] >= TRACK_FROM]
    return {"bench": b, "themes": themes, "closes": closes}


def track(closes, day):
    """Past "consider" calls. Entry = first close on or after the report day (the report comes out
    before that day's US session). A theme already open isn't entered again until it's sold."""
    out, busy_until = [], {}
    for f in sorted((ROOT / "data").glob("????-??-??/analysis.json")):
        called = f.parent.name
        if called >= day:
            continue
        ideas = json.loads(f.read_text(encoding="utf-8")).get("stock_ideas") or {}
        for p in ideas.get("picks", []):
            key = p["key"]
            if p["call"] != "consider" or called <= busy_until.get(key, ""):
                continue
            pts = [x for x in closes.get(key, []) if called <= x[0] < day]
            if not pts:
                continue
            buy = pts[0][1]
            sold = next((x for x in pts if x[1] / buy - 1 >= TAKE_PROFIT), None)
            busy_until[key] = sold[0] if sold else "9999"
            out.append({"key": key, "called": called, "now": (pts[-1][1] / buy - 1) * 100,
                        "low": (min(c for _, c in pts) / buy - 1) * 100, "sold": sold and sold[0]})
    return out


def _p(v):
    return "n/a" if v is None else f"{v:+.0f}%"


def _odds(o):
    if not o:
        return "history too short"
    wait = f"{o['wait_months']:.0f} mo" if o["wait_months"] else "n/a"
    return f"{o['hit']:.0f}% hit (median wait {wait}); misses {_p(o['miss_result'])}; bad dip {_p(o['bad_dip'])}"


def payload_lines(ideas, news, day):
    """Inputs for the analyst's stock_ideas answer."""
    if not ideas:
        return ["\n## US stock themes", "- price fetch failed today: return no picks"]
    b = ideas["bench"]
    lines = [f"\n## US stock themes (computed from closes to {b['date']}; for stock_ideas only)",
             f"Odds = past 10 years, bought any day: share that reached {TARGET} within 12 months, and the "
             "median 12-month result of those that didn't. Bad dip = 1 entry in 10 fell at least this far.",
             f"- benchmark S&P 500 ({STOCK_BENCHMARK}): 1M {_p(b['m1'])}, 3M {_p(b['m3'])}, 6M {_p(b['m6'])}; "
             f"odds {_odds(b['odds'])}"]
    for t in STOCK_THEMES:
        s = ideas["themes"].get(t["key"])
        if not s:
            lines.append(f"- {t['key']} ({t['label']}): price fetch failed, do not pick")
            continue
        stocks = ", ".join(f"{k} 3M {_p(v['m3'])} / {_p(v['off_high'])} from high"
                           for k, v in s["stocks"].items() if v)
        lines.append(f"- {t['key']} ({t['label']}, {t['etf']}): {s['trend']}; 1M {_p(s['m1'])}, 3M {_p(s['m3'])}, "
                     f"6M {_p(s['m6'])}, {_p(s['off_high'])} from 52-week high, {_p(s['vs_200d'])} vs 200-day "
                     f"average; odds {_odds(s['odds'])}; stocks: {stocks}")
    for key, items in (news or {}).items():
        lines.append(f"\n## US stock theme {key} - headlines, last 7 days")
        lines += [f"- {h['title']} ({h['source']})" for h in items or []]
    if past := track(ideas["closes"], day):
        lines.append('\n## Your past "consider" calls')
        lines += [f"- {p['key']} on {p['called']}: " + (f"reached {TARGET} on {p['sold']}" if p["sold"]
                  else f"{p['now']:+.1f}% so far, lowest {p['low']:+.1f}%") for p in past]
    return lines


def section(ideas, analysis, day):
    md = ["## US stock themes to research"]
    if not ideas:
        return md + ["_Price fetch failed today (see Source status)._", ""]
    md += [f"_For a buy, hold, sell at {TARGET} plan. Calls are the analyst's judgment from headlines and price "
           "trends, without company financials or valuations: a shortlist to research, not a forecast._", ""]
    answer = (analysis or {}).get("stock_ideas")
    if answer:
        md += [answer["summary"], ""]
        for p in answer["picks"]:
            t = THEME[p["key"]]
            md += [f"**{p['call'].upper()}: {t['label']}** ({', '.join(t['stocks'])}; ETF {t['etf']})",
                   f"- _Why now:_ {p['why_now']}", f"- _Already priced in?_ {p['priced_in']}",
                   f"- _What would break it:_ {p['risk']}", ""]
    b = ideas["bench"]
    md += [f"### Theme trends (closes to {b['date']})",
           f"| Theme (ETF) | Trend | 1M | 3M | 6M | From 52w high | Hit {TARGET} in 12M | Median wait "
           "| If missed, 12M result | Bad dip |", "|---|---|---|---|---|---|---|---|---|---|"]
    rows = [(t["label"], t["etf"], ideas["themes"].get(t["key"])) for t in STOCK_THEMES]
    rows.sort(key=lambda r: -(r[2]["m3"] or 0) if r[2] else 999)
    for label, etf, s in [("**S&P 500**", STOCK_BENCHMARK, b | {"trend": "benchmark"})] + rows:
        if not s:
            md.append(f"| {label} ({etf}) | fetch failed | | | | | | | | |")
            continue
        o = s["odds"]
        odds = (f"{o['hit']:.0f}% | " + (f"{o['wait_months']:.0f} mo" if o["wait_months"] else "n/a")
                + f" | {_p(o['miss_result'])} | {_p(o['bad_dip'])}") if o else "n/a | | | "
        md.append(f"| {label} ({etf}) | {s['trend']} | {_p(s['m1'])} | {_p(s['m3'])} | {_p(s['m6'])} "
                  f"| {_p(s['off_high'])} | {odds} |")
    md += ["", "_Trend: leading = above its 200-day average and beating the S&P 500 over 3 months; lagging = above "
           "it but behind the S&P; stretched = 20%+ above it; weak = below it. The label describes the "
           "price, it doesn't predict: leading themes haven't hit the target more often than weak ones. Odds use every entry day in up to 10 "
           "years of ETF prices, so they overlap and describe the past; single stocks swing more. "
           "Bad dip = 1 entry in 10 fell at least this far before selling._", "",
           "### Stocks in each theme", "| Theme | 3-month move (distance from 52-week high) |", "|---|---|"]
    for t in STOCK_THEMES:
        if s := ideas["themes"].get(t["key"]):
            md.append(f"| {t['label']} | " + " · ".join(
                f"{k} {_p(v['m3'])} ({_p(v['off_high'])})" if v else f"{k} n/a" for k, v in s["stocks"].items()) + " |")
    if past := track(ideas["closes"], day):
        done = sum(bool(p["sold"]) for p in past)
        md += ["", f"### Track record: {done} of {len(past)} CONSIDER calls reached {TARGET}",
               "| Called | Theme ETF | Result | Lowest point |", "|---|---|---|---|"]
        md += [f"| {p['called']} | {THEME[p['key']]['label'] if p['key'] in THEME else p['key']} | "
               + (f"reached {TARGET} on {p['sold']}" if p["sold"] else f"open, {p['now']:+.1f}%")
               + f" | {p['low']:+.1f}% |" for p in past]
    return md + [""]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    syms, got = all_symbols(), {}
    for i in range(0, len(syms), 20):
        got |= fetch_prices(syms[i:i + 20])
    if gone := [s for s in syms if s not in got]:
        print("No prices for:", ", ".join(gone))
    print("\n".join(section(summarise(got), None, "9999")))
