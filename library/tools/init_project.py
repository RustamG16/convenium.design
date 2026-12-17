#!/usr/bin/env python3
"""Install the Gate R readiness hook into a project's .claude/settings.json. stdlib only.

    python library/tools/init_project.py <project> --codex    # configure the Codex apply_patch hook
    python library/tools/init_project.py <project>            # merge; keeps every other key and hook
    python library/tools/init_project.py <project> --dry-run  # print the merged settings, write nothing

Reads templates/claude-settings.json, replaces <convenium-design> with this repo's absolute path, and adds its
PreToolUse entry unless a hook that runs readiness_hook.py is already registered (then that entry's command is
refreshed). Existing settings are never dropped. START-HERE.md step 0 runs this for every new project.
"""
import json, os, sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TOOLS))


def merged(settings, template):
    hooks = settings.setdefault("hooks", {})
    pre = hooks.setdefault("PreToolUse", [])
    new = template["hooks"]["PreToolUse"][0]
    for entry in pre:
        for h in entry.get("hooks", []):
            if "readiness_hook.py" in str(h.get("command", "")):
                h.update(new["hooks"][0])
                entry["matcher"] = new["matcher"]
                return settings
    pre.append(new)
    return settings


def codex_settings(settings):
    entries = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    script = os.path.join(TOOLS, "readiness_hook.py").replace("\\", "/")
    python = sys.executable.replace("\\", "/")
    command = f'"{python}" -B -X utf8 "{script}"'
    for entry in entries:
        for hook in entry.get("hooks", []):
            if "readiness_hook.py" in str(hook.get("command", "")) and entry.get("matcher") == "apply_patch":
                hook["command"] = command
                return settings
    entries.append({"matcher": "apply_patch", "hooks": [{"type": "command", "command": command}]})
    return settings


def main(argv):
    if not argv:
        print(__doc__); return 2
    project = os.path.abspath(argv[0])
    if "--codex" in argv:
        path = os.path.join(project, ".codex", "hooks.json")
        settings = json.load(open(path, encoding="utf-8-sig")) if os.path.isfile(path) else {}
        out = json.dumps(codex_settings(settings), indent=2, ensure_ascii=False) + "\n"
        if "--dry-run" in argv:
            print(out)
            return 0
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        print(f"Codex patch hook configured in {path}. Review in Codex before relying on enforcement.")
        return 0
    tpl = open(os.path.join(ROOT, "templates", "claude-settings.json"), encoding="utf-8").read()
    template = json.loads(tpl.replace("<convenium-design>", ROOT.replace("\\", "/")))
    path = os.path.join(project, ".claude", "settings.json")
    settings = json.load(open(path, encoding="utf-8-sig")) if os.path.isfile(path) else {}
    out = json.dumps(merged(settings, template), indent=2, ensure_ascii=False) + "\n"
    if "--dry-run" in argv:
        print(out); return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(out)
    print(f"Gate R hook installed in {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
