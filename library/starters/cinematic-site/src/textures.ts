import * as THREE from 'three'

const P = { abyss: '#15171C', deep: '#262A33', sea: '#5B6475', red: '#B4532A', mist: '#E2E2E0' }

async function loadRecolour(url: string, color: string): Promise<HTMLImageElement> {
  const txt = await (await fetch(url)).text()
  const svg = txt.replace(/currentColor/g, color)
  const img = new Image()
  img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)
  await img.decode()
  return img
}
const mk = (w: number, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c }
const tex = (c: HTMLCanvasElement, srgb = true) => {
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace
  t.anisotropy = 8
  t.needsUpdate = true
  return t
}

function noise(ctx: CanvasRenderingContext2D, w: number, h: number, a: number, n: number) {
  for (let i = 0; i < n; i++) {
    ctx.fillStyle = `rgba(0,0,0,${Math.random() * a})`
    ctx.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 1.6, 1 + Math.random() * 1.6)
  }
}

export type PassTextures = {
  cover: THREE.CanvasTexture; grain: THREE.CanvasTexture
  pageR: THREE.CanvasTexture; pageL: THREE.CanvasTexture
  seal: THREE.CanvasTexture; bloom: THREE.CanvasTexture; shadow: THREE.CanvasTexture
}

export async function makeTextures(): Promise<PassTextures> {
  await Promise.all([document.fonts.load('300 40px Gambetta'), document.fonts.load('400 40px Gambetta'), document.fonts.load('500 20px "JetBrains Mono"')])
  const [markMist, markRed] = await Promise.all([
    loadRecolour('/placeholder/mark.svg', P.mist), loadRecolour('/placeholder/mark.svg', P.red),
  ])

  // ---- cover: deep tone, placeholder mark embossed in mist ----
  const cv = mk(1024, 1440), c = cv.getContext('2d')!
  const g = c.createLinearGradient(0, 0, 1024, 1440)
  g.addColorStop(0, '#2C313B'); g.addColorStop(1, '#1C1F26')
  c.fillStyle = g; c.fillRect(0, 0, 1024, 1440)
  noise(c, 1024, 1440, 0.1, 20000)
  // inset frame
  c.strokeStyle = 'rgba(226,226,224,.38)'; c.lineWidth = 3
  c.beginPath(); c.roundRect(70, 70, 884, 1300, 28); c.stroke()
  c.strokeStyle = 'rgba(226,226,224,.18)'; c.lineWidth = 2
  c.beginPath(); c.roundRect(90, 90, 844, 1260, 20); c.stroke()
  // emboss: dark offset then light
  const mw = 400, mx = 512 - mw / 2, my = 470
  c.globalAlpha = 0.55; c.filter = 'brightness(0)'; c.drawImage(markMist, mx + 5, my + 6, mw, mw); c.filter = 'none'
  c.globalAlpha = 0.95; c.drawImage(markMist, mx, my, mw, mw); c.globalAlpha = 1
  c.fillStyle = P.mist; c.textAlign = 'center'
  c.font = '300 74px Gambetta'; (c as any).letterSpacing = '26px'
  c.globalAlpha = 0.92; c.fillText('YOUR BRAND', 512 + 13, 1010)
  c.font = '500 26px "JetBrains Mono"'; (c as any).letterSpacing = '12px'; c.globalAlpha = 0.6
  c.fillText('CHAPTER · ONE · TWO', 512 + 6, 1090); c.globalAlpha = 1
  const cover = tex(cv)

  // leather grain (bump)
  const gv = mk(256), gc = gv.getContext('2d')!
  gc.fillStyle = '#808080'; gc.fillRect(0, 0, 256, 256)
  for (let i = 0; i < 9000; i++) { const v = 90 + Math.random() * 90; gc.fillStyle = `rgb(${v},${v},${v})`; gc.fillRect(Math.random() * 256, Math.random() * 256, 2, 2) }
  const grain = tex(gv, false); grain.wrapS = grain.wrapT = THREE.RepeatWrapping; grain.repeat.set(4, 5)

  // ---- pages ----
  const page = (right: boolean) => {
    const v = mk(1024, 1440), p = v.getContext('2d')!
    p.fillStyle = '#e4e4e1'; p.fillRect(0, 0, 1024, 1440)
    // guilloche
    p.strokeStyle = 'rgba(91,100,117,.22)'; p.lineWidth = 1.4
    for (let k = 0; k < 46; k++) {
      p.beginPath()
      for (let x = 0; x <= 1024; x += 8) {
        const y = 720 + Math.sin(x / 90 + k * 0.28) * (150 + k * 6) * Math.sin(k * 0.1 + 1) + (k - 23) * 22
        x === 0 ? p.moveTo(x, y) : p.lineTo(x, y)
      }
      p.stroke()
    }
    p.strokeStyle = 'rgba(21,23,28,.35)'; p.lineWidth = 3
    p.beginPath(); p.roundRect(60, 60, 904, 1320, 8); p.stroke()
    p.fillStyle = 'rgba(21,23,28,.62)'; p.font = '500 28px "JetBrains Mono"'; (p as any).letterSpacing = '8px'; p.textAlign = 'left'
    p.fillText(right ? 'PAGE' : 'DATA', 100, 130)
    p.fillStyle = 'rgba(21,23,28,.18)'
    for (let i = 0; i < 6; i++) p.fillRect(100, 1120 + i * 36, 560 + (i % 2) * 140, 5)
    if (!right) { p.strokeStyle = 'rgba(21,23,28,.35)'; p.beginPath(); p.roundRect(100, 200, 300, 380, 10); p.stroke() }
    noise(p, 1024, 1440, 0.05, 8000)
    return tex(v)
  }

  // ---- seal ----
  const sv = mk(1024), s = sv.getContext('2d')!
  const R = 480; s.translate(512, 512)
  s.strokeStyle = P.red; s.fillStyle = P.red
  s.lineWidth = 16; s.beginPath(); s.arc(0, 0, R - 10, 0, 7); s.stroke()
  s.lineWidth = 5; s.beginPath(); s.arc(0, 0, R - 44, 0, 7); s.stroke()
  s.lineWidth = 5; s.beginPath(); s.arc(0, 0, 268, 0, 7); s.stroke()
  const ring = 'YOUR BRAND · APPROVED · YOUR BRAND · APPROVED · '
  s.font = '400 64px Gambetta'; s.textAlign = 'center'; s.textBaseline = 'middle'
  const n = ring.length, rad = 362
  for (let i = 0; i < n; i++) {
    const a = -Math.PI / 2 + ((i + 0.5) / n) * Math.PI * 2
    s.save(); s.rotate(a + Math.PI / 2); s.translate(0, -rad); s.fillText(ring[i], 0, 0); s.restore()
  }
  s.drawImage(markRed, -170, -176, 340, 340)
  // distress: erase speckles
  s.globalCompositeOperation = 'destination-out'
  for (let i = 0; i < 2600; i++) { s.fillStyle = `rgba(0,0,0,${Math.random() * 0.9})`; const r = Math.random() * 2.6; s.beginPath(); s.arc((Math.random() - .5) * 1000, (Math.random() - .5) * 1000, r, 0, 7); s.fill() }
  for (let i = 0; i < 40; i++) { s.fillStyle = 'rgba(0,0,0,.7)'; s.beginPath(); s.arc((Math.random() - .5) * 960, (Math.random() - .5) * 960, 5 + Math.random() * 9, 0, 7); s.fill() }
  const seal = tex(sv)

  // ---- ink bloom ----
  const bv = mk(512), b = bv.getContext('2d')!
  const bg = b.createRadialGradient(256, 256, 40, 256, 256, 256)
  bg.addColorStop(0, 'rgba(180,83,42,.0)'); bg.addColorStop(.62, 'rgba(180,83,42,.38)'); bg.addColorStop(.8, 'rgba(180,83,42,.16)'); bg.addColorStop(1, 'rgba(180,83,42,0)')
  b.fillStyle = bg; b.fillRect(0, 0, 512, 512)
  const bloom = tex(bv)

  // ---- soft contact shadow ----
  const hv = mk(256), h = hv.getContext('2d')!
  const hg = h.createRadialGradient(128, 128, 10, 128, 128, 128)
  hg.addColorStop(0, 'rgba(0,0,0,.75)'); hg.addColorStop(.55, 'rgba(0,0,0,.3)'); hg.addColorStop(1, 'rgba(0,0,0,0)')
  h.fillStyle = hg; h.fillRect(0, 0, 256, 256)
  const shadow = tex(hv)

  return { cover, grain, pageR: page(true), pageL: page(false), seal, bloom, shadow }
}
