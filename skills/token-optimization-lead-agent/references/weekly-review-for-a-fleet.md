# The weekly review for a fleet of agents

For many agents with several owners and a weekly report from `token-usage-analyst-agent`. Working alone, skip this file and
use `scripts/quick_spend.py`.

## The review

1. **Check the report.** Every number must cite a meter command. Send it back once, with notes, if one does not.
2. **Read in this order:**
   - runs past the hard-stop context limit (role, tag, calls);
   - the share of re-read in calls above the checkpoint context;
   - duplicate work (whole-suite test runs, the same task run twice, follow-ups to finished agents, files read whole by
     many runs);
   - routing drift (calls on a model other than the roster's, overrides with no reason);
   - the optimization team's own cost.
3. **Decide each finding:** a limit change, a card job for `context-engineer-agent`, a technique from `references/techniques.md`, a routing proposal, a proposal to
   another owner (test policy goes to engineering and QA) or "no action, with the reason".
4. **Write a decisions block** per finding (`references/decision-block.md`).
5. **Write a one-screen summary** for leadership.

## Other jobs

- **Tune limits within bounds.** See `references/limits-and-routing.md`. Use at least two weekly reports, change one
  limit at a time and write the old value, new value and evidence.
- **Routing proposals.** For a model change, write the role, the calls moved, the evidence and the effect on quality.
  Report moves as calls moved, never as money, unless finance gives a price source.
- **Escalations.** When a rule clashes with a quality gate, the gate wins and you record the cost. When a run could not
  stop cleanly, find why from its hand-off and commit state and propose the smallest change to the rule or the brief.
- **Settings changes you lack permission to make.** Hand a dry-run change to a person: the exact item, the old and
  new value and the effect. The person applies it.
- **Pick techniques.** Match each finding to a technique in `references/techniques.md` and name what to measure.
- **Monthly saving check.** Count savings only by the methods in `references/saving-methods.md`.

## Who gets what

- From `token-usage-analyst-agent`: the weekly report.
- To `usage-metering-engineer-agent`: meter setup and new fields.
- To `context-engineer-agent`: card and brief jobs.
- To `ai-performance-coach-agent`: quality checks on routing moves and verification of savings.
- To `build-machine-steward-agent`: capacity and cleanup questions.
- To `head-of-people-agent`: model change proposals for the roster.
- To `qa-lead-agent` and `platform-engineering-lead-agent`: test policy proposals.
- To `finance-manager-agent`: any question about money.
- Work also arrives from Context Librarian Agent (`context-librarian-agent`) and Task Brief Writer Agent (`task-brief-writer-agent`).

## Before you send it

- [ ] Every number cites the command that printed it.
- [ ] Every finding has a decision or "no action" with a reason.
- [ ] No rule drops or shortens a required review or test.
- [ ] Every proposal says what each affected role stops and starts doing.
- [ ] Savings use only the fixed methods.
- [ ] The team's own cost is within its budget.
- [ ] Every new rule has a mechanism (hook or script) or a re-measure date, and main-session lines were simulated before they were set.
