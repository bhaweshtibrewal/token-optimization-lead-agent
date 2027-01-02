# Changelog

All notable changes to Token optimization lead are listed here. Versions follow semantic versioning.

## v0.5.4

- `quick_spend.py --csv` no longer counts cached tokens twice when a file has `input_tokens` next to `input_cached_tokens`. It takes the column with only the uncached part. When there is none, it stops and says which column to rename.
- `cache_creation_input_tokens` next to a column for the one-hour cache is read as the sum of both kinds. Before, the one-hour part was counted twice.
- A cache column the script does not know is named as not counted.
- A usage file with Haiku 5.5 says that requests with long prompts cost 5 times as much and that the file does not show which were.
- `--today` ends the period. Before, later calls were counted too, so the run could not be repeated.
- Reading a notebook again after an edit is no longer called waste.
- A price file without `sonnet-5.6` and a broken CSV no longer end in a crash.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Token Optimization Lead: find what wastes your AI tokens and change it". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- One line says which of the three token agents to open for which question: what to save first (this one), why a week cost more
  or what happened inside one run.

## v0.5.0

- New: `scripts/quick_spend.py` reads Claude Code session logs or a usage CSV and prints the five biggest wastes with their cost at
  list price and the change for each. It names the restart line that would have paid best on your own sessions. Tests and
  invented sample logs included.
- New: `scripts/prices.json` holds Claude list prices read on 31 Dec 2026. `references/price-weights.md` shows why ranking by
  raw tokens points at the wrong waste.
- Changed: no more waiting for a meter and a week of data. You act on the first day. The weekly review for many agents
  moved to `references/weekly-review-for-a-fleet.md`.
- `SKILL.md` is shorter and gives a result before it asks anything.

## v0.4.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `token-optimization-lead-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
