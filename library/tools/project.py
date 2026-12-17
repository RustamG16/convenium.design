#!/usr/bin/env python3
"""project.py — project library/ into the host trees. stdlib only.

    python library/tools/project.py <claude|codex|ship|digest|plugin|shipyard|all> [--dry-run]

A generated tree is disposable: editing one is a defect; this overwrites it. Every generated
root carries GENERATED.md (source + rebuild command) and MANIFEST.txt (every file written).

Delete budget: a file is deleted only if its exact path is in that root's previous
MANIFEST.txt AND the root has a GENERATED.md. Anything else is a hard halt. On a first run
(no MANIFEST.txt) the generator writes only and deletes nothing.
"""
import hashlib, json, os, re, shutil, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, "library")
REG_PATH = os.path.join(LIB, "registry", "skills.registry.json")

REG = json.load(open(REG_PATH, encoding="utf-8"))
# normalise `enabled` from phase before any projection emits it: pipeline-routed skills
# are enabled, the unrouted capability library is not. convenium_design_get_context filters on this.
for _r in REG:
    _r["enabled"] = _r.get("phase") != "unrouted"

BY_ID = {r["id"]: r for r in REG}
REGISTRY = {"skills": REG,
            "tools": json.load(open(os.path.join(LIB, "registry", "tools.json"), encoding="utf-8")),
            "plugins": json.load(open(os.path.join(LIB, "registry", "plugins.json"), encoding="utf-8")),
            "presets": json.load(open(os.path.join(LIB, "registry", "presets.json"), encoding="utf-8"))}

AGENTS_DIR = os.path.join(LIB, "agents")
AGENTS = {}
for f in sorted(os.listdir(AGENTS_DIR)):
    if not f.endswith(".md") or f == "README.md":
        continue
    txt = open(os.path.join(AGENTS_DIR, f), encoding="utf-8").read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", txt, re.S)
    fm = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip()
    body = m.group(2)
    body = re.sub(r"^# .+?\n\n", "", body, count=1, flags=re.S)  # drop the "# name" heading
    AGENTS[f[:-3]] = {"fm": fm, "body": body.strip("\n")}

READONLY_TOOLS = "Read, Glob, Grep, Bash, WebFetch, Skill"   # Skill: the packet names ONE SKILL.md to open
WRITE_TOOLS = READONLY_TOOLS + ", Write, Edit, NotebookEdit"


class Plan:
    def __init__(self, root_abs, source_desc, rebuild_cmd):
        self.root = root_abs
        self.source = source_desc
        self.rebuild = rebuild_cmd
        self.files = {}   # relpath (posix, from root) -> str content

    def add(self, rel, content):
        self.files[rel.replace("\\", "/")] = content

    # ---- manifest / delete budget --------------------------------------
    def _manifest_path(self):
        return os.path.join(self.root, "MANIFEST.txt")

    def _prev_manifest(self):
        p = self._manifest_path()
        if not os.path.isfile(p):
            return None
        return set(l.strip() for l in open(p, encoding="utf-8") if l.strip())

    def _has_generated_md(self):
        return os.path.isfile(os.path.join(self.root, "GENERATED.md"))

    def _existing_managed(self, managed_pred):
        out = set()
        for dp, _, fns in os.walk(self.root):
            for fn in fns:
                ap = os.path.join(dp, fn)
                rel = os.path.relpath(ap, self.root).replace("\\", "/")
                if managed_pred(rel):
                    out.add(rel)
        return out

    def reconcile(self, managed_pred):
        """returns (writes, deletes, halt_reason|None)"""
        planned = set(self.files) | {"GENERATED.md", "MANIFEST.txt"}
        existing = self._existing_managed(managed_pred)
        writes = []
        for rel, content in sorted(self.files.items()):
            ap = os.path.join(self.root, rel)
            old = open(ap, encoding="utf-8").read() if os.path.isfile(ap) else None
            if old != content:
                writes.append(rel)
        stale = sorted(existing - planned)
        prev = self._prev_manifest()
        if prev is None:
            return writes, [], None            # first run: write only
        if stale and not self._has_generated_md():
            return writes, stale, f"{self.root}: {len(stale)} stale file(s) but no GENERATED.md"
        illegal = [s for s in stale if s not in prev]
        if illegal:
            return writes, stale, (f"{self.root}: refuse to delete {len(illegal)} file(s) not in "
                                   f"previous MANIFEST.txt: " + ", ".join(illegal[:8]))
        return writes, stale, None

    def apply(self, managed_pred, dry_run):
        writes, deletes, halt = self.reconcile(managed_pred)
        tag = "[dry-run] " if dry_run else ""
        print(f"{tag}{os.path.relpath(self.root, ROOT)}: {len(writes)} write(s), {len(deletes)} delete(s)")
        if halt:
            print("  HALT:", halt)
            return False
        if dry_run:
            for w in writes[:6]:
                print("   +", w)
            if len(writes) > 6:
                print(f"   … +{len(writes) - 6} more")
            for d in deletes:
                print("   -", d)
            return True
        for rel, content in self.files.items():
            ap = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(ap), exist_ok=True)
            write_text(ap, content)
        for rel in deletes:
            os.remove(os.path.join(self.root, rel))
        # prune now-empty dirs
        for dp, dns, fns in os.walk(self.root, topdown=False):
            if not os.listdir(dp) and dp != self.root:
                os.rmdir(dp)
        man = sorted(self.files) + ["GENERATED.md", "MANIFEST.txt"]
        write_text(os.path.join(self.root, "GENERATED.md"),
                   f"# GENERATED — do not edit\n\nSource: {self.source}\nRebuild: `{self.rebuild}`\n\n"
                   f"Every file listed in `MANIFEST.txt` is overwritten on each rebuild. Hand edits are lost.\n")
        write_text(os.path.join(self.root, "MANIFEST.txt"), "\n".join(sorted(set(man))) + "\n")
        return True


