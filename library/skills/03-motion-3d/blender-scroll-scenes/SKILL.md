---
name: blender-scroll-scenes
description: Use when building a cinematic scroll scene for the web from storyboard stills with Blender, meaning layered renders (colour, depth, alpha), a camera path mapped to scroll progress, depth-map parallax in WebGL, idle motion that keeps the background alive when scrolling stops, or a headless Blender CPU render run in the background.
---

# Blender scroll scenes

Owner's words this skill serves: "Use blender to create dynamic scroll animated scenes with parallax effect with elements floating with scroll and when stopping the scroll background stays dynamic."

Core rule: Blender bakes only what scroll scrubs (camera move, parallax, layer order). Everything that must move when scroll stops is NOT baked: it runs in the browser (section 4).

Tools on this machine (CPU only, about 30 s per 1080p frame):
- Blender: `C:\Users\marij\Projects\Convenium.World\convenium-mediastudio\.tools\blender-4.5.15-windows-x64\blender.exe`
- FFmpeg: `C:\Users\marij\Projects\Convenium.World\convenium-mediastudio\.tools\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe` (not on PATH; use the full path)
- Template: `templates/layered_scene.py` (next to this file; tested headless on 4.5.15, 2 frames at 25%)
- Web players it feeds: `preview-v2/src/depthgl.ts` (`DepthPlane`), `seq.ts` (`Seq`), `ScrubVideo.tsx`

Pipeline: storyboard stills (owner picked) -> planes in Blender -> layers -> WebP -> `DepthPlane` / `Seq` -> idle layer in the browser.

## 1. Layered renders

- One `.blend`/script per scene. Stills become textured planes (Emission shader mixed with Transparent by the image alpha, so no lighting and colour stays true). Simple geometry (floor, ribbon, cloth) only where a still cannot give parallax.
- Planes sit at distinct depths. Starting values from the template: bg z=-6, mid z=0, fg z=+4, camera z 10 -> 9. Floating elements (ornaments, petals, glass cards) are their own planes at fg depth or closer.
- Cut every plane from the storyboard still BEFORE Blender: bg (complete, no foreground), mid, fg float elements as alpha PNG. Do not stretch one flat still across depth.
- Passes per frame, all from one render, via the compositor (Cycles CPU, 12 samples, denoise off, `film_transparent = True`):

| Output | Folder | Format | Notes |
|---|---|---|---|
| colour | `color/` | PNG RGBA 8-bit | `view_transform = 'Standard'` |
| depth | `depth/` | PNG grey 16-bit | Z pass through Map Range, FIXED range, near = white (1.0), far = black (0.0) |
| alpha per plane | `alpha_bg/`, `alpha_mid/`, `alpha_fg/` | PNG grey 8-bit | Object Index + ID Mask (silhouette of the plane) |

- Depth rules: never use the Normalize node (it rescales per frame and the depth flickers while scrubbing). Use Map Range with constants `FAR`/`NEAR` (template: 18.0 / 4.5 metres) chosen once per scene so every frame covers about 0..1. A Mist pass is an acceptable alternative if mist start/depth are set once and never keyed.
- Depth and alpha File Output nodes use `color_management = 'OVERRIDE'` with `Non-Color` (raw data, no sRGB curve). The template does this.
- Alpha for a plane whose silhouette comes from its texture alpha (petals, ornaments): ID Mask only gives the quad. Render that plane in its own view layer (other collections excluded, `film_transparent`) and use its Combined alpha. Costs one extra render of that layer.
- Frame size: 16:9 at 1600x900 (desktop). Portrait is a separate render (section 5).

## 2. Camera path

- One camera. A Bezier curve with `use_path = True`, `path_duration = N`, a Follow Path constraint (`use_curve_follow = False`, camera keeps a fixed orientation), and two keyframes on `curve.eval_time`: 0 at frame 1, N at frame N, interpolation `LINEAR`.
- Frame range = scroll: frame k of N <-> progress (k-1)/(N-1). Frame 1 = progress 0, frame N = progress 1. Set `frame_start = 1`, `frame_end = N`.
- Constant speed in Blender (LINEAR). Easing lives in the browser (Lenis + GSAP ScrollTrigger `scrub`), so the scroll feel can change without re-rendering.
- N per scene: 60 to 120 frames. 60 for a short push or tilt, 90 default, 120 for a long dolly. More than 120 only with an owner yes (render time and bytes).
- Travel limits: lateral sway at most +/-0.6 world units and dolly at most 1 unit at the template's scale; the camera never passes through a plane; any move must stay inside the 10% overscan (section 3).
- Chaining: the end pose of scene A equals the start pose of scene B (same curve end point, same lens). Render the shared boundary once and copy the file: B's `f0001` is a byte copy of A's `f{N}`. Verify with `sha256sum` (check 4). Fix `sc.cycles.seed` so a re-render of the same frame is reproducible; copying is still the rule.
- No pixel patching, no frame-blend retiming: if a boundary does not match, re-render.

## 3. Depth parallax in the browser (`depthgl.ts`)

