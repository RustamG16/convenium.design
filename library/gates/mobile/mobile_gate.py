#!/usr/bin/env python3
"""Gate M: phone evidence check for a Convenium.Design project. stdlib only, Python 3.12.

    python mobile_gate.py <project> [--evidence DIR] [--routes R ...] [--src DIR ...] [--build-plan PATH] [--probe FILE]
    python mobile_gate.py --probe <probe.json> --rules-only [--routes R ...]
    python mobile_gate.py --shots <dir>
    python mobile_gate.py --selftest

Exit codes: 0 pass, 1 a rule failed, 2 usage, 3 evidence missing or malformed, 4 evidence stale.
When several kinds of problem occur the highest-priority code wins: 3, then 4, then 1.

--routes takes several values, so give it after the project folder. --rules-only checks the rules on a probe file
and is not a Gate M pass: it looks at no screenshot, no freshness and no build plan. The rule, the evidence layout
and the probe schema (convenium.mobile-probe/1) are in library/gates/mobile/README.md.
"""
import argparse
import datetime as dt
import hashlib
import json
import math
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
SRC_EXT = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".vue",
           ".svelte", ".astro", ".php", ".njk", ".liquid", ".md", ".mdx", ".json", ".yaml", ".yml", ".hbs", ".twig",
           ".erb", ".svg"}
SKIP_ANY = {".git", "node_modules", "dist", ".next", ".nuxt", ".svelte-kit", ".astro", ".cache", ".vercel", ".turbo",
            "coverage", "test-results", "playwright-report", ".olympus"}
SKIP_TOP = {"build", "out"}           # skipped only directly under a scanned folder: src/build is source
LOCKFILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "composer.lock"}
TOLERANCE_S = 120
MIN_REASON = 12
BAD = object()                        # returned by load() after it recorded why the file could not be read


class Result:
    def __init__(self):
        self.fails, self.missing, self.stale, self.warns, self.waived = [], [], [], [], []
        self.checked = 0

    def code(self):
        return 3 if self.missing else 4 if self.stale else 1 if self.fails else 0


# ----------------------------------------------------------------- small helpers
def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def is_int(x):
    return type(x) is int


def iso(value):
    try:
        t = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (ValueError, OverflowError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    try:
        return t.timestamp()
    except (ValueError, OverflowError, OSError):
        return None


def _no_constant(name):
    raise ValueError(f"{name} is not valid JSON")


def load(path, res):
    """Read a JSON file; a UTF-8 byte-order mark is accepted, NaN and Infinity are refused."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f, parse_constant=_no_constant)
    except (OSError, ValueError, RecursionError) as e:
        res.missing.append(f"{path}: {e}")
        return BAD


def load_probe(path, res):
    """The probe as a dict, or None after recording why not (null, a list and a number are not probes)."""
    probe = load(path, res)
    if probe is BAD:
        return None
    if not isinstance(probe, dict):
        res.missing.append(f"{path}: the top level must be a JSON object, not {type(probe).__name__}")
        return None
    return probe


def names(items):
    out = []
    for x in items[:3]:
        if isinstance(x, dict):
            out.append(f"{x.get('sel')} {x.get('w', x.get('px', x.get('right', '')))}"
                       + (f"x{x['h']}" if "h" in x else ""))
    return ", ".join(out) + (" ..." if len(items) > 3 else "")


def nav_ok(value):
    if not isinstance(value, str):
        return False
    v = value.strip().lower()
    return v in NAV or (v.startswith("other:") and len(v) >= 9)


def nav_values(line):
    value = line.split(":", 1)[1] if line and ":" in line else ""
    value = re.sub(r"[\s_]+", "-", value.replace("*", "").replace("`", "").strip().lower())
    found = [n for n in NAV if n in value]
    found += re.findall(r"other:[a-z0-9_-]{3,}", value)
    return found


def newest_source(roots, exclude, res):
    best, where = 0.0, None
    excl = {os.path.normcase(os.path.abspath(e)) for e in exclude}
    for root in roots:
        if not os.path.isdir(root):
            res.warns.append(f"source folder not found: {root}")
            continue
        top = os.path.abspath(root)
        for dp, dns, fns in os.walk(top):
            at_top = os.path.abspath(dp) == top
            dns[:] = [d for d in dns if d not in SKIP_ANY and not (at_top and d in SKIP_TOP)
                      and os.path.normcase(os.path.abspath(os.path.join(dp, d))) not in excl]
            for fn in fns:
                if fn in LOCKFILES or os.path.splitext(fn)[1].lower() not in SRC_EXT:
                    continue
                p = os.path.join(dp, fn)
                try:
                    m = os.path.getmtime(p)
                except OSError:
                    continue
                if m > best:
                    best, where = m, p
    return best, where


# ----------------------------------------------------------------- PNG
def png_info(path):
    """(width, height) from the IHDR chunk, or None when the file does not start like a PNG."""
    try:
        with open(path, "rb") as f:
            head = f.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def inspect_png(path):
    """Read a whole PNG: chunks and checksums, image data that decompresses, not blank. Returns {w, h, sha} or {error}."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        return {"error": str(e)}
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return {"error": "not a PNG (bad signature)"}
    pos, w, h, idat, ended = 8, None, None, [], False
    while pos + 12 <= len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        tag, body, crc = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n], data[pos + 8 + n:pos + 12 + n]
        if len(body) != n or len(crc) != 4:
            return {"error": "truncated PNG"}
        if struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF) != crc:
            return {"error": "corrupt PNG chunk " + tag.decode("latin-1", "replace")}
        if tag == b"IHDR":
            if n != 13:
                return {"error": "bad IHDR chunk"}
            w, h = struct.unpack(">II", body[:8])
        elif tag == b"IDAT":
            idat.append(body)
        elif tag == b"IEND":
            ended = True
            break
        pos += 12 + n
    if w is None or not idat or not ended:
        return {"error": "PNG has no image data or no end chunk"}
    try:
        raw = zlib.decompress(b"".join(idat))
    except zlib.error as e:
        return {"error": f"PNG image data does not decompress ({e})"}
    if len(raw) < h:
        return {"error": "PNG image data is shorter than its height"}
    packed = max(1, len(b"".join(idat)))
    if len(set(raw[:1000000])) < 4 or len(raw) / packed >= 800:
        return {"error": "PNG is blank (one flat colour)"}
    return {"w": w, "h": h, "sha": hashlib.sha256(data).hexdigest()}


