#!/usr/bin/env python3
"""The single health check for Convenium.Design. stdlib only. Exit 0 = clean, 1 = problems.

    python library/tools/verify.py                    # library + system checks
    python library/tools/verify.py --project <path>   # a website project's six context files
    python library/tools/verify.py --routes <path>    # selected roles, skills and intended outputs
    python library/tools/verify.py --before-build <path>  # prerequisites, even before first code exists
    python library/tools/verify.py --story <path> [--finish]  # ordered proof and optional blind review
    python library/tools/verify.py --mobile <path>    # Gate M: phone evidence of a website project
    python library/tools/verify.py --plan <run plan>  # a 00-run-plan.md before the first spawn

Project checks (`--project`), when the project has `.olympus/` (run discipline, incident 2026-12-11,
`library/knowledge/00-rules/incident-2026-12-11-visapanda.md`):
  P1. `.olympus/00-owner-words.md` exists with verbatim owner quotes; `00-run-plan.md` exists and passes `--plan`
  P2. owner words that ask for impressive work force `ambition: high` in the plan
  P3. every completed phase that names a skill or runs a specialist has a `skills-applied.json` record
      (skill loaded by the host mechanism or pasted, sha256 of the body, >= 3 rules, role file used)
  P4. reference study (`01-reference-study.md` + screenshots + stack decision) for design work or declared references
  P5. `06-build-plan.md`: per-section Components / Data as UI / Motion / Imagery/3D/video / Colour field / Copy,
      and an asset-library table for design work
  P6. Gate E (`04-visual-direction.json`) before build; Gate G (`11-impact-gate.json`) after build, with floors,
      presence checks and the planned asset libraries found in the build
  P7. the finish review carries the comparison; publication needs E and G; merged deliverables need the owner's quote
  P8. Gate R (incident 2026-12-12): `03-readiness.json` dated before every completed build phase (agents, role files,
      skill sets with load proof, tool checks, UI reference and interface direction, owner acknowledgement); every
      default skill of the work-types row per role has a skills-applied record (plugin skills via the Skill tool);
      every completed build or preview has an independent-critic comparison (`08-critic-comparison.json`); Gate E
      pending blocks builds except owner-ordered previews (`preview_before_gate_e`)
  P9. each readiness agent entry carries its identity (model, memory file); the UI reference names an owner-approved
      style in `library/references/styles/` and the interface direction's Reference section cites it; a recorded
      owner verdict (`## <date> - verdict` in owner words) without a later agent-memory lesson is a warning

System checks added 2026-12-12: every role file has `library/agents/memory/<role>.md` with the six sections; every
registry and external plugin skill has an entry in `registry/skill-map.json` (SKILL-MAP.md is regenerated and
stale-checked by the project.py dry run); the readiness hook passes its own built-in cases (`readiness_hook.py`).

Library checks:
  1. every skill folder has SKILL.md whose frontmatter `name:` equals the folder name
  2. exactly one registry record per skill folder, and one folder per record
  3. phase, hosts and status are valid; `enabled` agrees with phase
  4. descriptions are real text (not empty, not a bare YAML `|` / `>` marker)
  5. routed skills carry a runtimePrompt
  6. library/agents files are slugs and map one-to-one onto crew.json members
  7. every agent `skills:` entry is a registry id or a declared external skill, and is
     projected for every host the agent runs on
  8. every slots.json / presets.json skill reference is a registry id
  9. defaultOn skills reach every host (claude + codex)
 10. no skill body cites a repo path that exists neither in the skill folder nor the repo

System checks (formerly scripts/validate-system.ps1):
 11. required files exist; templates/run.json parses
 12. every generated skill folder has SKILL.md with a matching name and a description
 13. registry <-> .claude/skills + extended/skills and .agents/skills parity; every agent in both host formats
 14. generated trees match a fresh projection (project.py all --dry-run plans 0 writes)
 15. line caps; CLAUDE.md shares no 16-word run with AGENTS.md; no TODO markers in
     system-authored files
 16. Shipyard: every family covers a real category, every registry skill resolves to an
     artifact, every artifacts.json override names a registry skill and contains its family
     name, and the knowledge base is fresh (its sourceHash equals the hash of the sources)
"""
import glob, hashlib, json, os, re, subprocess, sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import story_gate
LIB = os.path.dirname(TOOLS)
ROOT = os.path.dirname(LIB)
SKILLS = os.path.join(LIB, "skills")
REGISTRY = os.path.join(LIB, "registry")

VALID_PHASES = {"always", "diagnose", "direct", "prepare", "build", "verify", "unrouted"}
VALID_HOSTS = {"claude", "codex", "studio"}
VALID_STATUS = {"active", "stub", "manual"}
# v2 governance (owner, 2026-11-08): the agent set is no longer a fixed list. It is the set of
# agent files in library/agents/ (slug-named), and crew.json must map one-to-one onto it, so an agent
# added through the Shipyard Forge (or by hand) is governed by the same checks as the original eight.
AGENT_SLUG = re.compile(r"^[a-z][a-z0-9-]{1,47}$")


def library_agents():
    d = os.path.join(LIB, "agents")
    return {f[:-3] for f in os.listdir(d) if f.endswith(".md") and f != "README.md"}


REQUIRED_FILES = [
    "README.md", "START-HERE.md", "PROMPT.md", "CLAUDE.md", "USAGE.md", "AGENTS.md",
    "ARCHITECTURE.md", "ARCHITECTURE-ESSENTIALS.md", ".codex/config.toml",
    "config/MCP-SETUP.md", "templates/run.json", "templates/00-run-plan.md", "templates/07-qa.json",
    *[f"templates/{n}.md" for n in ("00-brief", "01-audit", "02-concepts", "03-critique",
                                    "04-decision", "05-asset-manifest", "06-build-plan",
                                    "07-qa", "08-metrics", "09-handoff", "10-finish-review",
                                    "DESIGN", "PRODUCT")],
    *[f"templates/project-context/{n}" for n in ("PRD.md", "ARCHITECTURE.md",
                                                 "ARCHITECTURE-ESSENTIALS.md", "AGENTS.md",
                                                 "CODEX.md", "PROGRESS-AND-DECISIONS.md")],
    "templates/BRAND.md", "library/schemas/brand-dna.schema.json",
    "library/schemas/taste-profile.schema.json",
    "library/README.md", "library/registry/skills.registry.json",
    "library/registry/ROUTING-DIGEST.md", "library/tools/project.py", "library/tools/verify.py",
    "library/registry/crew.json", "library/registry/workflows.json",
    "ship/index.html", "ship/style.css", "ship/ship.js", "ship/data/ship-data.js",
    "library/registry/artifacts.json",
    "library/gates/mobile/mobile_gate.py", "library/gates/mobile/probe.js",
    "templates/00-owner-words.md", "templates/01-reference-study.md",
    "library/schemas/skills-applied.schema.json", "library/schemas/visual-direction.schema.json",
    "library/schemas/impact-gate.schema.json",
    "library/gates/direction/README.md", "library/gates/impact/README.md", "library/gates/impact/probe.js",
    "library/gates/olympus/selftest.py",
    "library/knowledge/00-rules/incident-2026-12-11-visapanda.md",
    "library/references/README.md", "library/references/references.json", "library/references/techniques.md",
    "library/starters/cinematic-site/README.md",
    "library/schemas/references.schema.json", "library/registry/work-types.json", "library/registry/WORK-TYPES.md",
    "library/gates/readiness/README.md", "library/schemas/readiness.schema.json",
    "library/schemas/critic-comparison.schema.json", "templates/03-readiness.json",
    "templates/03-interface-direction.md", "templates/08-critic-comparison.json",
    "library/knowledge/00-rules/incident-2026-12-12-convenium-az-preview.md",
    "library/knowledge/00-rules/owner-binding-rules-2026-12-12.md",
    "library/tools/readiness_hook.py", "library/tools/init_project.py", "templates/claude-settings.json",
    "library/registry/skill-map.json", "library/registry/SKILL-MAP.md", "library/agents/memory/README.md",
    "library/references/styles/cinematic-house-style.md",
]
# shipyard/ was split into its own repo; its knowledge base is only required where the folder exists
if os.path.isdir(os.path.join(ROOT, "shipyard")):
    REQUIRED_FILES.append("shipyard/public/data/knowledge-base.json")
LINE_CAPS = {"library/registry/ROUTING-DIGEST.md": 200, "CLAUDE.md": 120, "PROMPT.md": 120}
PROJECT_CONTEXT = ["PRD.md", "ARCHITECTURE.md", "ARCHITECTURE-ESSENTIALS.md", "AGENTS.md",
                   "CODEX.md", "PROGRESS-AND-DECISIONS.md"]
# skipped by the TODO scan: vendored, generated, retired, or project material
TODO_SKIP = {".git", "node_modules", "third-party", "test_projects", "unused", ".olympus",
             ".claude", ".agents", ".codex", "knowledge", "skills", "dist", "test-results",
             "playwright-report"}
CITED_PATH = re.compile(r"`((?:library|templates|scripts|profiles|dashboard|config|"
                        r"references|\.claude/agents|\.claude/skills|\.agents/skills)/[^`\s]+)`")

bad = []
warn = []                                   # printed, never fail the run


def read(path):
    return open(path, encoding="utf-8", errors="replace").read()


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    return m.group(1) if m else None


def fm_field(fm, key):
    m = re.search(rf"^{key}:\s*(.+)$", fm or "", re.M)
    return m.group(1).strip().strip("\"'") if m else None


def inline_list(value):
    return [s.strip() for s in (value or "").strip("[]").split(",") if s.strip()]


