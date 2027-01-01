"""Stats (indicator z-scores, control-chart flags on your own score history) + Markdown."""
import statistics
from datetime import datetime

import stock_ideas
from config import INDICATORS, THEMES

MIN_BASELINE = 20  # days of history before control-chart flags are trusted


def indicator_stats(series):
    dates, closes = zip(*series)
    last, prior = closes[-1], closes[-61:-1]
    sd = statistics.stdev(prior) if len(prior) > 1 else 0
    return {"date": dates[-1], "last": last,
            "chg_1d": (last / closes[-2] - 1) * 100,
            "chg_5d": (last / closes[-6] - 1) * 100,
            "z": (last - statistics.mean(prior)) / sd if sd else 0.0}


def _indicator_table(stats, keys):
    rows = ["| Indicator | Latest | 1d | 5d | z | |", "|---|---|---|---|---|---|"]
    for key in keys:
        s = stats[key]
        flag = "⚠️" if abs(s["z"]) >= 2 else ""
        rows.append(f"| {INDICATORS[key]['label']} | {s['last']:.2f} ({s['date']}) | {s['chg_1d']:+.1f}% "
                    f"| {s['chg_5d']:+.1f}% | {s['z']:+.1f} | {flag} |")
    return rows


def psi_band(v):
    for limit, word in [(50, "good"), (100, "moderate"), (200, "unhealthy"), (300, "very unhealthy")]:
        if v <= limit:
            return word
    return "hazardous"


def spc_flags(history):
    """Individuals-chart style checks on today's scores vs your own past scores."""
    if len(history) < 2:
        return [], len(history) - 1
    today, prior = history[-1], history[-61:-1]
    if len(prior) < MIN_BASELINE:
        return [], len(prior)
    flags = []
    for field, val in today.items():
        if field == "date" or field.endswith("_count") or not isinstance(val, (int, float)):
            continue
        past = [h[field] for h in prior if isinstance(h.get(field), (int, float))]
        if len(past) < MIN_BASELINE:
            continue
        mean, sd = statistics.mean(past), statistics.stdev(past)
        if sd and abs(z := (val - mean) / sd) >= 2:
            flags.append(f"**{field}** = {val} is {z:+.1f}σ from its {len(past)}-day mean ({mean:.1f})")
        recent = [h.get(field) for h in history[-7:]]
        if len(recent) == 7 and all(isinstance(r, (int, float)) and r > mean for r in recent):
            flags.append(f"**{field}** above its mean 7 days running - sustained shift")
    return flags, len(prior)


def _bar(n, total=5):
    return "●" * n + "○" * (total - n)


