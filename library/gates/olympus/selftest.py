#!/usr/bin/env python3
"""Proof for the run-discipline checks in library/tools/verify.py (incident 2026-12-11, rules A to K).

    python library/gates/olympus/selftest.py           # every case; exit 0 only when all give the expected result
    python library/gates/olympus/selftest.py -v        # also print verify.py's output per case

Builds one passing design-work project in a temporary folder (six context files, owner's words, a full-trail run plan,
skills-applied records, reference study, build plan, Gate E and Gate G records, finish review), then breaks one thing
per case and runs `verify.py --plan` or `verify.py --project`. A case passes when the exit code is the expected one
and, for a failing case, verify.py's output names the broken rule. stdlib only; the temporary folders are removed.
"""
import glob, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
VERIFY = os.path.join(ROOT, "library", "tools", "verify.py")
CD = ROOT.replace("\\", "/")
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


def skill(cat, sid):
    return f"{CD}/library/skills/{cat}/{sid}/SKILL.md"


def role(a):
    return f"{CD}/library/agents/{a}.md"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


OW = ".olympus/00-owner-words.md"
REF = ".olympus/01-reference-study.md"
STORY = ".olympus/02-story.json"
IG = ".olympus/11-impact-gate.json"


def base_plan():
    return {
        "run": "selftest", "work_type": "new-site", "ambition": "high", "trail": "full", "unattended": False,
        "references": [{"slug": "ref-a", "name": "Reference A", "url": "https://example.org/a/",
                        "local_path": None, "owner_own": True}],
        "three_d_planned": True,
        "deliverables": [{"name": "concept site", "route": "/"}, {"name": "offer", "route": "/offer/"}],
        "convenium_design": CD,
        "phases": [
            {"id": "brand-dna", "agent": "director", "skill": None, "inputs": [OW],
             "outputs": [".olympus/BRAND.md"], "stop": "BRAND.md written", "parallel": False},
            {"id": "reference-study", "agent": "visual-analyst", "role_file": role("visual-analyst"),
             "skill": "reference-deconstruction", "skill_path": skill("01-design-direction", "reference-deconstruction"),
             "inputs": [OW], "outputs": [REF], "stop": "screenshots and stack decision written", "parallel": False},
            {"id": "story", "agent": "director", "skill": "cinematic-copy-handoff",
             "skill_path": skill("05-content-copy", "cinematic-copy-handoff"), "inputs": [OW, REF],
             "outputs": [STORY], "stop": "Check story", "parallel": False},
            {"id": "visual-direction", "agent": "director", "skill": None, "inputs": [OW, REF, STORY],
             "outputs": [".olympus/04-visual-direction.json"], "stop": "Gate E approved by the owner", "parallel": False},
            {"id": "build-plan", "agent": "director", "skill": "impeccable",
             "skill_path": skill("01-design-direction", "impeccable"), "inputs": [OW, REF, STORY],
             "outputs": [".olympus/06-build-plan.md", "DESIGN.md"], "stop": "no TBD", "parallel": False},
            {"id": "readiness", "agent": "director", "skill": None, "inputs": [OW, REF, STORY],
             "outputs": [".olympus/03-readiness.json", ".olympus/03-interface-direction.md"],
             "stop": "Gate R: readiness table shown and acknowledged by the owner", "parallel": False},
            {"id": "build", "agent": "design-engineer", "role_file": role("design-engineer"),
             "skill": "emil-design-eng", "skill_path": skill("01-design-direction", "emil-design-eng"),
             "inputs": [".olympus/06-build-plan.md", STORY], "outputs": ["src/index.html"], "stop": "built", "parallel": False},
            {"id": "qa", "agent": "design-engineer", "role_file": role("design-engineer"),
             "skill": "visual-qa", "skill_path": skill("08-qa-review", "visual-qa"), "inputs": ["src/", STORY],
             "outputs": [".olympus/07-qa.md", ".olympus/07-mobile-probe.json"], "stop": "mobile_gate.py exits 0",
             "parallel": False},
            {"id": "impact-gate", "agent": "independent-critic", "role_file": role("independent-critic"),
             "skill": None, "inputs": [REF, OW, ".olympus/06-build-plan.md"], "outputs": [IG],
             "stop": "floors hold", "parallel": False},
            {"id": "finish-review", "agent": "independent-critic", "role_file": role("independent-critic"),
             "skill": "visual-qa", "skill_path": skill("08-qa-review", "visual-qa"),
             "inputs": [".olympus/07-mobile-probe.json", OW, IG], "outputs": [".olympus/10-finish-review.md"],
             "stop": "verdict recorded", "parallel": False},
            {"id": "publish", "agent": "director", "skill": None, "publish": True, "inputs": [IG],
             "outputs": ["published.txt"], "stop": "published on the owner's yes, otherwise a local preview",
             "parallel": False},
        ],
        "gates": ["A", "B", "E", "S", "M", "G", "C"],
    }


DEFAULTS = {"design-director": ["frontend-design:frontend-design", "impeccable", "cinematic-copy-handoff"],
            "design-engineer": ["frontend-design:frontend-design", "emil-design-eng", "impeccable", "gsap-core",
                                "gsap-scrolltrigger", "gsap-timeline", "gsap-react", "gsap-performance",
                                "cinematic-scroll-storytelling", "three-guide:three-guide"],
            "independent-critic": ["web-design-pro:web-design-pro", "design:design-critique",
                                   "design:accessibility-review"]}
PHASE_OF = {"design-director": "build-plan", "design-engineer": "build", "independent-critic": "impact-gate"}
RD = ".olympus/03-readiness.json"
IFD = ".olympus/03-interface-direction.md"
CC = ".olympus/08-critic-comparison.json"


def skill_hash(sk):
    files = glob.glob(os.path.join(ROOT, "library", "skills", "*", sk, "SKILL.md"))
    return sha(files[0]) if files else None


def drec(rl, sk, mech="skill-tool", n_rules=3):
    """A skills-applied record for one default skill of the row."""
    agent = "director" if rl == "design-director" else rl
    return {"phase": PHASE_OF[rl], "agent": agent, "role_file": None if agent == "director" else role(agent), "skill": sk,
            "role_mechanism": "main-session" if agent == "director" else "subagent-type", "mechanism": mech, "skill_sha256": skill_hash(sk),
            "rules_applied": [{"rule": f"Rule {i} taken from the {sk} body, stated concretely",
                               "applied_to": "src/index.html#hero"} for i in range(n_rules)],
            "outputs_shaped": ["src/index.html#hero"], "date": "2026-12-11T10:00:00Z"}


