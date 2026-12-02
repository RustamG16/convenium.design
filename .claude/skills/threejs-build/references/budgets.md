# Starting budgets and checklists

Starting figures; replace with measured numbers from the project's own devices. They complement
`../../webgl-experience/references/budget.md`, which asks for project-specific targets, and are overridden by the
WebGL contract in `06-build-plan.md`.

## Tier table

| | low (phone) | mid | high |
|---|---|---|---|
| Triangles on screen | 100k or fewer | 300k | 1M |
| Draw calls | 50 | 100 | 200 |
| Texture memory | 64 MB | 128 MB | 256 MB |
| 3D transfer (compressed) | 1.5 MB | 3 MB | 6 MB |
| Frame target | 30 fps steady | 60 fps | 60 fps |
| Pixel ratio cap | 1 | 1.5 | 2 |
| Texture size cap | 1024 px | 2048 px | 2048 px |
| Dynamic lights | 1 | 2 | 3 |
| Real-time shadows | none | one 1024 map | one 2048 map |
| Post-processing | none | one cheap effect | per effect, costed |

Texture memory is width x height x 4 bytes x 1.33 for mipmaps when a texture is uncompressed; KTX2 textures stay
compressed on the GPU and take a fraction of that. Count both numbers.

## Model inspection (record before coding)

- File size on disk and after compression.
- Triangles, vertices, meshes, materials, draw calls (meshes times materials).
- Textures: count, dimensions, format, colour space of each.
- Animation clips and their length; morph targets.
- Real-world scale and the origin of the root.

## Tier decision signals

Coarse pointer, viewport area, `hardwareConcurrency`, `deviceMemory` where present, `prefers-reduced-data`,
`prefers-reduced-motion`. Not the user agent. After the first 60 frames compare the median frame time with the tier
target and step down one tier if it is over; never step up in the same visit.

## Leak test, step by step

1. Note `renderer.info.memory.geometries`, `renderer.info.memory.textures` and the JS heap.
2. Mount the scene, wait for the first frame, unmount. Repeat 10 times.
3. The counters equal the starting numbers; the heap does not trend upward after a forced collection.
4. Repeat through a route change in the real app, not only through a test button.

## Phone checklist

Poster in the HTML; canvas lazy after first paint; 44 px hotspot buttons; no hover-only information; `touch-action:
pan-y` so the page scrolls; reduced motion shows the poster; battery saver and Save-Data show the poster with a
"Load 3D" button; context loss shows the poster; first scene frame within the budget on a mid-range Android phone.