How `DepthPlane` reads the files: `load(id, colourUrl, depthUrl)`; the fragment shader samples the depth red channel, `dd = d - 0.5`, and shifts the colour lookup by `par * dd * 2` (field `px`/`py` per layer, image uv). Near (white) moves by +p, far (black) by -p. The player assumes a 16:9 image (`ia = 16/9`), so desktop frames must be 16:9.

Rules:
- Max displacement: `|px|, |py|` at most 0.02 of image width (32 px at 1600 wide) by default; hard ceiling 0.04. Beyond that, edges tear. Raise only after looking at the full-size result.
- Overscan the camera by 10%: planes are sized to the frustum x 1.10 plus the sway distance (template: `OVERSCAN = 1.10`). The page shows the inner 90.9% (crop in CSS or `fx`/zoom `s` about 1.10).
- Depth edges: before WebP export, dilate the depth map 2 px at foreground edges so silhouettes do not pull background texels, and blur depth 1 px (`-vf gblur=sigma=1`). Hard 0/1 steps in depth are the main cause of tearing.
- Inpaint: bg plane must be complete behind foreground cut-outs (paint or generate the area behind mid and fg elements). A bg with a hole shows the hole the moment the camera moves.
- Depth maps hold the nearest surface per pixel, not layers. For big separations, use separate alpha planes (fg/mid) composited in order instead of relying on one depth map.
- Pointer tilt on desktop: add to `px`/`py` of each layer, same ceiling.

Frame sequences: `Seq` expects 0-based `url(i)`. Map: `i => base + 'f' + String(i + 1).padStart(4, '0') + '.webp'` with `count = N`. Seq keeps DPR at most 1.5 and 1920x1080 maximum; pass `transparent: true` for alpha layers.

## 4. Idle layer (NOT baked)

Runs in real time in the browser so the background stays dynamic after the scroll stops. Frame loop independent of scroll; paused when the tab is hidden; reduced-motion shows a still.

| Not baked | How in the browser |
|---|---|
| dust, sparks, embers, petals | particles (r3f points or canvas), 150 to 400 on desktop, 60 to 120 on phone |
| light flicker, fire glow | shader term on the colour plane (`depthgl` `fire` + `fl` driven by time, not scroll) |
| wind sway, cloth, grass | vertex or UV sine warp on the depth plane, amplitude at most 0.004 uv |
| drifting ornaments, floating cards | alpha sprites on their own plane, slow sine (period 6 to 14 s) plus scroll parallax |
| pointer tilt (desktop) | small px/py offset, eased |

Exported as separate alpha sprites (never baked into colour): buta and other ornaments, petals, glass cards, any element that drifts or sways. Export each as a transparent PNG -> WebP (alpha), 512 px longest side or smaller, plus the plane depth value it lives at. If an element is baked into the colour plane it cannot float, and the background freezes with it.
Living loops (fire, grass, cloth video) are a separate step (generated clips; owner approves before final). Not part of this skill.

## 5. Export

Naming (relative to the scene folder, frame number 4 digits starting at 0001):

```
scene-id/color/f0001.webp  ...  f0090.webp
scene-id/depth/f0001.webp
scene-id/alpha/alpha_mid/f0001.webp      (only layers that are used)
scene-id/sprites/petal-a.webp            (idle sprites, section 4)
scene-id/phone/color/f0001.webp  phone/depth/...   (portrait set, same names)
scene-id/manifest.json
```

Sizes and budgets:
- Desktop 1600x900. Phone: separate Blender run, `PORTRAIT=1` (900x1600 in the template), same camera path, composition checked at 390 px width. Do not crop the desktop frames for phone.
- Colour WebP quality 80: at most 140 KB per frame desktop, at most 80 KB phone. Whole scene colour at most 12 MB desktop, 6 MB phone. Depth and alpha lossless WebP: at most 60 KB per frame (smooth maps compress small). If over budget, lower quality to 72 before reducing frame count.
- Depth WebP is 8-bit (web); source stays 16-bit PNG. WebP has no grey mode: depth is stored as R=G=B, so "single-channel" means R equals G equals B.

FFmpeg (full path above; example with `FF` set to it; batch 1-based numbering preserved):

```bash
FF="C:/Users/marij/Projects/Convenium.World/convenium-mediastudio/.tools/ffmpeg-9.0.2-essentials_build/bin/ffmpeg.exe"
# colour: PNG -> WebP q80
mkdir -p web/color && "$FF" -y -start_number 1 -i out/color/f%04d.png -c:v libwebp -quality 80 -compression_level 6 -start_number 1 web/color/f%04d.webp
# depth: 16-bit PNG -> 8-bit lossless WebP, 1 px blur
mkdir -p web/depth && "$FF" -y -start_number 1 -i out/depth/f%04d.png -vf "gblur=sigma=1" -c:v libwebp -lossless 1 -compression_level 6 -start_number 1 web/depth/f%04d.webp
# alpha: same as depth, per plane folder
# all-intra MP4 when a video scrub is used instead of frames (every frame a keyframe, seekable)
"$FF" -y -framerate 30 -start_number 1 -i out/color/f%04d.png -c:v libx264 -g 1 -crf 22 -pix_fmt yuv420p -an -movflags +faststart scene.mp4
```

