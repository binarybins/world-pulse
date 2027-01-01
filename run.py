"""Daily run.
  python run.py                  fetch + Claude API + report (needs ANTHROPIC_API_KEY)
  python run.py --no-llm         fetch + data-only report, no AI
  python run.py --prompt-only    fetch + write data/<day>/prompt.md for Claude Code to answer
  python run.py --use-analysis   no fetch: render report from data/<day>/analysis.json"""
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import sources
import stock_ideas
from config import (CATCHUP_DAYS_MAX, CATCHUP_QUERIES, HOLDINGS, INDICATORS, MARKET_NEWS, OUTLETS, STOCK_THEMES,
                    STRAITS_TIMES, THEMES,
                    TOP_NEWS, TRENDS_GEOS,
                    news_search, news_search_between)
from report import indicator_stats, render

SGT = timezone(timedelta(hours=8))
ROOT = Path(__file__).parent
HISTORY = ROOT / "data" / "history.jsonl"


def collect(missed=()):
    raw, status = {"news": {}, "trends": {}, "china": {}, "themes": {}, "markets": {}, "indicators": {}}, []

    def grab(name, fn, *args, pause=0.0):
        try:
            out = fn(*args)
            status.append((name, "ok", ""))
            return out
        except Exception as e:  # noqa: BLE001 - every failure goes in the report
            status.append((name, "FAILED", f"{type(e).__name__}: {e}"[:200]))
            return None
        finally:
            time.sleep(pause)

    for region, url in TOP_NEWS.items():
        if (got := grab(f"news:{region}", sources.google_news, url, 40, pause=1)):
            raw["news"][region] = got[0]
    raw["st"] = {key: grab(f"st:{key}", sources.straits_times, url, pause=1)
                 for key, url in STRAITS_TIMES.items()}
    raw["outlets"] = {key: grab(key, sources.rss_with_summary, o["url"], pause=1)
                      for key, o in OUTLETS.items()}
    for geo in TRENDS_GEOS:
        raw["trends"][geo] = grab(f"trends:{geo}", sources.google_trends, geo, pause=1)
    for name, fn in [("baidu", sources.baidu_hot), ("toutiao", sources.toutiao_hot),
                     ("zhihu", sources.zhihu_hot)]:
        raw["china"][name] = grab(f"china:{name}", fn)
    for t in THEMES:
        world = grab(f"theme:{t['key']}", sources.google_news, news_search(t["query"]), 15, pause=1)
        sg = grab(f"theme:{t['key']}+SG", sources.google_news,
                  news_search(f"({t['query']}) Singapore"), 10, pause=1)
        raw["themes"][t["key"]] = {
            "headlines": world[0] if world else [],
            "sg_headlines": sg[0] if sg else [],
            "sg_count_24h": sg[1] if sg else None,  # 100 = feed cap, read as ">=100"
        }
        if t.get("extra_query"):
            extra = grab(f"theme:{t['key']}+extra", sources.google_news, news_search(t["extra_query"]), 10, pause=1)
            raw["themes"][t["key"]]["extra_headlines"] = extra[0] if extra else []
    for key, q in MARKET_NEWS.items():
        got = grab(f"markets:{key}", sources.google_news, news_search(q), 15, pause=1)
        raw["markets"][key] = got[0] if got else []
    for key, ind in INDICATORS.items():
        raw["indicators"][key] = grab(f"ind:{key}", sources.yahoo_daily, ind["symbol"])
    import holdings  # display only: not used in build_payload, so the analyst never sees it
    raw["holdings"] = {key: grab(f"holding:{key}", holdings.fetch, key, pause=0.5) for key in HOLDINGS}
    symbols, prices = stock_ideas.all_symbols(), {}
    for i in range(0, len(symbols), 20):  # the endpoint takes 20 symbols a call
        batch = symbols[i:i + 20]
        if (got := grab(f"stocks:prices{i // 20 + 1}", stock_ideas.fetch_prices, batch, pause=1)):
            prices |= got
            status += [(f"stock:{s}", "FAILED", "missing from Yahoo's response") for s in batch if s not in got]
    raw["stock_ideas"] = grab("stocks:summary", stock_ideas.summarise, prices)
    raw["stock_news"] = {}
    for t in STOCK_THEMES:
        got = grab(f"stocknews:{t['key']}", sources.google_news, news_search(t["query"], "7d"), 8, pause=1)
        raw["stock_news"][t["key"]] = got[0] if got else []
    raw["psi"] = grab("nea:psi", sources.nea_psi)
    raw["catchup"] = {}
    for day in missed:
        queries = [(name, q, 15) for name, q in CATCHUP_QUERIES.items()] + [(t["key"], t["query"], 8) for t in THEMES]
        raw["catchup"][day] = {name: grab(f"catchup:{day}:{name}", catchup_search, q, day, n, pause=1)
                               for name, q, n in queries}
    return raw, status