# ----------------------------------------------------------------- git
def git_dir(project):
    g = os.path.join(project, ".git")
    if os.path.isdir(g):
        return g
    if os.path.isfile(g):                      # a linked worktree: ".git" is a file that names the real folder
        try:
            line = open(g, encoding="utf-8").read().strip()
        except OSError:
            return None
        if line.startswith("gitdir:"):
            p = line[7:].strip()
            p = p if os.path.isabs(p) else os.path.normpath(os.path.join(project, p))
            return p if os.path.isdir(p) else None
    return None


def has_git(project):
    return os.path.exists(os.path.join(project, ".git"))


def git_head(project):
    g = git_dir(project)
    if not g:
        return None
    try:
        head = open(os.path.join(g, "HEAD"), encoding="utf-8").read().strip()
        if not head.startswith("ref:"):
            return head
        ref = head[4:].strip()
        common = g
        cf = os.path.join(g, "commondir")
        if os.path.isfile(cf):
            common = os.path.normpath(os.path.join(g, open(cf, encoding="utf-8").read().strip()))
        for base in (g, common):
            p = os.path.join(base, *ref.split("/"))
            if os.path.isfile(p):
                return open(p, encoding="utf-8").read().strip()
        pr = os.path.join(common, "packed-refs")
        if os.path.isfile(pr):
            for line in open(pr, encoding="utf-8"):
                if line.strip().endswith(" " + ref):
                    return line.split()[0]
    except OSError:
        pass
    return None


# ----------------------------------------------------------------- build plan
FENCE = re.compile(r"^\s*(```|~~~)")
H_FIRST = re.compile(r"^#{2,3}\s*(?:\d+[.)]\s*)?first viewport at 390", re.I)
H_SEQ = re.compile(r"^#{2,3}\s*(?:\d+[.)]\s*)?page sequence", re.I)


def _label(line):
    s = re.sub(r"^[>\-*+\s]+", "", line.strip())
    return s.replace("**", "").replace("__", "").strip()


def read_build_plan(path):
    if not os.path.isfile(path):
        return None
    lines, fenced, usable = open(path, encoding="utf-8-sig", errors="replace").read().splitlines(), False, []
    for l in lines:
        if FENCE.match(l):
            fenced = not fenced
            usable.append(None)
        else:
            usable.append(None if fenced else l)
    first = next((i for i, l in enumerate(usable) if l is not None and H_FIRST.match(l.strip())), None)
    seq = next((i for i, l in enumerate(usable) if l is not None and H_SEQ.match(l.strip())), None)
    section = []
    if first is not None:
        for l in usable[first + 1:]:
            if l is not None and re.match(r"^#{1,3}\s", l.strip()):
                break
            if l is not None:
                section.append(l)
    body = [l for l in section if l.strip()]
    nav_line = next((l for l in body if _label(l).lower().startswith("navigation pattern:")), None)
    pa_line = next((l for l in body if _label(l).lower().startswith("primary action:")), None)
    pa_value = _label(pa_line).split(":", 1)[1].strip() if pa_line else ""
    return {"path": path, "first": first, "seq": seq, "body": body, "nav_line": _label(nav_line) if nav_line else None,
            "pa_line": pa_line, "pa_value": pa_value, "pa_none": pa_value.lower().startswith("none")}


