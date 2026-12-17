"""Cinematic story checks shared by planning, readiness and verification.
These validate evidence coverage. Only someone seeing the rendered page can judge meaning.
"""
import json
from pathlib import Path
import re

FILE = "02-story.json"
SKILL = "cinematic-copy-handoff"
REVIEW = "08-story-review.json"
CUES = {"cinematic-scroll-storytelling", "scroll-scrubbed-visual-sequence", SKILL}
PLACEHOLDER = re.compile(r"^(?:[-.…?]+|<.*>|tbd\b.*|todo\b.*|n/?a|placeholder|lorem ipsum.*)$", re.I)


def required(plan):
    row = plan.get("work_type_row")
    kind = plan.get("work_type")
    phases = plan.get("phases")
    return (plan.get("story_required") is True or row == "cinematic-site"
            or (not row and kind == "new-site" and plan.get("ambition") == "high")
            or (kind in ("new-site", "new-page", "redesign") and plan.get("three_d_planned") is True)
            or any(str(p.get("skill")) in CUES for p in (phases if isinstance(phases, list) else [])
                   if isinstance(p, dict)))


def phase_errors(plan):
    if not required(plan):
        return []
    if not isinstance(plan.get("phases"), list):
        return ["expected a list of phases"]
    phases = [p for p in plan["phases"] if isinstance(p, dict)]
    def paths(p, field):
        items = p.get(field)
        return [str(o).replace("\\", "/").removeprefix("./") for o in items] if isinstance(items, list) else []
    author = [i for i, p in enumerate(phases) if p.get("skill") == SKILL
              and p.get("agent") == "director" and ".olympus/" + FILE in paths(p, "outputs")]
    if len(author) != 1:
        return [f"schedule one director phase with {SKILL} producing .olympus/{FILE} before the first concept"]
    issues = []
    for i, phase in enumerate(phases):
        outputs = paths(phase, "outputs")
        creative = (phase.get("agent") in ("design-engineer", "asset-producer")
                    or phase.get("skill") in ("concept-studio", "asset-director")
                    or any(o.endswith(("02-concepts.md", "04-visual-direction.json", "06-build-plan.md",
                                       "03-readiness.json", "05-asset-manifest.md")) for o in outputs))
        if creative and i <= author[0]:
            issues.append(f"{phase.get('id')} runs before the story")
        if creative and ".olympus/" + FILE not in paths(phase, "inputs"):
            issues.append(f"{phase.get('id')} needs .olympus/{FILE} as input")
    if plan.get("copy_handoff"):
        source = plan["copy_handoff"]
        if not isinstance(source, dict) or not present(source.get("skill_path")) or not present(source.get("output")):
            issues.append("copy_handoff needs skill_path and output")
        else:
            target = source["output"]
            if not any(target in paths(p, "outputs") for p in phases[:author[0]]) or target not in paths(phases[author[0]], "inputs"):
                issues.append("schedule the writing handoff before the story and read it in the story phase")
    if phases[author[0]].get("parallel") is True:
        issues.append("the story must finish before creative work starts")
    return issues


def present(v):
    return isinstance(v, str) and bool(v.strip()) and not PLACEHOLDER.fullmatch(v.strip())


def norm(v):
    return " ".join(re.findall(r"\w+", v.casefold())) if isinstance(v, str) else ""


