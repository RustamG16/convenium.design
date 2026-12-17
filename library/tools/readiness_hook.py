#!/usr/bin/env python3
"""Gate R enforcement as a Claude Code PreToolUse hook. stdlib only.

Registered by `library/tools/init_project.py` from `templates/claude-settings.json` into a project's
`.claude/settings.json` (matcher `Agent|Task|Write|Edit|MultiEdit`). Reads the hook JSON on stdin:
`cwd`, `tool_name`, `tool_input` (Agent/Task: `prompt`, `description`, `subagent_type`; Write/Edit: `file_path`).

In a project with `.olympus/` it blocks (exit 2, reason on stderr, which Claude Code shows to the model):
  - starting a subagent whose type is design-engineer, or whose prompt asks to build or implement a page,
    preview, site, section or hero;
  - writing or editing a file under a build folder of the project (`preview*/`, `app/`, `src/`);
unless `.olympus/03-readiness.json` exists, parses, has schema convenium.readiness/1 with checks, is newer than
the last change to `.olympus/00-run-plan.md`, and its latest check lists, for design-director, design-engineer and
independent-critic, the identity (model, memory_file) and every default skill of the run's work-types row with an
accepted mechanism (plugin skills only by the Skill tool), and names an approved style in ui_reference.style. The full
record (tools, interface direction, owner acknowledgement) is checked by `verify.py --project`.
Lean lane: when 00-run-plan.md names `work_type_row: "cinematic-site-lean"`, Gate R's skill checks are replaced by
artifact checks for that project only: a build write or build subagent needs `.olympus/look-approved.json` (names
existing image files), and a write for chapter N (named in `.olympus/current-chapter.json`, order = plan `chapters`)
needs `.olympus/review/<previous chapter>.json` with verdict `pass`. Every other lane is unchanged.
`python readiness_hook.py --selftest` pipes sample events through the hook (pass, block and fail-open cases). Never blocks reads, research subagents, the readiness file or any `.olympus/` write. If the hook itself
fails, it prints a warning and allows (fail open, exit 0).

    echo '{"cwd": "...", "tool_name": "Write", "tool_input": {"file_path": ".../src/App.tsx"}}' | python readiness_hook.py
"""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD_DIRS = re.compile(r"^(preview[^/]*|app|src)(/|$)", re.I)
BUILD_PROMPT = re.compile(r"\b(build|implement|code|develop)\w*\b[^.\n]{0,60}\b(page|preview|site|website|section|hero|"
                          r"homepage|landing|chapter|ui|interface)\b", re.I)
HOW_TO = ("How to fix: write .olympus/03-readiness.json from templates/03-readiness.json in convenium-design "
          "(library/gates/readiness/README.md): load every default skill of the work-types row with the Skill tool "
          "(paste only library skills not installed as plugins), check node, npm, the browser and the stack "
          "packages, name the UI reference and 03-interface-direction.md, print the readiness table and the identity "
          "blocks to the owner, record his acknowledgement, then retry.")