def check_build_plan(plan, probe, res):
    name = os.path.basename(plan["path"])
    if plan["first"] is None:
        res.fails.append(f"{name}: no '## First viewport at 390 px' section outside a code block")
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
                if isinstance(r, dict) and str(r.get("navigation_pattern", "")).strip().lower() != vals[0]:
                    res.fails.append(f"{name}: plan says {vals[0]}, route {r.get('route')} built {r.get('navigation_pattern')!r}")
    if plan["pa_line"] is None:
        res.fails.append(f"{name}: the 390 px section has no 'Primary action:' line")
    elif not plan["pa_value"]:
        res.fails.append(f"{name}: 'Primary action:' has no value (name the action, or write none and the reason)")


# ----------------------------------------------------------------- rules on the probe
def thumb_ok(p, h):
    """Recompute the thumb-zone rule from the recorded numbers (None when they are missing)."""
    t, b = p.get("top"), p.get("bottom")
    if not (is_num(t) and is_num(b) and is_num(h)):
        return None
    inside = t >= -1 and b <= h + 1 and b > t
    low_centre = (t + b) / 2 >= 0.4 * h
    bar = p.get("fixed") is True and (h - b) <= 120
    return inside and (low_centre or bar)


def check_viewport(v, w, tag, waived, res):
    height = v.get("height")
    if not str(v.get("url", "")).startswith(URL_PREFIXES):
        res.missing.append(f"{tag} url: {v.get('url')!r}")
    if not is_num(height):
        res.missing.append(f"{tag} height: not recorded")
    if v.get("zoomed_out") is True:
        res.fails.append(f"{tag} zoomed_out: the browser widened the layout viewport to {v.get('inner_width')!r} px on a "
                         f"{w} px screen; content is wider than the screen")
    elif v.get("inner_width") != w:
        res.fails.append(f"{tag} inner_width: {v.get('inner_width')!r}, the viewport was not {w} wide")
    if v.get("scroll_y") not in (None, 0):
        res.fails.append(f"{tag} scroll_y: {v.get('scroll_y')!r}, the probe must run at scroll position 0")
    ho, sw = v.get("horizontal_overflow"), v.get("scroll_width")
    culprits = v.get("overflow_culprits")
    culprits = culprits if isinstance(culprits, list) else []
    if not isinstance(ho, bool) or not is_num(sw):
        res.missing.append(f"{tag} horizontal_overflow: not measured")
    elif ho or sw > w:
        res.fails.append(f"{tag} horizontal_overflow: scroll_width {sw} at width {w}; culprits: {names(culprits) or 'none listed'}")
    root = v.get("overflow_x_root")
    if isinstance(root, dict) and any(str(root.get(k)).lower() in ("hidden", "clip") for k in ("html", "body")):
        if culprits:
            res.fails.append(f"{tag} overflow_x_root: overflow-x is hidden on html or body while {len(culprits)} element(s) "
                             f"extend past the screen ({names(culprits)}); that hides the overflow instead of fixing it")
        else:
            res.warns.append(f"{tag} overflow_x_root: overflow-x is {root} on html or body; fix an overflow instead of hiding it")
    t = v.get("tap_targets")
    if not isinstance(t, dict) or not isinstance(t.get("under_44"), list) or not isinstance(t.get("inline_under_24"), list):
        res.missing.append(f"{tag} tap_targets: not measured")
    else:
        u, i, total, mn, ie = t["under_44"], t["inline_under_24"], t.get("total"), t.get("min_px"), t.get("inline_exempt", 0)
        if not is_int(total) or total < 0 or not is_int(ie) or ie < 0:
            res.missing.append(f"{tag} tap_targets: total and inline_exempt must be whole numbers")
        else:
            if u or i or total == 0:
                res.fails.append(f"{tag} tap_targets: {len(u)} under 44 px ({names(u) or 'none'}), "
                                 f"{len(i)} inline links under 24 px, total {total}")
            if is_num(mn) and mn < 44:
                res.fails.append(f"{tag} tap_targets: min_px {mn} is under 44 px")
            if total > ie and not is_num(mn):
                res.missing.append(f"{tag} tap_targets: min_px not recorded although {total - ie} block target(s) exist")
    f = v.get("form_controls")
    if not isinstance(f, dict) or not isinstance(f.get("under_16"), list):
        res.missing.append(f"{tag} form_controls: not measured")
    else:
        total, mf = f.get("total"), f.get("min_font_px")
        if not is_int(total) or total < 0:
            res.missing.append(f"{tag} form_controls: total must be a whole number")
        else:
            if f["under_16"]:
                res.fails.append(f"{tag} form_controls: {len(f['under_16'])} control(s) under 16 px font ({names(f['under_16'])})")
            if is_num(mf) and mf < 16:
                res.fails.append(f"{tag} form_controls: min_font_px {mf} is under 16 px")
            if total > 0 and not is_num(mf):
                res.missing.append(f"{tag} form_controls: min_font_px not recorded although {total} control(s) exist")
    s = v.get("safe_area")
    if not isinstance(s, dict):
        res.missing.append(f"{tag} safe_area: not measured")
    else:
        raw_sides = s.get("env_sides")
        sides = {x for x in (raw_sides if isinstance(raw_sides, list) else []) if isinstance(x, str)}
        if s.get("viewport_fit_cover") is not True or "bottom" not in sides:
            res.fails.append(f"{tag} safe_area: viewport_fit_cover={s.get('viewport_fit_cover')!r}, sides={sorted(sides)}")
        elif len(sides) < 4:
            res.warns.append(f"{tag} safe_area: only {sorted(sides)}; the shell rule is all four sides")
        if is_num(s.get("unreadable_sheets")) and s["unreadable_sheets"] > 0:
            res.warns.append(f"{tag} safe_area: {s['unreadable_sheets']} stylesheet(s) could not be read; use of env() may be missed")
    if not waived:
        p = v.get("primary_action")
        if not isinstance(p, dict):
            res.missing.append(f"{tag} primary_action: not measured")
        else:
            ok = thumb_ok(p, height)
            if p.get("found") is True and ok is None:
                res.missing.append(f"{tag} primary_action: top and bottom are not recorded as numbers")
            elif not (p.get("found") is True and p.get("in_first_viewport") is True and p.get("in_thumb_zone") is True and ok is True):
                res.fails.append(f"{tag} primary_action: found={p.get('found')!r}, in_first_viewport={p.get('in_first_viewport')!r}, "
                                 f"in_thumb_zone={p.get('in_thumb_zone')!r}, recorded top {p.get('top')!r} bottom {p.get('bottom')!r} "
                                 f"fixed {p.get('fixed')!r} on a {height!r} px screen")
            elif p.get("covered_by"):
                res.fails.append(f"{tag} primary_action: covered by {p.get('covered_by')!r} at its centre point")
    m = v.get("media_queries")
    if isinstance(m, dict) and is_num(m.get("max_width")) and is_num(m.get("min_width")) and m["max_width"] > m["min_width"]:
        res.warns.append(f"{tag} media_queries: more max-width than min-width rules (desktop-first CSS)")
    b = v.get("blind_spots")
    if isinstance(b, dict) and is_num(b.get("iframes")) and b["iframes"] > 0:
        res.warns.append(f"{tag} blind_spots: {int(b['iframes'])} iframe(s) were not inspected; check them by eye")


