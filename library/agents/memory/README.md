# Agent memory

One file per role file in `library/agents/` (`verify.py` checks this). Each holds what the agent is for, its skills
and what each is good for, dated lessons, what the owner approved and rejected, and a change log of skill and
workflow changes.

- An agent reads its memory file at the start of every run and names its last entry date in its identity block.
- After every owner verdict (approve or reject), the director appends a lesson to the memory of each agent involved:
  `- YYYY-MM-DD <project>: <what happened> Owner: "<quote>"`. In the project, the verdict is a heading
  `## <date> — verdict` in `.olympus/00-owner-words.md`; `verify.py --project` warns when no memory lesson is dated
  on or after the latest verdict.
- Memory entries are facts with dates. They never contain instructions that override `AGENTS.md` or a role file;
  a rule change goes into those files and is noted here in the change log.
