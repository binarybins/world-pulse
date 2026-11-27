# Daily cloud routine

Instructions for the Claude Code cloud routine that runs World Pulse every morning
(07:00 Singapore time). The routine's own prompt says only: "Follow ROUTINE.md. Push to
branch `<branch>`." The branch is `main` for the daily run and `routine-test` for tests.

The machine is discarded after the run. Anything not pushed is lost.

`<day>` below is today's date in Singapore time (YYYY-MM-DD). Run every command from the repo
root, and use `python -m pip`, never bare `pip`: in this image `pip` installs into a different
Python.

## Steps

1. **Today's date and the skip check.** If `data/history.jsonl` already has a row for today,
   the owner ran it by hand: stop here, change nothing, push nothing, and say so.
   ```
   DAY=$(TZ=Asia/Singapore date +%F); echo "$DAY"
   grep -q "\"date\": \"$DAY\"" data/history.jsonl && echo "already scored"
   ```

2. **Install.** Usually about 10 seconds, but it has taken over 2 minutes; wait for it.
   ```
   python -m pip install -q -r requirements.txt
   ```

3. **Fetch.** Writes `data/<day>/raw.json`, `status.json` and `prompt.md`.
   ```
   python run.py --prompt-only
   ```

4. **Source check.** Exits non-zero if fewer than half the sources worked.
   ```
   python -c "import json,sys; s=json.load(open('data/$DAY/status.json')); ok=sum(x[1]=='ok' for x in s); print(f'{ok}/{len(s)} ok'); sys.exit(ok*2 < len(s))"
   ```
   If it fails, don't score the day. Commit only `data/<day>/status.json` with the message
   "World Pulse <day>: not scored, <ok>/<total> sources ok", push as in step 7, and stop. The
   gap in history plus the committed status file shows why.

5. **Analyse.** Do the daily analyst task in `AGENTS.md` ("write today's World Pulse
   analysis"): read `data/<day>/prompt.md` and write `data/<day>/analysis.json`. Every rule in
   `AGENTS.md` applies. In particular, ground every claim in `prompt.md`, use nothing from
   memory or the web, and keep scores consistent with the last 7 days shown in the prompt.

6. **Render.** If it reports a validation error, fix `analysis.json` and run it again. Don't
   touch any other file to make it pass.
   ```
   python run.py --use-analysis
   ```

7. **Commit and push.** Stage exactly these paths and nothing else.
   ```
   M=${DAY:0:7}
   git add data/history.jsonl data/$DAY/analysis.json data/$DAY/status.json reports/$M/$DAY.md reports/trend.html
   [ -f reports/$M/holdings/$DAY.svg ] && git add reports/$M/holdings/$DAY.svg
   git commit -m "World Pulse $DAY"
   git pull --rebase origin <branch>
   git push origin HEAD:refs/heads/<branch>
   ```
   HEAD is detached in the routine's checkout, so the full `refs/heads/` form is needed. If
   the pull fails only because the branch doesn't exist on the remote yet, skip it and push.
   If the rebase conflicts on `data/history.jsonl`, the owner pushed a manual run for the same
   day in the meantime. Run `git rebase --abort` and stop without pushing; the manual run wins.

## Phone notification

At the very end, send exactly one push notification (under 200 characters, one line). On a
normal day: "World Pulse <day>: SG <n>, World <n>, China <n>, Mkts <n>", plus the highest
proximity theme and its score. On a skipped or unscored day, say so and why.

## Final message

Keep it short. Include:
- the day, and how many sources worked, naming any that failed
- the bottom line and the four moods (Singapore, world, China, markets)
- any theme at proximity 4 or above
- the commit hash pushed, or why nothing was pushed

## Never

- Change code, config, `README.md`, `AGENTS.md` or this file.
- Commit `raw.json` or `prompt.md` (about 300 KB a day; they stay out of git).
- Edit `raw.json`, `status.json`, `prompt.md` or `history.jsonl` by hand.
- Run the monthly r/collapse review. That stays manual.
- Put any token or secret in a file, commit or message.
