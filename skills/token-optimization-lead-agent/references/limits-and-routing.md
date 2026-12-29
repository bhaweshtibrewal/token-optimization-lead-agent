# Limits and routing

## Run limits (an example starting point)

The numbers below are one team's settings, shown as an example. Derive yours from two weeks of meter data:

1. For each role, list runs by peak context and calls.
2. Find the point where re-read per call climbs steeply. That is near your checkpoint.
3. Set the hard stop well above the checkpoint, below the model's context window and below where your runs start to
   fail or compact.
4. Set the bounds you may change alone at about half and double the defaults, and send anything outside to the owner.

| Limit | Example default | Example bound you may set alone |
|---|---|---|
| Checkpoint: commit work in progress, write a hand-off, stop | about 40 calls or 250k context | 25 to 60 calls; 150k to 300k context |
| Hard stop | about 75 calls or 400k peak context, or any context compaction | 60 to 120 calls; 300k to 500k context |

After a checkpoint, a fresh agent continues from the hand-off. A fresh run re-reads far less than a long one.

Changes outside the bounds go to the operations owner.

## How to change a limit
1. Use at least two weekly reports. A run's length depends on its task, so compare re-read per task, not per run.
2. Change one limit at a time.
3. Write the old value, the new value and the evidence in the rules file and its change log.
4. Name the figure that should move next week.

## Routing table (a starting point)

| Work | Model tier | Effort |
|---|---|---|
| Specs, plans, final reviews; security, legal or money reviews | Largest | Highest |
| Building on security, auth, money or migration paths | Largest | High |
| Building against an approved card or drawing | Mid | High |
| Words customers read | Per roster | High |
| Measuring and formatting script output | Smallest | Low |

The roster's model column wins. A dispatcher override needs a reason line. List every override without one in the
weekly review.

## Brief rules (example)
- Paths, not pastes.
- A length cap (one team uses about 6,000 characters; set yours from the meter).
- Starts with the task tag, so the meter can join runs into tasks.
- States goal, read-only paths, write paths, done-when and the checkpoint limit.

## Rules as mechanisms

- Text-only limit and effort rules tend not to fire. Hooks and scripts hold.
- Ship a new rule as one line in the always-loaded file, plus an automatic check where one is possible.
- Re-measure each rule on a fixed cycle (default monthly). If its metric did not move, turn it into a hook or archive
  it with the date and the reason.

## Simulate the restart line before you set it

- For each candidate line (for example 200k, 250k and 400k tokens), replay real long sessions as if they restarted
  at that line.
- Charge every restart its own starting load plus a handoff cost (default 10k tokens, `restart_handoff_tokens`).
- Report the net saving and the number of restarts per long session at each line. Treat the results as upper
  bounds, because real restarts lose some context.

## Free or side-model routing

- Bulk, low-risk first passes on non-private text may go to a free hosted model or a local one, if the user allowed
  it (`side_model_allowed`).
- Never send keys, private or customer data, legal words, money decisions, final copy or code that will ship.
- Show the effort level next to the context reading, so a long session at top effort is easy to spot.
