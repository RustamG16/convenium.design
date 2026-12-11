import { useEffect, useRef } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { SplitText } from 'gsap/SplitText'
import { useGSAP } from '@gsap/react'
import Lenis from 'lenis'
import { reduced } from './state'

gsap.registerPlugin(ScrollTrigger, SplitText, useGSAP)

// Video-loop hero (technique T16, reference `contralabs`): one full-bleed loop with a poster, not pinned and not
// scrubbed; it scrolls away like any element. Put the files in public/media/ (they stay in the project, never in
// convenium-design). Phone gets its own portrait crop; reduced motion shows the poster only.
const SRC = {
  wide: { webm: '/media/hero-1920x1080.webm', mp4: '/media/hero-1920x1080.mp4', poster: '/media/hero-1920x1080.avif' },
  phone: { webm: '/media/hero-1080x1350.webm', mp4: '/media/hero-1080x1350.mp4', poster: '/media/hero-1080x1350.avif' },
}

export default function VideoHero({ visible }: { visible: boolean }) {
  const root = useRef<HTMLElement>(null)
  const video = useRef<HTMLVideoElement>(null)
  const phone = typeof window !== 'undefined' && matchMedia('(max-width: 767px)').matches
  const src = phone ? SRC.phone : SRC.wide

  useGSAP(() => {
    const q = gsap.utils.selector(root)
    if (reduced) return
    const lenis = new Lenis({ lerp: 0.1 })
    lenis.on('scroll', ScrollTrigger.update)
    const tick = (t: number) => lenis.raf(t * 1000)
    gsap.ticker.add(tick); gsap.ticker.lagSmoothing(0)
    let split: SplitText | null = null
    document.fonts.ready.then(() => {
      if (!root.current) return
      split = SplitText.create(q('h1')[0] as HTMLElement, { type: 'words,chars', mask: 'chars' })
      gsap.timeline({ defaults: { ease: 'power3.out' } })
        .from(split.chars, { yPercent: 115, duration: 1, ease: 'power4.out', stagger: 0.03 })
        .from(q('.lead, .cta .btn'), { opacity: 0, y: 22, duration: 0.8, stagger: 0.1 }, '-=0.5')
    })
    // gentle drift as the hero leaves; the film itself keeps playing
    gsap.to(q('.vhero-media'), { yPercent: 12, ease: 'none', scrollTrigger: { trigger: root.current, start: 'top top', end: 'bottom top', scrub: true } })
    return () => { split?.revert(); gsap.ticker.remove(tick); lenis.destroy() }
  }, { scope: root })

  // pause when the tab is hidden
  useEffect(() => {
    const v = video.current
    if (!v) return
    if (visible) v.play().catch(() => {}); else v.pause()
  }, [visible])

  return (
    <section className="vhero" ref={root}>
      <div className="vhero-media">
        {reduced
          ? <img src={src.poster} alt="" />
          : <video ref={video} autoPlay muted loop playsInline preload="auto" poster={src.poster}>
              <source src={src.webm} type="video/webm" /><source src={src.mp4} type="video/mp4" />
            </video>}
      </div>
      <div className="vhero-text">
        <h1>Your headline</h1>
        <p className="lead">One sentence that says what you do and for whom.</p>
        <div className="cta"><a href="#" className="btn btn-red">Primary action</a><a href="#" className="btn btn-out">Secondary action</a></div>
      </div>
    </section>
  )
}