def validate(story, review=None):
    if not isinstance(story, dict) or story.get("schema") != "convenium.story/1":
        return ["expected a convenium.story/1 object"]
    issues = []
    def need(obj, where, fields):
        for key in fields.split():
            if not present(obj.get(key)):
                issues.append(f"{where}: missing {key}")
    need(story, "brief", "audience question promise why_together next_action")
    locales = story.get("locales")
    if not isinstance(locales, list) or not locales or not all(present(l) for l in locales):
        issues.append("list the actual launch locales")
        locales = []
    beats = story.get("beats")
    if not isinstance(beats, list) or len(beats) < 2 or not all(isinstance(b, dict) for b in beats):
        return issues + ["supply at least two ordered beats"]
    ids, facts, expected = set(), set(), story.get("question")
    for i, b in enumerate(beats):
        k = f"beat {i+1}"
        need(b, k, "id question visible learns cue fallback")
        key = norm(b.get("id"))
        if key in ids:
            issues.append(f"{k}: duplicate beat")
        ids.add(key)
        if norm(b.get("question")) != norm(expected):
            issues.append(f"{k}: question does not follow the preceding handoff")
        fact = norm(b.get("learns"))
        if fact in facts or fact == norm(b.get("visible")):
            issues.append(f"{k}: give a new takeaway beyond the visual description")
        facts.add(fact)
        expected = b.get("leads_to")
        need(b, k, "leads_to")
        if i < len(beats)-1:
            need(b, k, "because")
        lines = b.get("copy")
        if not isinstance(lines, dict):
            issues.append(f"{k}: copy must be keyed by language")
        else:
            need(lines, k, " ".join(locales))
    if norm(expected) != norm(story.get("next_action")):
        issues.append("last beat must lead to the declared visitor action")
    offers = story.get("services")
    if not isinstance(offers, list) or not all(isinstance(x, dict) for x in offers):
        return issues + ["services must be a list of concrete demonstrations"]
    if not offers and not present(story.get("no_services_reason")):
        issues.append("list the services or explain why this experience offers none")
    seen, names = set(), set()
    for i, demo in enumerate(offers):
        k = f"service {i+1}"
        need(demo, k, "id beat need deliverable action result")
        if demo.get("proof_type") not in ("interaction", "comparison", "artifact", "walkthrough", "excerpt"):
            issues.append(f"{k}: show a demonstration, scenery alone is insufficient")
        if norm(demo.get("beat")) not in ids:
            issues.append(f"{k}: demo is not attached to a beat")
        result = norm(demo.get("result"))
        name = norm(demo.get("id"))
        if name in names or result in seen or result in [norm(demo.get(f)) for f in ("action", "deliverable")]:
            issues.append(f"{k}: show a distinct observable result")
        seen.add(result)
        names.add(name)
    if review is not None:
        if not isinstance(review, dict) or review.get("scope") != "rendered-only":
            return issues + ["record the separate rendered-only review"]
        need(review, "review", "first_impression understood_offer understood_connection next_step evidence")
        if review.get("verdict") != "pass":
            issues.append("comprehension unresolved, visual score cannot override it")
        tested = review.get("observations")
        if not isinstance(tested, dict):
            issues.append("review must include service observations")
        else:
            for demo in offers:
                key = str(demo.get("id", ""))
                if not present(tested.get(key)):
                    issues.append(f"review: missing observation for {key}")
    return issues


def check(project, finished=False, plan=None):
    base = Path(project) / ".olympus"
    def read(name):
        return json.loads((base / name).read_text(encoding="utf-8-sig"))
    try:
        story = read(FILE)
        review = read(REVIEW) if finished else None
        if finished and review is None:
            return [f"{REVIEW}: expected review evidence"]
        issues = validate(story, review)
        if issues or not plan:
            return issues
        for key, actual in (("locales", story["locales"]), ("service_ids", [s["id"] for s in story["services"]])):
            if key in plan and (not isinstance(plan[key], list) or set(map(str, plan[key])) != set(actual)):
                issues.append(f"{key} must cover the declared plan exactly")
        source = plan.get("copy_handoff")
        if source:
            import hashlib
            if not isinstance(source, dict) or not present(source.get("output")) or not present(source.get("skill_path")):
                return issues + ["malformed writing handoff"]
            evidence = json.loads((Path(project) / source["output"]).read_text(encoding="utf-8-sig"))
            digest = hashlib.sha256(Path(source["skill_path"]).read_bytes()).hexdigest()
            if not isinstance(evidence, dict) or evidence.get("skill_sha256") != digest:
                return issues + ["writing skill body hash missing or stale"]
            for field in ("buyer_intent", "query_evidence", "claim_source", "review_status"):
                if not present(evidence.get(field)):
                    issues.append(f"writing handoff: missing {field}")
            for locale in story["locales"]:
                if not isinstance(evidence.get("copy"), dict) or not present(evidence["copy"].get(locale)):
                    issues.append(f"writing handoff: missing {locale} draft")
        return issues
    except (OSError, ValueError) as exc:
        return [f"story evidence missing or unreadable: {exc}"]
