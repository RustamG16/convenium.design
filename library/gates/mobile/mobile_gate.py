#!/usr/bin/env python3
"""Gate M: phone evidence check for a Convenium.Design project. stdlib only, Python 3.12.

    python mobile_gate.py <project> [--evidence DIR] [--routes R ...] [--src DIR ...] [--build-plan PATH] [--probe FILE]
    python mobile_gate.py --probe <probe.json> --rules-only [--routes R ...]
    python mobile_gate.py --shots <dir>
    python mobile_gate.py --selftest

Exit codes: 0 pass, 1 a rule failed, 2 usage, 3 evidence missing or malformed, 4 evidence stale.
When several kinds of problem occur the highest-priority code wins: 3, then 4, then 1.

--routes takes several values, so give it after the project folder. The rule, the evidence layout and
the probe schema (convenium.mobile-probe/1) are in library/gates/mobile/README.md.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = "convenium.mobile-probe/1"
WIDTHS = (320, 375, 390, 430)
DPRS = (1, 2, 3)
NAV = ("bottom-tab-bar", "hamburger-drawer", "top-bar-links", "segmented-tabs", "none-single-screen")
URL_PREFIXES = ("http://", "https://", "file://")
SRC_EXT = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".js", ".jsx", ".mjs", ".cjs", ".ts",
           ".tsx", ".vue", ".svelte", ".astro", ".php", ".njk", ".liquid"}
SKIP = {".git", "node_modules", ".olympus", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit",
        ".astro", ".cache", ".vercel", ".turbo", "coverage", "test-results", "playwright-report"}
TOLERANCE_S = 120
MIN_REASON = 12


class Result:
    def __init__(self):
        self.fails, self.missing, self.stale, self.warns, self.waived = [], [], [], [], []
        self.checked = 0

    def code(self):
        return 3 if self.missing else 4 if self.stale else 1 if self.fails else 0


# ----------------------------------------------------------------- small helpers
def iso(value):
    try:
        t = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return t.timestamp()


def newest_source(roots, res):
    best, where = 0.0, None
    for root in roots:
        if not os.path.isdir(root):
            res.warns.append(f"source folder not found: {root}")
            continue
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP]
            for fn in fns:
                if os.path.splitext(fn)[1].lower() in SRC_EXT:
                    p = os.path.join(dp, fn)
                    try:
                        m = os.path.getmtime(p)
                    except OSError:
                        continue
                    if m > best:
                        best, where = m, p
    return best, where


def png_info(path):
    """(width, height) from the IHDR chunk, or None when the file is not a PNG."""
    try:
        with open(path, "rb") as f:
            head = f.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def git_head(project):
    g = os.path.join(project, ".git")
    try:
        head = open(os.path.join(g, "HEAD"), encoding="utf-8").read().strip()
        if not head.startswith("ref:"):
            return head
        ref = head[4:].strip()
        p = os.path.join(g, *ref.split("/"))
        if os.path.isfile(p):
            return open(p, encoding="utf-8").read().strip()
        for line in open(os.path.join(g, "packed-refs"), encoding="utf-8"):
            if line.strip().endswith(" " + ref):
                return line.split()[0]
    except OSError:
        pass
    return None


def nav_ok(value):
    value = str(value or "")
    return value in NAV or (value.startswith("other:") and len(value) >= 9)


def nav_values(line):
    value = line.split(":", 1)[1].lower() if line and ":" in line else ""
    found = [n for n in NAV if n in value]
    found += re.findall(r"other:[^\s,;`]{3,}", value)
    return found


def names(items):
    out = []
    for x in items[:3]:
        if isinstance(x, dict):
            out.append(f"{x.get('sel')} {x.get('w', x.get('px', x.get('right', '')))}"
                       + (f"x{x['h']}" if "h" in x else ""))
    return ", ".join(out) + (" ..." if len(items) > 3 else "")


def load(path, res):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        res.missing.append(f"{path}: {e}")
        return None


# ----------------------------------------------------------------- build plan
def read_build_plan(path):
    if not os.path.isfile(path):
        return None
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    low = [l.strip().lower() for l in lines]
    first = next((i for i, l in enumerate(low) if l.startswith("## first viewport at 390")), None)
    seq = next((i for i, l in enumerate(low) if l.startswith("## page sequence")), None)
    section = []
    if first is not None:
        for l in lines[first + 1:]:
            if l.strip().startswith("## "):
                break
            section.append(l)
    body = [l for l in section if l.strip()]
    nav_line = next((l for l in body if l.strip().lower().startswith("navigation pattern:")), None)
    pa_line = next((l for l in body if l.strip().lower().startswith("primary action:")), None)
    pa_value = pa_line.split(":", 1)[1].strip().lower() if pa_line else ""
    return {"path": path, "first": first, "seq": seq, "body": body, "nav_line": nav_line,
            "pa_line": pa_line, "pa_none": pa_value.startswith("none")}


def check_build_plan(plan, probe, res):
    name = os.path.basename(plan["path"])
    if plan["first"] is None:
        res.fails.append(f"{name}: no '## First viewport at 390 px' section")
        return
    if plan["seq"] is not None and plan["first"] > plan["seq"]:
        res.fails.append(f"{name}: '## First viewport at 390 px' comes after the page sequence")
    if len(plan["body"]) < 3:
        res.fails.append(f"{name}: the 390 px section has fewer than 3 lines")
    if any(re.search(r"\btbd\b", l, re.I) for l in plan["body"]):
        res.fails.append(f"{name}: the 390 px section still says TBD")
    if plan["nav_line"] is None:
        res.fails.append(f"{name}: the 390 px section has no 'Navigation pattern:' line")
    else:
        vals = nav_values(plan["nav_line"])
        if not vals:
            res.fails.append(f"{name}: 'Navigation pattern:' names none of {', '.join(NAV)}")
        elif len(vals) > 1:
            res.fails.append(f"{name}: 'Navigation pattern:' lists several patterns, so it is not decided")
        else:
            for r in probe.get("routes") or []:
                if isinstance(r, dict) and str(r.get("navigation_pattern", "")) != vals[0]:
                    res.fails.append(f"{name}: plan says {vals[0]}, route {r.get('route')} built {r.get('navigation_pattern')!r}")
    if plan["pa_line"] is None:
        res.fails.append(f"{name}: the 390 px section has no 'Primary action:' line")


# ----------------------------------------------------------------- rules on the probe
def check_viewport(v, w, tag, waived, res):
    if not str(v.get("url", "")).startswith(URL_PREFIXES):
        res.missing.append(f"{tag} url: {v.get('url')!r}")
    if v.get("zoomed_out") is True:
        res.fails.append(f"{tag} zoomed_out: the browser widened the layout viewport to {v.get('inner_width')!r} px on a "
                         f"{w} px screen; content is wider than the screen")
    elif v.get("inner_width") != w:
        res.fails.append(f"{tag} inner_width: {v.get('inner_width')!r}, the viewport was not {w} wide")
    if v.get("scroll_y") not in (None, 0):
        res.fails.append(f"{tag} scroll_y: {v.get('scroll_y')!r}, the probe must run at scroll position 0")
    ho, sw = v.get("horizontal_overflow"), v.get("scroll_width")
    if not isinstance(ho, bool) or not isinstance(sw, (int, float)) or isinstance(sw, bool):
        res.missing.append(f"{tag} horizontal_overflow: not measured")
    elif ho or sw > w:
        res.fails.append(f"{tag} horizontal_overflow: scroll_width {sw} at width {w}; "
                         f"culprits: {names(v.get('overflow_culprits') or []) or 'none listed'}")
    t = v.get("tap_targets")
    if not isinstance(t, dict) or not isinstance(t.get("under_44"), list) or not isinstance(t.get("inline_under_24"), list):
        res.missing.append(f"{tag} tap_targets: not measured")
    else:
        u, i = t["under_44"], t["inline_under_24"]
        if u or i or not t.get("total"):
            res.fails.append(f"{tag} tap_targets: {len(u)} under 44 px ({names(u) or 'none'}), "
                             f"{len(i)} inline links under 24 px, total {t.get('total')!r}")
    f = v.get("form_controls")
    if not isinstance(f, dict) or not isinstance(f.get("under_16"), list):
        res.missing.append(f"{tag} form_controls: not measured")
    elif f["under_16"]:
        res.fails.append(f"{tag} form_controls: {len(f['under_16'])} control(s) under 16 px font ({names(f['under_16'])})")
    s = v.get("safe_area")
    if not isinstance(s, dict):
        res.missing.append(f"{tag} safe_area: not measured")
    else:
        sides = set(s.get("env_sides") or [])
        if s.get("viewport_fit_cover") is not True or "bottom" not in sides:
            res.fails.append(f"{tag} safe_area: viewport_fit_cover={s.get('viewport_fit_cover')!r}, sides={sorted(sides)}")
        elif len(sides) < 4:
            res.warns.append(f"{tag} safe_area: only {sorted(sides)}; the shell rule is all four sides")
        if s.get("unreadable_sheets"):
            res.warns.append(f"{tag} safe_area: {s.get('unreadable_sheets')} stylesheet(s) could not be read; use of env() may be missed")
    if not waived:
        p = v.get("primary_action")
        if not isinstance(p, dict):
            res.missing.append(f"{tag} primary_action: not measured")
        elif not (p.get("found") is True and p.get("in_first_viewport") is True and p.get("in_thumb_zone") is True):
            res.fails.append(f"{tag} primary_action: found={p.get('found')!r}, in_first_viewport="
                             f"{p.get('in_first_viewport')!r}, in_thumb_zone={p.get('in_thumb_zone')!r}")
    m = v.get("media_queries")
    if isinstance(m, dict) and (m.get("max_width") or 0) > (m.get("min_width") or 0):
        res.warns.append(f"{tag} media_queries: more max-width than min-width rules (desktop-first CSS)")
    o = v.get("overflow_x_root")
    if isinstance(o, dict) and any(str(o.get(k)) in ("hidden", "clip") for k in ("html", "body")):
        res.warns.append(f"{tag} overflow_x_root: overflow-x is {o} on html or body; fix the overflow instead of hiding it")


def check_route(r, res, plan):
    name = str(r.get("route", "?"))
    nav = str(r.get("navigation_pattern", ""))
    if not nav_ok(nav):
        res.fails.append(f"{name} navigation_pattern: {nav!r} (use one of {', '.join(NAV)} or other:<name>)")
    waived = False
    waiver = r.get("primary_action_waiver")
    if waiver is not None:
        reason = str(waiver).strip()
        if len(reason) < MIN_REASON:
            res.fails.append(f"{name} primary_action_waiver: the reason needs {MIN_REASON} or more characters")
        elif plan is None:
            res.warns.append(f"{name} primary_action_waiver accepted without a build plan to confirm 'Primary action: none'")
            waived = True
        elif not plan["pa_none"]:
            res.fails.append(f"{name} primary_action_waiver: the build plan names a primary action")
        else:
            waived = True
        if waived:
            res.waived.append(f"{name} primary_action: {reason}")
    by_w = {}
    for v in r.get("viewports") or []:
        if isinstance(v, dict):
            by_w[v.get("width")] = v
    for w in WIDTHS:
        v = by_w.get(w)
        tag = f"{name} {w}"
        if v is None:
            res.missing.append(f"{tag}: viewport entry missing")
            continue
        res.checked += 1
        check_viewport(v, w, tag, waived, res)


def check_rules(probe, res, routes_wanted=(), plan=None):
    if not isinstance(probe, dict) or probe.get("schema") != SCHEMA:
        got = probe.get("schema") if isinstance(probe, dict) else None
        res.missing.append(f"schema: {got!r}, expected {SCHEMA!r}")
        return
    if probe.get("composed_first") != 390:
        res.fails.append(f"composed_first: {probe.get('composed_first')!r}, must be 390 "
                         "(the 390 px first viewport is composed before any desktop layout)")
    if not str(probe.get("build_id", "")).strip():
        res.fails.append("build_id: empty")
    if not str(probe.get("base_url", "")).startswith(URL_PREFIXES):
        res.missing.append(f"base_url: {probe.get('base_url')!r}")
    if iso(probe.get("captured_at")) is None:
        res.missing.append(f"captured_at: {probe.get('captured_at')!r} is not ISO 8601")
    routes = probe.get("routes")
    if not isinstance(routes, list) or not routes:
        res.missing.append("routes: none")
        return
    have = {r.get("route") for r in routes if isinstance(r, dict)}
    for want in routes_wanted:
        if want not in have:
            res.missing.append(f"{want}: route not in probe")
    for r in routes:
        if isinstance(r, dict):
            check_route(r, res, plan)
        else:
            res.missing.append("routes: an entry is not an object")


# ----------------------------------------------------------------- files and freshness
def check_files(project, evidence, probe, probe_path, src_roots, res):
    newest, where = newest_source(src_roots, res)
    if where is None:
        res.warns.append("no source files found; freshness against the sources was not checked")
    elif os.path.getmtime(probe_path) < newest:
        res.stale.append(f"probe file is older than {where}")
    for r in probe.get("routes") or []:
        if not isinstance(r, dict):
            continue
        for v in r.get("viewports") or []:
            if not isinstance(v, dict) or v.get("width") not in WIDTHS:
                continue
            tag = f"{r.get('route', '?')} {v.get('width')}"
            rel = str(v.get("screenshot") or "")
            parts = rel.split("/")
            if not rel or os.path.isabs(rel) or ".." in parts or ":" in rel:
                res.missing.append(f"{tag} screenshot: {rel!r} must be a path relative to the evidence folder")
                continue
            shot = os.path.join(evidence, *parts)
            if not os.path.isfile(shot):
                res.missing.append(f"{tag} screenshot: {rel!r} not found under the evidence folder")
                continue
            info = png_info(shot)
            if info is None:
                res.missing.append(f"{tag} screenshot: {rel} is not a PNG")
            elif v.get("dpr") not in DPRS or info[0] != v["width"] * v["dpr"]:
                res.fails.append(f"{tag} screenshot: {rel} is {info[0]} px wide, expected width x dpr "
                                 f"({v['width']} x {v.get('dpr')!r}); take it at DPR 1, 2 or 3")
            elif isinstance(v.get("height"), int) and info[1] != v["height"] * v["dpr"]:
                res.warns.append(f"{tag} screenshot: {rel} is {info[1]} px tall, a first-viewport shot is "
                                 f"{v['height'] * v['dpr']} (full-page capture?)")
            if where is not None and os.path.getmtime(shot) < newest:
                res.stale.append(f"{tag} screenshot: {rel} is older than {where}")
            ts = iso(v.get("captured_at"))
            if ts is None:
                res.missing.append(f"{tag} captured_at: {v.get('captured_at')!r} is not ISO 8601")
            elif where is not None and ts < newest - TOLERANCE_S:
                res.stale.append(f"{tag} captured_at is earlier than the newest source file {where}")
    head, bid = git_head(project), str(probe.get("build_id", ""))
    if head and bid.startswith("git:"):
        h = bid[4:]
        if len(h) < 7:
            res.warns.append(f"build_id {bid}: a commit prefix needs 7 or more characters to be checked")
        elif not head.startswith(h):
            res.stale.append(f"build_id {bid} is not the current HEAD {head[:12]}")


def evaluate_project(project, evidence=None, probe_path=None, src_roots=None, plan_path=None, routes=()):
    res = Result()
    project = os.path.abspath(project)
    evidence = os.path.abspath(evidence) if evidence else os.path.join(project, ".olympus")
    probe_path = probe_path or os.path.join(evidence, "07-mobile-probe.json")
    if not os.path.isfile(probe_path):
        res.missing.append(f"{probe_path}: no probe file")
        return res
    probe = load(probe_path, res)
    if probe is None:
        return res
    plan_path = plan_path or os.path.join(evidence, "06-build-plan.md")
    plan = read_build_plan(plan_path)
    if plan is None:
        res.warns.append(f"build plan not found at {plan_path}; the phone-first section was not checked")
    check_rules(probe, res, routes, plan)
    if isinstance(probe, dict) and probe.get("schema") == SCHEMA:
        check_files(project, evidence, probe, probe_path, src_roots or [project], res)
        if plan is not None:
            check_build_plan(plan, probe, res)
    return res


def report(res, label):
    for kind, items in (("MISSING", res.missing), ("STALE  ", res.stale), ("FAIL   ", res.fails),
                        ("WAIVED ", res.waived), ("WARN   ", res.warns)):
        for item in items:
            print(kind, item)
    code = res.code()
    counts = (f"{res.checked} viewport entries, {len(res.fails)} fail, {len(res.missing)} missing, "
              f"{len(res.stale)} stale, {len(res.waived)} waived, {len(res.warns)} warn")
    if code == 0:
        print(f"\nCLEAN (Gate M, {label}): {counts}")
    else:
        print(f"\nGate M not passed ({label}): exit {code}; {counts}")
    return code


# ----------------------------------------------------------------- inspection mode
def inspect_shots(folder):
    seen = {}
    print(f"screenshots under {folder}")
    for dp, dns, fns in os.walk(folder):
        dns.sort()
        for fn in sorted(fns):
            if not fn.lower().endswith(".png"):
                continue
            p = os.path.join(dp, fn)
            info = png_info(p)
            rel = os.path.relpath(p, folder).replace("\\", "/")
            if info is None:
                print(f"  {rel}: not a PNG")
                continue
            could = [(g, d) for g in WIDTHS for d in DPRS if info[0] == g * d]
            label = ", ".join(f"{g} px at DPR {d}" for g, d in could) or "no gate width"
            print(f"  {rel}: {info[0]}x{info[1]} -> {label}")
            for g, d in could:
                seen.setdefault(g, []).append(rel)
    have = [g for g in WIDTHS if g in seen]
    miss = [g for g in WIDTHS if g not in seen]
    print(f"gate widths present: {', '.join(map(str, have)) or 'none'}")
    print(f"gate widths missing: {', '.join(map(str, miss)) or 'none'}")
    print("note: this lists what the files could be; Gate M still needs the probe file and a pass of the rules")
    return 0


# ----------------------------------------------------------------- self-test
def make_png(path, width, height=16):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\x00" * width for _ in range(height))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


PLAN_TEXT = """# Fixture build plan