def render(now, raw, stats, analysis, usage, status, history):
    md = [f"# World Pulse - {now:%A %d %b %Y}",
          f"_Generated {now:%H:%M} SGT · sources {sum(s[1] == 'ok' for s in status)}/{len(status)} ok_\n"]
    themes = {t["key"]: t for t in THEMES}
    market_keys = [k for k in stats if INDICATORS[k].get("group") == "markets"]
    z_note = "z = distance from the prior 60 trading days, in σ. |z| ≥ 2 is flagged."

    if analysis:
        md += ["## Bottom line", analysis["bottom_line"], ""]

        md += ["## Mood", "| Region | Mood (−5..+5) | Summary |", "|---|---|---|"]
        for r in analysis["regions"]:
            md.append(f"| {r['region'].title()} | **{r['mood']:+d}** {r['mood_word']} | {r['summary']} |")

        for r in analysis["regions"]:
            md += ["", f"### Top stories: {r['region'].title()}"]
            for i, s in enumerate(r["top_stories"][:5], 1):
                md.append(f"{i}. **{s['headline']}** ({s['sentiment']:+d}): {s['why']}")

        md += ["", "## Collapse watch: how close to Singapore?",
               "Proximity: 1 distant · 2 via markets · 3 measurable in SG soon · 4 affecting SG now · 5 acute",
               "", "| Theme | Proximity | Intensity /10 | Trend | SG-linked articles 24h |",
               "|---|---|---|---|---|"]
        for t in sorted(analysis["themes"], key=lambda t: (-t["proximity"], -t["intensity"])):
            n = raw["themes"][t["key"]]["sg_count_24h"]
            n = "≥100" if n == 100 else ("n/a" if n is None else n)
            md.append(f"| {themes[t['key']]['label']} | {_bar(t['proximity'])} {t['proximity']} "
                      f"| {t['intensity']} | {t['trend']} | {n} |")
        md.append("")
        for t in sorted(analysis["themes"], key=lambda t: -t["proximity"]):
            md += [f"**{themes[t['key']]['label']}**: {t['how_it_reaches_sg']}",
                   f"  _Evidence:_ {t['evidence']}", ""]
        if analysis.get("markets"):
            m = analysis["markets"]
            md += ["## Markets & investing", f"**Mood {m['mood']:+d}** {m['mood_word']}: {m['summary']}", ""]
            for i, s in enumerate(m["top_stories"][:5], 1):
                md.append(f"{i}. **{s['headline']}** ({s['sentiment']:+d}): {s['why']}")
            md += ["", f"_For a Singapore investor:_ {m['sg_investor_note']}", "", z_note, ""]
            md += _indicator_table(stats, market_keys) + [""]
    else:
        md += ["_No Claude analysis this run (see Source status). Headlines below are raw._", ""]
        for region, items in raw["news"].items():
            md += [f"### {region.replace('_', ' ').title()}"] + [f"- {h['title']}" for h in items[:10]] + [""]
        for key, items in (raw.get("st") or {}).items():
            md += [f"### The Straits Times: {key}"] + [f"- {h['title']}" for h in (items or [])[:10]] + [""]
        md += ["### Theme coverage, last 24h", "| Theme | SG-linked articles |", "|---|---|"]
        for t in THEMES:
            n = raw["themes"][t["key"]]["sg_count_24h"]
            md.append(f"| {t['label']} | {'≥100' if n == 100 else n} |")
        md.append("")

    if "stock_ideas" in raw:  # absent from raw.json written before 2027-01-02
        md += stock_ideas.section(raw["stock_ideas"], analysis, f"{now:%Y-%m-%d}")

    for day, groups in raw.get("catchup", {}).items():
        md += [f"## Catch-up: {datetime.fromisoformat(day):%A %d %b} (no run that day)",
               "_Dated Google News searches, not judged. No scores were recorded for this day._", ""]
        for name, items in groups.items():
            label = themes[name]["label"] if name in themes else name.title()
            if items:
                md.append(f"**{label}**: " + " · ".join(h["title"] for h in items[:3 if name in themes else 8]))
        md.append("")

    if any((raw.get("holdings") or {}).values()):
        import holdings
        md += ["## My holdings", "_Prices in SGD. Gold = COMEX gold futures × USD/SGD. "
               "SGX opens at 9:00: runs after that show live bank prices, earlier runs the last close._", ""]
        md += holdings.table(raw["holdings"])
        if notes := holdings.fx_notes(raw["holdings"]):
            md += ["", "_Fixed deposits: breakeven = the rate at which principal + simple interest so far, "
                   "changed back, returns the SGD put in (dashed line; dotted = rate changed at). Interest "
                   "assumes the deposit runs to maturity._", ""] + notes
        md += ["", f"![Holdings: past month and past 7 days](holdings/{now:%Y-%m-%d}.svg)", ""]

    market_shown = bool(analysis and analysis.get("markets"))
    md += ["## Hard indicators", z_note, ""]
    md += _indicator_table(stats, [k for k in stats if not (market_shown and k in market_keys)])
    if raw.get("psi"):
        p = raw["psi"]
        md.append(f"\n**Singapore haze**: 24h PSI max {p['psi_24h_max']} ({psi_band(p['psi_24h_max'])}) · "
                  + ", ".join(f"{k} {v}" for k, v in p["psi_24h_by_region"].items()))

    flags, n = spc_flags(history)
    md += ["", "## Control-chart flags (your own score history)"]
    if n < MIN_BASELINE:
        md.append(f"Baseline still building: {max(n, 0)}/{MIN_BASELINE} prior days. Flags start after that.")
    else:
        md += [f"- {f}" for f in flags] or ["No scores outside 2σ or in a sustained run today."]

    if analysis and analysis.get("watch_next"):
        md += ["", "## Watch next"] + [f"- {w}" for w in analysis["watch_next"]]

    md += ["", "## What people are searching (Google Trends)"]
    for geo, items in raw["trends"].items():
        if items:
            md.append(f"- **{geo}**: " + " · ".join(t["query"] for t in items[:8]))

    md += ["", "## Source status", "| Source | Status | Detail |", "|---|---|---|"]
    md += [f"| {n} | {s} | {d} |" for n, s, d in status if s != "ok"] or ["| all | ok | |"]
    if usage:
        md.append(f"\n_Claude {usage['model']}: {usage['input_tokens']:,} in / {usage['output_tokens']:,} out "
                  f"≈ USD {usage['cost_usd']}_")
    md.append("\n_China caveat: domestic hot lists show what survives censorship and platform curation; "
              "pinned items are official messaging. Proximity scores are a reasoned judgment, not a probability._")
    return "\n".join(md) + "\n"
