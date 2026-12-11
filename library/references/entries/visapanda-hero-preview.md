# visapanda-hero-preview: VisaPanda hero preview

Own work, **approved by owner on 2026-12-11 as good enough for client prototypes**. Source
`C:/Users/marij/Projects/scopg/preview` (screenshots from `C:/Users/marij/Projects/scopg/.olympus/qa/preview`) · not
published · serves: cinematic-site, marketing-site. Use it as the quality floor for a client prototype and as a
working setup to start from; never reuse the client's brand.

## Stack

Vite 8, React 19, TypeScript; GSAP 3.15 with ScrollTrigger and SplitText through `@gsap/react`; Lenis 1.3 on the GSAP
ticker; three 0.187 with `@react-three/fiber` 9 and `@react-three/drei` 10 (`Environment`, `Lightformer`, HDRI
`studio_small_09_1k.hdr`); a custom GLSL field shader (`field.glsl.ts`) and canvas-drawn textures; fonts Gambetta
(Fontshare) for display, Manrope for text, JetBrains Mono for labels; the mascot as a WebM/MP4 loop with poster.
Files: `App.tsx`, `Hero.tsx` (timeline), `Scene.tsx` (R3F), `Next.tsx`, `Cursor.tsx`, `state.ts` (shared scroll state
and the reduced-motion flag), `styles.css`.

## Chapter structure (one pinned hero, 3.8 viewports, scrub 0.8)

1. **Arrive** (load): a seal disc preloader fades into the scene; the headline "Stamped for China" rises by masked
   characters (stagger 0.035); lead, nav, two CTAs, founders line, scroll hint, rails and hairline follow; Lenis starts
   when the intro ends.
2. **Flow** (0 to 35 %): the band field flows, the camera pushes in, the headline tracks wider and lifts away, the
   passport rises into frame.
3. **Stamp** (35 to 64 %): the passport opens and slides right, the stamp descends, presses (squash), lifts; the seal
   blooms; four process steps enter one by one with a note.
4. **Window** (63 to 100 %): the page fills and becomes a rounded clip-path window onto the mascot video (scale 1.5 to
   1.12); three glass stat tiles tilt in and count up.

Then "Choose your door": three cards with pointer-driven 3D tilt and a light spot, entering on scroll. Custom cursor
on fine pointers only; a progress bar; under reduced motion the end states are shown and the shader time is frozen.
