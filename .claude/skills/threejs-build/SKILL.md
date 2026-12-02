---
name: threejs-build
description: Implement an approved Three.js scene on a website. Owns the GLB pipeline (export, meshopt or Draco compression, KTX2 textures), the renderer and lighting setup, pointer picking with raycast hover, DOM-projected controls that keep the scene accessible, device-pixel-ratio and quality tiers, the render loop and its pauses, full disposal, and the reduced-motion, no-WebGL and context-loss fallbacks with phone GPU budgets. Use only after webgl-experience returned a go verdict and a WebGL contract; it builds that contract and does not decide whether 3D is justified.
---

# Three.js build

A 3D scene on a website is a guest in a document. The document must work without it, the scene must leave no trace
when it goes, and a three-year-old phone sets the budget.

This skill implements the contract that `webgl-experience` wrote into `06-build-plan.md`; that skill decides
whether 3D is justified and this one never reopens the verdict. It points out for the rest: scroll choreography is
`gsap-scrolltrigger` and `scroll-scrubbed-visual-sequence`; React lifecycle is `gsap-react`; the phone layout around
the canvas is `mobile-app-shell` and `mobile-web-app`; sourcing models, HDRIs and textures is
`library/catalog/3d.md` with the rights recorded through `asset-director`.

Authored for Convenium.Design on 2026-12-02. It is original text. The numbers in section 3 are starting figures, not
measurements; replace them with numbers from the project's own devices. `references/sources.md` lists which API
statements were checked against the three.js and glTF documentation and which were not.

## 0. Read the contract, then measure the asset

- Refuse to start without the WebGL contract in `06-build-plan.md` (verdict go, purpose, budgets, fallbacks). With
  no contract, stop and send the run back to `webgl-experience`. Copy its budget table into the task.
- If the need is one product that people rotate, the `model-viewer` web component (Apache-2.0) may be enough and is
  less code to own; use plain three.js when the contract needs control of the scene.
- Inspect every model before writing code: triangles, draw calls (meshes times materials), texture count and
  dimensions, file size, animation clips. A model over budget is an asset problem: fix it in the pipeline, not in
  the renderer.

## 1. GLB pipeline

- One format in production: binary glTF (`.glb`), Y up, metres, real-world scale, transforms applied, one root.
- Geometry compression: meshopt as the default (small decoder, fast, also compresses animation and morph data);
  Draco only for static, geometry-heavy files. Never both on one primitive. The ratified extension is
  `KHR_meshopt_compression`; `GLTFLoader` also reads the older vendor form `EXT_meshopt_compression`. Check which
  one the exporter writes and that the project's three.js version reads it.
- Textures: KTX2 with Basis (UASTC for normal maps, ETC1S for colour where banding allows); power-of-two sizes;
  at most 1024 px on phones and 2048 px on desktop; roughness, metalness and occlusion packed in one texture.
- Clean-up pass: weld, dedupe, prune unused nodes, join meshes that share a material, instance repeats
  (`InstancedMesh`), resample animation. The glTF Transform command line has `optimize`, `meshopt`, `draco`,
  `etc1s` and `uastc`; it is code and is listed in `docs/upgrade/NEEDS-OWNER.md`, not installed by this repository.
- Loading: `GLTFLoader` with `setMeshoptDecoder`, and `setDRACOLoader` or `setKTX2Loader` only when used. Host the
  decoder and transcoder files yourself (copied from the three.js package: `setDecoderPath` for Draco,
  `setTranscoderPath` for Basis, and call `detectSupport(renderer)` on `KTX2Loader` before loading); never load
  them from a third-party CDN. Use one `LoadingManager`. The poster image is in the DOM from the first paint, and the
  canvas fades in over it only after the first rendered frame.
- Record for every asset in the asset manifest: source, licence, original and shipped size, triangle count.

## 2. Renderer, colour and lighting

- One renderer and one canvas per page. Decide `antialias` once at creation (off on the low tier), set
  `alpha: true` only if the page shows through, and `powerPreference: 'high-performance'` only for the hero scene.
- Colour: the renderer's output colour space is sRGB (the current default). `GLTFLoader` tags the textures it
  creates; tag textures you load by hand (colour maps sRGB, data maps linear). Fix one tone mapping in the plan
  and check it on screen against the `DESIGN.md` palette.
- Lighting recipe by cost: (1) an environment map (prefiltered, small HDR or a generated room) for ambient light
  and reflections; (2) one directional key light; (3) shadows last: baked, a contact-shadow plane, or one 1024
  shadow map with a tight frustum. No real-time shadows on the low tier; no more than 3 dynamic lights.
- Materials: `MeshStandardMaterial` by default. `MeshPhysicalMaterial` (transmission, clearcoat) is a budget line
  and is switched off on phones.
- Post-processing is opt-in per effect with its frame-time cost written down; none on the low tier.

## 3. Quality tiers and pixel ratio

- Three tiers, chosen at start and lowered at run time: `high` (desktop, recent GPU), `mid` (recent phones,
  laptops), `low` (older phones, Save-Data, battery saver where detectable).
- Cap the pixel ratio: `renderer.setPixelRatio(Math.min(devicePixelRatio, cap))` with cap 2, 1.5 and 1. A phone at
  ratio 3 renders nine times the pixels of ratio 1; never pass the raw value.
- Choose the tier from signals, not user-agent strings: `(pointer: coarse)`, viewport area,
  `navigator.hardwareConcurrency`, `navigator.deviceMemory` where present, `prefers-reduced-data`. Then verify:
  measure the first 60 frames and step down one tier when the median frame time is over the tier's target. Step down
  only, with hysteresis; never oscillate.
