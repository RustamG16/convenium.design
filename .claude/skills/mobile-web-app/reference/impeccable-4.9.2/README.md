# Impeccable mobile references (4.9.2), read-only

Reference pages only. They are not a second copy of the impeccable skill and there is no launcher here. Read
NOTICE.md for the source and the licence.

- Where a page says `$impeccable <command>`, use the repo's own impeccable skill
  (`library/skills/01-design-direction/impeccable`) or apply the rule by hand. `adapt.md` and `adapt.native.md` end
  with a hand-off to `$impeccable polish`; in this repository the polish pass is the finish review.
- `audit.native.md` ends with a step ("Save the Report") that runs a launcher from the skill's `scripts/` folder.
  That launcher is code and is not vendored: skip that step and keep the report in the project's `.olympus/`.
- `ios.md`, `android.md`, `adapt.native.md` and `audit.native.md` describe NATIVE apps (pt and dp units, Simulator
  and emulator screenshots). For a website the unit is CSS px, screenshots come from a browser and
  `mobile-web-app/SKILL.md` governs. Use them for vocabulary and for what a fluent iPhone or Android user expects.
- `adapt.md` is the web page. Read it for the mobile-first reasoning, input-method queries and the verification of
  custom controls (a slider can pass every width check and still refuse to drag on iOS).
- The tap-target numbers differ by platform: 44 CSS px on the web (Gate M), 44 pt on iOS, 48 dp on Android.
- Do not edit these files. A change goes into `mobile-web-app/SKILL.md`.