# ------------------------------------------------------------------ library
def check_library():
    folders = {}  # id -> [categories]
    for cat in sorted(os.listdir(SKILLS)):
        catdir = os.path.join(SKILLS, cat)
        if not os.path.isdir(catdir):
            continue
        for sid in sorted(os.listdir(catdir)):
            sdir = os.path.join(catdir, sid)
            if not os.path.isdir(sdir):
                continue
            folders.setdefault(sid, []).append(cat)
            p = os.path.join(sdir, "SKILL.md")
            if not os.path.isfile(p):
                bad.append(f"{cat}/{sid}: no SKILL.md")
                continue
            body = read(p)
            if fm_field(frontmatter(body), "name") != sid:
                bad.append(f"{cat}/{sid}: frontmatter name != folder")
            for m in CITED_PATH.finditer(body):
                ref = m.group(1).rstrip(".,;:)")
                if any(c in ref for c in "<>*{}$"):
                    continue
                if not (os.path.exists(os.path.join(sdir, ref)) or os.path.exists(os.path.join(ROOT, ref))):
                    bad.append(f"{sid}: SKILL.md cites missing path {ref}")
    for sid, cats in folders.items():
        if len(cats) > 1:
            bad.append(f"{sid}: exists in multiple categories {cats}")

    reg = json.load(open(os.path.join(REGISTRY, "skills.registry.json"), encoding="utf-8"))
    by_id = {r["id"]: r for r in reg}
    if len(by_id) != len(reg):
        bad.append("duplicate id in skills.registry.json")
    for r in reg:
        sid = r["id"]
        if sid not in folders:
            bad.append(f"registry record {sid} has no skill folder")
        if r["phase"] not in VALID_PHASES:
            bad.append(f"{sid}: invalid phase {r['phase']!r}")
        desc = str(r.get("description", "")).strip()
        if desc in ("", "|", ">", "|-", ">-") or len(desc) < 12:
            bad.append(f"{sid}: description is empty or a bare YAML marker ({desc!r})")
        hosts = r.get("hosts") or []
        if not hosts or not set(hosts) <= VALID_HOSTS:
            bad.append(f"{sid}: invalid hosts {hosts!r}")
        if r.get("status") not in VALID_STATUS:
            bad.append(f"{sid}: invalid status {r.get('status')!r}")
        if "enabled" not in r:
            bad.append(f"{sid}: missing `enabled`")
        elif bool(r["enabled"]) != (r["phase"] != "unrouted"):
            bad.append(f"{sid}: enabled={r['enabled']} disagrees with phase={r['phase']}")
        if r["phase"] != "unrouted" and not str(r.get("runtimePrompt", "")).strip():
            bad.append(f"{sid}: routed ({r['phase']}) but empty runtimePrompt")
        if r.get("defaultOn") and not {"claude", "codex"} <= set(hosts):
            bad.append(f"{sid}: defaultOn but not projected to both claude and codex")
    for sid in folders:
        if sid not in by_id:
            bad.append(f"skill folder {sid} has no registry record")

    ext = {}
    ext_path = os.path.join(REGISTRY, "external-skills.json")
    if os.path.isfile(ext_path):
        ext = json.load(open(ext_path, encoding="utf-8"))
    external = set(ext.get("plugin", [])) | set(ext.get("builtin", []))

    agents_dir = os.path.join(LIB, "agents")
    present = library_agents()
    for a in sorted(present):
        if not AGENT_SLUG.match(a):
            bad.append(f"agent file name is not a slug (a-z, 0-9, -): {a}.md")
    for a in sorted(present):
        fm = frontmatter(read(os.path.join(agents_dir, f"{a}.md")))
        if fm_field(fm, "name") != a:
            bad.append(f"agent {a}: frontmatter name mismatch")
        if fm_field(fm, "model") not in (None, "", "opus", "sonnet", "haiku", "inherit"):
            bad.append(f"agent {a}: model must be a tier alias (opus|sonnet|haiku|inherit), got {fm_field(fm, 'model')!r}")
        for sk in inline_list(fm_field(fm, "routes")):
            if sk in external:
                continue
            r = by_id.get(sk)
            if not r:
                bad.append(f"agent {a}: skill {sk} is neither registered nor a declared external skill")
            elif not {"claude", "codex"} <= set(r["hosts"]) or r["status"] == "stub":
                bad.append(f"agent {a}: skill {sk} is not projected to both claude and codex")

    slots = json.load(open(os.path.join(REGISTRY, "slots.json"), encoding="utf-8"))
    for slot in slots.get("slots", []):
        for c in [slot.get("default")] + [c["skill"] for c in slot.get("candidates", [])]:
            if c and c not in by_id:
                bad.append(f"slots.json {slot['id']}: skill {c} not in registry")
    for p in json.load(open(os.path.join(REGISTRY, "presets.json"), encoding="utf-8")):
        for sk in p["skills"]:
            if sk not in by_id:
                bad.append(f"presets.json {p['id']}: skill {sk} not in registry")

    # the console's authored data: one crew member per agent, ships with valid phases
    crew = json.load(open(os.path.join(REGISTRY, "crew.json"), encoding="utf-8")).get("crew", [])
    crew_ids = {m["id"] for m in crew}
    crew_agents = [m["role"]["agent"] for m in crew]
    for a in sorted(set(crew_agents) - present):
        bad.append(f"crew.json: crew member for agent {a!r} has no library/agents/{a}.md")
    for a in sorted(present - set(crew_agents)):
        bad.append(f"crew.json: agent {a} has no crew member (every agent file needs exactly one)")
    for a in sorted({x for x in crew_agents if crew_agents.count(x) > 1}):
        bad.append(f"crew.json: agent {a} has more than one crew member")
    if len({m["station"] for m in crew}) != len(crew):
        bad.append("crew.json: stations must be unique")
    for m in crew:
        if not re.match(r"^#[0-9A-Fa-f]{6}$", m.get("pigment", "")):
            bad.append(f"crew.json {m['id']}: pigment is not a hex colour")
        for r in m.get("related", []):
            if r not in crew_ids:
                bad.append(f"crew.json {m['id']}: related id {r} does not exist")
    wf = json.load(open(os.path.join(REGISTRY, "workflows.json"), encoding="utf-8"))
    ship_ids = {s["id"] for s in wf.get("ships", [])}
    if wf.get("default") not in ship_ids:
        bad.append(f"workflows.json: default ship {wf.get('default')!r} does not exist")
    for s in wf.get("ships", []):
        for sk in s.get("skills", []):
            if sk not in by_id:
                bad.append(f"workflows.json {s['id']}: skill {sk} not in registry")
        for st in s.get("stages", []):
            if "gate" in st:
                continue
            if st.get("phase") not in VALID_PHASES:
                bad.append(f"workflows.json {s['id']}/{st.get('id')}: invalid phase {st.get('phase')!r}")
            for c in st.get("crew", []):
                if c not in crew_ids:
                    bad.append(f"workflows.json {s['id']}/{st.get('id')}: crew id {c} not in crew.json")
    return folders, reg


# ------------------------------------------------------------------- system
def check_system(reg):
    for rel in REQUIRED_FILES:
        if not os.path.isfile(os.path.join(ROOT, rel)):
            bad.append(f"missing required file: {rel}")
    try:
        json.load(open(os.path.join(ROOT, "templates", "run.json"), encoding="utf-8"))
    except Exception as e:  # noqa: BLE001 - report any parse failure
        bad.append(f"templates/run.json is invalid JSON: {e}")

    import project  # the Claude tiers (core / extended / plugin-sourced) are defined once, in project.py
    have = {}
    trees = (("claude", ".claude/skills"), ("claude", "extended/skills"), ("codex", ".agents/skills"))
    for host, rel in trees:
        d = os.path.join(ROOT, rel)
        found = {n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))} if os.path.isdir(d) else set()
        have[host] = have.get(host, set()) | found
        for n in sorted(found):
            p = os.path.join(d, n, "SKILL.md")
            if not os.path.isfile(p):
                bad.append(f"{rel}/{n}: no SKILL.md")
                continue
            fm = frontmatter(read(p))
            if fm is None or fm_field(fm, "name") != n:
                bad.append(f"{rel}/{n}: frontmatter missing or name mismatch")
            elif not re.search(r"^description:\s*\S", fm, re.M):
                bad.append(f"{rel}/{n}: missing description")
            elif host == "claude" and not re.search(r"^description:\s*[\"']?Use when ", fm, re.M):
                bad.append(f"{rel}/{n}: description does not start with 'Use when'")
    ids = {r["id"] for r in reg}
    for r in reg:
        if r["status"] == "stub" or not r["enabled"]:
            continue
        for host, rel in (("claude", ".claude/skills or extended/skills"), ("codex", ".agents/skills")):
            if host == "claude" and r["id"] in project.PLUGIN_SOURCED:
                continue  # its one source is the installed plugin of the same name
            if host in r["hosts"] and r["id"] not in have[host]:
                bad.append(f"registry id {r['id']} ({host} host) has no {rel} folder")
    for host, rel in (("claude", ".claude/skills or extended/skills"), ("codex", ".agents/skills")):
        for n in sorted(have[host] - ids):
            bad.append(f"{rel}/{n} has no registry record")
    core = [n for n in os.listdir(os.path.join(ROOT, ".claude", "skills"))
            if os.path.isdir(os.path.join(ROOT, ".claude", "skills", n))]
    if len(core) > project.CORE_SKILL_LIMIT:
        bad.append(f"core plugin has {len(core)} skills (limit {project.CORE_SKILL_LIMIT})")

    for f in os.listdir(os.path.join(LIB, "agents")):
        if not f.endswith(".md") or f == "README.md":
            continue
        n = f[:-3]
        if not any(os.path.isfile(os.path.join(ROOT, t, "agents", f)) for t in (".claude", "extended")):
            bad.append(f"agent {n} missing .claude/agents/{f} and extended/agents/{f}")
        toml = os.path.join(ROOT, ".codex", "agents", f"{n}.toml")
        if not os.path.isfile(toml):
            bad.append(f"agent {n} missing .codex/agents/{n}.toml")
        else:
            t = read(toml)
            for key in ("name", "description", "developer_instructions"):
                if not re.search(rf"^{key}\s*=", t, re.M):
                    bad.append(f".codex/agents/{n}.toml is missing {key}")

    dry = subprocess.run([sys.executable, os.path.join(TOOLS, "project.py"), "all", "--dry-run"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = dry.stdout + dry.stderr
    if dry.returncode != 0 or "HALT" in out:
        bad.append("project.py all --dry-run did not report OK:\n" + out)
    if "1 write (ship console data)" in out:
        bad.append("ship/data/ship-data.js is stale — run `python library/tools/project.py ship`")
    pending = sum(int(n) for n in re.findall(r"(\d+) write", out))
    if pending:
        bad.append(f"generated trees are stale: project.py all --dry-run plans {pending} write(s); "
                   "run `python library/tools/project.py all` and commit")

    # plugin manifest: every component path exists inside the repo (claude plugin validate
    # is the authoritative check; this catches the drift project.py cannot see)
    for proot in (ROOT, os.path.join(ROOT, "extended")):
        pj = os.path.join(proot, ".claude-plugin", "plugin.json")
        if not os.path.isfile(pj):
            bad.append(f"missing {os.path.relpath(pj, ROOT)} (run `python library/tools/project.py plugin`)")
            continue
        manifest = json.load(open(pj, encoding="utf-8"))
        paths = [manifest.get("skills", "")] + list(manifest.get("agents", []))
        for rel in filter(None, paths):
            if not rel.startswith("./") or not os.path.exists(os.path.join(proot, rel)):
                bad.append(f"{os.path.relpath(pj, ROOT)} path {rel!r} must start with ./ and exist")

    for rel, cap in LINE_CAPS.items():
        p = os.path.join(ROOT, rel)
        if os.path.isfile(p):
            n = len(read(p).splitlines())
            if n > cap:
                bad.append(f"{rel} is {n} lines (cap {cap})")

    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-zA-Z0-9 ]", " ", t)).lower().strip()
    agents_words = norm(read(os.path.join(ROOT, "AGENTS.md")))
    for line in read(os.path.join(ROOT, "CLAUDE.md")).splitlines():
        w = norm(line).split()
        for i in range(len(w) - 15):
            window = " ".join(w[i:i + 16])
            if window in agents_words:
                bad.append(f"CLAUDE.md shares a 16-word run with AGENTS.md: '{window}'")
                break

    markers = ("[" + "TODO", "TODO" + ":")
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in TODO_SKIP]
        for fn in fns:
            if not fn.endswith((".md", ".py", ".ps1", ".json", ".toml", ".mjs", ".js")):
                continue
            p = os.path.join(dp, fn)
            if any(m in read(p) for m in markers):
                bad.append(f"unresolved TODO marker in {os.path.relpath(p, ROOT)}")


def check_references(refdir=None):
    """library/references/references.json: valid index, cited techniques exist, every screenshot and entry file
    exists, and `gaps` lists exactly the work types no entry serves (so a missing kind of reference stays visible)."""
    refdir = refdir or os.path.join(LIB, "references")
    p = os.path.join(refdir, "references.json")
    if not os.path.isfile(p):
        bad.append("library/references/references.json is missing"); return None
    idx = _load_json(p, "library/references/references.json")
    if not isinstance(idx, dict) or idx.get("schema") != "convenium.references/1" or not isinstance(idx.get("entries"), list):
        bad.append("references.json: schema must be convenium.references/1 with an entries list"); return None
    types = idx.get("work_types") if isinstance(idx.get("work_types"), list) else []
    tp = os.path.join(refdir, "techniques.md")
    techs = set(re.findall(r"^## (T\d{2})\b", read(tp), re.M)) if os.path.isfile(tp) else set()
    if not techs:
        bad.append("library/references/techniques.md has no '## Tnn' techniques")
    seen, served = set(), set()
    # library/references/shots/ is kept out of git (screenshots of other companies' sites stay on this machine).
    # Absent folder (fresh clone): one warning. Folder present: every listed screenshot must exist.
    shots_dir = os.path.join(refdir, "shots")
    shots_local = os.path.isdir(shots_dir)
    if not shots_local:
        warn.append("library/references/shots/ is absent (fresh clone; screenshots are local only): "
                    "screenshot files not checked")
    for e in idx["entries"]:
        if not isinstance(e, dict):
            bad.append("references.json: an entry is not an object"); continue
        rid = str(e.get("id", ""))
        if not SLUG.match(rid) or rid in seen:
            bad.append(f"references.json: entry id {rid!r} is not a unique slug"); continue
        seen.add(rid)
        for k, n in (("name", 3), ("what_works", 40), ("stack_clues", 10), ("do_not_copy", 20)):
            if len(str(e.get(k) or "").strip()) < n:
                bad.append(f"references {rid}: {k} is missing or too short")
        if e.get("kind") not in ("external", "own-work"):
            bad.append(f"references {rid}: kind must be external or own-work")
        if e.get("kind") == "own-work" and len(str(e.get("approval") or "").strip()) < 12:
            bad.append(f"references {rid}: own work needs the owner's approval recorded in `approval`")
        if not (e.get("url") or e.get("local_path")):
            bad.append(f"references {rid}: needs a url (or a local_path for unpublished own work)")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("date_seen", ""))):
            bad.append(f"references {rid}: date_seen must be YYYY-MM-DD")
        sv = e.get("serves") if isinstance(e.get("serves"), list) else []
        if not sv or any(t not in types for t in sv):
            bad.append(f"references {rid}: serves {sv!r} must be work types listed in work_types")
        served |= set(sv)
        for t in e.get("techniques") or []:
            if t not in techs:
                bad.append(f"references {rid}: technique {t!r} is not in techniques.md")
        shots = e.get("screenshots") if isinstance(e.get("screenshots"), list) else []
        if not shots:
            bad.append(f"references {rid}: no screenshots")
        for s_ in shots:
            if not str(s_).lower().endswith(IMAGE_EXT):
                bad.append(f"references {rid}: screenshot {s_} is not an image path")
            elif not str(s_).startswith("shots/"):
                bad.append(f"references {rid}: screenshot {s_} must live under shots/")
            elif shots_local and not os.path.isfile(os.path.join(refdir, str(s_))):
                bad.append(f"references {rid}: screenshot {s_} does not exist under library/references/")
        if e.get("interface_reference") is True and len(str(e.get("interface_notes") or "").strip()) < 40:
            bad.append(f"references {rid}: an interface reference describes its interface in interface_notes")
        if not os.path.isfile(os.path.join(refdir, str(e.get("entry", "")))):
            bad.append(f"references {rid}: entry page {e.get('entry')!r} does not exist")
    want = sorted(set(types) - served)
    if sorted(idx.get("gaps") or []) != want:
        bad.append(f"references.json: gaps must list exactly the work types with no entry: {want}")
    return set(types)