- Starting budgets (more in `references/budgets.md`); the project's contract overrides them:

  | | low (phone) | mid | high |
  |---|---|---|---|
  | Triangles on screen | 100k or fewer | 300k | 1M |
  | Draw calls | 50 | 100 | 200 |
  | Texture memory | 64 MB | 128 MB | 256 MB |
  | 3D transfer (compressed) | 1.5 MB | 3 MB | 6 MB |
  | Frame target | 30 fps steady | 60 fps | 60 fps |
  | Pixel ratio cap | 1 | 1.5 | 2 |

## 4. Render loop

- Render on demand when nothing moves (a still product, orbit only): draw on input and on animation ticks, not every
  frame.
- Pause when the canvas is off screen (`IntersectionObserver`) and when the tab is hidden (`visibilitychange`);
  resume without a time jump by clamping the delta.
- One clock. If GSAP drives the scene, GSAP's ticker calls `render`; never two `requestAnimationFrame` loops.
- Resize with a `ResizeObserver` on the canvas container, not `window.resize`; update the camera aspect and the
  renderer size only when the size changed; reserve the layout space so the canvas causes no layout shift.

## 5. Pointer picking and hover

- One `Raycaster`, one pointer vector, pointer events on the canvas only. Raycast against a short list of pickable
  proxies (low-poly or bounding meshes), never the whole scene; at most once per frame, and only when the pointer
  moved.
- Hover is an enhancement. On `(pointer: coarse)` there is no hover: a tap selects, and a second tap or a visible
  button acts. Show a pointer cursor over pickable objects.
- Do not block scrolling: `touch-action: pan-y` on the canvas unless the contract gives the scene the gesture. Orbit
  controls on phones need an explicit "drag to rotate" mode or a two-finger rule.

## 6. DOM-projected controls

- Every action a person can take in the scene exists as a real `<button>` or `<a>` in the DOM, in reading order,
  with a text name. The canvas is `aria-hidden="true"` or `role="img"` with a text alternative; it is never the only
  way to reach something.
- Place labels and hotspot buttons by projecting the 3D anchor to screen space on every rendered frame
  (`vector.project(camera)` to a CSS `translate3d`). Hide them when they are behind the camera or occluded, and keep
  them 44 x 44 px or larger on phones.
- Focus and hover are one state: focusing the DOM button highlights the mesh, and hovering the mesh highlights the
  button. Keyboard order follows the DOM, not camera distance.
- Announce scene state changes in a polite live region; text stays in the DOM, never in textures.

## 7. Fallbacks

- Order of checks before any 3D code is downloaded: `prefers-reduced-motion: reduce` gives the poster (or a scene
  that renders one still frame, with no autoplay and no scroll-linked camera); no WebGL2 context gives the poster;
  Save-Data or `prefers-reduced-data` gives the poster with a "Load 3D" button; the low tier with a failed frame
  test gives the poster.
- The poster is a real `<img>` (AVIF or WebP, rendered from the same camera), present in the HTML and sized to the
  reserved box; it is the LCP element. The scene loads lazily with a dynamic `import()` after the first paint or on
  approach.
- Handle `webglcontextlost` (call `preventDefault()` so the browser may restore it, and show the poster) and
  `webglcontextrestored` (rebuild every GPU resource, or stay on the poster). Phones drop contexts when the page is
  in the background.
- With no JavaScript, the poster and all text and links still work.

## 8. Disposal

- One `dispose()` per scene module, called on route change, on unmount and when falling back: stop the loop;
  disconnect observers; remove listeners; traverse the scene and dispose every geometry, every material and every
  texture it holds (maps, environment map, render targets); dispose controls, composer passes, the PMREM
  generator and the decoders; call `renderer.dispose()`; remove the canvas; null the references.
- Prove it: mount and unmount the scene 10 times. `renderer.info.memory.geometries` and `.textures` return to the
  starting numbers and the JS heap does not climb.

## 9. Verify

| Check | How |
|---|---|
| Frame time per tier | a mid-range Android phone and an older iPhone, real devices; emulation does not model GPU or heat |
| Thermal soak | 5 minutes of continuous use; frame time must not collapse |
| Leak test | mount and unmount 10 times (section 8) |
| Context loss | `WEBGL_lose_context` on the canvas context, then restore |
| Fallback paths | reduced motion and no WebGL show the poster and every action works by keyboard |
| Loading | the LCP element is the poster; layout shift from the canvas is 0; 3D transfer within the budget |
| Touch | picking works by touch; the page still scrolls over the canvas |
| Evidence | `visual-qa` receives the poster and the scene at the phone widths of `library/gates/mobile/README.md` |

## Before you finish

| Symptom | Fix |
|---|---|
| Raw `devicePixelRatio` passed to the renderer | cap it by tier |
| The loop runs while off screen | `IntersectionObserver` pause |
| Memory climbs across routes | section 8 |
| A hotspot is only clickable inside the canvas | add a DOM button |
| White flash before the model appears | poster under the canvas |
| Draco decoder fetched from a CDN | host it yourself, or use meshopt |
| 4096 px textures on phones | KTX2 at 1024 |
| Real-time shadows on phones | baked shadow or contact plane |
| Two `requestAnimationFrame` loops | one ticker |
| The scene blocks page scroll | `touch-action: pan-y` |
| No WebGL contract in the plan | stop, go back to `webgl-experience` |
