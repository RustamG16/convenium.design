# Fixture: run plan with Gate M

A run plan in the shape of `templates/00-run-plan.md`. A phase outputs the probe file and the reviewer opens the
phone evidence first, so `python library/tools/verify.py --plan <this file>` is expected to exit 0 once the wiring
(hook H2) is applied.

```json
{
  "run": "gate-m-fixture",
  "trail": "abridged",
  "work_type": "repair",
  "ambition": "standard",
  "unattended": false,
  "references": [],
  "abridged_basis": {"approved_design": "the live site approved at Gate C on 2026-11-30", "change": "phone first viewport repair"},
  "deliverables": [{"name": "site", "route": "/"}],
  "convenium_design": "<absolute path of the Convenium.Design folder>",
  "phases": [
    {
      "id": "build",
      "agent": "design-engineer",
      "role_file": "<convenium_design>/library/agents/design-engineer.md",
      "skill": "impeccable",
      "skill_path": "<convenium_design>/library/skills/01-design-direction/impeccable/SKILL.md",
      "inputs": [".olympus/06-build-plan.md", "DESIGN.md"],
      "outputs": ["src/"],
      "stop": "the slice builds and the 390 px first viewport matches the build plan",
      "parallel": false
    },
    {
      "id": "qa",
      "agent": "design-engineer",
      "role_file": "<convenium_design>/library/agents/design-engineer.md",
      "skill": "visual-qa",
      "skill_path": "<convenium_design>/library/skills/08-qa-review/visual-qa/SKILL.md",
      "inputs": ["src/"],
      "outputs": [".olympus/07-qa.md", ".olympus/07-mobile-probe.json", ".olympus/07-mobile/"],
      "stop": "mobile_gate.py exits 0",
      "parallel": false
    },
    {
      "id": "review",
      "agent": "independent-critic",
      "role_file": "<convenium_design>/library/agents/independent-critic.md",
      "skill": "visual-qa",
      "skill_path": "<convenium_design>/library/skills/08-qa-review/visual-qa/SKILL.md",
      "inputs": [".olympus/07-mobile-probe.json", ".olympus/07-mobile/", ".olympus/07-desktop/", "DESIGN.md", ".olympus/00-owner-words.md"],
      "outputs": [".olympus/10-finish-review.md"],
      "stop": "verdict recorded in run.json",
      "parallel": false
    }
  ],
  "gates": ["M", "C"]
}
```
