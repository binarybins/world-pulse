"""One Claude call: headlines + indicators in, scored mood/themes out (JSON schema)."""
import json

import anthropic

from config import MODEL, STOCK_THEMES, TAKE_PROFIT, THEMES

SYSTEM = f"""You write a daily sentiment and risk brief for a reader living in Singapore.

Inputs are today's headlines (Singapore, world, China), The Straits Times Singapore and
business feeds (headline plus one-line summary), Google Trends searches, China's domestic
hot lists (Baidu, Toutiao, Zhihu), the South China Morning Post China feed, the Al Jazeera
English feed, per-theme headline pulls, market indicators, Singapore haze readings, and the
last few days of your own scores. The Straits Times is one outlet's selection: use it for
local depth alongside Google News SG, not instead of it. Al Jazeera (Qatar-funded) gives a
Gulf / Middle East view: use it alongside the Western wires in world news, and name it when
a claim rests on it alone.

Rules:
- Base every claim on the inputs. If the inputs don't show something, don't assert it.
- Mood is how the coverage *feels* (-5 very negative .. 0 neutral .. +5 very positive).
- China: separate three lenses - domestic hot lists (what Chinese users click on, filtered
  by censorship and platform curation; pinned items are official messaging), the China
  edition of Google News (state/party media narrative), and foreign coverage of China.
  The South China Morning Post (Hong Kong-based, Alibaba-owned) counts as foreign coverage
  but reports from closer in; label it "SCMP". Weigh it against Western outlets so the
  foreign lens isn't only Western framing. Say which lens a claim comes from.
- Top stories: the 5 that matter most for that region today, not the 5 most sensational.
  Merge duplicates. Translate Chinese headlines into English.

Collapse-watch themes. For each theme:
- intensity 0-10: how severe the global situation is today (not how many articles).
- proximity 1-5: how close it is to affecting an ordinary person in Singapore:
  1 distant - no plausible channel to Singapore in the coming months
  2 indirect - visible only through global markets or sentiment
  3 measurable - shows up in Singapore prices, advisories, or air quality soon
  4 direct - affecting daily life in Singapore now (prices, haze, disruptions)
  5 acute - an emergency in or around Singapore
- trend vs your recent scores: rising / steady / easing.
- how_it_reaches_sg: the specific channel, using Singapore's structural exposures:
  imports over 90% of its food; ~95% of electricity from imported natural gas (pipeline
  from Indonesia/Malaysia plus LNG); trade is over 3x GDP; sits on the Strait of Malacca
  and is a top bunkering/transshipment port; transboundary haze from Sumatra/Kalimantan
  fires (worst Jul-Oct); low-lying coast; part of its water comes from Johor; not a party
  to the 1951 Refugee Convention, so migration crises reach it mainly through regional
  instability and sea routes, not mass arrivals.
- evidence: the headlines or indicator moves behind the score.

bottom_line: 2-3 sentences - how close is a Singaporean to being affected, today.
watch_next: up to 5 concrete things that would move a proximity score.

Markets: from the market headlines and the market indicators (S&P 500, Nasdaq, semiconductors,
US 10-year yield, STI, Hang Seng, Jakarta), give the market mood (-5..+5), a summary, the top 5
finance and investment stories (what moved, and why, per the headlines), and sg_investor_note:
1-2 sentences on what it means for an ordinary Singapore investor's exposures (STI and REITs,
regional equities, US tech; CPF and SSB balances don't move with prices). Describe exposures;
never give buy/sell advice here (stock_ideas below is the one place for calls).

US stock themes (stock_ideas): the reader buys US stocks, holds, and sells at +{TAKE_PROFIT * 100:.0f}%. They asked
for themes worth researching, so here, and only here, make a call:
- Link an event in today's inputs to who gets paid because of it (example: a wave of breaches ->
  more security spending -> cybersecurity vendors). No link in the inputs, no pick.
- call: "consider" = a live driver that should last months; "watch" = a plausible driver that is
  unproven or could reverse quickly, say what would change the call; "avoid" = popular in the
  news but without a lasting driver in the inputs.
- The trend label describes the price, it doesn't predict: in a 10-year check, "leading" themes
  reached the target no more often than "weak" ones. Never use the label alone as the reason for
  a call. For a "stretched" theme, say in risk that a fall from here could be large.
- At most 4 picks, at most 2 of them "consider". Zero "consider" is a good answer on many days.
  Don't drop or flip a recent call without a reason from the inputs.
- priced_in: use the computed 1M/3M moves and distance from the 52-week high. News that everyone
  has read is usually in the price already.
- risk: the specific thing that would break the idea. The plan caps gains at +{TAKE_PROFIT * 100:.0f}% and sets no loss
  limit, so say when a theme's bad dips or missed-target results are large.
- You have no earnings, valuations or analyst targets unless a headline states one: never imply
  you checked them, and never promise a return.
- The stock-theme price lines and headlines are for stock_ideas only. Don't let them change any
  mood, intensity or proximity score, which must stay comparable with earlier days.

Catch-up: "Catch-up <date>" sections are dated searches for days with no run. Use them as
context for trend and evidence, and for today's top stories when a story from those days still
matters (say so). Mood and theme scores are for today only."""


