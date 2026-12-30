# Worked example

## One founder, one day of logs

Invented company: Acme Forms, one founder, Claude Code on Opus 5.6. The day: one session of 120 calls with two breaks of 95
minutes, and three search helpers. The invented logs are in `examples/logs` of the repository, so you can run it yourself.

```text
$ python3 scripts/quick_spend.py --logs examples/logs --today 2026-09-07
READ 4 files, 4 runs, 156 calls, 2026-09-01 to 2026-09-01. Skipped: nothing
WORTH ABOUT $15.31 at list price of 2026-12-31. This is not your bill: a plan, credits or a discount changes it
                           tokens  of tokens  of cost
  fresh input                  2k         0%       0%
  written to the cache       1.1M         4%      55%
  read from the cache       26.1M        96%      34%
  output                      86k         0%      11%

BIGGEST WASTES (they overlap: do not add them up)
1. The cache went cold: about $4.19, 27% of the total
   Seen: 2 times the whole session was paid for again, 537k tokens (2 after a break longer than the cache lives)
   Do: Before a break: /clear, or save a short hand-over and start fresh. Pick model and effort at the start. Paying by API key with breaks of 5 to 60 minutes: set promptCacheTtl to 1h.
2. Sessions that run too long: about $2.04, 13% of the total
   Seen: starting again at 150k tokens would have paid best: 3 restarts in 1 runs, each charged its starting load plus 10k for the hand-over
   Do: Set the warning line at 150k. At the line: save state in a file, /clear, go on from the file.
3. Big model on read-only helpers: about $0.70, 5% of the total
   Seen: 3 helper runs on a top model changed no file
   Do: Give search and summary helpers a smaller model (model: sonnet or haiku in the subagent file). Check first: run 10 old tasks on both and compare the answers. Keep the big model where one is worse.
4. Large tool output: about $0.22, 1% of the total
   Seen: over 5k tokens each and carried by every later call: Bash 1 times, 9k tokens
   Do: Ask for the last 100 lines, a count or a filter. For test runs use a hook that trims the output. Send long reading to a helper that returns a summary.
Smaller: The same file read twice in one session

NOT SEEN: work outside these logs, pictures and whether a run was needed. Savings are what the logs show after the fact, so treat them as the most you could save.
```

**What the agent says.** "Most tokens are cache reads, 96%, but they are 34% of the cost. The money goes on writing the cache:
55%. Two breaks made you pay for the whole session again: $4.19 of $15.31. Fix that first. Save a short hand-over and `/clear`
before you leave. Next week the line should say 0 times."

**Check by hand.** Call 61 carries 219,000 tokens and call 96 carries 324,000. The part that had been cached before, 216,000 and
321,000 tokens, was written again at $8 a million instead of read at $0.20: 537,000 x $7.80 / 1,000,000 = $4.19.

**What it does not do.** It does not add $4.19 and $2.04. A restart before the break would have saved part of both.

**Changes made.** Week 1: the hand-over before a break. Week 2: a warning at 150k tokens. Week 3: the three helpers move to
Sonnet, after 10 old searches gave the same answers on both.

## Later, with a fleet

Invented company, invented roles, round invented numbers. Company A runs about 20 AI agents in four roles: planner,
builder, reviewer and formatter.

### Week 0: no meter yet

There is no usage report. First step: ask `usage-metering-engineer-agent` to set up a meter that reads session logs
and reports, per run, calls, peak context, input, cache-read and output tokens, the model and the task tag. One week
of data is collected before any rule changes.

### Week 1: the report

From `token-usage-analyst-agent`, every line citing a meter command:

```
meter runs --days 7                      → 120 runs, 4 past the hard stop (all builders)
meter cache --by role --days 7           → cache-read share: planner 70%, builder 20%, reviewer 65%, formatter 60%
meter calls --by model --role formatter  → 900 calls on the largest model, roster says smallest
meter reads --whole --min-runs 10        → one 2,000-line API spec read whole by 30 runs
```

### Decisions

```text
Decision 1 · week 1
Evidence: meter cache --by role --days 7 → builder cache-read share 20%
Decision: card job to context-engineer-agent: builder briefs put the task tag and date after the fixed instructions
Stops / starts: dispatcher: stops putting the date in line one of builder briefs
Check next week: builder cache-read share above 50%

Decision 2 · week 1
Evidence: meter calls --by model --role formatter → 900 calls on the largest model
Decision: proposal to the roster owner: formatters back to the smallest model, with a reviewer sample of 20 outputs
Stops / starts: formatters: run on the smallest model; reviewer: samples 20 outputs a week for two weeks
Check next week: calls moved; sample pass rate at or above last week's

Decision 3 · week 1
Evidence: meter reads --whole --min-runs 10 → API spec read whole by 30 runs
Decision: card job to context-engineer-agent: a one-page card of the spec with section paths
Stops / starts: builders: open the card, then the one section they need
Check next week: whole reads of the spec under 5
```

No limit changed: one week of data is not enough. The 4 hard-stop runs are noted; the limit is reviewed after week 2.

### Week 2

```
meter cache --by role --days 7 → builder cache-read share 55%
meter runs --days 7            → 110 runs, 1 past the hard stop
```

Saving counted only by the fixed methods: cards (whole-file tokens minus card tokens, times later calls) and calls
moved (900 calls, reported as calls). The reviewer sample passed 19 of 20, the same as before. Verified by
`ai-performance-coach-agent` before it is reported.
