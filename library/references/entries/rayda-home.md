# rayda-home: Rayda concept site, home

Owner's own earlier project. Live https://rustamg16.github.io/rayda-concept/ · source `C:/Users/marij/Projects/Rayda` ·
seen 2026-12-11 · serves: cinematic-site, marketing-site.

Order: intro film and hero panels → "Discover three countries" frame-scrub sequence (`ScrubSequence`) → dark globe
section (dotted three.js globe with route arcs, three country cards) → tours → MICE → ground → process timeline →
trip builder → proof → FAQ → journal → closing → explore.

Motion: Lenis lerp 0.1 on the GSAP ticker; ScrollTrigger scrub 0.6 on film and globe; a six-panel CSS intro and a
`clip-path: inset()` film reveal; a header card drop; the three.js fox guide (`src/features/fox`) and globe
(`src/features/globe`); the intro is skipped on a repeat visit.

Stack (`package.json`): Vite, React 19, TypeScript, GSAP 3.15 with @gsap/react, Lenis 1.3, three 0.187, d3-geo,
topojson-client, world-atlas; Vitest. This is the default setup for a new pitch site (`AGENTS.md` § Reference first).
