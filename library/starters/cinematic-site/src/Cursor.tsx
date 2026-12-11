import { useEffect, useRef } from 'react'
import gsap from 'gsap'

export default function Cursor() {
  const el = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return
    const c = el.current!
    gsap.set(c, { xPercent: 0, x: -100, y: -100 })
    const qx = gsap.quickTo(c, 'x', { duration: 0.35, ease: 'power3.out' })
    const qy = gsap.quickTo(c, 'y', { duration: 0.35, ease: 'power3.out' })
    const move = (e: PointerEvent) => { qx(e.clientX); qy(e.clientY); mx = e.clientX; my = e.clientY }
    let label = 'SCROLL'
    const setLab = (t: string, on: boolean) => { c.classList.toggle('lab', on); if (on) c.firstElementChild!.textContent = t }
    const upd = (target: Element | null) => {
      const hit = target?.closest('a,button,.door') as HTMLElement | null
      if (hit?.classList.contains('door')) setLab('OPEN', true)
      else if (hit) setLab('', false)
      else setLab(label, scrollY < 120)
    }
    const sc = () => upd(document.elementFromPoint(mx, my))
    let mx = 0, my = 0
    window.addEventListener('scroll', sc, { passive: true })
    const over = (e: PointerEvent) => {
      mx = e.clientX; my = e.clientY; upd(e.target as Element)
      const hit = (e.target as HTMLElement).closest('a,button,.door')
      c.classList.toggle('big', !!hit && !(hit as HTMLElement).classList.contains('door'))
      c.classList.toggle('dot', !!hit && (hit as HTMLElement).classList.contains('door'))
    }
    window.addEventListener('pointermove', move); window.addEventListener('pointerover', over)
    return () => { window.removeEventListener('scroll', sc); window.removeEventListener('pointermove', move); window.removeEventListener('pointerover', over) }
  }, [])
  return <div className="cur" ref={el}><span /></div>
}
