"""Monthly r/collapse review - a doom-biased early-signal lens, kept out of the daily brief.

  python collapse_month.py                  fetch top posts of the month, write prompt.md
  # in Claude Code: "write this month's r/collapse review"  -> writes analysis.json
  python collapse_month.py --use-analysis   render reports/collapse-<date>.md

Reddit's "top of month" is the last 30 days rolling, not the calendar month. Its JSON API
403s anonymous calls and quick repeat requests get 429, so this makes one RSS call.
"""
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

from config import THEMES
from sources import _get

FEED = "https://www.reddit.com/r/collapse/top/.rss?t=month&limit=25"
ATOM = {"a": "http://www.w3.org/2005/Atom"}
ROOT = Path(__file__).parent
SGT = timezone(timedelta(hours=8))

INSTRUCTIONS = """You review the month's top r/collapse posts for a reader living in Singapore.

r/collapse is selected for doom, so it is a biased sensor: use it to find leads, never to
judge how bad the world is. The daily-brief excerpts below show what mainstream feeds and
indicators already covered this month.

For every post (refer to it by its number n):
- key: the theme it belongs to, or "other"
- kind: news | research | data | commentary | meme (image posts with no source are usually memes)
- sg_relevance 0-3: 0 none; 1 only via global markets or sentiment; 2 a plausible channel to
  Singapore within a year; 3 direct impact on Singapore. Singapore's exposures: imports over
  90% of its food and ~95% of electricity is imported gas; trade over 3x GDP; Strait of
  Malacca shipping and bunkering; transboundary haze; low-lying coast.
- in_daily_briefs: true only if the daily-brief excerpts covered the same development
- note: one line on what the linked source reports, judged from its headline and outlet only
  (you have not read the article - don't invent details); flag sensational framing

theme_summary: which themes dominated once memes and commentary are excluded, and how that
compares with the daily brief's proximity scores.
leads: up to 5 developments from the posts that the daily briefs did NOT cover and that could
matter for Singapore - each with why.
bottom_line: 2-3 sentences - did the sub surface anything the daily briefs missed?"""


def schema():
    post = {"type": "object", "additionalProperties": False,
            "required": ["n", "key", "kind", "sg_relevance", "in_daily_briefs", "note"],
            "properties": {"n": {"type": "integer"},
                           "key": {"type": "string", "enum": [t["key"] for t in THEMES] + ["other"]},
                           "kind": {"type": "string",
                                    "enum": ["news", "research", "data", "commentary", "meme"]},
                           "sg_relevance": {"type": "integer", "description": "0..3"},
                           "in_daily_briefs": {"type": "boolean"},
                           "note": {"type": "string"}}}
    return {"type": "object", "additionalProperties": False,
            "required": ["posts", "theme_summary", "leads", "bottom_line"],
            "properties": {"posts": {"type": "array", "items": post},
                           "theme_summary": {"type": "string"},
                           "leads": {"type": "array", "items": {"type": "string"}},
                           "bottom_line": {"type": "string"}}}


def fetch_posts():
    out = []
    for e in ET.fromstring(_get(FEED).content).findall("a:entry", ATOM):
        permalink = e.find("a:link", ATOM).get("href")
        m = re.search(r'href="([^"]+)">\[link\]', e.findtext("a:content", "", ATOM))
        link = html.unescape(m.group(1)) if m else permalink
        out.append({"title": e.findtext("a:title", "", ATOM), "url": link, "permalink": permalink,
                    "domain": urlparse(link).netloc.removeprefix("www."),
                    "posted": (e.findtext("a:published", "", ATOM) or e.findtext("a:updated", "", ATOM))[:10]})
    return out


def daily_context(today):
    """Compact excerpts of the last 30 days of daily analyses, for the corroboration check."""
    lines = []
    for d in sorted((ROOT / "data").glob("20??-??-??")):
        a_path = d / "analysis.json"
        if not a_path.exists() or not (today - timedelta(days=30)).isoformat() <= d.name <= today.isoformat():
            continue
        a = json.loads(a_path.read_text(encoding="utf-8"))
        heads = [s["headline"] for r in a["regions"] for s in r["top_stories"]]
        themes = ", ".join(f"{t['key']} p{t['proximity']}" for t in a["themes"])
        lines.append(f"- {d.name}: {' | '.join(heads)}\n  proximity: {themes}")
    return lines


