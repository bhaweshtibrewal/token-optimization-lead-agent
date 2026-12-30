# Techniques that actually save tokens

Each technique names what to measure before and after. Count the saving only by the methods in `saving-methods.md`.

## 1. Prompt caching with a stable prefix

Most model APIs can cache the start of a prompt and charge far less for cached input (`price-weights.md` has the numbers for Claude). Caching works only on an exact
prefix match.
- Put what never changes first: system instructions, tool definitions, long reference text. Put what changes last.
- Do not insert timestamps, random ids or reordered tool lists near the top. One changed character breaks the cache.
- Read the cache numbers the API returns (cache write and cache read tokens). A low cache-read share means the prefix
  is not stable.
- Measure: cache-read tokens as a share of input tokens, per role, week over week.

## 2. Trim tool output, not instructions

Tool results are often the biggest input. A test run that prints 3,000 lines is re-sent on every later call.
- Ask tools for quiet output: a dot reporter for tests, `--quiet` flags, only failing lines.
- Claude Code has a ready example of a hook that keeps the last 100 lines of a test run:
  https://code.claude.com/docs/en/costs#offload-processing-to-hooks-and-skills (read 31 Dec 2026).
- Cap command output and write the full log to a file the agent can open if needed.
- Measure: average tool result size per call.

## 3. Isolate large reads in a sub-agent

When a task needs to read many files to answer one question, give the reading to a sub-agent that returns a short
answer. The large reads stay out of the main context.
- Give the sub-agent one narrow question and an answer cap.
- Measure: peak context of the main run with and without the sub-agent.

## 4. Route simple work to smaller models, with a check

Formatting, measuring, extracting and short lookups rarely need the largest model.
- Move one role at a time. Keep a quality check on the moved work (a reviewer sample or a test) for the first weeks.
- Measure: calls moved and the check's pass rate before and after. Report calls, not money, unless finance gives a
  price source.

## 5. Compaction and restart policy

A run that keeps going pays for its whole history on every call.
- Checkpoint: commit work in progress, write a hand-off, stop. A fresh run reads the hand-off, not the history.
- Prefer restart from a hand-off over automatic compaction when the work splits cleanly.
- Measure: runs past the hard stop and re-read per task.

## 6. Cap outputs

Ask for the length you need: a word or character cap on reports, a fixed format, "no preamble".
- Measure: output tokens per call for the role.

## 7. Do not re-read large files

- Read the part you need (a line range, a search), not the whole file.
- Keep a short card (a summary with paths and line numbers) for files many runs need. Cards are a context engineer's
  job.
- Measure: files read whole by more than N runs a week.

## 8. Load detail on demand

Instructions that load on every call should hold only what every call needs. Move rarely needed detail to a file the
agent opens only when a step calls for it. Nothing is deleted; it just loads less often.