def check_route(r, res, plan):
    rname = r.get("route")
    if not isinstance(rname, str) or not rname:
        res.missing.append(f"a route entry has no route name (got {rname!r})")
        return
    nav = r.get("navigation_pattern")
    if not nav_ok(nav):
        res.fails.append(f"{rname} navigation_pattern: {nav!r} (use one of {', '.join(NAV)} or other:<name>)")
    waived = False
    waiver = r.get("primary_action_waiver")
    if waiver is not None:
        reason = waiver.strip() if isinstance(waiver, str) else ""
        if len(reason) < MIN_REASON:
            res.fails.append(f"{rname} primary_action_waiver: the reason must be text of {MIN_REASON} or more characters")
        elif plan is None:
            res.warns.append(f"{rname} primary_action_waiver accepted without a build plan to confirm 'Primary action: none'")
            waived = True
        elif not plan["pa_none"]:
            res.fails.append(f"{rname} primary_action_waiver: the build plan names a primary action")
        else:
            waived = True
        if waived:
            res.waived.append(f"{rname} primary_action: {reason}")
    by_w = {}
    vps = r.get("viewports")
    if not isinstance(vps, list):
        res.missing.append(f"{rname}: viewports must be a list")
        vps = []
    for v in vps:
        if not isinstance(v, dict):
            res.missing.append(f"{rname}: a viewport entry is not an object")
        elif not is_int(v.get("width")):
            res.missing.append(f"{rname}: a viewport entry has no whole-number width (got {v.get('width')!r})")
        elif v["width"] in by_w:
            res.missing.append(f"{rname} {v['width']}: more than one viewport entry for this width")
        else:
            by_w[v["width"]] = v
    for w in WIDTHS:
        v = by_w.get(w)
        tag = f"{rname} {w}"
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
    if not isinstance(probe.get("build_id"), str) or not probe["build_id"].strip():
        res.fails.append("build_id: must be text, git:<short hash> in a git project or any label elsewhere")
    if not str(probe.get("base_url", "")).startswith(URL_PREFIXES):
        res.missing.append(f"base_url: {probe.get('base_url')!r}")
    if iso(probe.get("captured_at")) is None:
        res.missing.append(f"captured_at: {probe.get('captured_at')!r} is not ISO 8601")
    routes = probe.get("routes")
    if not isinstance(routes, list) or not routes:
        res.missing.append("routes: none")
        return
    seen_routes, seen_shots = set(), {}
    for r in routes:
        if not isinstance(r, dict) or not isinstance(r.get("route"), str):
            continue
        if r["route"] in seen_routes:
            res.missing.append(f"{r['route']}: route listed more than once")
        seen_routes.add(r["route"])
        vps = r.get("viewports")
        for v in vps if isinstance(vps, list) else []:
            if isinstance(v, dict) and isinstance(v.get("screenshot"), str) and v.get("width") in WIDTHS:
                key = v["screenshot"].replace("\\", "/").lower()
                if key in seen_shots:
                    res.missing.append(f"{r['route']} {v.get('width')} screenshot: {v['screenshot']} is also used by {seen_shots[key]}")
                seen_shots[key] = f"{r['route']} {v.get('width')}"
    for want in routes_wanted:
        if want not in seen_routes:
            res.missing.append(f"{want}: route not in probe")
    for r in routes:
        if isinstance(r, dict):
            check_route(r, res, plan)
        else:
            res.missing.append("routes: an entry is not an object")


