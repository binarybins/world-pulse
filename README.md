# World Pulse

Daily sentiment + collapse-risk brief for a reader in Singapore. Run it by hand once a day.

**Daily routine (no API key; the analyst step is done in a coding agent):**
```
python run.py --prompt-only     # ~1 min: fetch everything, write data/<day>/prompt.md
# in Claude Code or DeepSeek harness: "write today's World Pulse analysis"
python run.py --use-analysis    # no re-fetch: validate the analysis, render the report + trend chart
```

Trends: open `reports/trend.html` in a browser for mood, proximity and intensity over time,
switchable Daily / Weekly / Monthly (weekly and monthly are means of the days). It is rebuilt on
every `--use-analysis` run; `python chart.py` rebuilds it on its own from `data/history.jsonl`.

Other modes:
```
python run.py              # fetch + Claude API in one go (needs ANTHROPIC_API_KEY)
python run.py --no-llm     # data-only report, no AI
```

Agents doing the analyst step: read [AGENTS.md](AGENTS.md).
A complete real run is frozen in [`examples/`](examples/): read it before changing anything.

## How a report is produced

```
 config.py ─┐
            ▼
 run.py --prompt-only ── sources.py fetches ──► data/<day>/raw.json      (every headline, list, price)
            │                                   data/<day>/status.json   (per-source ok / FAILED)
            ├─ report.indicator_stats ────────► z-scores (computed, not judged)
            └─ analyse.prompt_document ───────► data/<day>/prompt.md     (instructions + JSON schema
                                                                          + all inputs, one file)
 analyst (agent or API) reads prompt.md ──────► data/<day>/analysis.json (mood, top stories,
                                                                          theme scores - JSON only)
 run.py --use-analysis
            ├─ analyse.normalise ─────────────► rejects missing regions or themes, clamps scores
            ├─ run.history_row ───────────────► data/history.jsonl       (one line per day)
            ├─ report.render ─────────────────► reports/<day>.md
            └─ chart.write ───────────────────► reports/trend.html       (all of history.jsonl)
```

**Measured vs judged.** Indicator values, z-scores, PSI, SG-linked article counts and
control-chart flags are computed in Python from `raw.json` and `history.jsonl`. Mood, top
stories, intensity, proximity and every piece of explanatory text come from `analysis.json`,
so they're the analyst's judgment, constrained by the schema in `analyse._schema()` and the
rules in `analyse.SYSTEM`.

**The analyst contract.** `prompt.md` is the *only* input the analyst gets, and
`analysis.json` is its *only* output. The same `SYSTEM` text and schema drive the API path
(`analyse.analyse`) and the agent path, so either analyst produces comparable history.

| File | Written by | In git? |
|---|---|---|
| `data/<day>/raw.json`, `status.json`, `prompt.md` | `run.py` | no (about 250 KB a day) |
| `data/<day>/analysis.json` | the analyst | no |
| `data/history.jsonl` | `run.py --use-analysis` | **yes**: the control-chart baseline; can't be regenerated |
| `reports/<day>.md` | `run.py` | no |
| `reports/trend.html` | `run.py --use-analysis`, `chart.py` | no (rebuilt from history) |
| `data/collapse/<date>/…`, `reports/collapse-<date>.md` | `collapse_month.py` + analyst | no |
| `examples/…` | frozen copy of 2026-10-14 | yes |

## What's in the report

- **Mood** for Singapore, world and China (−5..+5) plus the **top 5 stories** for each.
- **Collapse watch**: 9 themes (war, regional flashpoints, oil/energy, food, climate/haze,
  migration, financial, pandemic, shipping). Each gets:
  - *intensity* 0–10: how bad the global situation is
  - *proximity* 1–5: how close it is to an ordinary Singaporean (1 distant → 5 acute)
  - the channel by which it reaches Singapore, and the evidence behind the score
  - *SG-linked articles 24h*: Google News hits for the theme AND "Singapore" (100 = feed cap)
- **Markets & investing** (from 2026-10-19): market mood (−5..+5), top 5 finance stories and
  a note on what they mean for a Singapore investor's exposures (never buy/sell advice). Inputs
  are 3 Google News searches (`MARKET_NEWS`: global, Asia, Singapore) plus S&P 500, Nasdaq,
  semiconductors, US 10-year yield, STI, Hang Seng and Jakarta (z-scored like the others).
  `mood_markets` goes into `history.jsonl`, so its control chart starts 20 days after 2026-10-19.
- **Catch-up**: for days with no run, dated Google News headlines (not scored, no history row).
- **Hard indicators**: Brent, VIX, gold, USD/SGD, rice futures (z vs prior 60 trading days)
  and NEA's 24h PSI. These are measured, not judged by the model.
- **Control-chart flags** on your own score history (2σ, or 7 days above the mean). These start
  after 20 days of runs.

## Monthly: r/collapse review

r/collapse is a doom-selected community, so it's kept out of the daily scores entirely and
reviewed once a month for leads:

```
python collapse_month.py                  # one RSS call: top 25 posts of the last 30 days
# in Claude Code: "write this month's r/collapse review"
python collapse_month.py --use-analysis   # -> reports/collapse-<date>.md
```

Each post is tagged with a theme, a kind (news / research / data / commentary / meme), its
relevance to Singapore (0–3), and whether the month's daily briefs already covered it. The
report lists the leads the daily brief missed. Reddit's JSON API returns 403 and quick
repeat calls get 429, so this makes a single RSS request.

## Sources

| Lens | Source | Notes |
|---|---|---|
| SG / world headlines | Google News RSS (SG and US editions) | free, no key |
| China official narrative | Google News China edition | mostly state and party media |
| China domestic | Baidu, Toutiao, Zhihu hot lists | unofficial endpoints; **Weibo blocks anonymous calls (403)** |
| Searches | Google Trends daily RSS (SG MY ID US GB IN) | what people search for, not how they feel |
| Indicators | Yahoo Finance chart API, data.gov.sg PSI | unofficial (Yahoo) / official (NEA) |
| Analysis | Claude (`claude-opus-5-5`), one call | about 13k tokens in; roughly USD 0.10–0.30 a day |

GDELT was tested and dropped. It throttled this IP to about one request a minute, and its
daily tone series had gaps.

## Caveats

- China hot lists show what survives censorship and platform curation. Baidu "pinned"
  items are official messaging. Read the China mood as "the permitted mood".
- Google News ranks by its own relevance, so this is a sample of coverage, not a census.
- Proximity is a reasoned judgment grounded in the day's inputs, not a probability.
  Trust the trend and the control-chart flags more than any single day's number.
- Every source failure is listed under **Source status**. A source that fails never shows up
  as "neutral".

Edit `config.py` to change themes, queries, regions or indicators.