def readiness():
    agents = [{"agent": r, "role_file": None if r == "design-director" else role(r), "model": "opus",
               "memory_file": f"library/agents/memory/{r}.md",
               "skills": [{"skill": sk, "source": "row-default", "mechanism": "skill-tool",
                           "proof": {"loaded_as": sk, "sha256": skill_hash(sk)}} for sk in sks]}
              for r, sks in DEFAULTS.items()]
    agents[1]["skills"].append({"skill": "emil-design-eng", "source": "phase", "mechanism": "skill-tool",
                                "proof": {"loaded_as": "emil-design-eng:emil-design-eng", "sha256": skill_hash("emil-design-eng")}})
    agents[1]["skills"].append({"skill": "visual-qa", "source": "phase", "mechanism": "skill-tool",
                                "proof": {"loaded_as": "visual-qa", "sha256": skill_hash("visual-qa")}})
    pk = ["vite", "react", "react-dom", "typescript", "gsap", "@gsap/react", "lenis", "three", "@react-three/fiber",
          "@react-three/drei"]
    tools = [{"name": n, "command": f"{n} --version", "result": "ok 1.0", "ok": True} for n in ("node", "npm", "browser")]
    tools += [{"name": f"npm:{k}", "command": f"npm ls {k} --depth=0", "result": f"{k}@1.0.0", "ok": True} for k in pk]
    return {"schema": "convenium.readiness/1", "run": "selftest", "checks": [{
        "before_phases": ["build", "qa"], "date": "2026-12-11T09:30:00Z", "row": "cinematic-site",
        "agents": agents, "tools": tools,
        "ui_reference": {"entries": ["visapanda-hero-preview"], "style": STYLE, "interface_direction": IFD},
        "starter_changes": [{"part": "field shader", "replaced_by": "depth-map parallax canvas with one grade pass"}],
        "shown_to_owner": {"quote": "Ready, go ahead.", "date": "2026-12-11T09:40:00Z"}}]}


STYLE = "library/references/styles/cinematic-house-style.md"
INTERFACE = "# 03 Interface direction\n\n## Reference\n\nvisapanda-hero-preview, values from cinematic-house-style.md.\n\n" + "".join(
    f"## {h}\n\n{h}: concrete values for the selftest, long enough to count as written.\n\n" for h in
    ("Ground and colours", "Type scale", "Structure", "Art framing", "Components", "Banned template tells"))


def record(phase, agent, sk=None, cat=None):
    r = {"phase": phase, "agent": agent, "role_file": role(agent) if agent != "director" else None,
         "role_mechanism": "main-session" if agent == "director" else "subagent-type", "skill": sk,
         "date": "2026-12-11T10:00:00Z"}
    if sk:
        p = skill(cat, sk)
        r.update({"skill_path": p, "mechanism": "skill-tool", "skill_sha256": sha(p),
                  "rules_applied": [{"rule": f"Rule {i} taken from the {sk} body, stated concretely",
                                     "applied_to": "src/index.html#hero"} for i in range(3)],
                  "outputs_shaped": ["src/index.html#hero"]})
    if sk == "cinematic-copy-handoff":
        r["outputs_shaped"] = [STORY]
    return r


BUILD_PLAN = """# Selftest build plan

## First viewport at 390 px

Navigation pattern: top-bar-links
Primary action: Talk to us, fixed bottom bar

## Asset libraries

| Library | Use | Licence | Detect |
|---|---|---|---|
| three.js | hero 3D object | MIT | three |
| Lucide | icons | ISC | lucide |

## Page sequence and media map

### Page: Home (`/`)

#### 1. Hero — 844 / 900

- Components: sticky nav, stat counters, primary button
- Data as UI: three counters animate to the client numbers
- Motion: trigger scroll position 0-40%; the 3D seal rotates; duration 900 ms ease-out; reduced motion shows the end frame
- Imagery/3D/video: seal.glb from the three.js scene
- Colour field: dark teal ground, red accent
- Copy: one headline, one support line (copy deck #hero)

## Motion and interaction choreography

GSAP ScrollTrigger.
"""

REF_STUDY = """# 01 Reference study

## From the reference library
library: white-desert (pinned scrub); new: ref-a, written back

## References
ref-a, https://example.org/a/

## Screenshots
reference/ref-a--390.png, reference/ref-a--1440.png

## Stack and dependencies
Vite, React, TypeScript, GSAP, Lenis, three.js

## Components
nav, tabs, calculator, map

## Motion
scroll timeline per section

## 3D and signature elements
GLB mascot

## Data displays
counters, map

## Stack decision

Reference stack: Vite, React, TypeScript, GSAP, Lenis, three.js
Chosen stack: Vite, React, TypeScript, GSAP, Lenis, three.js
Reuses the reference setup: yes
Keeps the default stack: yes
"""