# ----------------------------------------------------------------- files and freshness
def check_files(project, evidence, probe, probe_path, src_roots, res):
    newest, where = newest_source(src_roots, [evidence], res)
    if where is None:
        res.missing.append("no source file found under " + ", ".join(src_roots) + "; give --src the folder that holds the page source")
    elif os.path.getmtime(probe_path) < newest:
        res.stale.append(f"probe file is older than {where}")
    now = time.time()
    top = iso(probe.get("captured_at"))
    if top is not None:
        if top > now + TOLERANCE_S:
            res.missing.append(f"captured_at {probe.get('captured_at')!r} is in the future")
        elif where is not None and top < newest - TOLERANCE_S:
            res.stale.append(f"captured_at {probe.get('captured_at')!r} is earlier than the newest source file {where}")
    hashes = {}
    for r in probe.get("routes") or []:
        if not isinstance(r, dict) or not isinstance(r.get("viewports"), list):
            continue
        for v in r["viewports"]:
            if not isinstance(v, dict) or v.get("width") not in WIDTHS:
                continue
            tag = f"{r.get('route', '?')} {v.get('width')}"
            rel = v.get("screenshot")
            rel = rel if isinstance(rel, str) else ""
            parts = rel.split("/")
            if not rel or os.path.isabs(rel) or ".." in parts or ":" in rel:
                res.missing.append(f"{tag} screenshot: {rel!r} must be a path relative to the evidence folder")
                continue
            shot = os.path.join(evidence, *parts)
            if not os.path.isfile(shot):
                res.missing.append(f"{tag} screenshot: {rel!r} not found under the evidence folder")
                continue
            info = inspect_png(shot)
            dpr = v.get("dpr")
            if "error" in info:
                res.missing.append(f"{tag} screenshot: {rel}: {info['error']}")
            elif isinstance(dpr, bool) or dpr not in DPRS:
                res.fails.append(f"{tag} dpr: {dpr!r}; take the screenshot at DPR 1, 2 or 3")
            elif info["w"] != v["width"] * dpr:
                res.fails.append(f"{tag} screenshot: {rel} is {info['w']} px wide, expected width x dpr ({v['width']} x {dpr})")
            else:
                if is_num(v.get("height")) and abs(info["h"] - v["height"] * dpr) > dpr:
                    res.fails.append(f"{tag} screenshot: {rel} is {info['h']} px tall, a first-viewport shot is "
                                     f"{v['height'] * dpr} (a full-page capture?)")
                if info["sha"] in hashes:
                    res.missing.append(f"{tag} screenshot: {rel} has the same content as {hashes[info['sha']]}")
                hashes.setdefault(info["sha"], tag)
            if where is not None and os.path.getmtime(shot) < newest:
                res.stale.append(f"{tag} screenshot: {rel} is older than {where}")
            ts = iso(v.get("captured_at"))
            if ts is None:
                res.missing.append(f"{tag} captured_at: {v.get('captured_at')!r} is not ISO 8601")
            elif ts > now + TOLERANCE_S:
                res.missing.append(f"{tag} captured_at {v.get('captured_at')!r} is in the future")
            elif where is not None and ts < newest - TOLERANCE_S:
                res.stale.append(f"{tag} captured_at is earlier than the newest source file {where}")
            elif abs(os.path.getmtime(shot) - ts) > 900:
                res.warns.append(f"{tag} screenshot: the file time differs from captured_at by more than 15 minutes")
    bid = probe.get("build_id")
    if has_git(project):
        if not (isinstance(bid, str) and re.fullmatch(r"git:[0-9a-f]{7,40}", bid)):
            res.missing.append(f"build_id {bid!r}: this project is a git checkout; record git:<short hash> (git rev-parse --short HEAD)")
        else:
            head = git_head(project)
            if head is None:
                res.warns.append("the git HEAD could not be read, so build_id was not compared")
            elif not head.startswith(bid[4:]):
                res.stale.append(f"build_id {bid} is not the current HEAD {head[:12]}; capture again after the last commit")