def project_root(start):
    d = os.path.abspath(start)
    while True:
        if os.path.isdir(os.path.join(d, ".olympus")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def is_build_agent(ti):
    if str(ti.get("subagent_type", "")).strip().lower() == "design-engineer":
        return True
    text = " ".join(str(ti.get(k, "")) for k in ("description", "prompt"))
    return "design-engineer" in text.lower() or bool(BUILD_PROMPT.search(text))


def plan_json(path):
    if not os.path.isfile(path):
        return {}
    m = re.search(r"```json\s*\n(.*?)\n```", open(path, encoding="utf-8", errors="replace").read(), re.S)
    try:
        return json.loads(m.group(1)) if m else {}
    except ValueError:
        return {}


def lean_problems(root, plan):
    """Lean cinematic lane (work_type_row cinematic-site-lean): check LOOK and PROOF artifacts, not skill hashes."""
    ol, out = os.path.join(root, ".olympus"), []
    lp = os.path.join(ol, "look-approved.json")
    try:
        look = json.load(open(lp, encoding="utf-8-sig")) if os.path.isfile(lp) else None
    except ValueError:
        look = None
    imgs = (look.get("images") or look.get("files")) if isinstance(look, dict) else None
    if not isinstance(imgs, list) or not imgs:
        out.append("LOOK: .olympus/look-approved.json is missing or does not name the approved image files "
                   '({"images": ["..."]}); nothing is built before the owner approves rendered frames')
    else:
        gone = [i for i in imgs if not os.path.isfile(os.path.join(root, str(i)))]
        if gone:
            out.append("LOOK: look-approved.json names image files that do not exist: " + ", ".join(map(str, gone)))
    chapters = [str(c) for c in (plan.get("chapters") or [])]
    cp = os.path.join(ol, "current-chapter.json")
    try:
        cur = str((json.load(open(cp, encoding="utf-8-sig")) or {}).get("chapter") or "") if os.path.isfile(cp) else ""
    except (ValueError, AttributeError):
        cur = ""
    if cur and cur in chapters and chapters.index(cur) > 0:
        prev = chapters[chapters.index(cur) - 1]
        rp = os.path.join(ol, "review", prev + ".json")
        try:
            verdict = json.load(open(rp, encoding="utf-8-sig")).get("verdict") if os.path.isfile(rp) else None
        except (ValueError, AttributeError):
            verdict = None
        if verdict != "pass":
            out.append(f"PROOF: chapter {cur} cannot be written: .olympus/review/{prev}.json is missing or its "
                       "verdict is not pass (the outside reviewer must pass the previous chapter)")
    elif chapters and cur not in chapters:
        out.append("PROOF: name the chapter being built in .olympus/current-chapter.json "
                   f'({{"chapter": "<id>"}}, one of: {", ".join(chapters)})')
    return out


def is_lean(root):
    plan = plan_json(os.path.join(root, ".olympus", "00-run-plan.md"))
    return plan if isinstance(plan, dict) and plan.get("work_type_row") == "cinematic-site-lean" else None


def problems(root):
    lean = is_lean(root)
    if lean:
        return lean_problems(root, lean)
    sys.path.insert(0, HERE)
    import verify                                     # shared rules: rows, plugin detection
    ol = os.path.join(root, ".olympus")
    rp, pp = os.path.join(ol, "03-readiness.json"), os.path.join(ol, "00-run-plan.md")
    if not os.path.isfile(rp):
        return ["there is no .olympus/03-readiness.json (Gate R has not run)"]
    try:
        rd = json.load(open(rp, encoding="utf-8-sig"))
    except ValueError as e:
        return [f".olympus/03-readiness.json is not valid JSON ({e})"]
    if not isinstance(rd, dict) or rd.get("schema") != "convenium.readiness/1" or not rd.get("checks"):
        return [".olympus/03-readiness.json needs schema convenium.readiness/1 and at least one check"]
    out = []
    if os.path.isfile(pp) and os.path.getmtime(rp) < os.path.getmtime(pp):
        out.append(".olympus/03-readiness.json is older than the last change to .olympus/00-run-plan.md; "
                   "re-run the readiness check for the changed plan")
    plan = plan_json(pp)
    if not isinstance(plan, dict) or not plan.get("phases"):
        return ["Gate R needs a readable 00-run-plan.md with phases before a build"]
    row = verify._row(plan)
    if verify.story_gate.required(plan):
        if not plan.get("brief_sha256") or plan["brief_sha256"] != verify.brief_id(root):
            out.append("missing or stale project decisions, reconcile the plan")
        out.extend(verify.story_gate.phase_errors(plan))
        out.extend(verify.story_gate.check(root, plan=plan))
    c = rd["checks"][-1] if isinstance(rd["checks"][-1], dict) else {}
    agents = {a.get("agent"): a for a in (c.get("agents") or []) if isinstance(a, dict)}
    for role, sks in ((row or {}).get("default_skills") or {}).items():
        if role not in ("design-director", "design-engineer", "independent-critic"):
            continue
        a = agents.get(role, {})
        if not str(a.get("model") or "").strip() or not str(a.get("memory_file") or "").replace("\\", "/").endswith(
                f"library/agents/memory/{role}.md"):
            out.append(f"{role}: identity block missing (model and memory_file library/agents/memory/{role}.md)")
        have = {s.get("skill"): s for s in (a.get("skills") or []) if isinstance(s, dict)}
        for sk in sks:
            s = have.get(sk)
            if s:
                proof = s.get("proof") if isinstance(s.get("proof"), dict) else {}
                err = verify.body_error(sk, proof.get("sha256"))
                if err:
                    out.append(f"{role}: {err}")
                name = str(proof.get("loaded_as", ""))
                if s.get("mechanism") == "skill-tool" and name != sk and (":" in sk or name.split(":")[-1] != sk):
                    out.append(f"{role}: incorrect loaded_as for {sk}")
            if not s:
                out.append(f"{role}: default skill {sk} is not in the latest readiness check")
            elif s.get("mechanism") == "codex-file" and verify._library_skill_path(sk):
                continue
            elif s.get("mechanism") == "skill-tool":
                if not str((s.get("proof") or {}).get("loaded_as") or "").strip():
                    out.append(f"{role}: {sk} has no proof.loaded_as (the name the Skill tool returned)")
            elif s.get("mechanism") == "prompt-included" and not verify._is_plugin_skill(sk):
                if not re.fullmatch(r"[0-9a-f]{64}", str((s.get("proof") or {}).get("sha256") or "")):
                    out.append(f"{role}: {sk} was pasted without the sha256 of the SKILL.md")
            else:
                out.append(f"{role}: {sk} must be loaded with the Skill tool (mechanism {s.get('mechanism')!r} "
                           "is not accepted for a plugin skill)")
    style = str((c.get("ui_reference") or {}).get("style") or "")
    if not style.replace("\\", "/").startswith("library/references/styles/"):
        out.append("ui_reference.style must name an owner-approved style (library/references/styles/"
                   "cinematic-house-style.md is the house default)")
    return out


def main():
    data = json.loads(sys.stdin.read() or "{}")
    tool, ti = data.get("tool_name", ""), data.get("tool_input") or {}
    cwd = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if tool == "apply_patch":
        # Codex sends the complete patch in tool_input.command. Check every target, including renames.
        paths = re.findall(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$",
                           str(ti.get("command", "")), re.M)
        roots = set()
        for path in paths:
            fp = os.path.abspath(os.path.join(cwd, path.strip()))
            root = project_root(os.path.dirname(fp))
            if root and BUILD_DIRS.match(os.path.relpath(fp, root).replace("\\", "/")):
                roots.add(root)
        for root in sorted(roots):
            lean = is_lean(root)
            if lean:
                found = lean_problems(root, lean)
                if found:
                    sys.stderr.write("Gate R blocked the project edit (lean lane). " + "; ".join(found) + "\n")
                    return 2
                continue
            import subprocess
            run = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, "verify.py"),
                                  "--before-build", root], capture_output=True, encoding="utf-8", errors="replace")
            if run.returncode:
                sys.stderr.write("Gate R blocked the project edit. " + (run.stdout + run.stderr)[:2000])
                return 2
        return 0
    if tool in ("Agent", "Task"):
        if not is_build_agent(ti):
            return 0
        root, what = project_root(cwd), f"starting a build subagent ({ti.get('subagent_type') or 'build prompt'})"
    elif tool in ("Write", "Edit", "MultiEdit"):
        fp = str(ti.get("file_path") or "")
        if not fp:
            return 0
        fp = os.path.abspath(fp if os.path.isabs(fp) else os.path.join(cwd, fp))
        root = project_root(os.path.dirname(fp))
        if not root:
            return 0
        rel = os.path.relpath(fp, root).replace("\\", "/")
        if rel.startswith(".olympus/") or not BUILD_DIRS.match(rel):
            return 0
        what = f"writing {rel}"
    else:
        return 0
    if not root:
        return 0
    found = problems(root)
    if not found:
        return 0
    how = ("How to fix (lean lane): see the lane section of library/registry/WORK-TYPES.md." if is_lean(root) else HOW_TO)
    sys.stderr.write(f"Gate R blocked {what} in {root}:\n" + "\n".join(f"- {p}" for p in found) + "\n" + how + "\n")
    return 2