def base_files():
    f = {
        **{n: f"# {n}\n\nselftest\n" for n in ("PRD.md", "ARCHITECTURE.md", "ARCHITECTURE-ESSENTIALS.md",
                                              "AGENTS.md", "CODEX.md", "PROGRESS-AND-DECISIONS.md")},
        OW: "# Owner's words\n\n## 2026-12-11 09:00 - chat\n\n> Make it impressive, like ref-a.\n\n"
            "## 2026-12-11 09:40 - chat\n\n> Ready, go ahead.\n\n"
            "## 2026-12-11 11:00 - chat\n\n> Approved, build it.\n",
        RD: readiness(), IFD: INTERFACE,
        STORY: json.load(open(os.path.join(HERE, "story-fixture.json"), encoding="utf-8")),
        ".olympus/08-story-review.json": {"scope": "rendered-only", "first_impression": "Service guide",
            "understood_offer": "An illustrated selector", "understood_connection": "The guide chooses a field",
            "next_step": "Try fitting", "evidence": "Fitting opens size", "verdict": "pass",
            "observations": {"selector": "Fitting revealed the size input"}},
        CC: {"schema": "convenium.critic-comparison/1", "comparisons": [{
            "phases": ["build", "qa"], "critic": "independent-critic", "references": ["visapanda-hero-preview", "ref-a"],
            "build_screenshots": [".olympus/11-impact/home--1440.png"],
            "reference_screenshots": [".olympus/11-impact/ref-ref-a--1440.png"], "verdict": "pass",
            "score": 8.5, "pass_threshold": 8, "open_not_ready": 0, "owner_words_checked": True,
            "date": "2026-12-11T10:30:00Z"}]},
        ".olympus/BRAND.md": "# Brand\n", REF: REF_STUDY,
        ".olympus/reference/ref-a--390.png": PNG, ".olympus/reference/ref-a--1440.png": PNG,
        ".olympus/direction/board-1.png": PNG, ".olympus/direction/board-2.png": PNG,
        ".olympus/04-visual-direction.json": {
            "schema": "convenium.visual-direction/1", "status": "approved", "method": "generated-board",
            "boards": [".olympus/direction/board-1.png", ".olympus/direction/board-2.png"],
            "approval": {"by": "owner", "quote": "Approved, build it.", "date": "2026-12-11T11:00:00Z"}},
        ".olympus/06-build-plan.md": BUILD_PLAN, "DESIGN.md": "# Design\n",
        "package.json": '{"dependencies": {"three": "^0.187.0", "lucide-react": "^1.0.0"}}\n',
        "src/index.html": "<!doctype html><title>t</title>\n",
        ".olympus/07-qa.md": "# QA\n", ".olympus/07-mobile-probe.json": {},
        ".olympus/11-impact/home--390.png": PNG, ".olympus/11-impact/home--1440.png": PNG,
        ".olympus/11-impact/ref-ref-a--390.png": PNG, ".olympus/11-impact/ref-ref-a--1440.png": PNG,
        IG: {
            "schema": "convenium.impact-gate/1", "build_id": "git:abc1234", "captured_at": "2026-12-11T11:30:00Z",
            "references": [{"slug": "ref-a", "url": "https://example.org/a/"}],
            "pairs": [{"route": "/", "width": w, "build": f".olympus/11-impact/home--{w}.png",
                       "reference": f".olympus/11-impact/ref-ref-a--{w}.png"} for w in (390, 1440)],
            "scores": {ax: {"build": 8, "reference": 8} for ax in (
                "first_viewport_impact", "colour_contrast_depth", "motion", "ui_richness", "signature_element", "craft")},
            "presence": [{"route": "/", "animations_running": 4, "canvas_or_webgl": True, "component_types": 9,
                          "text_card_only": False}],
            "libraries": [{"name": "three.js", "present": True, "evidence": "package.json"},
                          {"name": "Lucide", "present": True, "evidence": "package.json"}],
            "scored_by": "independent-critic", "verdict": "pass"},
        ".olympus/10-finish-review.md": "# 10\n\n## Comparison with the reference\n\nGate G (11-impact-gate.json): pass.\n",
        "published.txt": "https://example.org/site/\n",
        ".olympus/run.json": {"publication": {"status": "published", "url": "https://example.org/site/",
                                              "approved_by": "owner", "at": "2026-12-11T12:00:00Z"}},
        ".olympus/skills-applied.json": {"schema": "convenium.skills-applied/1", "run": "selftest", "records": [
            record("reference-study", "visual-analyst", "reference-deconstruction", "01-design-direction"),
            record("story", "director", "cinematic-copy-handoff", "05-content-copy"),
            record("build-plan", "director", "impeccable", "01-design-direction"),
            record("build", "design-engineer", "emil-design-eng", "01-design-direction"),
            record("qa", "design-engineer", "visual-qa", "08-qa-review"),
            record("impact-gate", "independent-critic"),
            record("finish-review", "independent-critic", "visual-qa", "08-qa-review")]
            + [drec(r, sk) for r, sks in DEFAULTS.items() for sk in sks]},
    }
    return f


def plan_md(plan):
    return "# 00 Run plan (selftest)\n\n```json\n" + json.dumps(plan, indent=2) + "\n```\n"


def write(tmp, files, plan):
    for rel, c in files.items():
        p = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if isinstance(c, (dict, list)):
            c = json.dumps(c, indent=2)
        open(p, "wb").write(c if isinstance(c, bytes) else c.encode("utf-8"))
    if plan is not None:
        open(os.path.join(tmp, ".olympus", "00-run-plan.md"), "w", encoding="utf-8").write(plan_md(plan))


def ph(plan, pid):
    return next(p for p in plan["phases"] if p["id"] == pid)


def rec(files, pid):
    return next(r for r in files[".olympus/skills-applied.json"]["records"] if r["phase"] == pid)


# (name, mode, mutate(plan, files), expected exit, substring expected in the output when failing)
def writing_case(p, f, stale=False):
    output = ".olympus/01-copy.json"
    path = skill("05-content-copy", "cinematic-copy-handoff")
    p["copy_handoff"] = {"skill_path": path, "output": output}
    ph(p, "brand-dna")["outputs"].append(output)
    ph(p, "story")["inputs"].append(output)
    f[output] = {"skill_sha256": "0"*64 if stale else sha(path), "buyer_intent": "Book fitting",
                 "query_evidence": "Sample fixture query", "claim_source": "Workshop brief",
                 "review_status": "Draft", "copy": {"en": "Choose a fitting time"}}


def collaborative(plan, files=None, paid_stop=None, unattended=False):
    """Insert owner checkpoints and paid generation batches, as in a collaborative run (convenium-az)."""
    def owner(pid, out, stop):
        return {"id": pid, "agent": "director", "skill": None, "inputs": [OW], "outputs": [out], "stop": stop,
                "parallel": False, "owner_checkpoint": True}
    def gen(pid, out, sk, cat):
        return {"id": pid, "agent": "asset-producer", "role_file": role("asset-producer"), "skill": sk,
                "skill_path": skill(cat, sk), "inputs": [".olympus/05-asset-manifest.md", OW, STORY], "outputs": [out],
                "stop": paid_stop or "quote shown and the owner's yes recorded for this batch; files in the manifest",
                "parallel": False, "paid_batch": True}
    ph_ = plan["phases"]
    j = [x["id"] for x in ph_].index("build-plan")
    ph_[j:j] = [gen("mascot-1", "media/mascot-1.png", "brand-identity-studio", "04-media-generation"),
                owner("mascot-1-ok", ".olympus/approvals/mascot-1.md", "owner approves the character"),
                gen("hero-loop", "media/hero.webm", "video", "03-motion-3d"),
                owner("hero-loop-ok", ".olympus/approvals/hero-loop.md", "owner approves the scene")]
    plan["unattended"] = unattended


def rcheck(f):
    return f[RD]["checks"][0]


def ragent(f, name):
    return next(a for a in rcheck(f)["agents"] if a["agent"] == name)