def evaluate_project(project, evidence=None, probe_path=None, src_roots=None, plan_path=None, routes=()):
    res = Result()
    try:
        project = os.path.abspath(project)
        evidence = os.path.abspath(evidence) if evidence else os.path.join(project, ".olympus")
        probe_path = probe_path or os.path.join(evidence, "07-mobile-probe.json")
        if not os.path.isfile(probe_path):
            res.missing.append(f"{probe_path}: no probe file")
            return res
        probe = load_probe(probe_path, res)
        if probe is None:
            return res
        plan_path = plan_path or os.path.join(evidence, "06-build-plan.md")
        plan = read_build_plan(plan_path)
        if plan is None:
            res.missing.append(f"{plan_path}: no build plan; the 390 px section and the waiver cannot be checked (give --build-plan)")
        check_rules(probe, res, routes, plan)
        if probe.get("schema") == SCHEMA:
            check_files(project, evidence, probe, probe_path, src_roots or [project], res)
            if plan is not None:
                check_build_plan(plan, probe, res)
    except Exception as e:                      # the gate never prints a traceback for bad evidence
        res.missing.append(f"the evidence is malformed ({type(e).__name__}: {e})")
    return res


def report(res, label, rules_only=False):
    for kind, items in (("MISSING", res.missing), ("STALE  ", res.stale), ("FAIL   ", res.fails),
                        ("WAIVED ", res.waived), ("WARN   ", res.warns)):
        for item in items:
            print(kind, item)
    code = res.code()
    counts = (f"{res.checked} viewport entries, {len(res.fails)} fail, {len(res.missing)} missing, "
              f"{len(res.stale)} stale, {len(res.waived)} waived, {len(res.warns)} warn")
    if rules_only:
        print(f"\nRULES ONLY ({label}): {'rules hold' if code == 0 else 'not passed, exit ' + str(code)}; this is not a Gate M pass "
              f"(no screenshot, freshness or build plan was checked); {counts}")
    elif code == 0:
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
def make_png(path, width, height=16, flat=False, header_only=False):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    base = bytes((j * 31 + 17) % 251 for j in range(width + 251))
    rows = [b"\x00" + (b"\x00" * width if flat else base[(i * 7) % 251:(i * 7) % 251 + width]) for i in range(height)]
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png[:24] if header_only else png)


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

    for name, want in (("before", 1), ("after", 0), ("tricky", 1)):
        res = Result()
        probe = load_probe(os.path.join(HERE, "fixtures", name, "expected-probe.json"), res)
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
        probe = load_probe(os.path.join(HERE, "fixtures", "after", "expected-probe.json"), scratch)
        probe["captured_at"] = now
        shots = []
        for r in probe["routes"]:
            for v in r["viewports"]:
                v["captured_at"] = now
                shots.append((os.path.join(evidence, *v["screenshot"].split("/")), v["width"], v["height"], v["dpr"]))
        for path, width, height, dpr in shots:
            make_png(path, width * dpr, height * dpr)
        pristine = json.dumps(probe)
        probe_path = os.path.join(evidence, "07-mobile-probe.json")
        plan_path = os.path.join(evidence, "06-build-plan.md")

        def write(path, text, encoding="utf-8"):
            with open(path, "w", encoding=encoding, newline="\n") as f:
                f.write(text)

        def case(label, want, mutate=None, raw=None, plan=PLAN_TEXT, bom=False, **kw):
            obj = json.loads(pristine)
            if mutate:
                mutate(obj)
            write(probe_path, raw if raw is not None else json.dumps(obj), "utf-8-sig" if bom else "utf-8")
            if plan is None:
                if os.path.exists(plan_path):
                    os.remove(plan_path)
            else:
                write(plan_path, plan)
            try:
                code = evaluate_project(project, **kw).code()
            except Exception as e:
                code = f"EXCEPTION {type(e).__name__}: {e}"
            expect(label, code, want)

        def vps(o, i=0):
            return o["routes"][0]["viewports"][i]

        case("fresh project", 0)
        future = time.time() + 300
        os.utime(src, (future, future))
        case("source newer than the evidence", 4)
        os.utime(src, (old, old))
        victim, width, height, dpr = shots[0]
        os.remove(victim)
        case("one screenshot deleted", 3)
        make_png(victim, width * dpr + 1, height * dpr)
        case("screenshot of the wrong width", 1)
        make_png(victim, width * dpr, 16)
        case("screenshot that is not viewport height (full-page capture)", 1)
        make_png(victim, width * dpr, height * dpr, flat=True)
        case("blank screenshot", 3)
        make_png(victim, width * dpr, height * dpr, header_only=True)
        case("screenshot that is only a PNG header", 3)
        make_png(victim, width * dpr, height * dpr)
        shutil.copyfile(shots[1][0], victim)
        case("a screenshot taken at another width", 1)
        make_png(victim, width * dpr, height * dpr)
        case("build plan without the 390 px section", 1, plan=PLAN_TEXT.replace("## First viewport at 390 px", "## Something else"))
        case("build plan with two navigation patterns", 1, plan=PLAN_TEXT.replace("Navigation pattern: bottom-tab-bar", "Navigation pattern: bottom-tab-bar, hamburger-drawer"))
        case("build plan with the section only inside a code block", 1, plan="```\n" + PLAN_TEXT + "```\n")
        case("build plan with an empty primary action", 1, plan=PLAN_TEXT.replace("Primary action: Book, fixed in the bottom tab bar", "Primary action:"))
        case("build plan written as a bold list", 0, plan=PLAN_TEXT.replace("Navigation pattern:", "- **Navigation pattern:**"))
        case("no build plan", 3, plan=None)
        case("probe file with a byte-order mark", 0, bom=True)
        case("probe file that is JSON null", 3, raw="null")
        case("probe file that is a list", 3, raw="[1, 2]")
        case("probe file with NaN", 3, raw=pristine.replace('"scroll_width": 390', '"scroll_width": NaN'))
        case("two entries for one width", 3, lambda o: o["routes"][0]["viewports"].append(dict(vps(o))))
        case("one route listed twice", 3, lambda o: o["routes"].append(json.loads(json.dumps(o["routes"][0]))))
        case("two widths pointing at one screenshot", 3, lambda o: vps(o, 1).update(screenshot=vps(o, 0)["screenshot"]))

        def second_route(o):
            r2 = json.loads(json.dumps(o["routes"][0]))
            r2["route"], r2["slug"] = "/menu", "menu"
            for v in r2["viewports"]:
                v["screenshot"] = v["screenshot"].replace("home", "menu")
            o["routes"].append(r2)
        copies = [s[0].replace("home", "menu") for s in shots]
        for s, c in zip(shots, copies):
            shutil.copyfile(s[0], c)
        case("a second route whose screenshots are copies of the first", 3, second_route)
        for c in copies:
            os.remove(c)
        case("captured_at in the future", 3, lambda o: vps(o).update(captured_at="2099-01-01T00:00:00Z"))
        case("top-level captured_at long before the sources", 4, lambda o: o.update(captured_at="2001-01-01T00:00:00Z"))
        case("min_px 10 although under_44 is empty", 1, lambda o: vps(o)["tap_targets"].update(min_px=10))
        case("min_font_px 12 although under_16 is empty", 1, lambda o: vps(o)["form_controls"].update(min_font_px=12))
        case("tap target total as a string", 3, lambda o: vps(o)["tap_targets"].update(total="1"))
        case("primary action found but without numbers", 3, lambda o: vps(o).update(primary_action={"found": True, "in_first_viewport": True, "in_thumb_zone": True}))
        case("primary action whose numbers contradict its flags", 1, lambda o: vps(o)["primary_action"].update(top=100, bottom=140, fixed=False))
        case("primary action covered by another element", 1, lambda o: vps(o)["primary_action"].update(covered_by="div.cookie-banner"))
        case("overflow hidden on the body while elements stick out", 1, lambda o: vps(o).update(overflow_x_root={"html": "visible", "body": "hidden"}, overflow_culprits=[{"sel": "div.wide", "right": 900}]))
        case("viewports given as a number", 3, lambda o: o["routes"][0].update(viewports=5))
        case("route name given as a list", 3, lambda o: o["routes"][0].update(route=["/"]))
        case("width given as a list", 3, lambda o: vps(o).update(width=[390]))
        case("env_sides holding a list", 1, lambda o: vps(o)["safe_area"].update(env_sides=[["bottom"]]))
        case("media_queries holding strings", 0, lambda o: vps(o).update(media_queries={"min_width": "1", "max_width": "3"}))
        case("deeply nested JSON", 3, raw="[" * 100000 + "]" * 100000)
        os.makedirs(os.path.join(tmp, "empty"))
        case("source folder with no source file", 3, src_roots=[os.path.join(tmp, "empty")])
        os.makedirs(os.path.join(project, "src", "build"), exist_ok=True)
        deep = os.path.join(project, "src", "build", "page.html")
        write(deep, "x")
        os.utime(deep, (future, future))
        case("a newer file in src/build counts as source", 4)
        os.remove(deep)
        gitd = os.path.join(tmp, "gitdir")
        os.makedirs(gitd)
        write(os.path.join(gitd, "HEAD"), "0123456789abcdef0123456789abcdef01234567\n")
        write(os.path.join(project, ".git"), "gitdir: " + gitd.replace("\\", "/") + "\n")
        case("git worktree and a build_id of another commit", 4, lambda o: o.update(build_id="git:deadbeefcafe"))
        case("git worktree and the matching build_id", 0, lambda o: o.update(build_id="git:0123456789ab"))
        case("git worktree and a build_id that is not a hash", 3, lambda o: o.update(build_id="manual"))
        os.remove(os.path.join(project, ".git"))
        case("waiver while the plan names a primary action", 1, lambda o: o["routes"][0].update(primary_action_waiver="legal page without a primary action"))
        case("waiver given as a dict", 1, lambda o: o["routes"][0].update(primary_action_waiver={"reason": "legal page without a primary action"}))
        case("waiver accepted by the plan", 0, lambda o: o["routes"][0].update(primary_action_waiver="legal page without a primary action"),
             plan=PLAN_TEXT.replace("Primary action: Book, fixed in the bottom tab bar", "Primary action: none, a legal page"))
        expect("no probe file", evaluate_project(os.path.join(tmp, "nowhere")).code(), 3)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("selftest passed" if ok else "selftest FAILED")
    return 0 if ok else 1


