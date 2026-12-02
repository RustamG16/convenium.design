# Fixture: run plan whose reviewer opens the desktop shots first

A phase outputs the probe file, but the reviewer lists `.olympus/07-desktop/` before the phone evidence. The
reviewer must open phone evidence first, so `python library/tools/verify.py --plan <this file>` is expected to exit 1
once the wiring (hook H2) is applied.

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
      "outputs": [".olympus/07-qa.md", ".olympus/07-mobile-probe.json", ".olympus/07-mobile/"],
      "stop": "mobile_gate.py exits 0",
      "parallel": false
    },
    {
      "id": "review",
      "agent": "independent-critic",
      "skill": "visual-qa",
      "inputs": [".olympus/07-desktop/", ".olympus/07-mobile-probe.json", ".olympus/07-mobile/", "DESIGN.md"],
      "outputs": [".olympus/10-finish-review.md"],
      "stop": "verdict recorded in run.json",
      "parallel": false
    }
  ],
  "gates": ["M", "C"]
}
```