STARTER_FILES = ["README.md", "package.json", "package-lock.json", "index.html", "vite.config.ts", "tsconfig.json",
                 "src/main.tsx"]


def check_starters(sdir=None):
    """library/starters/<name>/: a starter kit is complete source that builds, with no installed or built output."""
    sdir = sdir or os.path.join(LIB, "starters")
    names = sorted(n for n in os.listdir(sdir) if os.path.isdir(os.path.join(sdir, n))) if os.path.isdir(sdir) else []
    if not names:
        bad.append("library/starters/ holds no starter kit"); return
    for n in names:
        for f in STARTER_FILES:
            if not os.path.isfile(os.path.join(sdir, n, f)):
                bad.append(f"library/starters/{n}: {f} is missing")
        for junk in ("node_modules", "dist"):
            if os.path.isdir(os.path.join(sdir, n, junk)):
                bad.append(f"library/starters/{n}: {junk}/ must not be inside the library (build in a copy)")
        pj = os.path.join(sdir, n, "package.json")
        if os.path.isfile(pj):
            pk = _load_json(pj, f"library/starters/{n}/package.json") or {}
            if "build" not in (pk.get("scripts") or {}):
                bad.append(f"library/starters/{n}: package.json has no build script")


def check_work_types(reg, ref_types):
    """library/registry/work-types.json: the classify-the-request table names real work types, trails, ships,
    agents, skills and reference types."""
    p = os.path.join(REGISTRY, "work-types.json")
    wt = _load_json(p, "library/registry/work-types.json") if os.path.isfile(p) else None
    if not isinstance(wt, dict) or not isinstance(wt.get("requests"), list):
        bad.append("library/registry/work-types.json must hold a requests list"); return
    ids = {r["id"] for r in reg}
    ships = {s["id"] for s in json.load(open(os.path.join(REGISTRY, "workflows.json"), encoding="utf-8")).get("ships", [])}
    agents, seen = library_agents(), set()
    ext = json.load(open(os.path.join(REGISTRY, "external-skills.json"), encoding="utf-8"))
    external = set(ext.get("plugin", [])) | set(ext.get("builtin", []))
    for r in wt["requests"]:
        rid = r.get("id")
        if rid in seen:
            bad.append(f"work-types.json: duplicate request id {rid}")
        seen.add(rid)
        if r.get("work_type") not in WORK_TYPES:
            bad.append(f"work-types.json {rid}: work_type {r.get('work_type')!r} is not one verify.py accepts")
        if r.get("trail") not in ("full", "abridged", "fleet"):
            bad.append(f"work-types.json {rid}: trail {r.get('trail')!r}")
        elif r.get("trail") != "full" and (r.get("work_type") not in SMALL_WORK or r.get("ambition") == "high"):
            bad.append(f"work-types.json {rid}: only a scoped-change or repair may use a shorter trail")
        if r.get("ship") not in ships:
            bad.append(f"work-types.json {rid}: ship {r.get('ship')!r} is not in workflows.json")
        for a in r.get("agents") or []:
            if a not in agents and not os.path.isfile(os.path.join(LIB, "agents", "verbatim", a + ".md")):
                bad.append(f"work-types.json {rid}: agent {a} has no library/agents file")
        for sk in r.get("skills") or []:
            if sk not in ids:
                bad.append(f"work-types.json {rid}: skill {sk} is not in the registry")
        ds = r.get("default_skills")
        if rid == "cinematic-site":
            routed = {s["id"] for s in reg if s.get("enabled") and s.get("phase") != "unrouted"}
            for role, sk in (("design-director", story_gate.SKILL),
                             ("design-engineer", "cinematic-scroll-storytelling")):
                if (sk not in routed or sk not in (r.get("skills") or []) or not isinstance(ds, dict)
                        or sk not in (ds.get(role) or [])):
                    bad.append(f"cinematic-site: required route missing for {role} / {sk}")
        if r.get("default_stack") is not None or ds is not None:
            st = r.get("default_stack")
            if not isinstance(st, dict) or not isinstance(st.get("packages"), list) or len(st["packages"]) < 3:
                bad.append(f"work-types.json {rid}: default_stack needs a packages list")
            elif st.get("starter"):
                pj = os.path.join(ROOT, st["starter"], "package.json")
                if not os.path.isfile(pj):
                    bad.append(f"work-types.json {rid}: starter {st['starter']} has no package.json")
                else:
                    pk = _load_json(pj, st["starter"] + "/package.json") or {}
                    deps = set(pk.get("dependencies") or {}) | set(pk.get("devDependencies") or {})
                    for d in st["packages"]:
                        if d not in deps:
                            bad.append(f"work-types.json {rid}: default_stack package {d} is not in "
                                       f"{st['starter']}/package.json")
            if not isinstance(ds, dict) or not ds:
                bad.append(f"work-types.json {rid}: default_skills must map roles to skills")
            else:
                for role, sks in ds.items():
                    if role != "design-director" and role not in agents:
                        bad.append(f"work-types.json {rid}: default_skills role {role} has no library/agents file")
                    for sk in sks or []:
                        if sk not in ids and sk not in external:
                            bad.append(f"work-types.json {rid}: default skill {sk} is neither in the registry "
                                       "nor declared in external-skills.json")
        for t in r.get("reference_types") or []:
            if ref_types is not None and t not in ref_types:
                bad.append(f"work-types.json {rid}: reference type {t} is not a work type in references.json")
        if r.get("coverage") not in ("end-to-end", "partial", "gap") or not str(r.get("gaps") or "").strip():
            bad.append(f"work-types.json {rid}: coverage must be end-to-end, partial or gap, with gaps stated")


def check_shipyard(reg):
    """The artifact contract: every skill has an artifact, and the generated KB is not stale."""
    p = os.path.join(REGISTRY, "artifacts.json")
    if not os.path.isfile(p):
        return                                  # named by the required-files check
    arts = json.load(open(p, encoding="utf-8"))
    families = {f["category"]: f for f in arts.get("families", [])}
    by_id = {r["id"]: r for r in reg}
    real = {r["category"] for r in reg}
    for cat in sorted(set(families) - real):
        bad.append(f"artifacts.json: family category {cat} has no registry skill")
    for r in reg:
        if r["category"] not in families:
            bad.append(f"artifacts.json: skill {r['id']} does not resolve to an artifact "
                       f"(no family for category {r['category']})")
    for sid, over in arts.get("overrides", {}).items():
        r = by_id.get(sid)
        if not r:
            bad.append(f"artifacts.json: override {sid} names no registry skill")
        elif r["category"] in families and families[r["category"]]["name"] not in over.get("name", ""):
            bad.append(f"artifacts.json: override {sid} name {over.get('name')!r} "
                       f"does not contain its family {families[r['category']]['name']!r}")
    kb_path = os.path.join(ROOT, "shipyard", "public", "data", "knowledge-base.json")
    if not os.path.isfile(kb_path):
        return                                  # named by the required-files check
    kb = json.load(open(kb_path, encoding="utf-8"))
    sys.dont_write_bytecode = True
    sys.path.insert(0, TOOLS)
    import project                              # the one definition of the source hash
    if kb.get("sourceHash") != project.shipyard_source_hash():
        bad.append("shipyard knowledge base is stale — run `python library/tools/project.py shipyard`")
    missing = sorted(set(by_id) - {s["id"] for s in kb.get("skills", []) if s.get("artifact")})
    if missing:
        bad.append(f"shipyard knowledge base: {len(missing)} skill(s) without an artifact: {', '.join(missing[:8])}")


# ------------------------------------------------------------------ project
def check_project(path):
    path = os.path.abspath(path)
    for name in PROJECT_CONTEXT:
        p = os.path.join(path, name)
        if not os.path.isfile(p):
            bad.append(f"missing project context file: {name}")
        elif not read(p).strip():
            bad.append(f"empty project context file: {name}")
    router = os.path.join(path, "CODEX.md")
    if os.path.isfile(router) and len(read(router).splitlines()) > 120:
        bad.append("CODEX.md is over 120 lines; keep the router short")
    return path


def check_plan(path):
    """`00-run-plan.md`: the fenced json block must name only agents that have a library/agents file (or 'director'), one registered
    skill (or null) per phase, an output and a stop condition. This is what makes the
    activation protocol in AGENTS.md checkable instead of prose."""
    txt = read(path)
    m = re.search(r"```json\s*\n(.*?)\n```", txt, re.S)
    if not m:
        bad.append(f"{path}: no fenced json block"); return None
    try:
        plan = json.loads(m.group(1))
    except ValueError as e:
        bad.append(f"{path}: json block does not parse ({e})"); return None
    if not isinstance(plan, dict) or not isinstance(plan.get("phases", []), list):
        bad.append(f"{path}: the json block must be an object whose phases is a list"); return None
    by_id = {r["id"] for r in json.load(open(os.path.join(REGISTRY, "skills.registry.json"), encoding="utf-8"))}
    seen = set()
    for ph in plan.get("phases", []):
        if not isinstance(ph, dict):
            bad.append(f"{path}: a phase is not an object"); continue
        pid = ph.get("id", "?")
        if pid in seen:
            bad.append(f"plan {pid}: duplicate phase id")
        seen.add(pid)
        agent = ph.get("agent")
        if agent not in library_agents() and agent != "director":
            bad.append(f"plan {pid}: agent {agent!r} has no library/agents file (or use 'director')")
        sk = ph.get("skill")
        if isinstance(sk, list):
            bad.append(f"plan {pid}: one skill per phase, got a list")
        elif sk is not None and sk not in by_id:
            bad.append(f"plan {pid}: skill {sk!r} not in registry")
        if not ph.get("outputs"):
            bad.append(f"plan {pid}: no outputs")
        if not ph.get("stop"):
            bad.append(f"plan {pid}: no stop condition")
        if agent == "director" and ph.get("parallel"):
            bad.append(f"plan {pid}: the director never runs in parallel")
    # Gate M (phone evidence): inserted by scripts/upgrade/apply_wiring.py; rule in library/gates/mobile/README.md
    _ph = [p for p in (plan.get("phases") or []) if isinstance(p, dict)]
    _outs = lambda p: [str(o) for o in p.get("outputs")] if isinstance(p.get("outputs"), list) else []
    _probe = [i for i, p in enumerate(_ph) if any(o.endswith("07-mobile-probe.json") for o in _outs(p))]
    _builds = any(p.get("agent") == "design-engineer" for p in _ph)
    _code = any(re.search(r"(^|/)src/|\.(html|css|jsx?|tsx?|vue|svelte|astro)$", o) for p in _ph for o in _outs(p))
    _flag = plan.get("mobile_gate")
    if _flag not in (None, "not-applicable: concept-only"):
        bad.append(f"{path}: mobile_gate is {_flag!r}; the only accepted value is 'not-applicable: concept-only'")
    if _ph and not _probe and not (_flag == "not-applicable: concept-only" and not _builds and not _code):
        bad.append(f"{path}: no phase outputs .olympus/07-mobile-probe.json (Gate M applies to every trail; "
                   "a plan with no build may set mobile_gate to 'not-applicable: concept-only')")
    if _probe and "mobile_gate" not in str(_ph[_probe[0]].get("stop") or "").lower():
        bad.append(f"plan {_ph[_probe[0]].get('id', '?')}: the stop of the Gate M phase must say mobile_gate.py exits 0")
    _critics = [i for i, p in enumerate(_ph) if _probe and i > _probe[0] and p.get("agent") == "independent-critic"]
    if _probe and _builds and not _critics:
        bad.append(f"{path}: no independent-critic phase after the Gate M phase (the finish review reads the phone evidence)")
    for _i in _critics:
        if any(o.endswith("11-impact-gate.json") for o in _outs(_ph[_i])):
            continue                            # Gate G opens the reference first (rule H), not the phone shots
        _in = _ph[_i].get("inputs")
        if "07-mobile-probe.json" not in (str(_in[0]) if isinstance(_in, list) and _in else ""):
            bad.append(f"plan {_ph[_i].get('id', '?')}: the reviewer opens phone evidence first; its inputs must be a list "
                       "whose first entry is .olympus/07-mobile-probe.json")
    if not plan.get("phases"):
        bad.append(f"{path}: no phases")
    check_plan_discipline(plan, path)
    requested = plan.get("requested_skills", [])
    if not isinstance(requested, list) or not all(isinstance(s, str) for s in requested):
        bad.append("requested_skills must list skill IDs")
    elif requested and not bad:
        selected = {sk for _, sk, _ in routed_skills(plan)}
        for sk in sorted(set(requested) - selected):
            bad.append(f"requested skill {sk} has no role default or phase in this run")
    bad.extend("Story: " + error for error in story_gate.phase_errors(plan))
    return plan