def catchup_search(query, day, limit):
    """Headlines published on `day` (SGT) - a 2-day search window, filtered on pubDate."""
    d = datetime.fromisoformat(day)
    url = news_search_between(query, (d - timedelta(days=1)).date().isoformat(),
                              (d + timedelta(days=1)).date().isoformat())
    items, _ = sources.google_news(url, 100)
    return [h for h in items if h["published"]
            and parsedate_to_datetime(h["published"]).astimezone(SGT).date().isoformat() == day][:limit]


def missed_days(day, history):
    """Calendar days between the last scored run and today that have no run (newest CATCHUP_DAYS_MAX)."""
    if not history:
        return []
    d, today, out = datetime.fromisoformat(history[-1]["date"]) + timedelta(days=1), datetime.fromisoformat(day), []
    while d < today:
        out.append(d.date().isoformat())
        d += timedelta(days=1)
    return out[-CATCHUP_DAYS_MAX:]


def load_history(before_date):
    if not HISTORY.exists():
        return []
    rows = [json.loads(line) for line in HISTORY.read_text(encoding="utf-8").splitlines() if line]
    return sorted((r for r in rows if r["date"] < before_date), key=lambda r: r["date"])


def save_history(row):
    rows = [r for r in load_history("9999") if r["date"] != row["date"]] + [row]
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    HISTORY.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def build_payload(raw, stats, history, day):
    lines = []

    def heads(title, items, key="title"):
        lines.append(f"\n## {title}")
        for h in items or []:
            extra = " [PINNED]" if h.get("pinned") else ""
            lines.append(f"- {h[key]}{extra}" + (f" ({h['source']})" if h.get("source") else ""))

    heads("Singapore top news (Google News SG)", raw["news"].get("singapore"))
    for key, items in (raw.get("st") or {}).items():
        lines.append(f"\n## The Straits Times - {key} section (headline: one-line summary)")
        lines += [f"- {h['title']}" + (f": {h['summary']}" if h["summary"] else "") for h in items or []]
    heads("World top news (Google News US)", raw["news"].get("world"))
    heads("China edition of Google News (official narrative)", raw["news"].get("china_official"))
    for name, items in raw["china"].items():
        heads(f"China domestic hot list: {name}", items)
    for key, items in (raw.get("outlets") or {}).items():
        lines.append(f"\n## {OUTLETS[key]['label']} (headline: one-line summary)")
        lines += [f"- {h['title']}" + (f": {h['summary']}" if h["summary"] else "") for h in items or []]
    for geo, items in raw["trends"].items():
        lines.append(f"\n## Google Trends {geo}")
        for t in items or []:
            lines.append(f"- {t['query']} ({t['traffic']}) - {t['news'] or ''}")
    for t in THEMES:
        th = raw["themes"][t["key"]]
        heads(f"Theme {t['key']} - global headlines, last 24h", th["headlines"])
        heads(f"Theme {t['key']} - Singapore-linked headlines (count {th['sg_count_24h']}, "
              f"100 = feed cap)", th["sg_headlines"])
        if th.get("extra_headlines"):
            heads(f"Theme {t['key']} - extra: {t['extra_query']}", th["extra_headlines"])
    for key, items in raw.get("markets", {}).items():
        heads(f"Markets - {key} headlines, last 24h", items)
    lines.append("\n## Indicators (z = vs prior 60 trading days)")
    for key, s in stats.items():
        lines.append(f"- {INDICATORS[key]['label']}: {s['last']:.2f} on {s['date']}, "
                     f"1d {s['chg_1d']:+.1f}%, 5d {s['chg_5d']:+.1f}%, z {s['z']:+.1f}")
    if raw.get("psi"):
        lines.append(f"- Singapore PSI 24h by region: {raw['psi']['psi_24h_by_region']}")
    for day, groups in raw.get("catchup", {}).items():
        for name, items in groups.items():
            heads(f"Catch-up {day} (no run that day) - {name}", items)
    if "stock_ideas" in raw:
        lines += stock_ideas.payload_lines(raw["stock_ideas"], raw.get("stock_news"), day)
    if history:
        lines.append("\n## Your scores, last 7 days")
        for h in history[-7:]:
            lines.append(json.dumps({k: v for k, v in h.items() if not k.endswith("_count")}))
    return "\n".join(lines)


