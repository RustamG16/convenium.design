// Shared mutable scene state: GSAP tweens write, three.js reads every frame (no React re-renders).
export const S = {
  flow: 0,      // strata parting / drift 0..1
  push: 0,      // camera push-in 0..1
  pass: 0,      // passport rise 0..1
  open: 0,      // cover hinge + page fan 0..1
  stamp: 2.6,   // 0 high, 1 pressing, 0 again (driven as height)
  squash: 0,    // 0..1 press squash
  seal: 0,      // seal reveal 0..1
  bloom: 0,     // ink bloom 0..1
  zoom: 0,      // page scales to fill 0..1
  dark: 0,      // abyss veil on the field 0..1
  offsetX: 0,   // reduced-motion layout offset
  mx: 0, my: 0, // cursor -1..1 (smoothed in scene)
  intro: 0,     // scene fade-in 0..1
}
export const reduced = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