# ------------------------------------------------------- run discipline
# Each rule below closes a root cause of the VisaPanda run (11 Dec 2026): every proxy gate passed on a page
# the owner rated 0/10. The record: library/knowledge/00-rules/incident-2026-12-11-visapanda.md.
WORK_TYPES = {"new-brand", "new-site", "new-page", "redesign", "new-app", "dashboard", "video",
              "scoped-change", "repair", "concept-only"}
DESIGN_WORK = {"new-brand", "new-site", "new-page", "redesign", "new-app", "dashboard"}
SMALL_WORK = {"scoped-change", "repair"}
AMBITION_WORDS = re.compile(r"impress|\bwow\b|premium|award|awwwards|high[- ]end|stunning|world[- ]class|"
                            r"best[- ]in[- ]class|впечатл|\bвау\b|преми|beeindruck", re.I)
CONCEPT_INPUT = re.compile(r"(^|/)(00-concept[^/]*|02-concepts\.md)$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,47}$")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")
IMPACT_AXES = ("first_viewport_impact", "colour_contrast_depth", "motion", "ui_richness",
               "signature_element", "craft")
IMPACT_FLOOR, IMPACT_PARITY, IMPACT_MEAN, MIN_COMPONENT_TYPES = 6, 2, 7, 6
BUILD_PLAN_FIELDS = ("Components", "Data as UI", "Motion", "Imagery/3D/video", "Colour field", "Copy")
REF_HEADINGS = ("From the reference library", "References", "Screenshots", "Stack and dependencies", "Components", "Motion",
                "3D and signature elements", "Data displays", "Stack decision")
BOARD_METHODS = {"generated-board", "design-tool-comp", "photographic-moodboard"}


def _paths(p, key):
    v = p.get(key)
    return [str(o).replace("\\", "/").rstrip("/") for o in v] if isinstance(v, list) else []


def _has_out(p, suffix):
    return any(o.endswith(suffix) for o in _paths(p, "outputs"))


def _is_design_work(plan):
    return plan.get("work_type") in DESIGN_WORK or plan.get("ambition") == "high"


def _is_publish(p):
    return p.get("publish") is True or bool(re.search(r"publish|deploy", str(p.get("id", "")), re.I))


def _norm(t):
    return re.sub(r"\s+", " ", str(t)).strip().lower()


def check_plan_discipline(plan, path):
    """Rules B, C, D, E, G, H, J, K on the run plan (see the incident record)."""
    ph = [p for p in (plan.get("phases") or []) if isinstance(p, dict)]
    wt, amb, trail = plan.get("work_type"), plan.get("ambition"), plan.get("trail")
    if wt not in WORK_TYPES:
        bad.append(f"{path}: work_type is {wt!r}; declare one of {', '.join(sorted(WORK_TYPES))}")
    if amb not in ("standard", "high"):
        bad.append(f"{path}: ambition is {amb!r}; 'high' when the owner asks for impressive work, else 'standard'")
    if not isinstance(plan.get("unattended"), bool):
        bad.append(f"{path}: unattended must be true or false (rule J: an unattended run stops at a local preview)")
    refs = plan.get("references")
    if not isinstance(refs, list):
        bad.append(f"{path}: references must be a list of the references the owner or brief names ([] when none)")
        refs = []
    for r in refs:
        if not isinstance(r, dict) or not SLUG.match(str(r.get("slug", ""))) or not (r.get("url") or r.get("local_path")):
            bad.append(f"{path}: each reference needs a slug (a-z, 0-9, -) and a url or local_path, got {r!r}")
    design = _is_design_work(plan)

    if trail == "abridged":
        basis = plan.get("abridged_basis") if isinstance(plan.get("abridged_basis"), dict) else {}
        if wt not in SMALL_WORK or amb == "high" or not str(basis.get("approved_design", "")).strip():
            bad.append(f"{path}: the abridged trail is only for a scoped-change or repair of an approved design "
                       "(abridged_basis.approved_design names it) and never for ambition 'high'; "
                       f"work_type {wt!r} needs trail 'full'")
    elif trail == "fleet":
        if wt not in SMALL_WORK:
            bad.append(f"{path}: the fleet trail is a repair pass; work_type {wt!r} needs trail 'full'")
    elif trail != "full":
        bad.append(f"{path}: trail is {trail!r}; one of full, abridged, fleet")

    agents = library_agents()
    for p in ph:
        pid, a = p.get("id", "?"), p.get("agent")
        if a in agents:
            rf = str(p.get("role_file") or "").replace("\\", "/")
            if not rf.endswith(f"library/agents/{a}.md"):
                bad.append(f"plan {pid}: role_file must be the role definition library/agents/{a}.md that the "
                           "subagent is started from (rule B), got " + repr(p.get("role_file")))
            elif os.path.isabs(rf) and "<" not in rf and not os.path.isfile(rf):
                bad.append(f"plan {pid}: role_file {rf} does not exist")
        sk = p.get("skill")
        if isinstance(sk, str):
            sp = str(p.get("skill_path") or "").replace("\\", "/")
            if not sp.endswith(f"/{sk}/SKILL.md"):
                bad.append(f"plan {pid}: skill_path must end with /{sk}/SKILL.md (the body that is loaded), got {sp!r}")
            elif os.path.isabs(sp) and "<" not in sp and not os.path.isfile(sp):
                bad.append(f"plan {pid}: skill_path {sp} does not exist")

    builds = [i for i, p in enumerate(ph) if p.get("agent") == "design-engineer"]
    design_idx = [i for i, p in enumerate(ph) if p.get("agent") == "design-engineer"
                  or any(_has_out(p, s) for s in ("DESIGN.md", "06-build-plan.md", "02-concepts.md"))]
    ref_idx = [i for i, p in enumerate(ph) if _has_out(p, "01-reference-study.md")]
    vd_idx = [i for i, p in enumerate(ph) if _has_out(p, "04-visual-direction.json")]
    ig_idx = [i for i, p in enumerate(ph) if _has_out(p, "11-impact-gate.json")]
    fin_idx = [i for i, p in enumerate(ph) if _has_out(p, "10-finish-review.md")]
    gates = [str(g) for g in (plan.get("gates") or [])]
    if refs or design:
        if not ref_idx:
            bad.append(f"{path}: no phase outputs .olympus/01-reference-study.md (rule C: a named reference, or any "
                       "new brand/site/page/redesign, is studied before any stack or design decision)")
        elif design_idx and ref_idx[0] > design_idx[0]:
            bad.append(f"{path}: the reference study must come before the first design or build phase")
    if design and builds:
        if not vd_idx:
            bad.append(f"{path}: no Gate E phase outputs .olympus/04-visual-direction.json before the build (rule E)")
        elif vd_idx[0] > builds[0] or (ref_idx and vd_idx[0] < ref_idx[0]):
            bad.append(f"{path}: Gate E must sit after the reference study and before the first design-engineer phase")
        if not ig_idx:
            bad.append(f"{path}: no Gate G phase outputs .olympus/11-impact-gate.json after the build (rule G)")
        else:
            g = ig_idx[0]
            if ph[g].get("agent") != "independent-critic":
                bad.append(f"plan {ph[g].get('id', '?')}: Gate G is scored by the independent-critic")
            if g < builds[-1]:
                bad.append(f"plan {ph[g].get('id', '?')}: Gate G must come after the last design-engineer phase")
            if fin_idx and fin_idx[0] < g:
                bad.append(f"plan {ph[g].get('id', '?')}: Gate G must come before the finish review")
            ins = _paths(ph[g], "inputs")
            if not ins or not ins[0].endswith("01-reference-study.md"):
                bad.append(f"plan {ph[g].get('id', '?')}: the critic looks at the reference first; Gate G inputs "
                           "must start with .olympus/01-reference-study.md")
        for gate in ("E", "G"):
            if gate not in gates:
                bad.append(f"{path}: gates must include {gate!r} for design work")
    for p in ph:
        if p.get("agent") != "independent-critic":
            continue
        ins = _paths(p, "inputs")
        if not any(i.endswith("00-owner-words.md") for i in ins):
            bad.append(f"plan {p.get('id', '?')}: the critic receives the owner's words verbatim; "
                       "inputs must include .olympus/00-owner-words.md (rule H)")
        if any(CONCEPT_INPUT.search(i) for i in ins):
            bad.append(f"plan {p.get('id', '?')}: the critic is not framed by the author's concept; "
                       "remove the concept file from its inputs (rule H)")
        if design and builds and _has_out(p, "10-finish-review.md") and \
                not any(i.endswith("11-impact-gate.json") for i in ins):
            bad.append(f"plan {p.get('id', '?')}: the finish review reads the Gate G comparison; "
                       "inputs must include .olympus/11-impact-gate.json")
    for i, p in enumerate(ph):
        if not _is_publish(p):
            continue
        if design and builds and (not ig_idx or i < ig_idx[0]
                                  or not any(x.endswith("11-impact-gate.json") for x in _paths(p, "inputs"))):
            bad.append(f"plan {p.get('id', '?')}: publication comes after Gate G and lists "
                       ".olympus/11-impact-gate.json in its inputs (rule J)")
        if plan.get("unattended") is True and "local preview" not in str(p.get("stop", "")).lower():
            bad.append(f"plan {p.get('id', '?')}: in an unattended run the publish stop must say it falls back to "
                       "a local preview when Gate E or G has not passed (rule J)")
    check_plan_readiness(plan, path, ph, design)
    # collaborative runs: owner checkpoints and paid generation batches (AGENTS.md § Collaborative runs)
    for p in ph:
        pid, stop = p.get("id", "?"), str(p.get("stop", "")).lower()
        if p.get("owner_checkpoint"):
            if plan.get("unattended") is True:
                bad.append(f"plan {pid}: an unattended run has no owner checkpoints; set unattended: false")
            if p.get("agent") != "director" or "owner" not in stop:
                bad.append(f"plan {pid}: an owner checkpoint is a director phase whose stop names the owner's decision")
        if p.get("paid_batch"):
            if p.get("agent") != "asset-producer":
                bad.append(f"plan {pid}: a paid generation batch runs as asset-producer")
            if not any(x.endswith("05-asset-manifest.md") for x in _paths(p, "inputs")):
                bad.append(f"plan {pid}: a paid batch reads .olympus/05-asset-manifest.md (Gate S, the quote)")
            if "quote" not in stop or "owner" not in stop:
                bad.append(f"plan {pid}: a paid batch stops on a quote and the owner's yes for that batch")
            if "S" not in (plan.get("gates") or []):
                bad.append(f"plan {pid}: a paid batch needs Gate S in gates")
    if builds:
        dl = plan.get("deliverables")
        if not isinstance(dl, list) or not dl:
            bad.append(f"{path}: deliverables must list each deliverable with its own route (rule K)")
        else:
            routes = [str(d.get("route", "")).strip() for d in dl if isinstance(d, dict)]
            if len(routes) != len(dl) or not all(routes):
                bad.append(f"{path}: every deliverable needs a name and a route")
            elif len(set(routes)) != len(routes) and not str(plan.get("merge_approved_by_owner") or "").strip():
                bad.append(f"{path}: two deliverables share a route; separate deliverables stay separate pages unless "
                           "merge_approved_by_owner quotes the owner (rule K)")


def _load_json(p, label):
    try:
        return json.load(open(p, encoding="utf-8-sig"))
    except Exception as e:  # noqa: BLE001 - any parse failure is a finding
        bad.append(f"{label} is not valid JSON ({e})")
        return None


def _section(txt, heading, level=2):
    m = re.search(rf"^{'#' * level} {re.escape(heading)}[^\n]*\n(.*?)(?=^#{{1,{level}}} |\Z)", txt, re.S | re.M)
    return m.group(1) if m else None


def _field(body, label):
    m = re.search(rf"^\s*[-*]?\s*\**{re.escape(label)}\**:\**[ \t]*(\S.*)$", body, re.M | re.I)
    return m.group(1).strip() if m else None