def history_row(day, analysis, raw):
    row = {"date": day} | {f"mood_{r['region']}": r["mood"] for r in analysis["regions"]}
    for t in analysis["themes"]:
        row[f"{t['key']}_intensity"] = t["intensity"]
        row[f"{t['key']}_proximity"] = t["proximity"]
        row[f"{t['key']}_sg_count"] = raw["themes"][t["key"]]["sg_count_24h"]
    if analysis.get("markets"):
        row["mood_markets"] = analysis["markets"]["mood"]
    return row


def main():
    args = set(sys.argv[1:])
    now = datetime.now(SGT)
    day = now.date().isoformat()
    out_dir = ROOT / "data" / day
    raw_path, status_path, analysis_path = (out_dir / f for f in ("raw.json", "status.json", "analysis.json"))

    if "--use-analysis" in args:
        if not (raw_path.exists() and analysis_path.exists()):
            sys.exit(f"Need {raw_path} and {analysis_path} - run --prompt-only first, then write the analysis.")
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
        status = [tuple(s) for s in json.loads(status_path.read_text(encoding="utf-8"))]
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        missed = missed_days(day, load_history(day))
        print("Fetching sources ..." + (f" (+ catch-up for {', '.join(missed)})" if missed else ""))
        raw, status = collect(missed)
        raw_path.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
        status_path.write_text(json.dumps(status), encoding="utf-8")
    stats = {k: indicator_stats(v) for k, v in raw["indicators"].items() if v}
    history = load_history(day)

    from analyse import normalise, prompt_document
    analysis, usage = None, None
    if "--prompt-only" in args:
        prompt_path = out_dir / "prompt.md"
        prompt_path.write_text(prompt_document(build_payload(raw, stats, history, day), analysis_path.relative_to(ROOT).as_posix(), day),
                               encoding="utf-8")
        failed = [s for s in status if s[1] != "ok"]
        print(f"Sources: {len(status) - len(failed)}/{len(status)} ok")
        for name, state, err in failed:
            print(f"  {state:8} {name}  {err}")
        print(f"Prompt: {prompt_path}")
        print('Next: in Claude Code say "write today\'s World Pulse analysis", then run '
              "python run.py --use-analysis")
        return
    if "--use-analysis" in args:
        try:
            analysis = normalise(json.loads(analysis_path.read_text(encoding="utf-8")))
            status.append(("claude", "ok", "analysis written in Claude Code"))
        except Exception as e:  # noqa: BLE001
            status.append(("claude", "FAILED", f"{type(e).__name__}: {e}"[:300]))
    elif "--no-llm" in args:
        print("--no-llm: skipping Claude")
    elif not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
        print("No ANTHROPIC_API_KEY set - writing data-only report (tip: use --prompt-only)")
        status.append(("claude", "SKIPPED", "no ANTHROPIC_API_KEY"))
    else:
        print("Asking Claude ...")
        from analyse import analyse
        try:
            analysis, usage = analyse(build_payload(raw, stats, history, day))
            status.append(("claude", "ok", f"{usage['input_tokens']} in / {usage['output_tokens']} out"))
            analysis_path.write_text(json.dumps(analysis, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            status.append(("claude", "FAILED", f"{type(e).__name__}: {e}"[:300]))

    if analysis:
        row = history_row(day, analysis, raw)
        save_history(row)
        history = load_history(day) + [row]

    # One folder per month: reports/YYYY-MM/<day>.md, chart in reports/YYYY-MM/holdings/, so the
    # report's relative link holdings/<day>.svg resolves.
    month_dir = ROOT / "reports" / day[:7]
    path = month_dir / f"{day}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    if any((raw.get("holdings") or {}).values()):
        import holdings
        print(f"Holdings chart: {holdings.write_svg(raw['holdings'], month_dir / 'holdings' / f'{day}.svg', day)}")
    report = render(now, raw, stats, analysis, usage, status, history)
    path.write_text(report, encoding="utf-8")

    failed = [s for s in status if s[1] != "ok"]
    print(f"Report: {path}")
    if analysis:
        import chart
        print(f"Trend chart: {chart.write(load_history('9999'))}")
    print(f"Sources: {len(status) - len(failed)}/{len(status)} ok")
    for name, state, err in failed:
        print(f"  {state:8} {name}  {err}")


if __name__ == "__main__":
    main()
