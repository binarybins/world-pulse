# World Pulse

Daily sentiment + collapse-risk brief for a reader in Singapore. Run it by hand once a day
(or let the [daily Claude cloud routine](#daily-claude-cloud-routine) run it at 11:00 SGT).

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
            ├─ report.render ─────────────────► reports/<YYYY-MM>/<day>.md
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
| `data/<day>/raw.json`, `prompt.md` | `run.py` | no (about 300 KB a day) |
| `data/<day>/status.json` | `run.py` | yes (per-source ok / FAILED, small) |
| `data/<day>/analysis.json` | the analyst | yes |
| `data/history.jsonl` | `run.py --use-analysis` | **yes**: the control-chart baseline; can't be regenerated |
| `reports/<YYYY-MM>/<day>.md` | `run.py` | yes |
| `reports/trend.html` | `run.py --use-analysis`, `chart.py` | yes (rebuilt from history) |
| `reports/<YYYY-MM>/holdings/<day>.svg` | `run.py` (`holdings.write_svg`) | yes (about 20 KB) |
| `data/collapse/<date>/…`, `reports/collapse-<date>.md` | `collapse_month.py` + analyst | no |

The tracked files are about 45 KB a day, so the daily cloud routine can push them and the
reports can be read on GitHub.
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
- **US stock themes to research** (from 2027-01-02, `stock_ideas.py`): for a buy, hold, sell at
  +15% plan (`TAKE_PROFIT`). 13 themes (`STOCK_THEMES`), each measured by one ETF. Computed: trend
  against the S&P 500, distance from the 52-week high, and how often buying on any day of the past
  10 years reached +15% within 12 months, how long it took, and what happened when it didn't.
  Judged: up to 4 calls (consider / watch / avoid) linking the day's events to a theme. Every
  "consider" is then tracked on the theme's ETF. The analyst sees headlines and prices only, no
  company financials. `python stock_ideas.py` prints the computed tables on their own.
- **My holdings** (from 2026-11-04): gold in SGD/oz (COMEX gold futures × USD/SGD), DBS,
  OCBC and UOB shares, USD/SGD and GBP/SGD (`HOLDINGS` in `config.py`). A table of latest
  price and 1d / 7d / 1M change. The FX rows are fixed deposits: a dotted line at the rate changed at, a dashed
  **breakeven** line (the rate at which principal + simple interest so far, changed back,
  returns the SGD put in), and a note on the gain if changed back today. Plus `reports/<YYYY-MM>/holdings/<day>.svg`: a 1-month chart (daily closes) and a 7-day chart
  (hourly) for each. Display only: `holdings.py` never feeds the analyst, so scores stay
  comparable with earlier days.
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
| SG depth | The Straits Times public RSS: Singapore and business sections (`STRAITS_TIMES`) | from 2026-11-04; headline + one-line summary, no login; one outlet's selection, so used alongside Google News SG |
| China official narrative | Google News China edition | mostly state and party media |
| China domestic | Baidu, Toutiao, Zhihu hot lists | unofficial endpoints, 3 tries each; Baidu falls back to the board page's embedded data; **Weibo blocks anonymous calls (403)** |
| China, Hong Kong view | South China Morning Post public RSS, China section (`OUTLETS`) | from 2026-11-28; headline + one-line summary; counted as foreign coverage, labelled SCMP |
| Middle East / Gulf view | Al Jazeera English public RSS, all-news feed (`OUTLETS`) | from 2026-11-28; headline + one-line summary; section feeds 404, so the all-news feed |
| Searches | Google Trends daily RSS (SG MY ID US GB IN) | what people search for, not how they feel |
| US stock themes | Yahoo Finance multi-symbol (spark) API, Google News searches over 7 days | unofficial; 20 symbols a call, 10 years of closes |
| Indicators | Yahoo Finance chart API, data.gov.sg PSI | unofficial (Yahoo) / official (NEA) |
| Analysis | Claude (`claude-opus-5-5`), one call | about 13k tokens in; roughly USD 0.10–0.30 a day |

GDELT was tested and dropped. It throttled this IP to about one request a minute, and its
daily tone series had gaps.

## Daily Claude cloud routine

Plan agreed 2026-11-03; live from 2026-11-04 (see status below). Manual runs still work: the
routine skips any day that already has a history row.

**Status (2026-11-03):**
- Step 1 done: GitHub is connected to the personal Claude account (`binarybins`).
- A fetch-only cloud test passed on the `world-pulse-env` environment, which has network
  access. The Default environment blocks outbound hosts. 50/50 sources worked from the cloud,
  including The Straits Times and the China lists. A push dry run was accepted.
- Step 2 done: `ROUTINE.md`, the `.gitignore` change and the `AGENTS.md` exception.
- Step 3 done: an Opus 5.5 test scored 11-03 on branch `routine-test`. All 9 proximities and
  the China and markets moods matched the manual run; four scores were 1 point more negative
  (it fetched 8 hours later). Pushing a new branch needed `HEAD:refs/heads/<branch>`; fixed.
- Step 5 done: the daily routine is live from 2026-11-04, and ends with a Claude app push
  notification (tested, arrives on the phone), so Telegram (step 6) is optional.

**Design**
- **When:** daily at 11:00 SGT, cron `0 3 * * *` (UTC). It was 07:00 SGT until 2027-01-01.
- **Where:** a Claude Code cloud routine on the owner's personal Claude account (claude.ai/code/routines).
- **Model:** `claude-opus-5-5`, the analyst behind the recent history, so scores stay comparable.
  Switching model (e.g. Sonnet to save plan usage) may cause a level shift in the control charts.
- **Output:** commits to `main` in this repo. A routine's machine is discarded after each run,
  so anything not pushed is lost. Read reports on GitHub, or `git pull` for `trend.html`.
- **Instructions:** kept in [`ROUTINE.md`](ROUTINE.md), so changes are normal commits. The
  routine's own prompt just says to follow it and names the branch to push to.

**Steps**

| # | Step | Who |
|---|---|---|
| 1 | Connect GitHub to the Claude account (`/web-setup` or claude.ai/connect-github) | owner |
| 2 | Repo changes (below), reviewed before merge | agent |
| 3 | One-off test run, pushing to a `routine-test` branch, not `main` | agent |
| 4 | Check source failures (China and Yahoo endpoints from a cloud IP), analysis quality, report formatting | owner + agent |
| 5 | Create the daily routine | agent |
| 6 | Optional: Telegram message with the bottom line, moods and a link to the report | owner creates bot, agent adds |
| 7 | Watch the first week for source failures and score shifts | agent, on request |

**Repo changes for step 2**
- `.gitignore`: track `reports/` and each day's `analysis.json` and `status.json` (about 45 KB a
  day). `raw.json` and `prompt.md` stay local (about 300 KB a day).
- `AGENTS.md`: let the routine commit and push only those files plus `data/history.jsonl`; no code changes.
- `ROUTINE.md`:
  1. Install requirements, then run `run.py --prompt-only`.
  2. Write the analysis under the rules in `AGENTS.md`.
  3. Run `--use-analysis`, then commit and push.
  4. Skip the day if today's row is already in `history.jsonl`, so manual runs never duplicate a row.
  5. If fewer than half the sources work, stop without scoring the day and push only that day's
     `status.json`, so the gap is visible rather than a misleading score.

**Test-run check:** score a day already scored locally, with its history row withheld from the
test, and compare the two analyses.

**Operating notes**
- `git pull` before working locally, since the routine pushes daily.
- The monthly r/collapse review stays manual.
- Pause or delete the routine at claude.ai/code/routines.
- Telegram bot tokens never go in the repo or the routine prompt. Check how routines hold secrets first.
- Telegram's Bot API has no fee for this use. WhatsApp Business costs about SGD 0.50 a month
  for one message a day and needs a separate business number, so it isn't planned.

## Caveats

- China hot lists show what survives censorship and platform curation. Baidu "pinned"
  items are official messaging. Read the China mood as "the permitted mood".
- Google News ranks by its own relevance, so this is a sample of coverage, not a census.
- Proximity is a reasoned judgment grounded in the day's inputs, not a probability.
  Trust the trend and the control-chart flags more than any single day's number.
- Every source failure is listed under **Source status**. A source that fails never shows up
  as "neutral".

Edit `config.py` to change themes, queries, regions or indicators.
