# Sources and confidence (checked 2026-12-02)

What `SKILL.md` states about three.js and glTF, and what the documentation said on that date. "Unverified" means the
page could not be read when checked (a 404 or an empty shell) and the statement rests on long-standing practice;
re-check it against the current documentation before a client launch.

| Statement in the skill | Result | Source |
|---|---|---|
| The renderer's `outputColorSpace` defaults to sRGB | confirmed | three.js docs, WebGLRenderer |
| Colour textures need sRGB tagging, data textures stay linear; `GLTFLoader` tags its own | unverified: the colour management manual page returned 404 | three.js manual |
| `GLTFLoader` has `setMeshoptDecoder`, `setDRACOLoader`, `setKTX2Loader` | confirmed | three.js docs, GLTFLoader |
| `GLTFLoader` reads `KHR_meshopt_compression` (ratified) and `EXT_meshopt_compression` (vendor) | confirmed | GLTFLoader docs; Khronos glTF extensions folders (`EXT_` is under Vendor, `KHR_` under Khronos) |
| `KTX2Loader.detectSupport(renderer)` must be called before loading; `setTranscoderPath` is optional and defaults to `examples/jsm/libs/basis/` | confirmed | three.js docs, KTX2Loader |
| `DRACOLoader.setDecoderPath`; the example path is `examples/jsm/libs/draco/` | confirmed | three.js docs, DRACOLoader and GLTFLoader |
| `renderer.info.memory` has `geometries` and `textures`; `renderer.info.render` has `calls` and `triangles` | confirmed | three.js docs, WebGLRenderer and Info |
| Geometries, materials and textures need `.dispose()`; render targets and `renderer.dispose()` exist | partly: `renderer.dispose()` confirmed; the cleanup manual page returned 404 | three.js docs, WebGLRenderer |
| glTF Transform's command line has `optimize`, `meshopt`, `draco`, `etc1s`, `uastc`; the licence is MIT | confirmed | gltf-transform.dev/cli, its repository |
| `webglcontextlost` and `webglcontextrestored` events | confirmed; `preventDefault()` to allow restoration is the WebGL specification, not on the MDN pages read | MDN |
| Capping the pixel ratio by tier | the documentation only says `setPixelRatio` sets the ratio and gives no cap; the cap is this skill's recommendation | three.js docs |
| The meshopt decoder module ships with the three.js examples | unverified: no page named the import path | none |
| `model-viewer` is licensed Apache-2.0 | confirmed; its poster and loading attributes were not read | its repository and site |
| The budget numbers in section 3 and `budgets.md` | original starting figures, not measurements | none |
