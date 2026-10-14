# World Pulse

Daily sentiment + collapse-risk brief for a reader in Singapore. Run it by hand once a day.

**Daily routine (no API key, uses Claude Code):**
```
python run.py --prompt-only     # ~1 min: fetch everything, write data/<day>/prompt.md
# in Claude Code: "write today's World Pulse analysis"  -> writes data/<day>/analysis.json
python run.py --use-analysis    # no re-fetch: validate the analysis, render the report
```

Other modes:
```
python run.py              # fetch + Claude API in one go (needs ANTHROPIC_API_KEY)
python run.py --no-llm     # data-only report, no AI
```

Output: `reports/YYYY-MM-DD.md`. Raw inputs and Claude's JSON go to `data/YYYY-MM-DD/`;
scores accumulate in `data/history.jsonl`. Both folders are git-ignored, so back up
`data/history.jsonl` because it's your baseline.

## What's in the report

- **Mood** for Singapore, world and China (−5..+5) plus the **top 5 stories** for each.
- **Collapse watch**: 9 themes (war, regional flashpoints, oil/energy, food, climate/haze,
  migration, financial, pandemic, shipping). Each gets:
  - *intensity* 0–10: how bad the global situation is
  - *proximity* 1–5: how close it is to an ordinary Singaporean (1 distant → 5 acute)
  - the channel by which it reaches Singapore, and the evidence behind the score
  - *SG-linked articles 24h*: Google News hits for the theme AND "Singapore" (100 = feed cap)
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
