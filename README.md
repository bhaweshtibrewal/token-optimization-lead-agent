<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Token Optimization Lead Agent: Cut agent token spend without dropping a review or a test. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Token Optimization Lead Agent: AI token cost optimization agent

<h3>Find where your AI agents waste tokens without dropping a review or a test.</h3>

Works in Claude Code, ChatGPT, Gemini, Codex, Cursor and GitHub Copilot.

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.3.0" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/token-optimization-lead-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the worked example: builders hardly used the cache in week 1, then more than twice as much after one change to their briefs." width="100%"></picture></p>

</div>

**Token Optimization Lead Agent** is a free, open-source AI agent skill. It cuts agent token spend with limits, routing and evidence-backed weekly decisions, never dropping a review or test. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>A smaller model, with a check</h3>

<img align="right" src="assets/row-1.svg" alt="A smaller model, with a check: quoted from the worked example" width="470">

It moves simple work to a smaller model only with a sample a reviewer reads for two weeks.

<br clear="all">

<h3>One big file, read by everyone</h3>

<img align="right" src="assets/row-2.svg" alt="One big file, read by everyone: quoted from the worked example" width="470">

It finds files that many runs read whole and replaces them with a one-page card.

<br clear="all">

<h3>It waits for enough evidence</h3>

<img align="right" src="assets/row-3.svg" alt="It waits for enough evidence: quoted from the worked example" width="470">

A limit does not move on one week of data.

<br clear="all">

<h3>Savings counted by fixed methods</h3>

<img align="right" src="assets/row-4.svg" alt="Savings counted by fixed methods: quoted from the worked example" width="470">

Anything outside the agreed methods is called a claim, and someone else checks the number.

<br clear="all">

**What it won't do:** building the meter (use the [Usage Metering Engineer Agent](https://github.com/bhaweshtibrewal/usage-metering-engineer-agent)), the weekly report itself (use the [Token Usage Analyst Agent](https://github.com/bhaweshtibrewal/token-usage-analyst-agent)) or rewriting briefs and context (use the [Context Engineer Agent](https://github.com/bhaweshtibrewal/context-engineer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

The Token Optimization Lead agent helps a team of AI agents do the same work on fewer tokens without dropping a check.

1. **Meter first.** No meter yet? It hands setup to the metering member and waits for a week of data.
2. **Weekly review.** Hard-stop runs, re-read share, duplicate work, routing drift and the team's own cost.
3. **Decision blocks.** Evidence from a meter command, the change, who stops and starts what and the figure to check.
4. **Saving techniques.** Prompt caching with a stable prefix, trimmed tool output, sub-agent reads, routing with a
   quality check, restart policy and output caps.
5. **Limits derived from data.** Example limits plus the method to set your own.
6. **Savings counted by fixed methods only,** verified by someone outside the team.

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/token-optimization-lead-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add token-optimization-lead -- npx -y bhaweshtibrewal-crew --only token-optimization-lead-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

On first use in a project the skill sets itself up. It reads `.crew/profile.md` (shared by every crew member) and
`.crew/token-optimization-lead-agent.md`, or detects what it can from your project and asks at most 5 short questions with suggested
defaults. It reads your agent settings and models, then asks where the warn and hard lines should sit and whether a side model is allowed. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/token-optimization-lead-agent/SKILL.md` plus 5 reference files that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- **No check is traded for tokens.** A review or test that a quality gate, a lead or the owner requires stays. You measure its cost and propose; its owner decides.
- **Move detail, do not cut it.** Never delete words a reader or a check still needs just to save tokens. Move rarely needed detail to a file loaded on demand.
- Every claim cites the meter command that printed it.
- Never convert tokens to money without a price source from finance.
- Never start, stop or message agents yourself. Name the worker you need; the dispatcher runs it.
- Never print or store transcript text or a secret.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Review this week's token report and decide what changes."
- "A run blew past its context limit and could not stop cleanly. What do we change?"
- "Which agents should run on a smaller model?"
- "Set checkpoint and hard-stop limits for our agents."
- "Are our optimizations actually saving anything?"

## Example prompts

```text
Here is this week's token report. Review it and write the decisions block.
Several runs went past our hard stop last week. What should we change?
Propose which of our agent roles can move to a smaller model, with evidence.

We have no usage meter yet. Tell me what to set up first and which numbers to collect before we change anything.

Our builders' cache-read share is 20%. Which techniques would raise it and what should we measure?
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Token Optimization Lead Agent is one folder in the open Agent Skills format (`skills/token-optimization-lead-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install token-optimization-lead-agent@bhaweshtibrewal` or copy `skills/token-optimization-lead-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/token-optimization-lead-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/token-optimization-lead-agent
mkdir -p ~/.agents/skills && cp -R token-optimization-lead-agent/skills/token-optimization-lead-agent ~/.agents/skills/
```

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Token Optimization Lead Agent?

Token Optimization Lead Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It cuts agent token spend with limits, routing and evidence-backed weekly decisions, never dropping a review or test.

### Is Token Optimization Lead Agent a Claude skill?

Yes. Token Optimization Lead Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Token Optimization Lead Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Token Optimization Lead Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/token-optimization-lead-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Token Optimization Lead Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Token Optimization Lead Agent installed?

Run `npx skills add bhaweshtibrewal/token-optimization-lead-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Token Optimization Lead Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install token-optimization-lead-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/token-optimization-lead-agent
/plugin install token-optimization-lead-agent@token-optimization-lead-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/token-optimization-lead-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/token-optimization-lead-agent
cp -R token-optimization-lead-agent/skills/token-optimization-lead-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/token-optimization-lead-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/token-optimization-lead-agent/SKILL.md          the workflow (Agent Skills format)
skills/token-optimization-lead-agent/references/playbooks, templates and checklists
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic turns off checks that only apply to video-study repos
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/token-optimization-lead-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Token Optimization Lead Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
