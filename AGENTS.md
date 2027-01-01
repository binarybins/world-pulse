# Instructions for coding agents (Claude Code, DeepSeek harness, others)

This repo produces a daily brief for one reader in Singapore. The pipeline is explained in
README.md under "How a report is produced", and `examples/` holds a complete real run.

## The two analyst tasks

**Daily: "write today's World Pulse analysis"**
1. Read `data/<today>/prompt.md` (today in Singapore time, UTC+8). If it's missing, ask the
   user to run `python run.py --prompt-only`. Don't fetch the sources yourself.
2. Follow the Instructions section in that file. Write ONLY a JSON object matching its JSON
   schema to `data/<today>/analysis.json`. No markdown, and no extra keys.
3. Tell the user to run `python run.py --use-analysis`, or run it yourself if allowed. It
   validates your JSON; fix anything it reports.

**Monthly: "write this month's r/collapse review"**
Same pattern with the newest `data/collapse/<date>/prompt.md`: refer to posts by number
`n`, then run `python collapse_month.py --use-analysis`.

`examples/2026-10-14/analysis.json` and `examples/collapse-2026-10-14/analysis.json` show
what a good answer looks like.

## Rules

- Ground every claim in `prompt.md`. Nothing from memory or the web goes into
  `analysis.json`, because the whole point is a comparable day-to-day record.
- Use the prompt's "Your scores, last 7 days" section to set `trend`. Keep scoring consistent
  with earlier days; the control charts compare you with your own past.
- r/collapse is a monthly lens only. It never feeds daily mood or proximity.
- Reddit notes come from headline and outlet only. You haven't read the articles, so don't
  invent details.
- `stock_ideas` is the only place for buy-type calls, and only on themes in `STOCK_THEMES`. The same
  grounding rule applies: no earnings, valuations or prices from memory. Its inputs never move mood,
  intensity or proximity. Its "consider" calls are tracked in the report, so don't edit old ones.
- Never edit `raw.json`, `status.json`, `prompt.md` or `history.jsonl` by hand.
- Don't commit or push. The user does that. **One exception:** the daily cloud routine, following
  `ROUTINE.md`, commits and pushes that day's `data/history.jsonl`, `data/<day>/analysis.json`,
  `data/<day>/status.json`, `reports/<YYYY-MM>/<day>.md`, `reports/trend.html` and
  `reports/<YYYY-MM>/holdings/<day>.svg`, and nothing else. It never changes code.
- The "My holdings" section (`holdings.py`) is display only. Never add holdings to
  `build_payload` or comment on them in `analysis.json`.

## Changing the code

- Keep the API path (`analyse.analyse`) and the agent path (`prompt.md`) on the same
  `SYSTEM` text and schema. If you change one, check the other.
- Every fetch goes through `run.collect()`'s `grab()`, so a failure shows up in Source status
  instead of silently becoming "neutral".
- Unofficial endpoints (Baidu, Toutiao, Zhihu, Yahoo, Reddit RSS) break without warning.
  Before rewriting a parser, probe the endpoint and look at the real response.