def write_text(path, content, attempts=5):
    """Write LF text. Retries briefly: on Windows a running host (e.g. a Claude Code
    session watching .claude/skills) can hold a file open and fail the write with EINVAL."""
    for i in range(attempts):
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(content)
            return
        except OSError:
            if i == attempts - 1:
                raise
            time.sleep(0.5 * (i + 1))


def copy_skill_body(sid):
    """return {relpath: content} for every file in the library skill folder."""
    rec = BY_ID[sid]
    src = os.path.join(LIB, "skills", rec["category"], sid)
    out = {}
    for dp, _, fns in os.walk(src):
        for fn in fns:
            ap = os.path.join(dp, fn)
            rel = os.path.relpath(ap, src).replace("\\", "/")
            try:
                out[rel] = open(ap, encoding="utf-8").read()
            except UnicodeDecodeError:
                out[rel] = open(ap, encoding="utf-8", errors="replace").read()
    return out


CLAUDE_LOCATE = ("> **Where Convenium.Design lives.** Paths such as `AGENTS.md`, `START-HERE.md`, `templates/` "
                 "and `library/` are relative to the Convenium.Design folder: `${CLAUDE_PLUGIN_ROOT}` when Convenium.Design "
                 "is installed as a plugin, otherwise the folder named in the project's "
                 "`.olympus/APOLLO.md`, or the current repository when you are working inside Convenium.Design.\n\n")
CODEX_LOCATE = ("Where Convenium.Design lives: paths such as AGENTS.md, START-HERE.md, templates/ and library/ are "
                "relative to the Convenium.Design folder named in the project's .olympus/APOLLO.md, or the current "
                "repository when working inside Convenium.Design.\n\n")


def claude_agent(name):
    a = AGENTS[name]
    ro = a["fm"].get("access") == "read-only"
    body = CLAUDE_LOCATE + re.sub(r"\$([a-z][a-z0-9-]+)",
                                  lambda m: f"the *{m.group(1)}* skill (Skill tool)", a["body"])
    fm = ["---", f"name: {name}", f"description: {a['fm']['description']}",
          f"tools: {READONLY_TOOLS if ro else WRITE_TOOLS}"]
    if a["fm"].get("model"):          # the model rule in AGENTS.md: planner/builder/reader tier per agent
        fm.append(f"model: {a['fm']['model']}")
    # `routes:` is deliberately NOT projected as `skills:` — Claude Code preloads every listed
    # skill body at spawn, which would defeat one-body-per-phase. The packet names the one path.
    fm += ["---", "", body, ""]
    return "\n".join(fm)