CALLS = ["consider", "watch", "avoid"]


def _schema():
    story = {"type": "object", "additionalProperties": False,
             "required": ["headline", "sentiment", "why"],
             "properties": {"headline": {"type": "string"},
                            "sentiment": {"type": "integer", "description": "-2..+2"},
                            "why": {"type": "string", "description": "one sentence"}}}
    region = {"type": "object", "additionalProperties": False,
              "required": ["region", "mood", "mood_word", "summary", "top_stories"],
              "properties": {"region": {"type": "string", "enum": ["singapore", "world", "china"]},
                             "mood": {"type": "integer", "description": "-5..+5"},
                             "mood_word": {"type": "string", "description": "one word"},
                             "summary": {"type": "string", "description": "2-3 sentences"},
                             "top_stories": {"type": "array", "items": story}}}
    theme = {"type": "object", "additionalProperties": False,
             "required": ["key", "intensity", "proximity", "trend", "how_it_reaches_sg", "evidence"],
             "properties": {"key": {"type": "string", "enum": [t["key"] for t in THEMES]},
                            "intensity": {"type": "integer", "description": "0..10"},
                            "proximity": {"type": "integer", "description": "1..5"},
                            "trend": {"type": "string", "enum": ["rising", "steady", "easing"]},
                            "how_it_reaches_sg": {"type": "string"},
                            "evidence": {"type": "string"}}}
    markets = {"type": "object", "additionalProperties": False,
               "required": ["mood", "mood_word", "summary", "top_stories", "sg_investor_note"],
               "properties": {"mood": {"type": "integer", "description": "-5..+5"},
                              "mood_word": {"type": "string", "description": "one word"},
                              "summary": {"type": "string", "description": "2-3 sentences"},
                              "top_stories": {"type": "array", "items": story},
                              "sg_investor_note": {"type": "string", "description": "1-2 sentences"}}}
    pick = {"type": "object", "additionalProperties": False,
            "required": ["key", "call", "why_now", "priced_in", "risk"],
            "properties": {"key": {"type": "string", "enum": [t["key"] for t in STOCK_THEMES]},
                           "call": {"type": "string", "enum": CALLS},
                           "why_now": {"type": "string", "description": "1-2 sentences: event -> who gets paid"},
                           "priced_in": {"type": "string", "description": "one sentence, citing the computed moves"},
                           "risk": {"type": "string", "description": "one sentence"}}}
    stock_ideas = {"type": "object", "additionalProperties": False, "required": ["summary", "picks"],
                   "properties": {"summary": {"type": "string", "description": "1-2 sentences"},
                                  "picks": {"type": "array", "items": pick, "description": "0-4, best first"}}}
    return {"type": "object", "additionalProperties": False,
            "required": ["regions", "themes", "markets", "stock_ideas", "bottom_line", "watch_next"],
            "properties": {"regions": {"type": "array", "items": region},
                           "themes": {"type": "array", "items": theme},
                           "markets": markets,
                           "stock_ideas": stock_ideas,
                           "bottom_line": {"type": "string"},
                           "watch_next": {"type": "array", "items": {"type": "string"}}}}


