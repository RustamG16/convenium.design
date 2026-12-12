---
id: rule-004
title: The owner's ten binding rules, and the failure behind them (12 Dec 2026)
source: owner's words in chat, 12 Dec 2026, quoted below; a run on a site with scroll-driven film transitions
status: ACTIVE — binding text in AGENTS.md § The owner's ten binding rules; checks in verify.py (--project) and the role files
captured: '2026-12-12'
promoted: '2026-12-12'
---

# The owner's ten binding rules (12 Dec 2026)

## The owner's words (verbatim, binding)

> "Before generating something, you have to understand me clearly. And don't change my instructions the way you want
> without asking me. Whenever I build something with Convenium design, in the plan you should ask the exact things.
> And in the plan was also everything exactly as I told. You confirm everything with me. You say yes. And then
> afterwards, you go and build whatever you want. What is the point of asking me if at the end you're gonna do the
> same thing that you want yourself?"

## What happened (generic)

A run was briefed with film-style scroll transitions, the owner's own projects as content, and a list of standing
rules (nothing autoplays, everything scroll-driven). The plan was confirmed. The build then:

- paraphrased a requirement away, so the builder never saw the owner's sentence;
- replaced the requested film transitions with code effects, and requested material with placeholders, without
  telling the owner (deadline pressure was the reason given);
- used a site the owner sent as a style example as if it were content;
- showed work that the critic had scored 4.5 out of 10, before any fix round.

## The ten rules

The binding wording is `AGENTS.md` § The owner's ten binding rules. Where each one lives:

| # | Rule | Where it is enforced or read |
|---|---|---|
| 1 | Every brief to a builder quotes the owner's words verbatim and is checked line by line against them and the confirmed plan | `AGENTS.md`; `design-director.md`; `design-engineer.md` (refuse a brief without the quote); `templates/00-brief.md` |
| 2 | Anything readable two ways gets one question to the owner before building | `AGENTS.md`; `design-director.md`; `design-engineer.md` |
| 3 | A confirmed plan is built exactly; no cheaper stand-in without the owner's yes | `AGENTS.md`; `design-engineer.md`; `asset-producer.md`; critic checks it |
| 4 | Real material first; a style example is a style reference only, never content | `AGENTS.md`; `asset-producer.md`; `design-engineer.md` |
| 5 | One section at a time to finished quality; the planner scrolls the live page itself | `AGENTS.md`; `design-director.md` |
| 6 | The independent critic runs before the owner sees anything and after every fix round; shown only at 8 of 10 or more with no open "not ready" item; the score is told | `AGENTS.md`; `independent-critic.md`; `verify.py --project` (score, threshold, open items, owner-words check in `08-critic-comparison.json`) |
| 7 | After every round, re-check the owner's standing rules and list them in the owner-words file | `AGENTS.md`; `templates/00-owner-words.md` (§ Standing rules) |
| 8 | Scroll transitions: side-by-side table before building; technique T19 | `AGENTS.md`; `library/references/techniques.md` T19 |
| 9 | Generated video: no patching, no frame-blend retiming, regenerate; shared boundary frames; full-size inspection | `AGENTS.md`; `asset-producer.md`; `independent-critic.md` |
| 10 | Cultural accuracy checked against a named source before showing | `AGENTS.md`; `asset-producer.md`; `independent-critic.md` |

## What a check cannot see

Whether the quote in a brief is the whole of what the owner said, whether the critic's score is honest, and whether
the planner truly scrolled the page. The records make skipping them visible; they do not make them true.