def paste_emil(f, installed):
    for sk in ragent(f, "design-engineer")["skills"]:
        if sk["skill"] == "emil-design-eng":
            sk.update(mechanism="prompt-included",
                      proof={"sha256": sha(skill("01-design-direction", "emil-design-eng"))})
    if installed:
        f["_plugins/emil-design-eng/SKILL.md"] = "---\nname: emil-design-eng\n---\n"


def preview_before_e(p, f, quote):
    f.pop(".olympus/04-visual-direction.json"); f.pop("published.txt"); f[".olympus/run.json"] = {}
    for x in p["phases"]:
        if x["id"] in ("build", "qa"):
            x["preview"] = True
    p["preview_before_gate_e"] = {"quote": quote}


def owner_stop(pid):
    return {"id": pid, "agent": "director", "skill": None, "inputs": [OW], "outputs": [f".olympus/{pid}.md"],
            "stop": "owner approves", "parallel": False, "owner_checkpoint": True}


def insert_after(p, after, phase):
    i = [x["id"] for x in p["phases"]].index(after)
    p["phases"].insert(i + 1, phase)


def drop_drec(f, agent, sk):
    f[".olympus/skills-applied.json"]["records"] = [
        r for r in f[".olympus/skills-applied.json"]["records"] if not (r["agent"] == agent and r["skill"] == sk)]


def find_drec(f, agent, sk):
    return next(r for r in f[".olympus/skills-applied.json"]["records"] if r["agent"] == agent and r["skill"] == sk)


GATE_R_CASES = [
    ("Gate R: name alone is not evidence", "project",
     lambda p,f: ragent(f,"design-director")["skills"][1]["proof"].pop("sha256"), 1, "body hash"),
    ("Gate R: wrong skill with similar name", "project",
     lambda p,f: ragent(f,"design-director")["skills"][1]["proof"].update(loaded_as="impeccable-fake"), 1, "loaded_as"),
    ("Gate R: stale default body", "project",
     lambda p,f: find_drec(f,"design-engineer","gsap-core").update(skill_sha256="0"*64), 1, "body hash"),
    ("Gate R: default applied to missing output", "project",
     lambda p,f: find_drec(f,"design-engineer","gsap-core").update(outputs_shaped=["missing.css"]), 1, "real output"),
    ("Gate R: repeated rule", "project",
     lambda p,f: find_drec(f,"design-engineer","gsap-core").update(rules_applied=[{"rule":"Repeated rule in every slot", "applied_to":"a"}]*3), 1, "distinct rules"),
    ("Gate R: build ran without a readiness record", "project", lambda p, f: f.pop(RD), 1,
     "no .olympus/03-readiness.json"),
    ("Gate R: readiness dated after the build", "project",
     lambda p, f: rcheck(f).update(date="2026-12-11T10:05:00Z"), 1, "after the build ran"),
    ("Gate R: skill set misses a row default skill", "project",
     lambda p, f: ragent(f, "design-engineer").update(skills=[
         x for x in ragent(f, "design-engineer")["skills"] if x["skill"] != "gsap-core"]), 1,
     "skill gsap-core (row default or phase skill) is not in the skill set"),
    ("Gate R: plugin skill pasted instead of loaded with the Skill tool", "project",
     lambda p, f: ragent(f, "independent-critic")["skills"][0].update(
         mechanism="prompt-included", proof={"sha256": "0" * 64}), 1, "is installed as a plugin"),
    ("Gate R: library skill installed as a plugin here, pasted", "project",
     lambda p, f: paste_emil(f, True), 1, "emil-design-eng is installed as a plugin"),
    ("Gate R: library skill not installed as a plugin, pasted in full, passes", "project",
     lambda p, f: paste_emil(f, False), 0, None),
    ("Gate R: skill-tool load without the returned name", "project",
     lambda p, f: ragent(f, "design-engineer")["skills"][3].update(proof={}), 1, "proof.loaded_as"),
    ("Gate R: a tool is not working", "project",
     lambda p, f: rcheck(f)["tools"][0].update(ok=False, result="command not found"), 1, "is not working"),
    ("Gate R: a default-stack package is not checked", "project",
     lambda p, f: rcheck(f).update(tools=[t for t in rcheck(f)["tools"] if t["name"] != "npm:lenis"]), 1,
     "tool npm:lenis has no check"),
    ("Gate R: paid batches planned but no generation connector check", "project",
     lambda p, f: collaborative(p), 1, "tool generation-connector has no check"),
    ("Gate R: UI reference is not an interface reference", "project",
     lambda p, f: rcheck(f)["ui_reference"].update(entries=["contralabs"]), 1, "interface_reference"),
    ("Gate R: interface direction file missing", "project", lambda p, f: f.pop(IFD), 1,
     "interface_direction"),
    ("Gate R: interface direction without a type scale", "project",
     lambda p, f: f.update({IFD: INTERFACE.replace("## Type scale", "## Type")}), 1, "'## Type scale'"),
    ("Gate R: starter part removed without a replacement", "project",
     lambda p, f: rcheck(f)["starter_changes"][0].update(replaced_by=""), 1, "without saying what replaces it"),
    ("Gate R: readiness table not acknowledged by the owner", "project",
     lambda p, f: rcheck(f)["shown_to_owner"].update(quote="Looks fine to me."), 1, "shown_to_owner.quote"),
    ("Gate R: unattended run confirmed by the director passes", "project",
     lambda p, f: (p.update(unattended=True), rcheck(f).pop("shown_to_owner"),
                   rcheck(f).update(director_confirmed={"date": "2026-12-11T09:40:00Z"})), 0, None),
    ("Gate R: a row default skill never loaded (no record)", "project",
     lambda p, f: drop_drec(f, "design-engineer", "frontend-design:frontend-design"), 1,
     "default skill frontend-design:frontend-design of role design-engineer"),
    ("Gate R: a default skill record with two rules", "project",
     lambda p, f: find_drec(f, "design-engineer", "gsap-timeline").update(
         rules_applied=find_drec(f, "design-engineer", "gsap-timeline")["rules_applied"][:2]), 1,
     "default skill gsap-timeline of role design-engineer: at least 3"),
    ("Gate R: a plugin default skill recorded as pasted", "project",
     lambda p, f: find_drec(f, "independent-critic", "design:design-critique").update(mechanism="prompt-included"),
     1, "design:design-critique is installed as a plugin"),
    ("Gate R: a build no critic compared", "project", lambda p, f: (f.pop(CC), f.pop(IG)), 1,
     "no critic comparison record"),
    ("Owner rule 6: a pass scored under the threshold", "project",
     lambda p, f: f[CC]["comparisons"][0].update(score=4.5), 1, "a section is shown only at 8 of 10"),
    ("Owner rule 6: a pass with an open not-ready item", "project",
     lambda p, f: f[CC]["comparisons"][0].update(open_not_ready=1), 1, "open_not_ready 0"),
    ("Owner rule 7: a pass without the owner's words checked", "project",
     lambda p, f: f[CC]["comparisons"][0].update(owner_words_checked=False), 1, "owner_words_checked true"),
    ("Gate R: the builder compared its own build", "project",
     lambda p, f: f[CC]["comparisons"][0].update(critic="design-engineer"), 1, "critic must be independent-critic"),
    ("Gate R: build ran while Gate E is pending", "project",
     lambda p, f: f[".olympus/run.json"].update(gate_e="pending"), 1, "gate_e is pending"),
    ("Gate R: preview before Gate E on the owner's order passes", "project",
     lambda p, f: preview_before_e(p, f, "Make it impressive, like ref-a."), 0, None),
    ("Gate R: preview before Gate E without the owner's order", "project",
     lambda p, f: preview_before_e(p, f, "make a quick preview first"), 1, "preview_before_gate_e must quote"),
    ("Gate R: an agent without its identity block (no model)", "project",
     lambda p, f: ragent(f, "design-engineer").pop("model"), 1, "identity needs model and memory_file"),
    ("Gate R: identity names the wrong memory file", "project",
     lambda p, f: ragent(f, "independent-critic").update(memory_file="notes.md"), 1,
     "memory_file library/agents/memory/independent-critic.md"),
    ("Gate R: no owner-approved style named", "project",
     lambda p, f: rcheck(f)["ui_reference"].pop("style"), 1, "ui_reference.style must name an owner-approved style"),
    ("Gate R: a style file that is not in the library", "project",
     lambda p, f: rcheck(f)["ui_reference"].update(style="library/references/styles/my-guess.md"), 1,
     "ui_reference.style must name an owner-approved style"),
    ("Gate R: interface direction does not cite the style", "project",
     lambda p, f: f.update({IFD: INTERFACE.replace("cinematic-house-style.md", "the preview")}), 1,
     "must cite the approved style cinematic-house-style.md"),
    ("memory: owner verdict after the newest memory lesson warns, does not fail", "project",
     lambda p, f: f.update({OW: f[OW] + "\n## 2099-01-01 10:00 — verdict\n\n> Approved, ship it.\n"}), 0,
     "WARN  owner verdict of 2099-01-01 has no agent-memory lesson"),
    ("Gate R plan: build without a readiness phase", "plan",
     lambda p, f: p.update(phases=[x for x in p["phases"] if x["id"] != "readiness"]), 1,
     "needs a director readiness phase"),
    ("Gate R plan: owner checkpoint between readiness and build", "plan",
     lambda p, f: insert_after(p, "readiness", owner_stop("stop-art")), 1, "needs a director readiness phase"),
    ("Gate R plan: owner sees a build before any critic", "plan",
     lambda p, f: insert_after(p, "build", owner_stop("stop-preview")), 1,
     "compares the build with the reference before the owner sees it"),
    ("Gate R plan: unknown work_type_row", "plan", lambda p, f: p.update(work_type_row="cinema"), 1,
     "is not a row"),
]