def selftest():
    """Pipe sample hook JSON into this script for pass, block and fail-open cases. Exit 0 when all match."""
    import shutil, subprocess, tempfile, time
    tmp = tempfile.mkdtemp(prefix="gate-r-hook-")
    proj, bare = os.path.join(tmp, "proj"), os.path.join(tmp, "bare")
    for d in (os.path.join(proj, ".olympus"), os.path.join(proj, "src"), bare):
        os.makedirs(d, exist_ok=True)
    plan = {"work_type": "new-site", "ambition": "high", "work_type_row": "cinematic-site", "phases": [
        {"id": "story", "agent": "director", "skill": "cinematic-copy-handoff",
         "outputs": [".olympus/02-story.json"]}]}
    fixture = os.path.join(HERE, "..", "gates", "olympus", "story-fixture.json")
    story = os.path.join(proj, ".olympus", "02-story.json")
    pp, rp = os.path.join(proj, ".olympus", "00-run-plan.md"), os.path.join(proj, ".olympus", "03-readiness.json")
    open(pp, "w", encoding="utf-8").write("# Run plan\n\n```json\n" + json.dumps(plan) + "\n```\n")
    sys.path.insert(0, HERE)
    import verify
    row = verify._row(plan)
    for name in ("PROGRESS-AND-DECISIONS.md", ".olympus/00-owner-words.md"):
        open(os.path.join(proj, name), "w", encoding="utf-8").write("sample decisions")
    plan["brief_sha256"] = verify.brief_id(proj)
    open(pp, "w", encoding="utf-8").write("# Run plan\n\n```json\n" + json.dumps(plan) + "\n```\n")

    def readiness(drop=None, mech=None):
        agents = []
        for role, sks in row["default_skills"].items():
            if role not in ("design-director", "design-engineer", "independent-critic"):
                continue
            skills = [{"skill": sk, "mechanism": mech if (mech == "prompt-included" and sk == "frontend-design:frontend-design")
                       else "skill-tool", "proof": {"loaded_as": sk}} for sk in sks if sk != drop]
            for item in skills:
                path = verify._library_skill_path(item["skill"])
                if path:
                    item["proof"]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
            agents.append({"agent": role, "model": "" if mech == "noid" else "opus",
                           "memory_file": f"library/agents/memory/{role}.md", "skills": skills})
        ui = {"style": "library/references/styles/cinematic-house-style.md"}
        open(rp, "w", encoding="utf-8").write(json.dumps({"schema": "convenium.readiness/1",
                                                          "checks": [{"agents": agents, "ui_reference": ui}]}))
        t = time.time()
        os.utime(pp, (t - 60, t - 60))
        os.utime(rp, (t, t))

    def run(event, raw=None):
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], input=raw if raw is not None
                           else json.dumps(event), capture_output=True, text=True)
        return r.returncode, r.stderr

    W = lambda path, cwd=proj: {"cwd": cwd, "tool_name": "Write", "tool_input": {"file_path": path, "content": "x"}}
    A = lambda **ti: {"cwd": proj, "tool_name": "Agent", "tool_input": ti}
    cases = [
        ("block: Codex multiple files including nested preview", None,
         {"cwd": proj, "tool_name": "apply_patch", "tool_input": {"command":
          "*** Update File: README.md\n*** Update File: preview-v2/continuous-preview/site.js\n"}}, 2),
        ("pass: Codex evidence only", None, {"cwd": proj, "tool_name": "apply_patch", "tool_input":
          {"command": "*** Add File: .olympus/02-story.json\n"}}, 0),
        ("block: write src/ with no readiness record", None, W(os.path.join(proj, "src", "App.tsx")), 2),
        ("block: design-engineer subagent with no readiness record", None,
         A(subagent_type="design-engineer", description="hero", prompt="Make the hero"), 2),
        ("block: generic subagent asked to build the preview", None,
         A(description="preview", prompt="Build the hero preview with GSAP"), 2),
        ("pass: research subagent", None, A(subagent_type="Explore", prompt="Find the colour tokens"), 0),
        ("pass: write into .olympus/", None, W(os.path.join(proj, ".olympus", "03-readiness.json")), 0),
        ("pass: write outside build folders", None, W(os.path.join(proj, "README.md")), 0),
        ("pass: write in a folder without .olympus", None, W(os.path.join(bare, "src", "a.ts"), bare), 0),
        ("pass: read tool", None, {"cwd": proj, "tool_name": "Read", "tool_input": {"file_path": "src/App.tsx"}}, 0),
        ("block: cinematic build without a story", "missing-story", W("src/App.tsx"), 2),
        ("pass: complete readiness record, write src/", "ok", W("src/App.tsx"), 0),
        ("pass: complete readiness record, design-engineer", "ok", A(subagent_type="design-engineer", prompt="x"), 0),
        ("block: readiness older than the run plan", "stale", W("src/App.tsx"), 2),
        ("block: a default skill is missing", "drop", W("src/App.tsx"), 2),
        ("block: plugin skill pasted instead of loaded", "paste", W("src/App.tsx"), 2),
        ("block: identity block (model) missing", "noid", W("src/App.tsx"), 2),
        ("fail open: malformed hook input", None, "{not json", 0),
    ]
    fails = 0
    for name, state, event, want in cases:
        if os.path.exists(rp):
            os.remove(rp)
        shutil.copyfile(fixture, story)
        if state == "missing-story":
            readiness()
            os.remove(story)
        elif state == "ok":
            readiness()
        elif state == "stale":
            readiness()
            t = time.time()
            os.utime(rp, (t - 120, t - 120))
        elif state == "drop":
            readiness(drop="gsap-scrolltrigger")
        elif state == "paste":
            readiness(mech="prompt-included")
        elif state == "noid":
            readiness(mech="noid")
        code, err = run(None, event) if isinstance(event, str) else run(event)
        ok = code == want and (want != 2 or "Gate R blocked" in err) and (name[:9] != "fail open" or "warning" in err)
        fails += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: exit {code}" + ("" if ok else f" (want {want}) {err.strip()[:200]}"))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{len(cases) - fails}/{len(cases)} hook cases as expected")
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - fail open: a broken hook must never stop the owner's work
        sys.stderr.write(f"readiness_hook warning: the Gate R hook failed and allowed the action ({e!r})\n")
        sys.exit(0)
