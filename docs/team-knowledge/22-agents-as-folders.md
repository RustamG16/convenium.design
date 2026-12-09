---
title: "Guide 22 — Agents as folders, not frameworks"
audience: [owner, salesperson]
scope: common
source: hq-2026-12-09
---

# Guide 22 — Agents as folders, not frameworks

Why Convenium builds agents as a folder tree, how that maps to our system, and the sources behind it. Read guide 20 for the rule and guide 21 for the architecture.

## 1. The idea

Two short reference videos make the same point. Building agents in code frameworks is the wrong layer. Instead, route the AI to the right instructions, the right tools and the right data, with a file tree:

- A folder per workflow.
- Inside it, a folder per task with instructions (prompts), tools and data.
- Tasks can have sub-tasks with the same three things.
- One coding agent runs the tree. MCP servers bring outside data. Sub-agents take tasks and can create new structure in the folders.
- When a vendor ships a feature that covers part of your workflow, you do not rewrite. It becomes a tool or a sub-task.

The claim is that this does not get replaced by a model update, because it sits on plain files. We treat this as a working rule, not a proven law. Our own use (the portfolio project) is the test.

## 2. What we took, and how it maps

| Idea | In Convenium |
|---|---|
| Folder per workflow and task | `workflows/<task>/{instructions.md, tools.md, data/}` in every project (guide 20) |
| One coding agent runs the tree | The session starts with one line: "Read `workflows/<task>/instructions.md`." `CODEX.md` routes the rest |
| Orchestrator | One orchestrator per department: a hub companion with a `department` field. Its team is a library of skills |
| Skills | A skill is a folder with `SKILL.md` and files beside it. Only name and description are always loaded; the body loads when needed |
| Outside data | The hub connector (MCP): `/mcp` for business data. Agents read and write through it, never around it |
| Vendor features | A line in `tools.md` or a sub-task folder |
| Sub-agents | Focused side tasks with a small tier model (see section 3) |
| Memory | `PROGRESS-AND-DECISIONS.md` (append only) plus the hub, not a growing chat |

What we did not take: no code framework, no custom agent runtime. The server never calls a model.

## 3. When a sub-agent is right

Use one when:
- The work is noisy (search results, logs, many files) and only the answer matters. The sub-agent keeps that out of the main context and returns a short summary.
- The task is mechanical and a small model can do it (inventories, copies, compression, routine checks).
- You want a second look that is not anchored on your own: a read-only review given the code, not your conclusion.
- Tasks are independent and touch different files, so they can run in parallel in separate worktrees.

Do not use one when:
- The job is a few tool calls whose target you already know.
- Several agents would edit the same files.
- You cannot write a clear brief. A sub-agent knows only what you put in the prompt.

A good brief states the goal, what is already ruled out, the files to read, the output shape and the stop condition. Limit its tools to what it needs. Check its result; do not assume it is right.

## 4. Keep context small

- Treat context as a limited resource. Load the essentials first, the task file second, other files only when needed.
- Keep pointers (paths, queries) instead of pasting big content. Fetch when needed.
- Write progress notes to a file so a new session can continue.
- Start the build in a fresh session from the written plan, not from the planning chat.

## 5. Sources

Each page was read before it was cited. Each line says what we took from it.

- Building effective agents (Anthropic). https://www.anthropic.com/engineering/building-effective-agents — use the simplest solution that works; frameworks can hide prompts; invest in tool design.
- Effective context engineering for AI agents (Anthropic). https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents — context is finite; keep references and fetch at runtime; sub-agents return summaries; keep notes outside the window.
- Equipping agents for the real world with Agent Skills (Anthropic). https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills — a skill is a folder with `SKILL.md`; information loads in levels as needed.
- AGENTS.md. https://agents.md — a plain Markdown file for project instructions; the nearest file applies; chat prompts override it.
- How Claude remembers your project (Claude Code docs). https://code.claude.com/docs/en/memory — CLAUDE.md is loaded each session as context, not enforced settings; specific and short works best; aim under 200 lines; an AGENTS.md can be read as project instructions.
- Create custom subagents (Claude Code docs). https://code.claude.com/docs/en/sub-agents — a subagent has its own context window, prompt and tool allowlist, and can run on a cheaper model; defined as a Markdown file in `.claude/agents/`.
- Extend Claude with skills (Claude Code docs). https://code.claude.com/docs/en/skills — a skill is a folder with `SKILL.md`; project skills live in `.claude/skills/`; only name and description stay in context until used.
- Documenting Architecture Decisions (Michael Nygard, 2011). https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions — a short record per decision with context, decision, status and consequences; keep old ones and mark them superseded.
- C4 model. https://c4model.com — describe architecture in levels: system, container, component, code; no fixed tool.
- The Twelve-Factor App. https://12factor.net — keep config in the environment; declare dependencies; separate build and run.

Not used: GitHub Pages and CI basics (not needed here). The two reference videos are social posts; we use only their core idea, which is also stated in the sources above in other words (simple building blocks, files as the interface, context kept small).

Our own rules for agents also say: ask the owner before deploy, merge or push; no secrets or prices in shared files; the top model plans and reviews, a mid model builds, a small model does mechanical work, one worktree per agent.