CASES = [
    ("plan: requested skill never scheduled", "plan",
     lambda p,f: p.update(requested_skills=["taste-skill"]), 1, "has no role default"),
    ("preflight: Codex bundled body", "preflight",
     lambda p,f: ragent(f,"design-director")["skills"][1].update(mechanism="codex-file"), 0, "PASS"),
    ("preflight: external plugin masquerading as bundled", "preflight",
     lambda p,f: ragent(f,"design-director")["skills"][0].update(mechanism="codex-file"), 1, "no bundled body"),
    ("story: unrelated output", "project", lambda p,f: rec(f,"story").update(outputs_shaped=["src/index.html"]), 1, "actual 02-story"),
    ("preflight: stale project decisions", "preflight",
     lambda p,f: p.update(brief_sha256="1"*64), 1, "stale project decisions"),
    ("preflight: complete evidence", "preflight", lambda p,f: None, 0, "PASS  Build prerequisites"),
    ("preflight: missing declared locale", "preflight", lambda p,f: p.update(locales=["az","en"]), 1, "locales must cover"),
    ("preflight: hidden service", "preflight", lambda p,f: p.update(service_ids=["selector","video"]), 1, "service_ids must cover"),
    ("story: no handoff phase", "plan", lambda p,f: p["phases"].remove(ph(p,"story")), 1, "schedule one director"),
    ("story: inputs skipped", "plan", lambda p,f: ph(p,"build")["inputs"].remove(STORY), 1, "needs .olympus/02-story"),
    ("story: missing", "project", lambda p,f: f.pop(STORY), 1, "story evidence missing"),
    ("story: scenery only", "project", lambda p,f: f[STORY]["services"][0].update(proof_type="background"), 1, "scenery alone"),
    ("story: writer handoff", "project", writing_case, 0, None),
    ("story: stale writing skill", "project", lambda p,f: writing_case(p,f,True), 1, "writing skill body hash"),
    ("story: unrelated change", "project", lambda p,f: f[STORY]["beats"][0].update(leads_to="Who?"), 1, "question does not follow"),
    ("story: empty outcome", "project", lambda p,f: f[STORY]["services"][0].update(result="TODO"), 1, "missing result"),
    ("story: repeat", "project", lambda p,f: f[STORY]["services"].append(f[STORY]["services"][0]), 1, "distinct observable"),
    ("story: missing locale", "project", lambda p,f: f[STORY]["locales"].append("az"), 1, "missing az"),
    ("story: no review", "project", lambda p,f: f.pop(".olympus/08-story-review.json"), 1, "story evidence missing"),
    ("story: comprehension failed", "project", lambda p,f: f[".olympus/08-story-review.json"].update(verdict="fail"), 1, "comprehension unresolved"),
    ("plan: collaborative run with owner checkpoints and quoted paid batches passes", "plan",
     lambda p, f: collaborative(p), 0, None),
    ("plan: paid batch without a quote and the owner's yes", "plan",
     lambda p, f: collaborative(p, paid_stop="files generated"), 1, "stops on a quote"),
    ("plan: owner checkpoints in an unattended run", "plan",
     lambda p, f: collaborative(p, unattended=True), 1, "has no owner checkpoints"),
    ("plan: full design plan passes", "plan", lambda p, f: None, 0, None),
    ("plan: abridged trail on a new site (D)", "plan", lambda p, f: p.update(trail="abridged"), 1, "abridged trail is only"),
    ("plan: abridged allowed for a repair of an approved design (D)", "plan",
     lambda p, f: p.update(trail="abridged", work_type="repair", ambition="standard",
                           abridged_basis={"approved_design": "site approved 2026-11-30", "change": "nav fix"}), 0, None),
    ("plan: no work_type (D)", "plan", lambda p, f: p.pop("work_type"), 1, "work_type is None"),
    ("plan: specialist without role_file (B)", "plan", lambda p, f: ph(p, "build").pop("role_file"), 1, "role_file must be"),
    ("plan: wrong skill_path (A)", "plan", lambda p, f: ph(p, "build").update(skill_path="/x/other/SKILL.md"), 1, "skill_path must end"),
    ("plan: reference named, no reference study (C)", "plan",
     lambda p, f: p.update(phases=[x for x in p["phases"] if x["id"] != "reference-study"]), 1, "01-reference-study.md"),
    ("plan: reference study after the build plan (C)", "plan",
     lambda p, f: p["phases"].insert(4, p["phases"].pop(1)), 1, "reference study must come before"),
    ("plan: no Gate E phase (E)", "plan",
     lambda p, f: p.update(phases=[x for x in p["phases"] if x["id"] != "visual-direction"]), 1, "no Gate E phase"),
    ("plan: no Gate G phase (G)", "plan",
     lambda p, f: p.update(phases=[x for x in p["phases"] if x["id"] != "impact-gate"]), 1, "no Gate G phase"),
    ("plan: Gate G does not open the reference first (H)", "plan",
     lambda p, f: ph(p, "impact-gate").update(inputs=[OW, REF]), 1, "looks at the reference first"),
    ("plan: critic without the owner's words (H)", "plan",
     lambda p, f: ph(p, "finish-review").update(inputs=[".olympus/07-mobile-probe.json", IG]), 1, "owner's words verbatim"),
    ("plan: critic framed by the concept (H)", "plan",
     lambda p, f: ph(p, "finish-review")["inputs"].append(".olympus/00-concept-seal.md"), 1, "not framed by the author's concept"),
    ("plan: publish before Gate G (J)", "plan",
     lambda p, f: p["phases"].insert(5, p["phases"].pop()), 1, "publication comes after Gate G"),
    ("plan: unattended publish without local-preview fallback (J)", "plan",
     lambda p, f: (p.update(unattended=True), ph(p, "publish").update(stop="published")), 1, "local preview"),
    ("plan: two deliverables on one page (K)", "plan",
     lambda p, f: p["deliverables"][1].update(route="/"), 1, "share a route"),
    ("project: complete design run passes", "project", lambda p, f: None, 0, None),
    ("project: no owner's words (I)", "project", lambda p, f: f.pop(OW), 1, "missing .olympus/00-owner-words.md"),
    ("project: owner asks for impressive work, plan says standard (D)", "project",
     lambda p, f: p.update(ambition="standard"), 1, "asks for impressive work"),
    ("project: no skills-applied.json (A)", "project",
     lambda p, f: f.pop(".olympus/skills-applied.json"), 1, "no .olympus/skills-applied.json"),
    ("project: skill only 'read', not loaded (A)", "project",
     lambda p, f: rec(f, "build").update(mechanism="read"), 1, "mechanism must be skill-tool or prompt-included"),
    ("project: sha256 is not the loaded body (A)", "project",
     lambda p, f: rec(f, "build").update(skill_sha256="0" * 64), 1, "skill_sha256 does not match"),
    ("project: fewer than three rules applied (A)", "project",
     lambda p, f: rec(f, "build").update(rules_applied=rec(f, "build")["rules_applied"][:2]), 1, "at least 3 concrete rules"),
    ("project: generic agent under a role label (B)", "project",
     lambda p, f: rec(f, "impact-gate").update(role_mechanism="general-purpose"), 1, "role_mechanism must be"),
    ("project: reference study missing after design started (C)", "project", lambda p, f: f.pop(REF), 1,
     "no .olympus/01-reference-study.md"),
    ("project: reference screenshot missing (C)", "project",
     lambda p, f: f.pop(".olympus/reference/ref-a--1440.png"), 1, "missing screenshot"),
    ("project: static stack against the owner's own project, no justification (C)", "project",
     lambda p, f: f.update({REF: REF_STUDY.replace("Chosen stack: Vite, React, TypeScript, GSAP, Lenis, three.js",
                                                   "Chosen stack: static HTML, vanilla JS").replace(
         "Reuses the reference setup: yes", "Reuses the reference setup: no")}), 1, "Justification against the reference"),
    ("project: build-plan section without Motion (F)", "project",
     lambda p, f: f.update({".olympus/06-build-plan.md": "\n".join(
         l for l in BUILD_PLAN.splitlines() if not l.startswith("- Motion:"))}), 1, "missing Motion"),
    ("project: build plan without asset-library table (F)", "project",
     lambda p, f: f.update({".olympus/06-build-plan.md": BUILD_PLAN.replace("## Asset libraries", "## Other")}), 1,
     "Asset libraries"),
    ("project: build ran without Gate E (E)", "project",
     lambda p, f: f.pop(".olympus/04-visual-direction.json"), 1, "no .olympus/04-visual-direction.json"),
    ("project: Gate E quote not in the owner's words (E)", "project",
     lambda p, f: f[".olympus/04-visual-direction.json"]["approval"].update(quote="looks fine"), 1, "verbatim in"),
    ("project: Gate E from a hand-coded sketch (E)", "project",
     lambda p, f: f[".olympus/04-visual-direction.json"].update(method="html-sketch"), 1, "method must be one of"),
    ("project: build complete without Gate G (G)", "project", lambda p, f: f.pop(IG), 1, "no .olympus/11-impact-gate.json"),
    ("project: Gate G axis under the floor, verdict still pass (G)", "project",
     lambda p, f: f[IG]["scores"]["motion"].update(build=4), 1, "verdict is 'pass' but"),
    ("project: Gate G trails the reference by more than 2 (G)", "project",
     lambda p, f: f[IG]["scores"]["craft"].update(build=7, reference=10), 1, "trails the reference"),
    ("project: Gate G page is only text and cards (G)", "project",
     lambda p, f: f[IG]["presence"][0].update(text_card_only=True), 1, "only text and cards"),
    ("project: Gate G no running animation (G)", "project",
     lambda p, f: f[IG]["presence"][0].update(animations_running=0), 1, "no running animation"),
    ("project: Gate G 3D planned but no canvas (G)", "project",
     lambda p, f: f[IG]["presence"][0].update(canvas_or_webgl=False), 1, "3D is planned"),
    ("project: Gate G planned asset library not in the build (G)", "project",
     lambda p, f: f.update({"package.json": '{"dependencies": {"three": "1"}}'}), 1, "planned asset library 'Lucide'"),
    ("project: finish review without the comparison (H)", "project",
     lambda p, f: f.update({".olympus/10-finish-review.md": "# 10\n\nScore 73/100.\n"}), 1, "Comparison with the reference"),
    ("project: published while Gate G fails (J)", "project",
     lambda p, f: f[IG].update(verdict="fail"), 1, "published, but Gate E is not approved or Gate G has not passed"),
    ("project: merge approval not quoted from the owner (K)", "project",
     lambda p, f: p.update(merge_approved_by_owner="merge them"), 1, "merge_approved_by_owner must quote"),
    ("project: reference study does not start from the library (C)", "project",
     lambda p, f: f.update({REF: REF_STUDY.replace("## From the reference library", "## Library")}), 1,
     "missing section '## From the reference library'"),
    ("project: default stack left without a written justification (defaults)", "project",
     lambda p, f: f.update({REF: REF_STUDY.replace("Keeps the default stack: yes", "Keeps the default stack: no")}), 1,
     "leaving the default stack"),
]