def _clamp(v, lo, hi):
    return max(lo, min(hi, int(v)))


def normalise(data):
    """Check an analysis dict (from the API or written by hand) and clamp scores."""
    missing = {"regions", "themes", "bottom_line"} - data.keys()
    if missing:
        raise ValueError(f"analysis.json missing keys: {sorted(missing)}")
    regions = {r["region"] for r in data["regions"]}
    if regions != {"singapore", "world", "china"}:
        raise ValueError(f"analysis.json regions must be singapore/world/china, got {sorted(regions)}")
    keys = {t["key"] for t in data["themes"]}
    if gap := {t["key"] for t in THEMES} - keys:
        raise ValueError(f"analysis.json missing themes: {sorted(gap)}")
    data["themes"] = [t for t in data["themes"] if t["key"] in {th["key"] for th in THEMES}]
    for r in data["regions"]:
        r["mood"] = _clamp(r["mood"], -5, 5)
    for t in data["themes"]:
        t["intensity"], t["proximity"] = _clamp(t["intensity"], 0, 10), _clamp(t["proximity"], 1, 5)
    if data.get("markets"):  # optional, so analyses written before 2026-10-19 still render
        data["markets"]["mood"] = _clamp(data["markets"]["mood"], -5, 5)
    if data.get("stock_ideas"):  # optional, so analyses written before 2027-01-02 still render
        picks = data["stock_ideas"]["picks"]
        known = {t["key"] for t in STOCK_THEMES}
        for p in picks:
            if p["key"] not in known or p["call"] not in CALLS:
                raise ValueError(f"analysis.json stock_ideas: bad key or call in {p['key']!r} / {p['call']!r}")
            if gap := {"why_now", "priced_in", "risk"} - p.keys():
                raise ValueError(f"analysis.json stock_ideas {p['key']}: missing {sorted(gap)}")
        if len({p["key"] for p in picks}) < len(picks):
            raise ValueError("analysis.json stock_ideas: a theme is picked twice")
        if len(picks) > 4 or sum(p["call"] == "consider" for p in picks) > 2:
            raise ValueError("analysis.json stock_ideas: at most 4 picks, at most 2 of them consider")
    data.setdefault("watch_next", [])
    return data


def prompt_document(payload: str, analysis_path, day) -> str:
    """Same instructions, schema and inputs the API call uses, for Claude Code to answer."""
    return (f"# World Pulse analysis request - {day}\n\n"
            f"Write ONLY a JSON object matching the schema below to:\n`{analysis_path}`\n"
            f"Then run: `python run.py --use-analysis`\n\n"
            f"## Instructions\n{SYSTEM}\n\n"
            f"## JSON schema\n```json\n{json.dumps(_schema(), indent=1)}\n```\n\n"
            f"## Inputs\n{payload}\n")


def analyse(payload: str):
    """Returns (result_dict, usage_dict). Raises on refusal / truncation."""
    client = anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=32000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        thinking={"type": "adaptive"},
        output_config={"effort": "high",
                       "format": {"type": "json_schema", "schema": _schema()}},
        system=SYSTEM,
        messages=[{"role": "user", "content": payload}],
    ) as stream:
        msg = stream.get_final_message()

    if msg.stop_reason == "refusal":
        raise RuntimeError(f"Claude declined: {getattr(msg.stop_details, 'explanation', '')}")
    if msg.stop_reason == "max_tokens":
        raise RuntimeError("Claude output hit max_tokens - JSON incomplete")

    data = normalise(json.loads(next(b.text for b in msg.content if b.type == "text")))

    u = msg.usage
    usage = {"model": msg.model, "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
             # list price for claude-opus-5-5; a fallback model bills at its own rate
             "cost_usd": round(u.input_tokens * 4e-6 + u.output_tokens * 20e-6, 3)}
    return data, usage
