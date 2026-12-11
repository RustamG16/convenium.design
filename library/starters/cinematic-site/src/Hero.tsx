import { lazy, Suspense, useRef } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { SplitText } from 'gsap/SplitText'
import { useGSAP } from '@gsap/react'
import Lenis from 'lenis'
import { S, reduced } from './state'

const Scene = lazy(() => import('./Scene'))
gsap.registerPlugin(ScrollTrigger, SplitText, useGSAP)

const NAV = ['Work', 'Services', 'About', 'Journal', 'Contact']
const STEPS = [['01', 'Listen'], ['02', 'Shape'], ['03', 'Build'], ['04', 'Launch']]
const STATS = [
  { n: 4, l: 'proof figure one', s: 'Replace with a real, sourced number.' },
  { n: 16, l: 'proof figure two', s: 'Replace with a real, sourced number.' },
  { n: 2, l: 'proof figure three', s: 'Replace with a real, sourced number.' },
]

export default function Hero({ visible }: { visible: boolean }) {
  const root = useRef<HTMLElement>(null)

  useGSAP((_c, contextSafe) => {
    const q = gsap.utils.selector(root)
    const vh = () => window.innerHeight

    // ---- reduced motion: one composed frame, no scrubbing ----
    if (reduced) {
      Object.assign(S, { flow: 0.45, push: 0.5, pass: 1, open: 1, stamp: 2.5, seal: 1, offsetX: 1.5, intro: 1 })
      gsap.set(q('.pre'), { display: 'none' })
      return
    }

    // ---- smooth scroll, one ticker ----
    const lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.9 })
    lenis.stop()
    lenis.on('scroll', ScrollTrigger.update)
    const tick = (t: number) => lenis.raf(t * 1000)
    gsap.ticker.add(tick); gsap.ticker.lagSmoothing(0)
    ;(window as any).__lenis = lenis

    // ---- pointer into the scene + magnetic primary button ----
    const onMove = (e: PointerEvent) => { S.mx = (e.clientX / innerWidth) * 2 - 1; S.my = -((e.clientY / innerHeight) * 2 - 1) }
    window.addEventListener('pointermove', onMove)
    const mag = q('.btn-red')[0] as HTMLElement
    const mx = gsap.quickTo(mag, 'x', { duration: 0.5, ease: 'elastic.out(1,0.5)' })
    const my = gsap.quickTo(mag, 'y', { duration: 0.5, ease: 'elastic.out(1,0.5)' })
    const magMove = contextSafe!((e: PointerEvent) => { const r = mag.getBoundingClientRect(); mx((e.clientX - (r.left + r.width / 2)) * 0.28); my((e.clientY - (r.top + r.height / 2)) * 0.34) })
    const magLeave = contextSafe!(() => { mx(0); my(0) })
    mag.addEventListener('pointermove', magMove); mag.addEventListener('pointerleave', magLeave)

    // ---- progress line ----
    const setProg = gsap.quickSetter(document.getElementById('prog'), 'scaleX')
    ScrollTrigger.create({ start: 0, end: 'max', onUpdate: s => setProg(s.progress) })
    const idxN = document.getElementById('idx-n')!, idxT = document.getElementById('idx-t')!
    ScrollTrigger.create({ trigger: root.current, start: 'top top', end: () => '+=' + vh() * 3.8, onUpdate: s => {
      const i = s.progress < 0.35 ? 0 : s.progress < 0.65 ? 1 : 2
      const n = '0' + (i + 1), t = ['Arrive', 'Stamp', 'Reveal'][i]
      if (idxN.textContent !== n) { idxN.textContent = n; idxT.textContent = t }
    } })

    // ---- initial states ----
    gsap.set(q('.stage'), { opacity: 0 })
    gsap.set(q('.nav, .founders, .scrollhint, .idx'), { opacity: 0, y: -10 }); gsap.set(q('.rail, .hair'), { opacity: 0 })
    gsap.set(q('.lead, .cta .btn'), { opacity: 0, y: 22 })
    gsap.set(q('.winmask'), { opacity: 0 })
    gsap.set(q('.tile'), { opacity: 0, y: 40, rotateX: -14, transformPerspective: 900 })

    const clip = { t: 0 }
    const CA = [42, 28, 42, 60, 50, 50, 50, 50, 50, 50, 50, 50]
    const CB = [8, 8, 8, 40, 46, 18, 50, 22, 30, 40, 34, 26]
    let split: SplitText | null = null
    let master: gsap.core.Timeline | null = null
    const build = () => {
      split = SplitText.create(q('.title h1')[0] as HTMLElement, { type: 'chars', mask: 'chars', charsClass: 'ch' })
      gsap.set(split.chars, { yPercent: 115 })

      // ---------- load sequence ----------
      const intro = gsap.timeline({ defaults: { ease: 'power3.out' }, onComplete: () => lenis.start() })
      intro
        .fromTo(q('.pre-disc'), { scale: 0.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: 'back.out(1.6)' })
        .to(q('.pre'), { opacity: 0, duration: 0.4, ease: 'power2.inOut', onComplete: () => { (q('.pre')[0] as HTMLElement).style.display = 'none' } }, '+=0.2')
        .to(q('.stage'), { opacity: 1, duration: 1.1 }, '<0.1')
        .to(S, { intro: 1, duration: 1.4, ease: 'power2.out' }, '<')
        .to(split!.chars, { yPercent: 0, duration: 1.0, ease: 'power4.out', stagger: 0.035 }, '<0.2')
        .to(q('.lead'), { opacity: 0.9, y: 0, duration: 0.8 }, '>-0.5')
        .to(q('.nav'), { opacity: 1, y: 0, duration: 0.8 }, '<0.1')
        .to(q('.cta .btn'), { opacity: 1, y: 0, duration: 0.8, stagger: 0.1 }, '<0.1')
        .to(q('.founders, .scrollhint, .idx'), { opacity: 0.8, y: 0, duration: 0.8 }, '<0.1')
        .to(q('.rail, .hair'), { opacity: 1, duration: 1.2 }, '<')

      // ---------- pinned, scrubbed master timeline: positions are percent of scroll (0..100) ----------
      const tl = gsap.timeline({
        defaults: { ease: 'none' },
        scrollTrigger: { trigger: root.current, start: 'top top', end: () => '+=' + vh() * 3.8, pin: true, scrub: 0.8, anticipatePin: 1, invalidateOnRefresh: true },
      })
      // chapter 2: the bands part, camera pushes, headline tracks wider and lifts away, passport rises
      tl.to(S, { flow: 0.55, push: 1, duration: 35 }, 0)
        .to(q('.title h1'), { letterSpacing: '0.13em', duration: 16, ease: 'power1.in' }, 0)
        .to(q('.title'), { yPercent: -34, opacity: 0, duration: 16, ease: 'power2.in' }, 0)
        .to(q('.founders, .scrollhint'), { opacity: 0, duration: 8 }, 0)
        .to(S, { pass: 1, duration: 22, ease: 'power2.out' }, 13)
      // chapter 3: open, slide right, stamp descends, presses, lifts; seal appears; four steps
        .to(S, { open: 1, duration: 12, ease: 'power2.inOut' }, 35)
        .to(q('.scrim'), { opacity: 1, duration: 8 }, 36)
        .to(q('.scrim'), { opacity: 0, duration: 5 }, 63)
        .to(S, { offsetX: 1.5, duration: 12, ease: 'power2.inOut' }, 35)
        .fromTo(S, { stamp: 2.0 }, { stamp: 0, duration: 6, ease: 'power3.in', immediateRender: false }, 46)
        .to(S, { squash: 1, duration: 0.7, ease: 'power4.out' }, 52)
        .to(S, { seal: 1, duration: 1.2, ease: 'power2.out' }, 52)
        .to(S, { bloom: 1, duration: 7, ease: 'power1.out' }, 52)
        .to(S, { squash: 0, duration: 3, ease: 'power2.out' }, 53)
        .to(S, { stamp: 2.6, duration: 4.5, ease: 'power2.in' }, 54.5)
        .fromTo(q('.step'), { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 2.2, ease: 'power3.out', stagger: 2.2 }, 51)
        .fromTo(q('.note'), { opacity: 0 }, { opacity: 0.85, duration: 3 }, 60)
        .to(q('.step, .note'), { opacity: 0, duration: 3 }, 64)
      // chapter 4: page fills, becomes a window onto the film, figures count up
        .to(S, { zoom: 1, offsetX: 1.03, duration: 13, ease: 'power2.inOut' }, 63)
        .to(q('.veil'), { opacity: 1, duration: 9 }, 67)
        .set(q('.winmask'), { opacity: 1 }, 73)
        .to(clip, { t: 1, duration: 15, ease: 'power3.inOut', onUpdate: () => { const f = (i: number) => (CA[i] + (CB[i] - CA[i]) * clip.t).toFixed(2) + '%'; (q('.winmask')[0] as HTMLElement).style.clipPath = `inset(${f(0)} ${f(1)} ${f(2)} ${f(3)} round ${f(4)} ${f(5)} ${f(6)} ${f(7)} / ${f(8)} ${f(9)} ${f(10)} ${f(11)})` } }, 73)
        .fromTo(q('.winmask .vid'), { scale: 1.5 }, { scale: 1.12, duration: 20 }, 73)
        .to(q('.tile'), { opacity: 1, y: 0, rotateX: 0, duration: 6, ease: 'power3.out', stagger: 3.2 }, 82)
        .to(q('.win-cap'), { opacity: 0.8, duration: 4 }, 90)
      const counts = [{ v: 0 }, { v: 0 }, { v: 0 }]
      STATS.forEach((st, i) => {
        tl.to(counts[i], { v: st.n, duration: 7, ease: 'power2.out', onUpdate: () => { const el = q('.tile .n')[i]; if (el) el.textContent = String(Math.round(counts[i].v)) } }, 82 + i * 3.2)
      })
      tl.to({}, { duration: 1 }, 99)
      master = tl
      ScrollTrigger.refresh()
    }

    document.fonts.ready.then(() => { if (!root.current) return; build() })

    return () => {
      split?.revert(); master?.kill()
      window.removeEventListener('pointermove', onMove)
      mag.removeEventListener('pointermove', magMove); mag.removeEventListener('pointerleave', magLeave)
      gsap.ticker.remove(tick); lenis.destroy()
    }
  }, { scope: root })

  return (
    <section className="hero" ref={root}>
      <div className="pre"><div className="pre-disc"><span className="mark" style={{ width: 54, height: 54, background: '#E2E2E0', WebkitMask: 'url(/placeholder/mark.svg) center/contain no-repeat', mask: 'url(/placeholder/mark.svg) center/contain no-repeat' }} /></div></div>
      <div className="stage" style={{ position: 'absolute', inset: 0 }}>
        <Suspense fallback={null}><Scene visible={visible} /></Suspense>
      </div>
      <div className="veil" />
      <div className="scrim" />
      <div className="winmask">
        <div className="vidbox">
          {/* Placeholder for the chapter-4 film or image: put a <video className="vid"> here (muted, loop, playsInline, poster). */}
          <div className="vid vid-ph"><span>Your film here</span></div>
        </div>
      </div>
      <div className="layer">
        <nav className="nav" aria-label="Main">
          <a href="#" aria-label="Home" className="logo" />
          <ul>{NAV.map(n => <li key={n}><a href="#">{n}</a></li>)}</ul>
          <div className="nav-r"><span className="lang"><b>EN</b> <span>/</span> RU</span><a href="#" className="btn btn-sm">Talk to us</a></div>
        </nav>
        <div className="title">
          <h1>Your<br />headline</h1>
          <p className="lead">One sentence that says what you do and for whom. Replace with the client's own words.</p>
          <div className="cta"><a href="#" className="btn btn-red">Primary action</a><a href="#" className="btn btn-out">Secondary action</a></div>
        </div>
        <div className="rail rail-l" /><div className="rail rail-r" /><div className="hair" />
        <div className="idx"><b id="idx-n">01</b><span>/ 03</span><em id="idx-t">Arrive</em></div>
        <div className="founders">Proof line: who stands behind this</div>
        <div className="scrollhint"><span>Scroll</span><i /></div>
        <div className="steps">{STEPS.map(([n, t]) => <div className="step" key={n}><em>{n}</em>{t}</div>)}</div>
        <div className="note">Four steps, one team. Replace with the client's process.</div>
        <div className="stats">{STATS.map(s => (
          <div className="tile" key={s.l}><div className="n">{reduced ? s.n : 0}</div><div className="l">{s.l}<small>{s.s}</small></div></div>
        ))}</div>
        <div className="win-cap">Chapter four caption</div>
      </div>
    </section>
  )
}