def asset_libraries(txt):
    """Rows of the build plan's `## Asset libraries` table: name, use, licence, detect."""
    sec = _section(txt, "Asset libraries")
    if sec is None:
        return None
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cells) < 4 or set("".join(cells)) <= set("-: "):
            continue
        if cells[0].lower() == "library":
            continue
        rows.append({"name": cells[0].strip("`"), "use": cells[1], "licence": cells[2], "detect": cells[3].strip("`")})
    return rows


def _resolve(project, rel):
    rel = str(rel).replace("\\", "/").split("#")[0]
    for base in (project, os.path.join(project, ".olympus")):
        p = os.path.join(base, rel)
        if rel and os.path.exists(p):
            return p
    return None


def check_skills_applied(project, plan, done):
    ph = [p for p in (plan.get("phases") or []) if isinstance(p, dict)]
    need = [p for p in ph if done(p) and (isinstance(p.get("skill"), str) or p.get("agent") != "director")]
    if not need:
        return
    sp = os.path.join(project, ".olympus", "skills-applied.json")
    if not os.path.isfile(sp):
        bad.append("no .olympus/skills-applied.json; completed phases without a skills-applied record: "
                   + ", ".join(str(p.get("id")) for p in need) + " (rule A)")
        return
    sa = _load_json(sp, ".olympus/skills-applied.json")
    if not isinstance(sa, dict) or sa.get("schema") != "convenium.skills-applied/1" or not isinstance(sa.get("records"), list):
        bad.append(".olympus/skills-applied.json: schema must be convenium.skills-applied/1 with a records list")
        return
    for p in need:
        pid, a, sk = p.get("id"), p.get("agent"), p.get("skill")
        rs = [r for r in sa["records"] if isinstance(r, dict) and r.get("phase") == pid]
        if not rs:
            bad.append(f"skills-applied: completed phase {pid} ({a}, skill {sk}) has no record (rules A, B)")
            continue
        r = next((x for x in rs if x.get("skill") == sk), rs[-1])
        if a == "director":
            if r.get("role_mechanism") != "main-session":
                bad.append(f"skills-applied {pid}: a director phase has role_mechanism 'main-session'")
        else:
            if not str(r.get("role_file") or "").replace("\\", "/").endswith(f"library/agents/{a}.md"):
                bad.append(f"skills-applied {pid}: role_file must name library/agents/{a}.md (rule B)")
            if r.get("role_mechanism") not in ("subagent-type", "prompt-included"):
                bad.append(f"skills-applied {pid}: role_mechanism must be subagent-type or prompt-included; "
                           "a generic agent under a role label is not the role (rule B)")
        if not isinstance(sk, str):
            continue
        if r.get("agent") != a:
            bad.append(f"skills-applied {pid}: the agent does not match the plan")
        if r.get("skill") != sk:
            bad.append(f"skills-applied {pid}: record names skill {r.get('skill')!r}, the plan names {sk!r}")
        if r.get("mechanism") not in ("skill-tool", "prompt-included", "codex-file"):
            bad.append(f"skills-applied {pid}: mechanism must be skill-tool or prompt-included; "
                       "telling an agent to read a skill is not use (rule A)")
        sha = str(r.get("skill_sha256") or "")
        if not re.fullmatch(r"[0-9a-f]{64}", sha):
            bad.append(f"skills-applied {pid}: skill_sha256 must be the sha256 of the SKILL.md that was loaded")
        else:
            local = _library_skill_path(sk) or str(p.get("skill_path") or "")
            if os.path.isfile(local) and hashlib.sha256(open(local, "rb").read()).hexdigest() != sha:
                bad.append(f"skills-applied {pid}: skill_sha256 does not match {local} (the body changed since, or "
                           "it was not the body loaded); re-load and re-record")
        rules = r.get("rules_applied") if isinstance(r.get("rules_applied"), list) else []
        good = [x for x in rules if isinstance(x, dict) and len(str(x.get("rule", ""))) >= 20
                and str(x.get("applied_to", "")).strip()]
        if len(good) >= 3 and len({_norm(str(x["rule"])) for x in good}) < 3:
            bad.append(f"skills-applied {pid}: document three distinct rules")
        if len(good) < 3:
            bad.append(f"skills-applied {pid}: at least 3 concrete rules from the skill, each with where it was "
                       f"applied (found {len(good)})")
        if sk == story_gate.SKILL and not any(str(o).split("#")[0].replace(chr(92), "/") == ".olympus/" + story_gate.FILE
                for o in (r.get("outputs_shaped") or [])):
            bad.append("story handoff must identify its actual 02-story.json output")
        shaped = r.get("outputs_shaped") if isinstance(r.get("outputs_shaped"), list) else []
        if not shaped:
            bad.append(f"skills-applied {pid}: outputs_shaped is empty")
        for o in shaped:
            if not _resolve(project, o):
                bad.append(f"skills-applied {pid}: outputs_shaped names {o!r}, which does not exist")


def check_reference_study(project, refs):
    p = os.path.join(project, ".olympus", "01-reference-study.md")
    if not os.path.isfile(p):
        bad.append("no .olympus/01-reference-study.md, and a design or build phase has already run (rule C)")
        return
    txt = read(p)
    for h in REF_HEADINGS:
        if _section(txt, h) is None:
            bad.append(f"01-reference-study.md: missing section '## {h}'")
    shots = os.path.join(project, ".olympus", "reference")
    files = [os.path.basename(f) for f in glob.glob(os.path.join(shots, "*")) if f.lower().endswith(IMAGE_EXT)]
    slugs = [r.get("slug") for r in refs if isinstance(r, dict)]
    if not slugs:          # none named: the study names two best-in-class references
        slugs = sorted({f.split("--")[0] for f in files if "--" in f})
        if len(slugs) < 2:
            bad.append("01-reference-study.md: no reference was named, so the study chooses two best-in-class "
                       "references with screenshots .olympus/reference/<slug>--390.png and --1440.png")
    for s in slugs:
        for w in (390, 1440):
            if not any(f.startswith(f"{s}--{w}.") for f in files):
                bad.append(f"reference study: missing screenshot .olympus/reference/{s}--{w}.png")
    sec = _section(txt, "Stack decision") or ""
    chosen, ref_stack = _field(sec, "Chosen stack"), _field(sec, "Reference stack")
    if not chosen or not ref_stack:
        bad.append("01-reference-study.md: '## Stack decision' needs the lines 'Reference stack:' and 'Chosen stack:'")
        return
    owner_own = any(isinstance(r, dict) and r.get("owner_own") for r in refs)
    reuse = _field(sec, "Reuses the reference setup")
    if owner_own and not reuse:
        bad.append("01-reference-study.md: the reference is the owner's own project; state "
                   "'Reuses the reference setup: yes|no' (default yes)")
    keeps = _field(sec, "Keeps the default stack")
    needs = re.search(r"static|vanilla|no[- ]framework|plain html", chosen, re.I) or \
        (owner_own and reuse and reuse.lower().startswith("no")) or \
        (keeps and keeps.lower().startswith("no"))
    just = _section(txt, "Justification against the reference", 3) or ""
    if needs and len(just.strip()) < 300:
        bad.append("01-reference-study.md: a static/no-framework stack, leaving the default stack, or not reusing "
                   "the owner's own setup, needs "
                   "'### Justification against the reference' of at least 300 characters")


def check_build_plan(project, design):
    txt = read(os.path.join(project, ".olympus", "06-build-plan.md"))
    seq = _section(txt, "Page sequence")
    if seq is None:
        bad.append("06-build-plan.md: no '## Page sequence and media map'")
    else:
        secs = re.split(r"^#### ", seq, flags=re.M)[1:]
        if not secs:
            bad.append("06-build-plan.md: the page sequence has no '#### <n>. <section>' entries")
        for s in secs:
            title = s.splitlines()[0].strip()
            missing = [f for f in BUILD_PLAN_FIELDS if not _field(s, f)]
            if missing:
                bad.append(f"06-build-plan.md section '{title[:60]}': missing {', '.join(missing)} (rule F)")
            mo = _field(s, "Motion") or ""
            if mo and not mo.lower().startswith("none") and not all(
                    re.search(k, mo, re.I) for k in (r"trigger", r"duration|\d+\s*m?s\b", r"reduced")):
                bad.append(f"06-build-plan.md section '{title[:60]}': Motion names trigger, what moves, duration "
                           "and the reduced-motion state")
    if design:
        libs = asset_libraries(txt)
        if not libs:
            bad.append("06-build-plan.md: design work needs '## Asset libraries' with a table "
                       "| Library | Use | Licence | Detect | and at least one row (open-source assets first)")


def check_visual_direction(project, plan, owner_words):
    p = os.path.join(project, ".olympus", "04-visual-direction.json")
    if not os.path.isfile(p):
        bad.append("no .olympus/04-visual-direction.json, and a build phase has run: Gate E (approved rendered "
                   "direction) comes before any page build (rule E)")
        return None
    vd = _load_json(p, ".olympus/04-visual-direction.json")
    if not isinstance(vd, dict):
        return None
    ok = True
    if vd.get("schema") != "convenium.visual-direction/1" or vd.get("status") != "approved":
        bad.append("04-visual-direction.json: schema convenium.visual-direction/1 with status 'approved'"); ok = False
    if vd.get("method") not in BOARD_METHODS:
        bad.append(f"04-visual-direction.json: method must be one of {sorted(BOARD_METHODS)} "
                   "(rendered boards, never prose or hand-coded sketches)"); ok = False
    boards = [b for b in (vd.get("boards") or []) if str(b).lower().endswith(IMAGE_EXT) and _resolve(project, b)]
    if len(boards) < 2:
        bad.append("04-visual-direction.json: at least two rendered boards (png/jpg/webp) that exist"); ok = False
    ap = vd.get("approval") if isinstance(vd.get("approval"), dict) else {}
    if ap.get("by") == "owner":
        if not str(ap.get("quote", "")).strip() or _norm(ap.get("quote")) not in _norm(owner_words):
            bad.append("04-visual-direction.json: the owner's approval quote must appear verbatim in "
                       "00-owner-words.md"); ok = False
    elif ap.get("by") == "impact-check":
        if plan.get("unattended") is not True:
            bad.append("04-visual-direction.json: approval by impact-check is only for an unattended run"); ok = False
        cmp_ = _resolve(project, ap.get("comparison", ""))
        cj = json.load(open(cmp_, encoding="utf-8-sig")) if cmp_ and cmp_.endswith(".json") else None
        if not isinstance(cj, dict) or cj.get("verdict") != "pass":
            bad.append("04-visual-direction.json: approval by impact-check needs 'comparison' naming a passing "
                       "comparative check against the reference"); ok = False
    else:
        bad.append("04-visual-direction.json: approval.by must be 'owner' or 'impact-check'"); ok = False
    return str(ap.get("date", "")) if ok else None


def check_impact_gate(project, plan, build_plan_txt):
    p = os.path.join(project, ".olympus", "11-impact-gate.json")
    if not os.path.isfile(p):
        bad.append("no .olympus/11-impact-gate.json, and the build is complete: Gate G (side by side with the "
                   "reference) comes before the finish review, Gate C and any publication (rule G)")
        return None
    ig = _load_json(p, ".olympus/11-impact-gate.json")
    if not isinstance(ig, dict):
        return None
    fails = []
    if ig.get("schema") != "convenium.impact-gate/1":
        fails.append("schema must be convenium.impact-gate/1")
    refs = ig.get("references") if isinstance(ig.get("references"), list) else []
    if len(refs) < (1 if plan.get("references") else 2):
        fails.append("compare against the named reference, or two best-in-class references when none was named")
    pairs = [x for x in (ig.get("pairs") or []) if isinstance(x, dict)]
    for w in (390, 1440):
        if not any(x.get("width") == w and _resolve(project, x.get("build", "")) and _resolve(project, x.get("reference", ""))
                   for x in pairs):
            fails.append(f"no build/reference screenshot pair at {w} px with both files present")
    scores = ig.get("scores") if isinstance(ig.get("scores"), dict) else {}
    built = []
    for ax in IMPACT_AXES:
        s = scores.get(ax) if isinstance(scores.get(ax), dict) else {}
        b, r = s.get("build"), s.get("reference")
        if not all(isinstance(v, (int, float)) and 0 <= v <= 10 for v in (b, r)):
            fails.append(f"score {ax} needs build and reference, 0 to 10"); continue
        built.append(b)
        if b < IMPACT_FLOOR:
            fails.append(f"{ax}: build {b} is under the floor {IMPACT_FLOOR}")
        if b < r - IMPACT_PARITY:
            fails.append(f"{ax}: build {b} trails the reference {r} by more than {IMPACT_PARITY}")
    if len(built) == len(IMPACT_AXES) and sum(built) / len(built) < IMPACT_MEAN:
        fails.append(f"mean build score {sum(built) / len(built):.1f} is under {IMPACT_MEAN}")
    pres = [x for x in (ig.get("presence") or []) if isinstance(x, dict)]
    if not pres:
        fails.append("presence: no per-route probe result (library/gates/impact/probe.js)")
    for x in pres:
        rt = x.get("route", "?")
        if not isinstance(x.get("animations_running"), int) or x["animations_running"] < 1:
            fails.append(f"presence {rt}: no running animation")
        if not isinstance(x.get("component_types"), int) or x["component_types"] < MIN_COMPONENT_TYPES:
            fails.append(f"presence {rt}: {x.get('component_types')} distinct component types (floor {MIN_COMPONENT_TYPES})")
        if x.get("text_card_only") is not False:
            fails.append(f"presence {rt}: the page is only text and cards")
    if plan.get("three_d_planned") is True and not any(x.get("canvas_or_webgl") is True for x in pres):
        fails.append("3D is planned but no route has a canvas or WebGL context")
    found = {_norm(x.get("name")): x for x in (ig.get("libraries") or []) if isinstance(x, dict)}
    for lib in asset_libraries(build_plan_txt or "") or []:
        x = found.get(_norm(lib["name"]))
        ev = _resolve(project, x.get("evidence", "")) if x else None
        if not x or x.get("present") is not True or not ev:
            fails.append(f"planned asset library {lib['name']!r} is not shown present in the build (libraries[].evidence)")
        elif os.path.isfile(ev) and lib["detect"] and lib["detect"].lower() not in read(ev).lower():
            fails.append(f"planned asset library {lib['name']!r}: {lib['detect']!r} not found in {x.get('evidence')}")
    for f in fails:
        bad.append(f"Gate G: {f}")
    if fails and ig.get("verdict") == "pass":
        bad.append("Gate G: verdict is 'pass' but the floors above fail; the recorded verdict must match")
    elif not fails and ig.get("verdict") != "pass":
        bad.append("Gate G: verdict is not 'pass'")
    return str(ig.get("captured_at", "")) if not fails and ig.get("verdict") == "pass" else None