# reference library cases: run verify.check_references on a copy of library/references with one thing broken
def lib_mutations():
    def entry(idx, rid):
        return next(e for e in idx["entries"] if e["id"] == rid)
    return [
        ("library: the real reference library is valid", lambda d, idx: None, None),
        ("library: shots folder present, a screenshot is missing",
         lambda d, idx: os.remove(os.path.join(d, entry(idx, "monet-100")["screenshots"][0])),
         "does not exist under library/references/"),
        ("library: shots folder absent (fresh clone) is a warning, not a failure",
         lambda d, idx: shutil.rmtree(os.path.join(d, "shots")), "WARN:library/references/shots/ is absent"),
        ("library: a screenshot path outside shots/", lambda d, idx: entry(idx, "monument")["screenshots"].append("monument.webp"),
         "must live under shots/"),
        ("library: an entry cites an unknown technique", lambda d, idx: entry(idx, "monument")["techniques"].append("T99"),
         "technique 'T99'"),
        ("library: a gap is hidden (dashboard removed from gaps)", lambda d, idx: idx["gaps"].remove("dashboard"),
         "gaps must list exactly"),
        ("library: an invented entry fills a gap without screenshots", lambda d, idx: idx["entries"].append(
            {"id": "some-app", "name": "Some app", "kind": "external", "url": "https://example.org", "date_seen": "2026-12-11",
             "serves": ["app-ui"], "what_works": "x" * 50, "techniques": [], "stack_clues": "unknown stack",
             "do_not_copy": "everything about it, really", "screenshots": [], "entry": "entries/some-app.md"}), "no screenshots"),
        ("library: own work without a recorded approval", lambda d, idx: entry(idx, "visapanda-hero-preview").pop("approval"),
         "approval"),
        ("library: an entry without what-not-to-copy", lambda d, idx: entry(idx, "white-desert").update(do_not_copy=""),
         "do_not_copy"),
    ]