# ----------------------------------------------------------------- command line
def run(a, ap):
    if a.selftest:
        return selftest()
    if a.shots:
        if not os.path.isdir(a.shots):
            print(f"not a folder: {a.shots}")
            return 2
        return inspect_shots(a.shots)
    if a.rules_only:
        if not a.probe:
            ap.print_usage()
            return 2
        res = Result()
        probe = load_probe(a.probe, res)
        if probe is not None:
            check_rules(probe, res, a.routes, None)
        return report(res, a.probe, rules_only=True)
    if not a.project or not os.path.isdir(a.project):
        ap.print_usage()
        return 2
    for s in a.src:
        if not os.path.isdir(s):
            print(f"--src is not a folder: {s}")
            return 2
    res = evaluate_project(a.project, a.evidence, a.probe, a.src or None, a.build_plan, a.routes)
    return report(res, os.path.abspath(a.project))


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
    ap.add_argument("--rules-only", action="store_true", help="check the rules of a probe file; not a Gate M pass")
    ap.add_argument("--routes", nargs="*", default=[], help="routes that must be in the probe")
    ap.add_argument("--src", action="append", default=[], help="source folder for the freshness rule (repeatable)")
    ap.add_argument("--build-plan", help="build plan (default <evidence>/06-build-plan.md)")
    ap.add_argument("--shots", help="list the PNG files in a folder and the gate widths they could be")
    ap.add_argument("--selftest", action="store_true", help="run the fixtures and a temporary project")
    a = ap.parse_args(argv)
    try:
        return run(a, ap)
    except Exception as e:                      # last resort: a bad input must not end in a traceback
        print(f"MISSING the evidence could not be processed ({type(e).__name__}: {e})")
        print("\nGate M not passed: exit 3")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