Video scrub limits: at most 150 frames at 1280x720 (`-vf scale=1280:-2`); phone 720x1280. All-intra MP4 is about 8 to 25 MB per 5 s, so frames are the default and MP4 is the exception.

`manifest.json` (written after export, read by the page):

```json
{
  "id": "scene-id", "frames": 90, "fps": 30, "width": 1600, "height": 900,
  "phone": { "width": 900, "height": 1600 },
  "overscan": 1.10, "depth": { "near": 4.5, "far": 18.0, "invert": "near=white" },
  "layers": ["color", "depth", "alpha_bg", "alpha_mid", "alpha_fg"],
  "pattern": "{layer}/f{n:04d}.webp", "sprites": ["petal-a.webp"],
  "sha256_first": "...", "sha256_last": "..."
}
```

## 6. Headless operation

Exact command (Git Bash; PowerShell uses the same flags):

```bash
BL="C:/Users/marij/Projects/Convenium.World/convenium-mediastudio/.tools/blender-4.5.15-windows-x64/blender.exe"
"$BL" -b --factory-startup -P scene.py -- OUT_DIR PCT FRAMES N [PLATE_DIR] > render.log 2>&1
# or from a saved file:  "$BL" -b scene.blend -P script.py -- args
```

Template arguments after `--`: `OUT_DIR`, `PCT` (resolution percent, default 100), `FRAMES` (`all` or `1,30,60`), `N` (frame count, default 90), `PLATE_DIR` (optional, `bg.png`, `mid.png`, `fg.png`). `PORTRAIT=1` as an environment variable switches to the phone size.

Rules:
- Never render in the foreground. Start with the Bash tool's `run_in_background`, redirect everything to a log file (`> render.log 2>&1`), and poll with `grep FRAME render.log | tail -3` (the template prints `FRAME k/N done in Xs`). Do not poll in a sleep loop; wait for the completion notice.
- One Blender process at a time (CPU only).
- Test first: 3 frames at 25% (`PCT=25`, `FRAMES=1,45,90`). Open the three colour frames and the depth frame at full size and check composition, depth range and alpha before any full render. Only then run `PCT=100 FRAMES=all`.
- Resume: rerun with the missing frame numbers in `FRAMES`; frames already written stay.
- Timing estimate: seconds = frames x 30 x (PCT/100)^2. Example: 90 frames at 100% = 2700 s = 45 min; the 25% test of 3 frames is about 3 x 30 x 0.0625 = 6 s plus start-up. A desktop scene plus its phone set = 2 renders; say so before starting.
- Blender 4.5 names: engine `'CYCLES'` (`device = 'CPU'`); `'BLENDER_EEVEE_NEXT'` exists in 4.5 but needs OpenGL and is unverified on this Intel-only machine, so do not use it. Compositor: `scene.use_nodes = True` (valid in 4.5), File Output node `file_slots`.
- "Error: Not freed memory blocks: 3" at exit is harmless. Any Python Traceback is not.
- Only open `.blend` files and run scripts that you or the project wrote (they execute code).

## 7. Done checks (all five must pass, report each with its number)

1. Frame count: files in `color/` equal `manifest.frames`, numbered `f0001..f{N}` with no gaps; `depth/` and every used `alpha_*` folder have the same count.
2. Size: every colour WebP at most 140 KB (phone 80 KB), every depth/alpha WebP at most 60 KB; total colour at most 12 MB (phone 6 MB).
3. Depth: PNG source is 16-bit grey (header byte 24 = 16, colour type 0); the WebP has R=G=B everywhere; min is at most 0.1 and max is at least 0.9 across the scene (covers 0..1); the Normalize node is not used.
4. Boundary frames: `sha256sum` of this scene's `f{N}` equals the next scene's `f0001` (byte-identical), and first/last hashes are written in the manifest.
5. Phone: the `phone/` set exists with the same frame count and manifest entry, rendered at portrait size (900x1600), not cropped from desktop; plus a 3-frame test render was made and viewed before the full run (log shows it).

Quick hash check: `sha256sum scene-a/color/f0090.webp scene-b/color/f0001.webp`.

## Common mistakes

| Mistake | Fix |
|---|---|
| Depth flickers during scrub | Normalize used; replace with fixed Map Range |
| Depth looks washed out in the player | depth saved through sRGB; set Non-Color override on the File Output node |
| Edge tearing at silhouettes | displacement above 0.02, no depth dilate, bg not inpainted |
| Background freezes when scroll stops | ornaments, dust or flicker were baked into colour; move to idle layer |
| Black corners at the ends of the path | overscan below 10% or planes smaller than frustum + sway |
| Second scene jumps at the cut | boundary not a copied file; re-copy `f{N}`, never re-render for the boundary |
| Phone looks wrong | desktop frame cropped instead of a portrait render; `depthgl.ts` assumes 16:9, so pass the portrait set with its own cover handling and check at 390 px |
