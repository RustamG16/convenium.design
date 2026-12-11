import { useRef } from 'react'
import gsap from 'gsap'
import { useGSAP } from '@gsap/react'

const doors = [
  { k: 'Door 1', t: 'Audience one', cta: 'First path' },
  { k: 'Door 2', t: 'Audience two', cta: 'Second path' },
  { k: 'Door 3', t: 'Audience three', cta: 'Third path' },
]
export default function Next() {
  const root = useRef<HTMLElement>(null)
  useGSAP((_c, contextSafe) => {
    if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return
    const cleanups: (() => void)[] = []
    root.current!.querySelectorAll<HTMLElement>('.door').forEach(d => {
      const rx = gsap.quickTo(d, 'rotationX', { duration: 0.5, ease: 'power3.out' })
      const ry = gsap.quickTo(d, 'rotationY', { duration: 0.5, ease: 'power3.out' })
      const mv = contextSafe!((e: PointerEvent) => {
        const r = d.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height
        ry((x - 0.5) * 14); rx(-(y - 0.5) * 12)
        d.style.setProperty('--gx', x * 100 + '%'); d.style.setProperty('--gy', y * 100 + '%')
      })
      const lv = contextSafe!(() => { rx(0); ry(0) })
      d.addEventListener('pointermove', mv); d.addEventListener('pointerleave', lv)
      cleanups.push(() => { d.removeEventListener('pointermove', mv); d.removeEventListener('pointerleave', lv) })
    })
    gsap.from('.door', { y: 60, opacity: 0, duration: 0.9, ease: 'power3.out', stagger: 0.1, scrollTrigger: { trigger: '.doors', start: 'top 85%' } })
    return () => cleanups.forEach(f => f())
  }, { scope: root })
  return (
    <section className="next" ref={root}>
      <h2>Choose your door</h2>
      <p className="sub">Three ways in. One route per audience, each to its own page.</p>
      <div className="doors">
        {doors.map(d => (
          <a className="door" href="#" key={d.t} onClick={e => e.preventDefault()}>
            <span className="k">{d.k}</span><h3>{d.t}</h3><span className="go">{d.cta}<i /></span>
          </a>
        ))}
      </div>
      <div className="foot"><span>Concept preview</span><span>Cinematic starter · Convenium.Design</span></div>
    </section>
  )
}
