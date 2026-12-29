# Worked example: Company A's first two weekly reviews

Invented company, invented roles, round invented numbers. Company A runs about 20 AI agents in four roles: planner,
builder, reviewer and formatter.

## Week 0: no meter yet

There is no usage report. First step: ask `usage-metering-engineer-agent` to set up a meter that reads session logs
and reports, per run, calls, peak context, input, cache-read and output tokens, the model and the task tag. One week
of data is collected before any rule changes.

## Week 1: the report

From `token-usage-analyst-agent`, every line citing a meter command:

```
meter runs --days 7                      → 120 runs, 4 past the hard stop (all builders)
meter cache --by role --days 7           → cache-read share: planner 70%, builder 20%, reviewer 65%, formatter 60%
meter calls --by model --role formatter  → 900 calls on the largest model, roster says smallest
meter reads --whole --min-runs 10        → one 2,000-line API spec read whole by 30 runs
```

## Decisions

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

## Week 2

```
meter cache --by role --days 7 → builder cache-read share 55%
meter runs --days 7            → 110 runs, 1 past the hard stop
```

Saving counted only by the fixed methods: cards (whole-file tokens minus card tokens, times later calls) and calls
moved (900 calls, reported as calls). The reviewer sample passed 19 of 20, the same as before. Verified by
`ai-performance-coach-agent` before it is reported.