def codex_agent(name):
    a = AGENTS[name]
    lines = [f'name = "{name}"', f'description = "{a["fm"]["description"]}"']
    if a["fm"].get("access") == "read-only":
        lines.append('sandbox_mode = "read-only"')
    lines.append('developer_instructions = """')
    lines.append(CODEX_LOCATE + a["body"])
    lines.append('"""')
    return "\n".join(lines) + "\n\n"


# ------------------------------------------------- Claude projection policy
# Claude Code loads every SKILL.md description of an enabled plugin into every turn.
# Lean workflow, Phase 1 (17 Dec 2026): two Claude plugins from one library.
#   core      (.claude/skills, .claude/agents)      the default, at most 25 skills, one skill per job
#   extended  (extended/skills, extended/agents)    installed only when needed
# Skills that are also installed on the owner's machine as their own plugins are projected to neither:
# that plugin is their one source (PLUGIN_SOURCED). They stay in library/ for the Codex host.
CORE_SKILLS = {
    "lead",                             # the Design lead: the playbook Caelum opens (Step 3)
    "olympus-design-director",          # orchestration
    "reference-deconstruction",         # reference study
    "ux-evidence-audit",                # audit of an existing page
    "cinematic-copy-handoff",           # visitor story
    "concept-studio",                   # the one direction
    "asset-director",                   # asset manifest
    "higgsfield-generate",              # assets: the one Higgsfield skill
    "scroll-scrubbed-visual-sequence",  # scroll film on the page
    "blender-scroll-scenes",            # film scenes
    "mobile-web-app",                   # phone first
    "visual-qa",                        # browser QA
}
CORE_SKILL_LIMIT = 25
PLUGIN_SOURCED = {
    "gsap-core", "gsap-frameworks", "gsap-performance", "gsap-plugins", "gsap-react",
    "gsap-scrolltrigger", "gsap-timeline", "gsap-utils", "impeccable", "emil-design-eng",
    "grill-me", "grilling", "grill-with-docs", "domain-modeling",
} | {r["id"] for r in REG if r["id"].startswith("superpowers-")}
# planner, builder, reviewer. site-critic is a verbatim Claude agent file (library/agents/verbatim/).
CORE_AGENTS = {"design-director", "design-engineer"}
VERBATIM_AGENTS_DIR = os.path.join(AGENTS_DIR, "verbatim")
CORE_VERBATIM_AGENTS = {"site-critic"}
EXTENDED_ROOT = os.path.join(ROOT, "extended")


def claude_tier(r):
    """'core', 'extended' or None (not projected to Claude)."""
    if "claude" not in r["hosts"] or r["status"] == "stub" or r["id"] in PLUGIN_SOURCED:
        return None
    return "core" if r["id"] in CORE_SKILLS else "extended"


def verbatim_agents():
    if not os.path.isdir(VERBATIM_AGENTS_DIR):
        return {}
    return {f[:-3]: open(os.path.join(VERBATIM_AGENTS_DIR, f), encoding="utf-8").read()
            for f in sorted(os.listdir(VERBATIM_AGENTS_DIR)) if f.endswith(".md")}


# ---------------------------------------------------------------- targets
def build_claude(dry):
    ok = True
    core = [r for r in REG if claude_tier(r) == "core"]
    if len(core) > CORE_SKILL_LIMIT:
        print(f"  HALT: core plugin has {len(core)} skills (limit {CORE_SKILL_LIMIT})")
        return False
    vb = verbatim_agents()
    for tier, root in (("core", os.path.join(ROOT, ".claude")), ("extended", EXTENDED_ROOT)):
        ps = Plan(os.path.join(root, "skills"),
                  f"library/skills ({tier} tier; see claude_tier in project.py)",
                  "python library/tools/project.py claude")
        for r in REG:
            if claude_tier(r) != tier:
                continue
            for rel, c in copy_skill_body(r["id"]).items():
                ps.add(f"{r['id']}/{rel}", c)
        ok &= ps.apply(lambda rel: True, dry)

        pa = Plan(os.path.join(root, "agents"),
                  f"library/agents ({tier} tier)", "python library/tools/project.py claude")
        for name in AGENTS:
            if (name in CORE_AGENTS) == (tier == "core"):
                pa.add(f"{name}.md", claude_agent(name))
        for name, txt in vb.items():
            if (name in CORE_VERBATIM_AGENTS) == (tier == "core"):
                pa.add(f"{name}.md", txt)
        ok &= pa.apply(lambda rel: rel.endswith(".md"), dry)
    return ok