def mem_mutations():
    def mm(d, name):
        return os.path.join(d, "agents", "memory", name)

    def edit(path, old, new):
        t = open(path, encoding="utf-8").read()
        open(path, "w", encoding="utf-8").write(t.replace(old, new, 1))

    def smap(d, fn):
        p = os.path.join(d, "registry", "skill-map.json")
        m = json.load(open(p, encoding="utf-8"))
        fn(m)
        json.dump(m, open(p, "w", encoding="utf-8"))
    return [
        ("memory: the real agent memory and skill map are valid", lambda d: None, None),
        ("memory: a role file without a memory file", lambda d: os.remove(mm(d, "visual-analyst.md")),
         "library/agents/visual-analyst.md has no memory file"),
        ("memory: a memory file without lessons", lambda d: edit(mm(d, "design-engineer.md"), "## Lessons", "## Notes"),
         "section '## Lessons' is missing"),
        ("memory: an undated lesson", lambda d: edit(mm(d, "design-director.md"), "## Lessons\n\n",
                                                     "## Lessons\n\n- Always use more glass.\n"),
         "lesson without a date"),
        ("memory: a memory file for a role that does not exist", lambda d: open(mm(d, "ghost.md"), "w").write("x"),
         "memory/ghost.md has no role file"),
        ("skill map: a registry skill has no entry",
         lambda d: smap(d, lambda m: m.update(skills=[s for s in m["skills"] if s["skill"] != "gsap-core"])),
         "skill-map.json: no entry for gsap-core"),
        ("skill map: a plugin skill has no entry",
         lambda d: smap(d, lambda m: m.update(skills=[s for s in m["skills"] if s["skill"] != "design:design-critique"])),
         "skill-map.json: no entry for design:design-critique"),
        ("skill map: an unknown kind of design", lambda d: smap(d, lambda m: m["skills"][0]["good_for"].append("poster")),
         "unknown kind 'poster'"),
    ]


