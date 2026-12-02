# Fixture: run plan without Gate M

The same plan with the phone evidence removed: no phase outputs `.olympus/07-mobile-probe.json`. A plan that has a
`design-engineer` phase cannot waive Gate M, so `python library/tools/verify.py --plan <this file>` is expected to
exit 1 once the wiring (hook H2) is applied.

```json
{
  "run": "gate-m-fixture",
  "trail": "abridged",
  "convenium_design": "<absolute path of the Convenium.Design folder>",
  "phases": [
    {
      "id": "build",
      "agent": "design-engineer",
      "skill": "impeccable",
      "inputs": [".olympus/06-build-plan.md", "DESIGN.md"],
      "outputs": ["src/"],
      "stop": "the slice builds and the 390 px first viewport matches the build plan",
      "parallel": false
    },
    {
      "id": "qa",
      "agent": "design-engineer",
      "skill": "visual-qa",
      "inputs": ["src/"],
      "outputs": [".olympus/07-qa.md"],
      "stop": "07-qa.md written",
      "parallel": false
    },
    {
      "id": "review",
      "agent": "independent-critic",
      "skill": "visual-qa",
      "inputs": [".olympus/07-desktop/", "DESIGN.md"],
      "outputs": [".olympus/10-finish-review.md"],
      "stop": "verdict recorded in run.json",
      "parallel": false
    }
  ],
  "gates": ["C"]
}
```