# ---------------------------------------------------------------------------------------------------------------
# Gate R: readiness before every build (incident 2026-12-12, library/gates/readiness/README.md)
READINESS = "03-readiness.json"
COMPARISON = "08-critic-comparison.json"
INTERFACE_HEADINGS = ["Reference", "Ground and colours", "Type scale", "Structure", "Art framing", "Components",
                      "Banned template tells"]
ROW_BY_TYPE = {("new-site", "high"): "cinematic-site", ("new-site", "standard"): "marketing-site",
               ("new-page", "high"): "offer-page", ("new-page", "standard"): "offer-page",
               ("redesign", "high"): "redesign", ("redesign", "standard"): "redesign"}
_PLUGIN_CACHE = {}


def _work_types():
    p = os.path.join(REGISTRY, "work-types.json")
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {"requests": []}


def _row(plan):
    """The work-types row of a run: `work_type_row` in the plan, or inferred from work_type and ambition."""
    rid = plan.get("work_type_row") or ROW_BY_TYPE.get((plan.get("work_type"), plan.get("ambition")))
    return next((r for r in _work_types().get("requests", []) if r.get("id") == rid), None)


def _external_skills():
    ext = json.load(open(os.path.join(REGISTRY, "external-skills.json"), encoding="utf-8"))
    return set(ext.get("plugin", [])) | set(ext.get("builtin", []))


def _plugin_roots():
    env = os.environ.get("VERIFY_PLUGIN_ROOTS")
    if env is not None:
        return [r for r in env.split(os.pathsep) if r]
    home = os.path.expanduser("~")
    return [os.path.join(home, ".claude", "skills"), os.path.join(home, ".claude", "plugins")]


def _installed_plugin_names():
    """Folder names that hold a SKILL.md under the host's installed skills and plugins (cached per run)."""
    key = tuple(_plugin_roots())
    if key not in _PLUGIN_CACHE:
        names = set()
        for root in key:
            for d, _dirs, files in os.walk(root):
                if "SKILL.md" in files:
                    names.add(os.path.basename(d))
        _PLUGIN_CACHE[key] = names
    return _PLUGIN_CACHE[key]


def _library_skill_path(sk):
    hits = glob.glob(os.path.join(SKILLS, "*", str(sk), "SKILL.md"))
    return hits[0] if hits else None


def _is_plugin_skill(sk):
    """A plugin skill: declared external, or a library skill that is also installed as a host plugin here."""
    sk = str(sk)
    return ":" in sk or sk in _external_skills() or sk.split(":")[-1] in _installed_plugin_names()


def body_error(sk, digest):
    local = _library_skill_path(sk)
    if local and hashlib.sha256(open(local, "rb").read()).hexdigest() != digest:
        return f"{sk}: missing or stale body hash for the bundled SKILL.md"
    return ""


def _skill_load_ok(where, sk, mech, proof_name=None, sha=None):
    """Plugin skills are loaded with the Skill tool; pasting is accepted only for library skills not installed as
    plugins, with the sha256 of the SKILL.md that was pasted."""
    error = body_error(sk, sha)
    if error:
        bad.append(f"{where}: {error}")
    if mech == "codex-file":
        if not _library_skill_path(sk):
            bad.append(f"{where}: {sk} has no bundled body for codex-file")
        return
    if mech == "skill-tool":
        if proof_name is not None and not (str(proof_name) == sk or
                (":" not in sk and str(proof_name).split(":")[-1] == sk)):
            bad.append(f"{where}: skill {sk}: loaded_as {proof_name!r} does not name the skill as the Skill tool "
                       "returned it")
        return
    if mech == "prompt-included":
        if _is_plugin_skill(sk):
            bad.append(f"{where}: skill {sk} is installed as a plugin, so it is loaded with the Skill tool; "
                       "'prompt-included' is not accepted for it (Gate R)")
            return
        lp = _library_skill_path(sk)
        if not lp:
            bad.append(f"{where}: skill {sk} is neither a library skill nor loadable; cannot be pasted")
        elif sha is not None and hashlib.sha256(open(lp, "rb").read()).hexdigest() != str(sha):
            bad.append(f"{where}: skill {sk}: sha256 does not match the library SKILL.md (not pasted in full)")
        return
    bad.append(f"{where}: skill {sk}: mechanism must be skill-tool or prompt-included, got {mech!r}")