def write_prompt(out_dir, posts, today):
    ctx = daily_context(today)
    body = [f"# r/collapse monthly review - 30 days to {today}",
            f"\nWrite ONLY a JSON object matching the schema to:\n`{(out_dir / 'analysis.json').relative_to(ROOT).as_posix()}`",
            "Then run: `python collapse_month.py --use-analysis`",
            f"\n## Instructions\n{INSTRUCTIONS}",
            f"\n## JSON schema\n```json\n{json.dumps(schema(), indent=1)}\n```",
            "\n## Top posts of the month"]
    body += [f"{i}. {p['title']} (posted {p['posted']}, links to: {p['domain']})" for i, p in enumerate(posts, 1)]
    body += [f"\n## Daily-brief excerpts ({len(ctx)} days)"] + (ctx or ["(no daily analyses in this window)"])
    (out_dir / "prompt.md").write_text("\n".join(body) + "\n", encoding="utf-8")


def load_analysis(path, n_posts):
    a = json.loads(path.read_text(encoding="utf-8"))
    missing = {"posts", "theme_summary", "leads", "bottom_line"} - a.keys()
    if missing:
        raise SystemExit(f"analysis.json missing keys: {sorted(missing)}")
    valid = {t["key"] for t in THEMES} | {"other"}
    a["posts"] = [p for p in a["posts"] if p["key"] in valid and 1 <= p["n"] <= n_posts]
    if untagged := set(range(1, n_posts + 1)) - {p["n"] for p in a["posts"]}:
        raise SystemExit(f"analysis.json has no valid tag for posts {sorted(untagged)}")
    for p in a["posts"]:
        p["sg_relevance"] = max(0, min(3, int(p["sg_relevance"])))
    return a


def render(today, posts, a):
    labels = {t["key"]: t["label"] for t in THEMES} | {"other": "Other"}
    substantive = [p for p in a["posts"] if p["kind"] not in ("meme", "commentary")]
    md = [f"# r/collapse monthly review - 30 days to {today:%d %b %Y}",
          "_A doom-selected community: read it for leads, not for how bad things are. "
          "Kept out of the daily brief's scores._", "",
          "## Bottom line", a["bottom_line"], "",
          f"## Themes ({len(substantive)} of {len(a['posts'])} posts are news, research or data)",
          "| Theme | Posts | SG relevance ≥2 | Already in daily briefs |", "|---|---|---|---|"]
    for key in sorted({p["key"] for p in substantive}, key=lambda k: -sum(p["key"] == k for p in substantive)):
        ps = [p for p in substantive if p["key"] == key]
        md.append(f"| {labels[key]} | {len(ps)} | {sum(p['sg_relevance'] >= 2 for p in ps)} "
                  f"| {sum(p['in_daily_briefs'] for p in ps)} |")
    md += ["", a["theme_summary"], "", "## Leads the daily brief missed"]
    md += [f"- {lead}" for lead in a["leads"]] or ["None this month."]
    md += ["", "## All posts", "| # | Post | Theme | Kind | SG rel. | In briefs | Note |",
           "|---|---|---|---|---|---|---|"]
    for p in sorted(a["posts"], key=lambda p: p["n"]):
        src = posts[p["n"] - 1]
        title = src["title"].replace("|", "\\|")
        md.append(f"| {p['n']} | [{title}]({src['url']}) ({src['domain']}) | {labels[p['key']]} "
                  f"| {p['kind']} | {p['sg_relevance']} | {'yes' if p['in_daily_briefs'] else 'no'} "
                  f"| {p['note'].replace('|', '/')} |")
    return "\n".join(md) + "\n"


def main():
    collapse_dir = ROOT / "data" / "collapse"
    if "--use-analysis" in sys.argv:
        runs = sorted(d for d in collapse_dir.glob("*") if (d / "analysis.json").exists())
        if not runs:
            sys.exit("No data/collapse/<date>/analysis.json yet - run without flags first.")
        out_dir = runs[-1]
        posts = json.loads((out_dir / "posts.json").read_text(encoding="utf-8"))
        a = load_analysis(out_dir / "analysis.json", len(posts))
        report = ROOT / "reports" / f"collapse-{out_dir.name}.md"
        report.parent.mkdir(exist_ok=True)
        report.write_text(render(date.fromisoformat(out_dir.name), posts, a), encoding="utf-8")
        print(f"Report: {report}")
        return

    today = datetime.now(SGT).date()
    out_dir = collapse_dir / today.isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    posts = fetch_posts()
    (out_dir / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    write_prompt(out_dir, posts, today)
    print(f"{len(posts)} posts. Prompt: {out_dir / 'prompt.md'}")
    print("Next: in Claude Code say \"write this month's r/collapse review\", then run "
          "python collapse_month.py --use-analysis")


if __name__ == "__main__":
    main()