def build_codex(dry):
    ok = True
    ps = Plan(os.path.join(ROOT, ".agents", "skills"),
              "library/skills (hosts includes 'codex')",
              "python library/tools/project.py codex")
    for r in REG:
        if "codex" not in r["hosts"] or r["status"] == "stub":
            continue
        for rel, c in copy_skill_body(r["id"]).items():
            ps.add(f"{r['id']}/{rel}", c)
    ok &= ps.apply(lambda rel: True, dry)

    pa = Plan(os.path.join(ROOT, ".codex", "agents"),
              "library/agents", "python library/tools/project.py codex")
    for name in AGENTS:
        pa.add(f"{name}.toml", codex_agent(name))
    ok &= pa.apply(lambda rel: rel.endswith(".toml"), dry)
    return ok


def build_ship(dry):
    """The console's data file: ship/data/ship-data.js, joined from the library.

    The 2D ship console (ship/index.html) is hand-authored source; this is the only
    generated file it reads. Crew identities come from registry/crew.json, workflows
    (the ships) from registry/workflows.json, loadout slots from registry/slots.json,
    agents from library/agents frontmatter and skills from the registry — so any
    change to those sources reaches the user's console by rerunning this target.
    """
    crew = json.load(open(os.path.join(LIB, "registry", "crew.json"), encoding="utf-8"))
    workflows = json.load(open(os.path.join(LIB, "registry", "workflows.json"), encoding="utf-8"))
    slots = json.load(open(os.path.join(LIB, "registry", "slots.json"), encoding="utf-8"))
    doctrines = sorted(d for d in os.listdir(os.path.join(LIB, "doctrines"))
                       if os.path.isdir(os.path.join(LIB, "doctrines", d)))
    agents = []
    for name, a in AGENTS.items():
        skills = [s.strip() for s in a["fm"].get("routes", "").strip("[]").split(",") if s.strip()]
        agents.append({"id": name, "description": a["fm"].get("description", ""),
                       "access": a["fm"].get("access", "write"), "skills": skills})
    skills = [{"id": r["id"], "name": r["name"], "phase": r["phase"], "group": r["group"],
               "defaultOn": bool(r.get("defaultOn")), "routed": r["phase"] != "unrouted",
               "line": r["description"].split(". ")[0][:160]} for r in REG]
    data = {"version": 1,
            "source": "generated by `python library/tools/project.py ship` from library/ — do not edit",
            "crew": crew["crew"], "workflows": workflows, "slots": slots.get("slots", []),
            "agents": agents, "skills": skills, "doctrines": doctrines}
    content = ("// GENERATED by `python library/tools/project.py ship` — do not edit.\n"
               "// Sources: library/registry/{crew,workflows,slots}.json, library/agents/, the skills registry.\n"
               "window.CONVENIUM_SHIP_DATA = "
               + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")
    target = os.path.join(ROOT, "ship", "data", "ship-data.js")
    if not dry:
        os.makedirs(os.path.dirname(target), exist_ok=True)
    write_if_changed(target, content, dry, "ship console data")
    return True


def shipyard_sources():
    """Every library file the Shipyard knowledge base is joined from, as repo-relative posix paths."""
    rels = [f"library/registry/{n}.json" for n in ("skills.registry", "crew", "workflows", "slots",
                                                   "plugins", "tools", "artifacts")]
    rels += [f"library/agents/{n}.md" for n in sorted(AGENTS)]
    doctrines = os.path.join(LIB, "doctrines")
    for d in sorted(os.listdir(doctrines)):
        if os.path.isdir(os.path.join(doctrines, d)):
            rels += [f"library/doctrines/{d}/{n}" for n in ("profile.json", "design.md")]
    return rels


def shipyard_source_hash():
    """sha256 of the sources. Hashed as text with LF line ends, so a CRLF checkout agrees."""
    h = hashlib.sha256()
    for rel in shipyard_sources():
        h.update(rel.encode("utf-8") + b"\0")
        h.update(open(os.path.join(ROOT, rel), encoding="utf-8").read().encode("utf-8") + b"\0")
    return h.hexdigest()


def artifact_for(rec, families, overrides, slotted):
    """One registry skill -> its artifact: family from category, tier from real registry state."""
    fam = families[rec["category"]]
    if rec["phase"] != "unrouted":
        tier = "core"
    elif rec["id"] in slotted:
        tier = "swappable"
    elif rec["status"] == "active":
        tier = "library"
    else:
        tier = "dormant"
    title = " ".join(w.capitalize() for w in rec["name"].replace("-", " ").split())
    over = overrides.get(rec["id"], {})
    return {"family": fam["id"], "familyName": fam["name"], "pigment": fam["pigment"], "tier": tier,
            "name": over.get("name") or f"{fam['name']} of {title}", "lore": over.get("lore"),
            "defaultAnchor": fam["defaultAnchor"], "autoPlace": fam["autoPlace"]}


def build_shipyard(dry):
    """Shipyard's knowledge base: shipyard/public/data/knowledge-base.json, joined from the library.

    The second consumer of the registry after the 2D console. Deterministic (no timestamps), so
    a rebuild with unchanged sources writes nothing; `sourceHash` lets verify.py prove freshness.
    """
    if not os.path.isdir(os.path.join(ROOT, "shipyard")):
        print("  shipyard/ not present in this repo (split into its own repo) - skipped")
        return True
    reg_dir = os.path.join(LIB, "registry")
    load = lambda n: json.load(open(os.path.join(reg_dir, n), encoding="utf-8"))
    arts, crew, workflows, slots = load("artifacts.json"), load("crew.json"), load("workflows.json"), load("slots.json")
    families = {f["category"]: f for f in arts["families"]}
    slot_rows = {}
    for slot in slots.get("slots", []):
        for c in slot.get("candidates", []):
            slot_rows.setdefault(c["skill"], []).append({"slot": slot["id"], "changes": c.get("changes", "")})
    agents, routed_by = [], {}
    for name, a in AGENTS.items():
        routes = [s.strip() for s in a["fm"].get("routes", "").strip("[]").split(",") if s.strip()]
        for sk in routes:
            routed_by.setdefault(sk, []).append(name)
        act = re.search(r"\*\*Phase:\*\*\s*`([a-z-]+)`\s*·\s*\*\*Priority:\*\*\s*(\d+)", a["body"])
        when = re.search(r"\*\*Activate when:\*\*\s*(.+)", a["body"])
        agents.append({"id": name, "description": a["fm"].get("description", ""),
                       "access": a["fm"].get("access", "write"), "model": a["fm"].get("model"),
                       "routes": routes, "phase": act.group(1) if act else None,
                       "priority": int(act.group(2)) if act else None,
                       "activateWhen": when.group(1).strip() if when else None})
    # v2 (Shipyard live library): an unknown family or route is a loud failure that names every
    # problem, never a silent skip -- a skill that vanished from the knowledge base looked like a UI bug.
    problems = [f"skill {r['id']}: category {r['category']!r} has no artifact family in artifacts.json"
                for r in REG if r["category"] not in families]
    reg_ids = {r["id"] for r in REG}
    ext_path = os.path.join(reg_dir, "external-skills.json")
    ext = json.load(open(ext_path, encoding="utf-8")) if os.path.isfile(ext_path) else {}
    external = set(ext.get("plugin", [])) | set(ext.get("builtin", []))
    problems += [f"agent {name}: route {sk!r} is neither a registry skill nor a declared external skill"
                 for sk, names in routed_by.items() if sk not in reg_ids and sk not in external for name in names]
    if problems:
        print("  shipyard knowledge base NOT written:")
        for pr in problems:
            print(f"   - {pr}")
        return False
    skills = []
    for r in REG:
        skills.append({"id": r["id"], "name": r["name"], "phase": r["phase"], "group": r["group"],
                       "category": r["category"], "hosts": r["hosts"], "status": r["status"],
                       "defaultOn": bool(r.get("defaultOn")), "description": " ".join(r["description"].split()),
                       "skillPath": f"library/skills/{r['category']}/{r['id']}/SKILL.md",
                       "artifact": artifact_for(r, families, arts.get("overrides", {}), slot_rows),
                       "routedBy": routed_by.get(r["id"], []), "slots": slot_rows.get(r["id"], [])})
    doctrines = []
    ddir = os.path.join(LIB, "doctrines")
    for d in sorted(os.listdir(ddir)):
        if not os.path.isdir(os.path.join(ddir, d)):
            continue
        prof = json.load(open(os.path.join(ddir, d, "profile.json"), encoding="utf-8"))
        lines = open(os.path.join(ddir, d, "design.md"), encoding="utf-8").read().split("\n\n")
        doctrines.append({"id": d, "displayName": prof.get("displayName", d), "title": lines[0].lstrip("# ").strip(),
                          "summary": " ".join(lines[1].split()) if len(lines) > 1 else "",
                          "avoidList": prof.get("avoidList", []), "designPath": f"library/doctrines/{d}/design.md"})
    data = {"schema": "shipyard.kb.v1",
            "source": "generated by `python library/tools/project.py shipyard` from library/ — do not edit",
            "sourceHash": shipyard_source_hash(),
            "anchors": arts["anchors"], "anchorRule": arts["anchorRule"], "tiers": arts["tiers"],
            "families": arts["families"], "skills": skills, "agents": agents, "crew": crew["crew"],
            "workflows": {"default": workflows["default"], "ships": workflows["ships"]},
            "slots": slots.get("slots", []), "doctrines": doctrines,
            "plugins": load("plugins.json"), "tools": load("tools.json")}
    target = os.path.join(ROOT, "shipyard", "public", "data", "knowledge-base.json")
    if not dry:
        os.makedirs(os.path.dirname(target), exist_ok=True)
    write_if_changed(target, json.dumps(data, indent=1, ensure_ascii=False) + "\n", dry, "shipyard knowledge base")
    return True


def build_digest(dry):
    target = os.path.join(LIB, "registry", "ROUTING-DIGEST.md")
    active = [r for r in REG if r["phase"] != "unrouted"]
    order = {"always": 0, "diagnose": 1, "direct": 2, "prepare": 3, "build": 4, "verify": 5}
    active.sort(key=lambda r: (order.get(r["phase"], 9), r["id"]))
    lines = ["# Routing digest", "",
             "One line per pipeline-active skill. Route from this table, then follow the "
             "two-stage skill-loading rule in `AGENTS.md`.",
             f"Unrouted skills ({sum(1 for r in REG if r['phase']=='unrouted')}) are in "
             "`UNROUTED.md` — capabilities, invoked explicitly, not part of the pipeline.", "",
             "**default** marks the default loadout (`AGENTS.md` § Default loadout).", "",
             "| Skill | Phase | Line |", "|---|---|---|"]
    for r in active:
        d = r["description"].split(". ")[0].replace("|", "\\|")
        if len(d) > 110:
            d = d[:107] + "…"
        mark = " **default**" if r.get("loadout") else ""
        lines.append(f"| `{r['id']}`{mark} | {r['phase']} | {d} |")
    content = "\n".join(lines) + "\n"
    write_if_changed(target, content, dry, f"{len(active)} active skills")

    unrouted = sorted((r for r in REG if r["phase"] == "unrouted"), key=lambda r: (r["category"], r["id"]))
    lines = ["# Unrouted skills", "",
             "Generated by `python library/tools/project.py digest` — do not edit. These skills are "
             "in the library and projected to their hosts, but have no phase in Convenium.Design's pipeline. "
             "They are capabilities, invoked explicitly, and are excluded from `ROUTING-DIGEST.md`.",
             "", f"Count: {len(unrouted)}"]
    cat = None
    for r in unrouted:
        if r["category"] != cat:
            cat = r["category"]
            lines += ["", f"## {cat}", ""]
        d = " ".join(r["description"].split())
        lines.append(f"- `{r['id']}` - {d[:140]}")
    write_if_changed(os.path.join(LIB, "registry", "UNROUTED.md"), "\n".join(lines) + "\n", dry,
                     f"{len(unrouted)} unrouted skills")

    # step 1 of every run: classify the request (source: registry/work-types.json)
    wt = json.load(open(os.path.join(LIB, "registry", "work-types.json"), encoding="utf-8"))
    lines = ["# Work types: classify the request first", "",
             "Generated by `python library/tools/project.py digest` from `registry/work-types.json` — do not edit.", "",
             wt.get("note", ""), "",
             "What every skill makes and which kind of design it suits: [SKILL-MAP.md](SKILL-MAP.md).", "",
             "| Request | work_type | Ambition | Trail / ship | Role files (`library/agents/`) | Skills, one per phase | "
             "References (`library/references/`) | Coverage | Skill map |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in wt.get("requests", []):
        refs = ", ".join(r.get("reference_types") or []) or "the approved design"
        lines.append(f"| {r['label']} | `{r['work_type']}` | {r['ambition']} | {r['trail']} / `{r['ship']}` | "
                     f"{', '.join(r['agents'])} | {', '.join('`' + s + '`' for s in r['skills'])} | {refs} | "
                     f"**{r['coverage']}** | [map](SKILL-MAP.md#by-kind-of-design) |")
    for r in wt.get("requests", []):
        ln = r.get("lean")
        if ln:
            lines += ["", f"## Lane: {r['label']}", "", f"Set `work_type_row: \"{r['id']}\"` in 00-run-plan.md. "
                      "Three gates; the other gates stay for the full trail.", "", "| Gate | Passes when | Proof |",
                      "|---|---|---|"]
            lines += [f"| {g['id']} | {g['passes_when']} | {g['proof']} |" for g in ln["gates"]]
            lines += [""] + [f"- {ln[k]}" for k in ("spend", "agents", "run_plan", "build_order", "other_gates")]
    lines += ["", "## Defaults: stack and skills that apply without being named", "", wt.get("defaults_rule", ""), ""]
    ext = json.load(open(os.path.join(LIB, "registry", "external-skills.json"), encoding="utf-8"))
    plug = set(ext.get("plugin", [])) | set(ext.get("builtin", []))
    for r in wt.get("requests", []):
        st, ds = r.get("default_stack"), r.get("default_skills")
        if not st and not ds:
            continue
        lines += [f"### {r['label']}", "", f"- Stack: {st['summary']}. Starter: `{st.get('starter', 'none')}`."]
        if r.get("interface_default"):
            lines.append(f"- Interface reference (house default unless the owner approves another): "
                         f"`{r['interface_default']}` in `library/references/`.")
        if st.get("note"):
            lines.append(f"- Note: {st['note']}")
        if r.get("run_modes"):
            lines.append(f"- Run modes: {r['run_modes']}")
        for role, sks in ds.items():
            lines.append(f"- {role}: " + ", ".join(f"`{s}`" + (" (plugin)" if s in plug else "") for s in sks))
        gm = r.get("generated_media")
        if gm:
            lines.append(f"- Generated media ({gm['covers']}), by {gm['agent']}: {gm['rule']} {gm['real_people']} "
                         f"{gm['languages']}")
        lines.append("")
    lines += ["Skills marked (plugin) are host plugin skills listed in `registry/external-skills.json`, not bundled "
              "bodies; load them with the host's Skill tool. The others are registry skills.", ""]
    lines += [f"- `{k}`: {v}" for k, v in wt.get("skill_notes", {}).items() if k != "external"]
    lines += ["", "## Known gaps", ""]
    lines += [f"- **{r['label']}** ({r['coverage']}): {r['gaps']}" for r in wt.get("requests", [])
              if r.get("coverage") != "end-to-end"]
    write_if_changed(os.path.join(LIB, "registry", "WORK-TYPES.md"), "\n".join(lines) + "\n", dry,
                     f"{len(wt.get('requests', []))} request types")

    # which skill makes what, for which kind of design (source: registry/skill-map.json)
    sm = json.load(open(os.path.join(LIB, "registry", "skill-map.json"), encoding="utf-8"))
    kinds = sm.get("kinds", [])
    esc = lambda t: str(t).replace("|", "\\|")
    lines = ["# Skill map: what each skill makes and which design it suits", "",
             "Generated by `python library/tools/project.py digest` from `registry/skill-map.json` — do not edit.", "",
             sm.get("note", ""), "",
             "Kinds: " + ", ".join(f"`{k}`" for k in kinds) + ". Default skills per work type: `WORK-TYPES.md`. "
             "Per-agent notes and lessons: `library/agents/memory/`.", "", "## By kind of design", ""]
    for k in kinds:
        ids = [s["skill"] for s in sm["skills"] if k in s.get("good_for", [])]
        lines.append(f"- **{k}** ({len(ids)}): " + ", ".join(f"`{i}`" for i in ids))
    cat = None
    for s in sm["skills"]:
        if s["category"] != cat:
            cat = s["category"]
            lines += ["", f"## {cat}", "", "| Skill | Makes | Good for | Not for | Agents |", "|---|---|---|---|---|"]
        lines.append(f"| `{s['skill']}`{' (plugin)' if s['source'] == 'plugin' else ''} | {esc(s['produces'])} | "
                     f"{', '.join(s.get('good_for') or []) or '-'} | {esc(s.get('not_for') or '-')} | "
                     f"{', '.join(s.get('agents') or []) or '-'} |")
    write_if_changed(os.path.join(LIB, "registry", "SKILL-MAP.md"), "\n".join(lines) + "\n", dry,
                     f"{len(sm['skills'])} skills mapped")
    return True


def write_if_changed(target, content, dry, note):
    old = open(target, encoding="utf-8").read() if os.path.isfile(target) else None
    n = 0 if old == content else 1
    print(f"{'[dry-run] ' if dry else ''}{os.path.relpath(target, ROOT)}: {n} write ({note})")
    if not dry and n:
        write_text(target, content)


PLUGIN_VERSION = "0.4.1"


def build_plugin(dry):
    """Claude Code plugin + single-plugin marketplace, rooted at the repo itself.

    Install: `/plugin marketplace add <this folder | RustamG16/convenium.design>` then
    `/plugin install convenium-design@convenium-design`. Skills become `convenium-design:<id>`, agents `convenium-design:<name>`,
    so nothing collides with same-named personal or plugin skills. `agents` must list
    files (a directory is rejected); `skills` may be a directory.
    """
    plugin = {
        "name": "convenium-design",
        "version": PLUGIN_VERSION,
        "description": ("Convenium.Design core: a planner (design-director), a builder (design-engineer) and a "
                        "blind reviewer (site-critic), with one skill per job for a cinematic website."),
        "author": {"name": "Rustam Gurbanov"},
        "repository": "https://github.com/RustamG16/convenium.design",
        "license": "SEE LICENSE IN third-party/VERSIONS.md",
        "keywords": ["design", "website", "brand", "agents"],
        "skills": "./.claude/skills/",
        "agents": sorted(f"./.claude/agents/{n}.md" for n in CORE_AGENTS | (CORE_VERBATIM_AGENTS & set(verbatim_agents()))),
    }
    ext_agents = sorted([n for n in AGENTS if n not in CORE_AGENTS] +
                        [n for n in verbatim_agents() if n not in CORE_VERBATIM_AGENTS])
    extended = {
        "name": "convenium-design-extended",
        "version": PLUGIN_VERSION,
        "description": ("Convenium.Design extended set: every library skill and agent outside the core plugin. "
                        "Install only when a run needs one of them."),
        "author": {"name": "Rustam Gurbanov"},
        "repository": "https://github.com/RustamG16/convenium.design",
        "license": "SEE LICENSE IN third-party/VERSIONS.md",
        "keywords": ["design", "extended"],
        "skills": "./skills/",
        "agents": [f"./agents/{n}.md" for n in ext_agents],
    }
    market = {
        "name": "convenium-design",
        "owner": {"name": "Rustam Gurbanov"},
        "description": "Convenium.Design design system: the core plugin and the extended plugin, from this repository.",
        "plugins": [{"name": "convenium-design", "source": "./", "description": plugin["description"]},
                    {"name": "convenium-design-extended", "source": "./extended",
                     "description": extended["description"]}],
    }
    d = os.path.join(ROOT, ".claude-plugin")
    de = os.path.join(EXTENDED_ROOT, ".claude-plugin")
    if not dry:
        os.makedirs(d, exist_ok=True)
        os.makedirs(de, exist_ok=True)
    write_if_changed(os.path.join(d, "plugin.json"), json.dumps(plugin, indent=2) + "\n", dry, "plugin manifest")
    write_if_changed(os.path.join(de, "plugin.json"), json.dumps(extended, indent=2) + "\n", dry,
                     "extended plugin manifest")
    write_if_changed(os.path.join(d, "marketplace.json"), json.dumps(market, indent=2) + "\n", dry, "marketplace")
    return True


TARGETS = {"claude": build_claude, "codex": build_codex, "ship": build_ship,
           "digest": build_digest, "plugin": build_plugin, "shipyard": build_shipyard}


def main(argv):
    if not argv or argv[0] not in list(TARGETS) + ["all"]:
        print(__doc__)
        return 2
    dry = "--dry-run" in argv
    names = list(TARGETS) if argv[0] == "all" else [argv[0]]
    ok = True
    for n in names:
        print(f"\n== {n} ==")
        ok &= TARGETS[n](dry)
    print("\n" + ("OK" if ok else "HALT"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