def run_mem_case(mutate):
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(VERIFY))
    import verify
    tmp = tempfile.mkdtemp(prefix="olympus-mem-")
    try:
        for sub in ("agents", "registry"):
            shutil.copytree(os.path.join(ROOT, "library", sub), os.path.join(tmp, sub))
        mutate(tmp)
        reg = json.load(open(os.path.join(tmp, "registry", "skills.registry.json"), encoding="utf-8"))
        verify.bad.clear()
        verify.check_memory_and_map(reg, lib=tmp, run_hook=False)
        return list(verify.bad)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_lib_case(mutate):
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(VERIFY))
    import verify
    tmp = tempfile.mkdtemp(prefix="olympus-refs-")
    try:
        d = os.path.join(tmp, "references")
        shutil.copytree(os.path.join(ROOT, "library", "references"), d)
        idx = json.load(open(os.path.join(d, "references.json"), encoding="utf-8"))
        mutate(d, idx)
        json.dump(idx, open(os.path.join(d, "references.json"), "w", encoding="utf-8"))
        verify.bad.clear(); verify.warn.clear()
        verify.check_references(d)
        return list(verify.bad), list(verify.warn)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_starter_case(mutate):
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(VERIFY))
    import verify
    tmp = tempfile.mkdtemp(prefix="olympus-starters-")
    try:
        d = os.path.join(tmp, "starters")
        shutil.copytree(os.path.join(ROOT, "library", "starters"), d,
                        ignore=shutil.ignore_patterns("node_modules", "dist", "*.woff2", "*.hdr"))
        mutate(os.path.join(d, "cinematic-site"))
        verify.bad.clear()
        verify.check_starters(d)
        return list(verify.bad)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_case(mode, mutate):
    plan, files = base_plan(), base_files()
    mutate(plan, files)
    tmp = tempfile.mkdtemp(prefix="olympus-selftest-")
    try:
        write(tmp, files, plan)
        target = ["--plan", os.path.join(tmp, ".olympus", "00-run-plan.md")] if mode == "plan" else ["--project", tmp]
        if mode == "preflight":
            sys.path.insert(0, os.path.dirname(VERIFY))
            import verify
            plan.setdefault("brief_sha256", verify.brief_id(tmp))
            write(tmp, {}, plan)
            target = ["--before-build", tmp]
            rp = os.path.join(tmp, RD)
            if os.path.isfile(rp):
                import time
                os.utime(rp, (time.time()+1,)*2)
        env = dict(os.environ, VERIFY_PLUGIN_ROOTS=os.path.join(tmp, "_plugins"))
        r = subprocess.run([sys.executable, VERIFY] + target, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=env)
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_wt_case(mutate):
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(VERIFY))
    import verify
    tmp = tempfile.mkdtemp(prefix="olympus-wt-")
    try:
        reg_dir = os.path.join(tmp, "registry")
        shutil.copytree(os.path.join(ROOT, "library", "registry"), reg_dir)
        wt = json.load(open(os.path.join(reg_dir, "work-types.json"), encoding="utf-8"))
        mutate(wt)
        json.dump(wt, open(os.path.join(reg_dir, "work-types.json"), "w", encoding="utf-8"))
        reg = json.load(open(os.path.join(reg_dir, "skills.registry.json"), encoding="utf-8"))
        saved, verify.REGISTRY = verify.REGISTRY, reg_dir
        try:
            verify.bad.clear()
            verify.check_work_types(reg, verify.check_references())
            return list(verify.bad)
        finally:
            verify.REGISTRY = saved
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    verbose = "-v" in argv
    failed = 0
    from concurrent.futures import ThreadPoolExecutor
    global CASES
    CASES = CASES + GATE_R_CASES
    with ThreadPoolExecutor(max_workers=8) as pool:       # each case is its own process and temp folder
        results = list(pool.map(lambda c: run_case(c[1], c[2]), CASES))
    for (name, mode, mutate, want, needle), (code, out) in zip(CASES, results):
        ok = code == want and (needle is None or needle in out)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} exit {code} (want {want})  {name}")
        if verbose or not ok:
            for line in out.strip().splitlines():
                if line.startswith("FAIL") or line.startswith("CLEAN") or not ok:
                    print("        " + line)
    libs = lib_mutations()
    for name, mutate, needle in libs:
        found, warned = run_lib_case(mutate)
        if needle and needle.startswith("WARN:"):          # expect no failure and this warning
            ok = not found and any(needle[5:] in w for w in warned)
        else:
            ok = (not found) if needle is None else any(needle in b for b in found)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {'clean' if not found else str(len(found)) + ' finding(s)'}  {name}")
        if verbose or not ok:
            for b in found:
                print("        FAIL  " + b)
    wts = [("work types: the real classification table is valid", lambda w: None, None),
           ("work types: a new library generation drops the writing default",
            lambda w: w["requests"][0]["default_skills"]["design-director"].remove("cinematic-copy-handoff"),
            "required route missing"),
           ("work types: a row names a skill that is not in the registry",
            lambda w: w["requests"][0]["skills"].append("no-such-skill"), "skill no-such-skill"),
           ("work types: a new site routed to the abridged trail",
            lambda w: w["requests"][0].update(trail="abridged"), "shorter trail"),
           ("work types: a row names an agent with no role file",
            lambda w: w["requests"][0]["agents"].append("generic-builder"), "agent generic-builder"),
           ("work types: a default skill is neither registered nor a declared plugin skill",
            lambda w: w["requests"][0]["default_skills"]["design-engineer"].append("made-up-skill"),
            "default skill made-up-skill"),
           ("work types: a default-stack package the starter does not install",
            lambda w: w["requests"][0]["default_stack"]["packages"].append("barba"), "default_stack package barba"),
           ("work types: a default stack pointing at a missing starter",
            lambda w: w["requests"][0]["default_stack"].update(starter="library/starters/nope"), "has no package.json")]
    for name, mutate, needle in wts:
        found = run_wt_case(mutate)
        ok = (not found) if needle is None else any(needle in b for b in found)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {'clean' if not found else str(len(found)) + ' finding(s)'}  {name}")
        if verbose or not ok:
            for b in found:
                print("        FAIL  " + b)
    starters = [("starters: the real starter kit is complete", lambda d: None, None),
                ("starters: node_modules left inside the library", lambda d: os.makedirs(os.path.join(d, "node_modules")),
                 "node_modules/ must not be inside"),
                ("starters: lockfile missing", lambda d: os.remove(os.path.join(d, "package-lock.json")),
                 "package-lock.json is missing")]
    for name, mutate, needle in starters:
        found = run_starter_case(mutate)
        ok = (not found) if needle is None else any(needle in b for b in found)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {'clean' if not found else str(len(found)) + ' finding(s)'}  {name}")
        if verbose or not ok:
            for b in found:
                print("        FAIL  " + b)
    mems = mem_mutations()
    for name, mutate, needle in mems:
        found = run_mem_case(mutate)
        ok = (not found) if needle is None else any(needle in b for b in found)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {'clean' if not found else str(len(found)) + ' finding(s)'}  {name}")
        if verbose or not ok:
            for b in found:
                print("        FAIL  " + b)
    hook = subprocess.run([sys.executable, os.path.join(ROOT, "library", "tools", "readiness_hook.py"), "--selftest"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = hook.returncode == 0
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} readiness hook: {hook.stdout.strip().splitlines()[-1] if hook.stdout.strip() else 'no output'}")
    if verbose or not ok:
        print("        " + (hook.stdout + hook.stderr).strip().replace("\n", "\n        "))
    total = len(CASES) + len(libs) + len(wts) + len(starters) + len(mems) + 1
    print(f"\n{total - failed}/{total} cases as expected")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