def _iso_mtime(paths):
    ts = [os.path.getmtime(p) for p in paths if os.path.exists(p)]
    if not ts:
        return None
    import datetime
    return datetime.datetime.fromtimestamp(min(ts), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _phase_date(project, sa_records, p):
    """When a build phase ran: its skills-applied record date, else the oldest output's modification time."""
    ds = [str(r.get("date")) for r in sa_records if isinstance(r, dict) and r.get("phase") == p.get("id")
          and r.get("date")]
    if ds:
        return min(ds)
    return _iso_mtime([os.path.join(project, o) for o in _paths(p, "outputs")])


def check_plan_readiness(plan, path, ph, design):
    """--plan: a readiness phase before every build phase (no owner checkpoint in between), and an
    independent-critic comparison after every build before the owner sees it (next owner checkpoint or publish)."""
    if not design:
        return
    rid = plan.get("work_type_row")
    if rid is not None:
        row = next((r for r in _work_types().get("requests", []) if r.get("id") == rid), None)
        if not row:
            bad.append(f"{path}: work_type_row {rid!r} is not a row of library/registry/work-types.json")
        elif row.get("work_type") != plan.get("work_type"):
            bad.append(f"{path}: work_type_row {rid} is for work_type {row.get('work_type')}, the plan says "
                       f"{plan.get('work_type')}")
    for i, p in enumerate(ph):
        if p.get("agent") != "design-engineer":
            continue
        pid = p.get("id", "?")
        ok = False
        for j in range(i - 1, -1, -1):
            q = ph[j]
            if _has_out(q, READINESS):
                ok = q.get("agent") == "director"
                break
            if q.get("owner_checkpoint"):
                break
        if not ok:
            bad.append(f"plan {pid}: a build phase needs a director readiness phase (outputs .olympus/{READINESS}) "
                       "before it, with no owner checkpoint in between (Gate R)")
        nxt = next((k for k in range(i + 1, len(ph)) if ph[k].get("owner_checkpoint") or _is_publish(ph[k])), len(ph))
        if not any(ph[k].get("agent") == "independent-critic" and
                   (_has_out(ph[k], COMPARISON) or _has_out(ph[k], "11-impact-gate.json")) for k in range(i + 1, nxt)):
            bad.append(f"plan {pid}: an independent-critic phase (outputs .olympus/{COMPARISON} or "
                       "11-impact-gate.json) compares the build with the reference before the owner sees it (Gate R)")
    pv = plan.get("preview_before_gate_e")
    if pv is not None and (not isinstance(pv, dict) or not str(pv.get("quote", "")).strip()):
        bad.append(f"{path}: preview_before_gate_e must quote the owner's order: {{\"quote\": \"...\"}}")


def check_readiness(project, plan, ph, done, ow, row, sa_records):
    """--project, Gate R: a readiness record written before every completed build phase."""
    builds = [p for p in ph if p.get("agent") == "design-engineer" and done(p)]
    if not builds:
        return
    rp = os.path.join(project, ".olympus", READINESS)
    if not os.path.isfile(rp):
        bad.append(f"no .olympus/{READINESS}, but build phase(s) {', '.join(str(p.get('id')) for p in builds)} "
                   "ran: Gate R (skills, tools and UI reference confirmed before the build)")
        return
    rd = _load_json(rp, f".olympus/{READINESS}")
    if not isinstance(rd, dict) or rd.get("schema") != "convenium.readiness/1" or not isinstance(rd.get("checks"), list):
        bad.append(f"{READINESS}: schema must be convenium.readiness/1 with a checks list")
        return
    if not row:
        bad.append(f"{READINESS}: no work-types row for this plan; set work_type_row in the run plan")
        return
    defaults = row.get("default_skills") or {}
    refs = json.load(open(os.path.join(LIB, "references", "references.json"), encoding="utf-8"))
    ref_by = {e["id"]: e for e in refs.get("entries", []) if isinstance(e, dict)}
    rtypes = set(row.get("reference_types") or [])
    pkgs = (row.get("default_stack") or {}).get("packages") or []
    paid = any(p.get("paid_batch") for p in ph)
    for b in builds:
        bid = b.get("id")
        cs = [c for c in rd["checks"] if isinstance(c, dict) and bid in (c.get("before_phases") or [])]
        if not cs:
            bad.append(f"{READINESS}: no readiness check lists build phase {bid} in before_phases (Gate R)")
            continue
        c = cs[-1]
        bdate, cdate = _phase_date(project, sa_records, b), str(c.get("date") or "")
        if not re.match(r"\d{4}-\d{2}-\d{2}", cdate):
            bad.append(f"{READINESS} check for {bid}: date must be an ISO date-time")
        elif bdate and cdate >= bdate:
            bad.append(f"{READINESS} check for {bid}: dated {cdate}, after the build ran ({bdate}); readiness "
                       "comes before the build (Gate R)")
    for n, c in enumerate(rd["checks"]):
        where = f"{READINESS} check {n + 1} ({', '.join(map(str, c.get('before_phases') or []))})"
        agents = {a.get("agent"): a for a in (c.get("agents") or []) if isinstance(a, dict)}
        covered = [p for p in ph if p.get("id") in (c.get("before_phases") or [])]
        need_roles = {p.get("agent") for p in covered} | {"independent-critic", "design-director"}
        for role in sorted(r for r in need_roles if r):
            a = agents.get(role)
            if not a:
                bad.append(f"{where}: agent {role} is not listed with its role file and skill set")
                continue
            if role != "design-director" and not str(a.get("role_file") or "").replace("\\", "/").endswith(
                    f"library/agents/{role}.md"):
                bad.append(f"{where}: {role}: role_file must be library/agents/{role}.md")
            sks = {s.get("skill"): s for s in (a.get("skills") or []) if isinstance(s, dict)}
            want = list(defaults.get(role) or []) + [p.get("skill") for p in covered
                                                     if p.get("agent") == role and isinstance(p.get("skill"), str)]
            for sk in want:
                s = sks.get(sk)
                if not s:
                    bad.append(f"{where}: {role}: skill {sk} (row default or phase skill) is not in the skill set")
                    continue
                proof = s.get("proof") if isinstance(s.get("proof"), dict) else {}
                if s.get("mechanism") == "skill-tool" and not str(proof.get("loaded_as") or "").strip():
                    bad.append(f"{where}: {role}: skill {sk}: proof.loaded_as (the name the Skill tool returned) "
                               "is missing")
                if s.get("mechanism") == "prompt-included" and not re.fullmatch(r"[0-9a-f]{64}", str(proof.get("sha256") or "")):
                    bad.append(f"{where}: {role}: skill {sk}: proof.sha256 of the pasted SKILL.md is missing")
                _skill_load_ok(f"{where}: {role}", sk, s.get("mechanism"), proof.get("loaded_as") or None,
                               proof.get("sha256"))
        tools = {t.get("name"): t for t in (c.get("tools") or []) if isinstance(t, dict)}
        for tn in ["node", "npm", "browser"] + [f"npm:{k}" for k in pkgs] + (["generation-connector"] if paid else []):
            t = tools.get(tn)
            if not t:
                bad.append(f"{where}: tool {tn} has no check (command and result)")
            elif not str(t.get("command") or "").strip() or not str(t.get("result") or "").strip():
                bad.append(f"{where}: tool {tn}: command and result are both required")
            elif t.get("ok") is not True:
                bad.append(f"{where}: tool {tn} is not working ({str(t.get('result'))[:80]}); fix it before the build")
        ui = c.get("ui_reference") if isinstance(c.get("ui_reference"), dict) else {}
        ids = [e for e in (ui.get("entries") or []) if isinstance(e, str)]
        good = [e for e in ids if ref_by.get(e, {}).get("interface_reference") is True
                and rtypes & set(ref_by[e].get("serves") or [])]
        if not good:
            bad.append(f"{where}: ui_reference.entries needs a library entry marked interface_reference that serves "
                       f"{sorted(rtypes)} (house default for cinematic sites: visapanda-hero-preview); got {ids}")
        style = str(ui.get("style") or "").replace("\\", "/")
        sp = os.path.join(ROOT, style) if style.startswith("library/references/styles/") else ""
        if not sp or not os.path.isfile(sp):
            bad.append(f"{where}: ui_reference.style must name an owner-approved style file in "
                       f"library/references/styles/ (house default: {HOUSE_STYLE}); got {style!r}")
        elif not re.search(r"^Approved by the owner: \d{4}-\d{2}-\d{2}", read(sp), re.M):
            bad.append(f"{where}: {style} has no 'Approved by the owner: <date>' line; only owner-approved styles "
                       "can direct an interface")
        for role, a in sorted(agents.items()):
            mf = str(a.get("memory_file") or "").replace("\\", "/")
            if not str(a.get("model") or "").strip() or not mf.endswith(f"library/agents/memory/{role}.md"):
                bad.append(f"{where}: {role}: identity needs model and memory_file library/agents/memory/{role}.md "
                           "(the 'who I am' block, AGENTS.md § Identity)")
        ip = _resolve(project, ui.get("interface_direction") or "")
        if ip and sp and os.path.isfile(sp):
            ref = _section(read(ip), "Reference") or ""
            if os.path.basename(sp) not in ref and style not in ref:
                bad.append(f"{os.path.relpath(ip, project)}: '## Reference' must cite the approved style "
                           f"{os.path.basename(sp)}")
        if not ip:
            bad.append(f"{where}: ui_reference.interface_direction {ui.get('interface_direction')!r} does not exist "
                       "(templates/03-interface-direction.md)")
        else:
            txt = read(ip)
            for h in INTERFACE_HEADINGS:
                body = _section(txt, h)
                if body is None or len(body.strip()) < 20:
                    bad.append(f"{os.path.relpath(ip, project)}: section '## {h}' is missing or empty (interface "
                               "direction)")
        for sc in (c.get("starter_changes") or []):
            if not isinstance(sc, dict) or len(str(sc.get("replaced_by") or "").strip()) < 10:
                bad.append(f"{where}: starter part {sc.get('part') if isinstance(sc, dict) else sc!r} is removed "
                           "without saying what replaces it")
        if plan.get("unattended") is True:
            if not str((c.get("director_confirmed") or {}).get("date") or "").strip():
                bad.append(f"{where}: an unattended run records director_confirmed with a date")
        else:
            so = c.get("shown_to_owner") if isinstance(c.get("shown_to_owner"), dict) else {}
            q = str(so.get("quote") or "").strip()
            if not q or _norm(q) not in _norm(ow):
                bad.append(f"{where}: shown_to_owner.quote must be the owner's acknowledgement, verbatim in "
                           "00-owner-words.md (collaborative run)")


MEMORY_HEADINGS = ["What I am for", "My skills and what each is good for", "Lessons", "Owner approved",
                   "Owner rejected", "Change log"]
HOUSE_STYLE = "library/references/styles/cinematic-house-style.md"


def check_memory_and_map(reg, lib=None, run_hook=True):
    """System: one memory file per role file; one skill-map entry per registry and plugin skill."""
    lib = lib or LIB
    md = os.path.join(lib, "agents", "memory")
    roles = {f[:-3] for f in os.listdir(os.path.join(lib, "agents")) if f.endswith(".md") and f != "README.md"}
    for a in sorted(roles):
        mp = os.path.join(md, f"{a}.md")
        if not os.path.isfile(mp):
            bad.append(f"library/agents/{a}.md has no memory file library/agents/memory/{a}.md")
            continue
        txt = read(mp)
        for h in MEMORY_HEADINGS:
            if _section(txt, h) is None:
                bad.append(f"library/agents/memory/{a}.md: section '## {h}' is missing")
        for line in (_section(txt, "Lessons") or "").splitlines():
            if line.startswith("- ") and "none yet" not in line and not re.match(r"- \d{4}-\d{2}-\d{2}", line):
                bad.append(f"library/agents/memory/{a}.md: lesson without a date: {line[:60]!r}")
    for f in os.listdir(md) if os.path.isdir(md) else []:
        if f.endswith(".md") and f != "README.md" and f[:-3] not in roles:
            bad.append(f"library/agents/memory/{f} has no role file library/agents/{f}")
    sm = _load_json(os.path.join(lib, "registry", "skill-map.json"), "registry/skill-map.json") or {}
    kinds = set(sm.get("kinds") or [])
    have = {}
    for e in sm.get("skills") or []:
        if not isinstance(e, dict):
            continue
        have[e.get("skill")] = e
        if not str(e.get("produces") or "").strip() or not isinstance(e.get("good_for"), list):
            bad.append(f"skill-map.json: {e.get('skill')}: produces and good_for are required")
        for k in e.get("good_for") or []:
            if k not in kinds:
                bad.append(f"skill-map.json: {e.get('skill')}: unknown kind {k!r}")
    ext = json.load(open(os.path.join(lib, "registry", "external-skills.json"), encoding="utf-8"))
    want = {r["id"] for r in reg} | set(ext.get("plugin", []))
    for sk in sorted(want - set(have)):
        bad.append(f"skill-map.json: no entry for {sk} (what it makes, good for, not for, agents)")
    for sk in sorted(set(have) - want):
        bad.append(f"skill-map.json: {sk} is neither a registry skill nor an external plugin skill")
    hook = os.path.join(LIB, "tools", "readiness_hook.py")
    if run_hook and os.path.isfile(hook):
        r = subprocess.run([sys.executable, hook, "--selftest"], capture_output=True, text=True)
        if r.returncode != 0:
            bad.append("readiness_hook.py --selftest failed: " + (r.stdout + r.stderr).strip()[-300:])


def check_memory_after_verdict(ow):
    """--project: a recorded owner verdict should be followed by a dated lesson in agent memory (warning)."""
    vd = re.findall(r"^## (\d{4}-\d{2}-\d{2})[^\n]*verdict", ow, re.M | re.I)
    if not vd:
        return
    latest = max(vd)
    md = os.path.join(LIB, "agents", "memory")
    dates = []
    for f in os.listdir(md) if os.path.isdir(md) else []:
        if f.endswith(".md") and f != "README.md":
            dates += re.findall(r"^- (\d{4}-\d{2}-\d{2})", _section(read(os.path.join(md, f)), "Lessons") or "", re.M)
    if not dates or max(dates) < latest:
        warn.append(f"owner verdict of {latest} has no agent-memory lesson dated on or after it; the director appends "
                    "one with the owner's quote (library/agents/memory/README.md)")


def check_default_skills(project, ph, done, row, sa_records):
    """--project: each default skill of the row, per role that worked, has a skills-applied record with an
    accepted mechanism and >= 3 rules."""
    if not row or not any(p.get("agent") == "design-engineer" and done(p) for p in ph):
        return
    roles = {"design-engineer", "design-director"}
    if any(p.get("agent") == "independent-critic" and done(p) for p in ph):
        roles.add("independent-critic")
    for role, sks in (row.get("default_skills") or {}).items():
        if role not in roles:
            continue
        agent = "director" if role == "design-director" else role
        for sk in sks:
            rs = [r for r in sa_records if isinstance(r, dict) and r.get("agent") == agent and r.get("skill") == sk]
            if not rs:
                bad.append(f"skills-applied: default skill {sk} of role {role} (row {row.get('id')}) has no record; "
                           "the row's defaults are loaded without being named (Gate R)")
                continue
            r = rs[-1]
            _skill_load_ok(f"skills-applied {r.get('phase')}", sk, r.get("mechanism"), None,
                           r.get("skill_sha256"))
            shaped = r.get("outputs_shaped")
            if not isinstance(shaped, list) or not shaped or any(not _resolve(project, x) for x in shaped):
                bad.append(f"default skill {sk}: identify the real output shaped by the skill")
            rules = [x for x in (r.get("rules_applied") or []) if isinstance(x, dict)
                     and len(str(x.get("rule", ""))) >= 20 and str(x.get("applied_to", "")).strip()]
            if len(rules) >= 3 and len({_norm(str(x["rule"])) for x in rules}) < 3:
                bad.append(f"default skill {sk}: document three distinct rules")
            if len(rules) < 3:
                bad.append(f"skills-applied: default skill {sk} of role {role}: at least 3 concrete rules with where "
                           f"each was applied (found {len(rules)})")


def check_critic_comparisons(project, ph, done, sa_records):
    """--project: every completed build or preview was compared with the reference by an independent critic."""
    builds = [p for p in ph if p.get("agent") == "design-engineer" and done(p)]
    if not builds:
        return
    has_g = os.path.isfile(os.path.join(project, ".olympus", "11-impact-gate.json"))
    cp = os.path.join(project, ".olympus", COMPARISON)
    cmp_ = (_load_json(cp, f".olympus/{COMPARISON}") if os.path.isfile(cp) else None) or {}
    rows = [c for c in (cmp_.get("comparisons") or []) if isinstance(c, dict)]
    for b in builds:
        bid = b.get("id")
        cs = [c for c in rows if bid in (c.get("phases") or [])]
        if not cs:
            if not has_g:
                bad.append(f"build phase {bid} has no critic comparison record (.olympus/{COMPARISON}): an "
                           "independent critic compares every preview and build with the reference before the "
                           "owner sees it (Gate R)")
            continue
        c = cs[-1]
        if c.get("critic") != "independent-critic":
            bad.append(f"{COMPARISON} {bid}: critic must be independent-critic (an agent that did not build)")
        if not (c.get("references") or []):
            bad.append(f"{COMPARISON} {bid}: name the reference(s) compared against")
        shots = [s for s in (c.get("build_screenshots") or []) if _resolve(project, s)]
        rshots = [s for s in (c.get("reference_screenshots") or []) if _resolve(project, s) or os.path.isfile(str(s))]
        if not shots or not rshots:
            bad.append(f"{COMPARISON} {bid}: build and reference screenshots that exist are required")
        if c.get("verdict") not in ("pass", "fail"):
            bad.append(f"{COMPARISON} {bid}: verdict pass or fail")
        if c.get("verdict") == "pass":
            # owner's binding rules 6 and 7 (library/knowledge/00-rules/owner-binding-rules-2026-12-12.md)
            sc, th = c.get("score"), c.get("pass_threshold")
            if not isinstance(sc, (int, float)) or not isinstance(th, (int, float)) or isinstance(sc, bool):
                bad.append(f"{COMPARISON} {bid}: a pass records score and pass_threshold (out of 10); the score is "
                           "told to the owner (owner's rule 6)")
            elif th < 8 or sc < th:
                bad.append(f"{COMPARISON} {bid}: score {sc} against threshold {th}: a section is shown only at "
                           "8 of 10 or more (owner's rule 6)")
            if c.get("open_not_ready") != 0:
                bad.append(f"{COMPARISON} {bid}: a pass needs open_not_ready 0 (owner's rule 6)")
            if c.get("owner_words_checked") is not True:
                bad.append(f"{COMPARISON} {bid}: a pass needs owner_words_checked true: the build was checked against "
                           "the owner's verbatim words and standing rules (owner's rules 1 and 7)")
        bdate = _phase_date(project, sa_records, b)
        if bdate and str(c.get("date") or "") < bdate:
            bad.append(f"{COMPARISON} {bid}: the comparison is dated before the build it compares")
# ---------------------------------------------------------------------------------------------------------------


def brief_id(project):
    """Stable across CRLF/LF checkouts. Covers project decisions, never global role lessons."""
    h = hashlib.sha256()
    for rel in ("PROGRESS-AND-DECISIONS.md", ".olympus/00-owner-words.md"):
        path = os.path.join(project, rel)
        if not os.path.isfile(path):
            return None
        h.update(rel.encode() + b"\0" + read(path).encode("utf-8") + b"\0")
    return h.hexdigest()


def check_run(project):
    """Run discipline for a project with `.olympus/` (rules A to K of the incident record)."""
    ol = os.path.join(project, ".olympus")
    if not os.path.isdir(ol):
        return
    owp = os.path.join(ol, "00-owner-words.md")
    ow = read(owp) if os.path.isfile(owp) else ""
    if not ow:
        bad.append("missing .olympus/00-owner-words.md: every owner instruction, verbatim, appended as it arrives (rule I)")
    elif not re.search(r"^(## \S|\d+\.\s+\S)", ow, re.M) or \
            not re.search(r"^>[ \t]*\S|\"[^\"\n]{3,}\"|\u00ab[^\u00bb\n]{3,}\u00bb", ow, re.M):
        bad.append("00-owner-words.md: entries ('## <date time> - <channel>' or numbered) must carry the owner's "
                   "words verbatim, as '> ' lines or in quotation marks")
    pp = os.path.join(ol, "00-run-plan.md")
    if not os.path.isfile(pp):
        bad.append("missing .olympus/00-run-plan.md (written at step 0, before any agent)")
        return
    plan = check_plan(pp)
    if not isinstance(plan, dict):
        return
    ph = [p for p in (plan.get("phases") or []) if isinstance(p, dict)]
    design = _is_design_work(plan)
    if "brief_sha256" in plan and (not plan["brief_sha256"] or plan["brief_sha256"] != brief_id(project)):
        bad.append("stale project decisions: reconcile owner words and PROGRESS-AND-DECISIONS.md before revising the plan")
    if ow and AMBITION_WORDS.search(ow) and plan.get("ambition") != "high":
        bad.append("00-owner-words.md asks for impressive work (" + AMBITION_WORDS.search(ow).group(0)
                   + "); the run plan must say ambition 'high' (rule D)")
    rj = os.path.join(ol, "run.json")
    run = (_load_json(rj, ".olympus/run.json") if os.path.isfile(rj) else None) or {}
    hashes = run.get("artifact_hashes") if isinstance(run.get("artifact_hashes"), dict) else {}

    def done(p):
        outs = _paths(p, "outputs")
        return p.get("id") in hashes or bool(outs) and all(os.path.exists(os.path.join(project, o)) for o in outs)

    check_skills_applied(project, plan, done)
    check_memory_after_verdict(ow)
    sap = os.path.join(ol, "skills-applied.json")
    sa = (_load_json(sap, ".olympus/skills-applied.json") if os.path.isfile(sap) else None) or {}
    sa_records = sa.get("records") if isinstance(sa.get("records"), list) else []
    if design:
        row = _row(plan)
        check_readiness(project, plan, ph, done, ow, row, sa_records)
        check_default_skills(project, ph, done, row, sa_records)
        check_critic_comparisons(project, ph, done, sa_records)
    refs = plan.get("references") if isinstance(plan.get("references"), list) else []
    design_done = any(done(p) for p in ph if p.get("agent") == "design-engineer"
                      or any(_has_out(p, s) for s in ("DESIGN.md", "06-build-plan.md", "02-concepts.md")))
    if (refs or design) and (design_done or os.path.isfile(os.path.join(ol, "01-reference-study.md"))):
        check_reference_study(project, refs)
    if story_gate.required(plan) and (design_done or any(os.path.exists(os.path.join(ol, name)) for name in
            (story_gate.FILE, READINESS, "04-visual-direction.json", "05-asset-manifest.md", "06-build-plan.md"))):
        finished = os.path.isfile(os.path.join(ol, "10-finish-review.md")) or any(
            done(p) and _is_publish(p) for p in ph)
        bad.extend("Story: " + error for error in story_gate.check(project, finished, plan))
    bpp = os.path.join(ol, "06-build-plan.md")
    bp = read(bpp) if os.path.isfile(bpp) else ""
    if bp:
        check_build_plan(project, design)
    builds = [p for p in ph if p.get("agent") == "design-engineer"]
    e_date = g_date = None
    pv = plan.get("preview_before_gate_e") if isinstance(plan.get("preview_before_gate_e"), dict) else {}
    pv_ok = bool(str(pv.get("quote", "")).strip()) and _norm(pv.get("quote")) in _norm(ow)
    if pv and not pv_ok:
        bad.append("run plan: preview_before_gate_e must quote the owner's order verbatim from 00-owner-words.md")
    gated = [p for p in builds if done(p) and not (pv_ok and p.get("preview"))]
    if design and gated:
        e_date = check_visual_direction(project, plan, ow)
        if run.get("gate_e") == "pending":
            bad.append("run.json: gate_e is pending, but build phase(s) "
                       + ", ".join(str(p.get("id")) for p in gated) + " ran (rule E; a preview before Gate E needs "
                       "preview: true and the owner's order in preview_before_gate_e)")
    if design and builds and all(done(p) for p in builds):
        g_date = check_impact_gate(project, plan, bp)
    fr = os.path.join(ol, "10-finish-review.md")
    if design and os.path.isfile(fr):
        sec = _section(read(fr), "Comparison with the reference")
        if sec is None or "11-impact-gate" not in sec:
            bad.append("10-finish-review.md: '## Comparison with the reference' citing 11-impact-gate.json; a score "
                       "is reported only together with the comparison (rule H)")
    pub = run.get("publication") if isinstance(run.get("publication"), dict) else {}
    if pub.get("status") == "published" and design:
        if not e_date or not g_date:
            bad.append("run.json: published, but Gate E is not approved or Gate G has not passed (rule J)")
        elif pub.get("approved_by") == "advance-approval" and not (e_date <= str(pub.get("at", "")) and g_date <= str(pub.get("at", ""))):
            bad.append("run.json: an advance approval to publish covers only a build that passed E and G before "
                       "publication.at (rule J)")
    q = str(plan.get("merge_approved_by_owner") or "").strip()
    if q and _norm(q) not in _norm(ow):
        bad.append("run plan: merge_approved_by_owner must quote 00-owner-words.md verbatim (rule K)")


def routed_skills(plan):
    row = _row(plan) or {}
    for role, skills in (row.get("default_skills") or {}).items():
        agent = "director" if role == "design-director" else role
        if not any(p.get("agent") == agent for p in plan["phases"]):
            continue
        for sk in skills:
            yield agent, sk, "default"
    for p in plan["phases"]:
        if p.get("skill"):
            yield p["agent"], p["skill"], p["id"]


def route_report(plan):
    catalog = json.load(open(os.path.join(REGISTRY, "skill-map.json"), encoding="utf-8"))
    makes = {s["skill"]: s["produces"] for s in catalog["skills"]}
    print("Selected by plan only. No activation or application inferred.")
    handoff = plan.get("copy_handoff")
    if handoff:
        print(f"writer / upstream / {handoff['skill_path']} -> {handoff['output']}")
    for role, sk, source in routed_skills(plan):
        path = _library_skill_path(sk)
        origin = "bundled" if path else "external, host evidence required"
        print(f"{role} / {source} / {sk} [{origin}] -> {makes.get(sk, 'unknown output')}")
    optional = set((_row(plan) or {}).get("skills", [])) - {s for _,s,_ in routed_skills(plan)}
    print("Optional, not selected:", ", ".join(sorted(optional)) or "none")


def before_build(project):
    from readiness_hook import plan_json
    project = check_project(project)
    ol = os.path.join(project, ".olympus")
    pp = os.path.join(ol, "00-run-plan.md")
    if not os.path.isfile(pp):
        bad.append("missing .olympus/00-run-plan.md before build")
        return
    check_run(project)
    plan = plan_json(pp)
    if bad or not isinstance(plan, dict):
        return
    ph = plan["phases"]
    builds = [p for p in ph if p.get("agent") == "design-engineer"]
    if not builds:
        bad.append("no design-engineer build phase scheduled")
        return
    if story_gate.required(plan):
        if not plan.get("brief_sha256"):
            bad.append("cinematic plan needs brief_sha256 from --brief-id after reconciling project decisions")
        bad.extend("Story: " + e for e in story_gate.check(project, plan=plan))
        for phase in ph:
            if phase.get("skill") == story_gate.SKILL:
                for output in _paths(phase, "outputs"):
                    if not _resolve(project, output):
                        bad.append(f"story prerequisite missing: {output}")
    rp = os.path.join(ol, READINESS)
    if os.path.isfile(rp):
        for name in ("00-run-plan.md", "00-owner-words.md", story_gate.FILE, "06-build-plan.md"):
            path = os.path.join(ol, name)
            if os.path.isfile(path) and os.path.getmtime(path) > os.path.getmtime(rp):
                bad.append(f"readiness is older than {name}")
    ow = read(os.path.join(ol, "00-owner-words.md"))
    # Validate the upcoming build even when there are no build outputs to trigger --project.
    if os.path.isfile(rp):
        current = next((p for p in builds if not all(_resolve(project, out) for out in _paths(p, "outputs"))), builds[-1])
        check_readiness(project, plan, ph, lambda p: p is current, ow, _row(plan), [])
    else:
        bad.append(f"missing {READINESS} before build")
    if _is_design_work(plan):
        for name in ("01-reference-study.md", "06-build-plan.md"):
            if not os.path.isfile(os.path.join(ol, name)):
                bad.append(f"missing {name} before build")
        if not (all(p.get("preview") for p in builds) and plan.get("preview_before_gate_e")):
            if os.path.isfile(os.path.join(ol, "04-visual-direction.json")):
                check_visual_direction(project, plan, ow)
            else:
                bad.append("missing rendered direction approval before build")


def main(argv):
    if argv[:1] == ["--brief-id"]:
        digest = brief_id(argv[1]) if len(argv) == 2 else None
        print(digest or "Missing owner words or decision history")
        return int(not digest)
    if argv[:1] in (["--routes"], ["--before-build"]):
        if len(argv) != 2:
            print("usage: verify.py --routes|--before-build <project>")
            return 2
        if argv[0] == "--routes":
            pp = os.path.join(argv[1], ".olympus", "00-run-plan.md")
            if not os.path.isfile(pp):
                print("FAIL  Missing run plan")
                return 1
            plan = check_plan(pp)
            if not bad:
                route_report(plan)
        else:
            before_build(argv[1])
            if not bad:
                print("PASS  Build prerequisites. No quality, spend or publication approval implied.")
        for issue in dict.fromkeys(bad):
            print("FAIL ", issue)
        return int(bool(bad))
    if argv[:1] == ["--story"]:
        if len(argv) not in (2, 3) or (len(argv) == 3 and argv[2] != "--finish"):
            print("usage: verify.py --story <project> [--finish]")
            return 2
        from readiness_hook import plan_json
        plan = plan_json(os.path.join(argv[1], ".olympus", "00-run-plan.md"))
        issues = story_gate.check(argv[1], "--finish" in argv, plan)
        for error in issues:
            print("FAIL  Story:", error)
        if not issues:
            print("PASS  Story structure" + (" and review evidence" if "--finish" in argv else "") +
                  ". This does not certify the quality of the writing or approve a release.")
        return int(bool(issues))
    if argv[:1] == ["--plan"]:
        if len(argv) < 2:
            print(__doc__)
            return 2
        if not os.path.isfile(argv[1]):
            print(f"FAIL  run plan not found: {argv[1]}")
            return 1
        check_plan(argv[1])
        path = argv[1]
        for b in bad:
            print("FAIL ", b)
        print(f"\nCLEAN (run plan {path})" if not bad else f"\n{len(bad)} problem(s)")
        return 1 if bad else 0
    if argv[:1] == ["--mobile"]:
        gate = os.path.join(LIB, "gates", "mobile", "mobile_gate.py")
        if len(argv) < 2 or not os.path.isfile(gate):
            print("usage: verify.py --mobile <project>   (checker: " + gate + ")")
            return 2
        if "--rules-only" in argv:
            print("verify.py --mobile checks a project; --rules-only is for fixtures, run mobile_gate.py directly")
            return 2
        return subprocess.call([sys.executable, gate] + argv[1:])
    if argv[:1] == ["--project"]:
        if len(argv) < 2:
            print(__doc__)
            return 2
        path = check_project(argv[1])
        check_run(path)
        label = f"project context and run discipline {path}"
    else:
        folders, reg = check_library()
        check_system(reg)
        check_shipyard(reg)
        check_work_types(reg, check_references())
        check_starters()
        check_memory_and_map(reg)
        print(f"skills {len(folders)} | registry records {len(reg)}")
        label = "library + system"
    for w_ in warn:
        print("WARN ", w_)
    for b in bad:
        print("FAIL ", b)
    print(f"\nCLEAN ({label})" if not bad else f"\n{len(bad)} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