## First viewport at 390 px

At 390 x 844 the first screen shows a 200 px image block and the email field.
Headline 28 px, body 16 px, side margin 16 px, smallest tap target 44 px, inputs 16 px.
Navigation pattern: bottom-tab-bar
Primary action: Book, fixed in the bottom tab bar

## Page sequence and media map

1. Home
"""


def selftest():
    ok = True

    def expect(label, got, want):
        nonlocal ok
        flag = "ok " if got == want else "BAD"
        if got != want:
            ok = False
        print(f"selftest {flag} {label}: exit {got} (want {want})")

    for name, want in (("before", 1), ("after", 0)):
        res = Result()
        probe = load(os.path.join(HERE, "fixtures", name, "expected-probe.json"), res)
        if probe is not None:
            check_rules(probe, res, (), None)
        expect(f"{name} fixture, rules only", res.code(), want)

    tmp = tempfile.mkdtemp(prefix="gate-m-")
    try:
        project = os.path.join(tmp, "site")
        evidence = os.path.join(project, ".olympus")
        os.makedirs(os.path.join(evidence, "07-mobile"))
        src = os.path.join(project, "index.html")
        shutil.copyfile(os.path.join(HERE, "fixtures", "after", "index.html"), src)
        old = time.time() - 3600
        os.utime(src, (old, old))
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        scratch = Result()
        probe = load(os.path.join(HERE, "fixtures", "after", "expected-probe.json"), scratch)
        probe["captured_at"] = now
        shots = []
        for r in probe["routes"]:
            for v in r["viewports"]:
                v["captured_at"] = now
                shots.append((os.path.join(evidence, *v["screenshot"].split("/")), v["width"] * v["dpr"]))
        for path, width in shots:
            make_png(path, width)
        probe_path = os.path.join(evidence, "07-mobile-probe.json")
        with open(probe_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(probe, f, indent=2)
        plan_path = os.path.join(evidence, "06-build-plan.md")
        with open(plan_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(PLAN_TEXT)

        expect("fresh project", evaluate_project(project).code(), 0)
        future = time.time() + 300
        os.utime(src, (future, future))
        expect("source newer than the evidence", evaluate_project(project).code(), 4)
        os.utime(src, (old, old))
        victim, width = shots[0]
        os.remove(victim)
        expect("one screenshot deleted", evaluate_project(project).code(), 3)
        make_png(victim, width + 1)
        expect("screenshot of the wrong width", evaluate_project(project).code(), 1)
        make_png(victim, width)
        with open(plan_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(PLAN_TEXT.replace("## First viewport at 390 px", "## Something else"))
        expect("build plan without the 390 px section", evaluate_project(project).code(), 1)
        with open(plan_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(PLAN_TEXT.replace("Navigation pattern: bottom-tab-bar", "Navigation pattern: bottom-tab-bar, hamburger-drawer"))
        expect("build plan with two navigation patterns", evaluate_project(project).code(), 1)
        with open(plan_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(PLAN_TEXT)
        probe["routes"][0]["primary_action_waiver"] = "legal page without a primary action"
        with open(probe_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(probe, f, indent=2)
        expect("waiver while the plan names a primary action", evaluate_project(project).code(), 1)
        with open(plan_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(PLAN_TEXT.replace("Primary action: Book, fixed in the bottom tab bar", "Primary action: none, a legal page"))
        expect("waiver accepted by the plan", evaluate_project(project).code(), 0)
        expect("no probe file", evaluate_project(os.path.join(tmp, "nowhere")).code(), 3)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("selftest passed" if ok else "selftest FAILED")
    return 0 if ok else 1


# ----------------------------------------------------------------- command line
def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="mobile_gate.py", description="Gate M: phone evidence check.")
    ap.add_argument("project", nargs="?", help="website project folder")
    ap.add_argument("--evidence", help="evidence folder (default <project>/.olympus)")
    ap.add_argument("--probe", help="probe file (default <evidence>/07-mobile-probe.json)")
    ap.add_argument("--rules-only", action="store_true", help="check the rules on a probe file only")
    ap.add_argument("--routes", nargs="*", default=[], help="routes that must be in the probe")
    ap.add_argument("--src", action="append", default=[], help="source folder for the freshness rule (repeatable)")
    ap.add_argument("--build-plan", help="build plan (default <evidence>/06-build-plan.md)")
    ap.add_argument("--shots", help="list the PNG files in a folder and the gate widths they could be")
    ap.add_argument("--selftest", action="store_true", help="run the fixtures and a temporary project")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.shots:
        if not os.path.isdir(a.shots):
            ap.print_usage()
            return 2
        return inspect_shots(a.shots)
    if a.rules_only:
        if not a.probe:
            ap.print_usage()
            return 2
        res = Result()
        probe = load(a.probe, res)
        if probe is not None:
            check_rules(probe, res, a.routes, None)
        return report(res, a.probe)
    if not a.project or not os.path.isdir(a.project):
        ap.print_usage()
        return 2
    res = evaluate_project(a.project, a.evidence, a.probe, a.src or None, a.build_plan, a.routes)
    return report(res, os.path.abspath(a.project))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
