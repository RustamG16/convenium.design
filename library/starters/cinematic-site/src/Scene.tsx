import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer } from '@react-three/drei'
import { useEffect, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import { S, reduced } from './state'
import { vert, frag } from './field.glsl'
import { makeTextures, type PassTextures } from './textures'

const W = 1.42, H = 2.0, TH = 0.04
const ease = (x: number) => x * x * (3 - 2 * x)
const lerp = (a: number, b: number, t: number) => a + (b - a) * t

function rrShape(w: number, h: number, r: number) {
  const s = new THREE.Shape(), x = 0, y = -h / 2
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r)
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r)
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y)
  return s
}

function Field() {
  const mat = useRef<THREE.ShaderMaterial>(null!)
  const { size, gl } = useThree()
  const uniforms = useMemo(() => ({
    uTime: { value: reduced ? 40 : 0 }, uFlow: { value: 0 }, uPush: { value: 0 }, uIntro: { value: 0 },
    uRes: { value: new THREE.Vector2(1, 1) }, uMouse: { value: new THREE.Vector2() },
  }), [])
  useFrame(({ clock }) => {
    const u = mat.current.uniforms
    if (!reduced) u.uTime.value = clock.elapsedTime
    u.uFlow.value = S.flow; u.uPush.value = S.push; u.uIntro.value = S.intro
    u.uRes.value.set(size.width * gl.getPixelRatio(), size.height * gl.getPixelRatio())
    u.uMouse.value.set(S.mx, S.my)
  })
  return (
    <mesh frustumCulled={false} renderOrder={-10}>
      <planeGeometry args={[2, 2]} />
      <shaderMaterial ref={mat} vertexShader={vert} fragmentShader={frag} uniforms={uniforms} depthTest={false} depthWrite={false} toneMapped={false} />
    </mesh>
  )
}

function Stamp({ stampRef }: { stampRef: React.RefObject<THREE.Group> }) {
  const handle = useMemo(() => {
    const pts = [[0.0, 0.0], [0.19, 0], [0.19, 0.06], [0.1, 0.08], [0.085, 0.2], [0.1, 0.3], [0.075, 0.42], [0.095, 0.56], [0.13, 0.64], [0.12, 0.7], [0.06, 0.74], [0.0, 0.75]]
    return new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), 48)
  }, [])
  return (
    <group ref={stampRef}>
      {/* axis: local +Y; the die face looks down -Y, then the whole thing is rotated so -Y faces the page (-Z) */}
      <group rotation={[Math.PI / 2, 0, 0]}>
        <group name="squash">
          <mesh position={[0, 0.0, 0]}><cylinderGeometry args={[0.245, 0.245, 0.05, 64]} /><meshStandardMaterial color="#101216" roughness={0.9} /></mesh>
          <mesh position={[0, -0.026, 0]}><cylinderGeometry args={[0.236, 0.236, 0.006, 64]} /><meshStandardMaterial color="#B4532A" roughness={0.6} /></mesh>
        </group>
        <mesh position={[0, 0.025, 0]} geometry={handle}><meshStandardMaterial color="#E2E2E0" roughness={0.32} metalness={0.05} /></mesh>
        <mesh position={[0, 0.2, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.093, 0.016, 16, 48]} /><meshStandardMaterial color="#B4532A" roughness={0.4} /></mesh>
        <mesh position={[0, 0.2, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.1, 0.014, 16, 48]} /><meshStandardMaterial color="#262A33" roughness={0.4} /></mesh>
      </group>
    </group>
  )
}

function Passport({ t }: { t: PassTextures }) {
  const outer = useRef<THREE.Group>(null!)
  const cover = useRef<THREE.Group>(null!)
  const leaves = useRef<THREE.Group[]>([])
  const stampG = useRef<THREE.Group>(null!)
  const sealM = useRef<THREE.Mesh>(null!)
  const bloomM = useRef<THREE.Mesh>(null!)
  const smooth = useRef({ mx: 0, my: 0 })

  const coverGeo = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(rrShape(W, H, 0.07), { depth: 0.028, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.01, bevelSegments: 4, curveSegments: 20 })
    return g
  }, [])
  const coverMat = useMemo(() => new THREE.MeshStandardMaterial({ color: '#262A33', roughness: 0.62, metalness: 0.04, bumpMap: t.grain, bumpScale: 1.4 }), [t])
  const paper = useMemo(() => new THREE.MeshStandardMaterial({ color: '#d9dad6', roughness: 0.9 }), [])
  const pageR = useMemo(() => new THREE.MeshStandardMaterial({ map: t.pageR, roughness: 0.88 }), [t])
  const pageL = useMemo(() => new THREE.MeshStandardMaterial({ map: t.pageL, roughness: 0.88 }), [t])
  useMemo(() => { t.cover.repeat.set(1 / W, 1 / H); t.cover.offset.set(0, 0.5); t.cover.wrapS = t.cover.wrapT = THREE.ClampToEdgeWrapping }, [t])
  const embossMat = useMemo(() => new THREE.MeshStandardMaterial({ map: t.cover, roughness: 0.62, metalness: 0.04, bumpMap: t.grain, bumpScale: 1.4, transparent: false }), [t])

  useFrame(({ clock }, dt) => {
    const k = 1 - Math.pow(0.001, dt)
    smooth.current.mx += (S.mx - smooth.current.mx) * k * 0.6
    smooth.current.my += (S.my - smooth.current.my) * k * 0.6
    const tt = reduced ? 0 : clock.elapsedTime
    const pass = ease(S.pass), open = S.open, zoom = ease(S.zoom)
    const o = outer.current
    const base = lerp(1.18, 1.34, pass)
    const sc = lerp(lerp(base, 0.98, ease(Math.min(1, open * 1.2))), 3.05, zoom)
    o.scale.setScalar(sc)
    const rise = reduced ? 1 : pass
    o.position.set(S.offsetX, lerp(-3.6, 0, 1 - Math.pow(1 - rise, 3)) + Math.sin(tt * 0.9) * 0.025 * (1 - zoom) + zoom * 0.02, lerp(0, 0.5, zoom))
    const rx = lerp(lerp(-0.1, -0.1, pass), -0.78, ease(Math.min(1, open * 1.1)))
    o.rotation.set(lerp(rx, 0.0, zoom) + smooth.current.my * -0.09 * (1 - zoom) + Math.sin(tt * 0.7) * 0.012,
      lerp(lerp(0.52, 0.2, pass), 0, Math.max(open, zoom)) + smooth.current.mx * 0.14 * (1 - zoom) + Math.cos(tt * 0.6) * 0.015,
      lerp(-0.05, 0, open))
    // cover hinge + page fan
    cover.current.rotation.y = -Math.PI * ease(Math.min(1, open))
    leaves.current.forEach((lf, i) => {
      if (!lf) return
      const lag = 0.1 + i * 0.11
      const k2 = Math.min(1, Math.max(0, (open - lag * 0.55) / (1 - lag * 0.55 - 0.02)))
      lf.rotation.y = -Math.PI * (0.99 - i * 0.012) * ease(k2)
      lf.rotation.x = Math.sin(k2 * Math.PI) * 0.03 * (i + 1)
    })
    // stamp
    const sg = stampG.current
    sg.visible = S.pass > 0.5 && S.stamp < 2.2 && S.zoom < 0.6
    sg.position.set(W * 0.5, -0.1 + S.stamp * 0.12, 0.02 + S.stamp * 0.95)
    sg.rotation.set(S.stamp * 0.18, 0, S.stamp * -0.12)
    const sq = sg.getObjectByName('squash')!
    sq.scale.set(1 + S.squash * 0.07, 1 - S.squash * 0.5, 1 + S.squash * 0.07)
    // seal + bloom
    const seal = sealM.current, bl = bloomM.current
    const sm = seal.material as THREE.MeshBasicMaterial, bm = bl.material as THREE.MeshBasicMaterial
    sm.opacity = Math.min(1, S.seal * 1.4); seal.scale.setScalar(lerp(1.07, 1, Math.min(1, S.seal * 1.2)))
    bm.opacity = Math.sin(Math.min(1, S.bloom) * Math.PI) * 1.0 * (S.seal > 0 ? 1 : 0)
    bl.scale.setScalar(lerp(0.9, 1.55, Math.min(1, S.bloom)))
    seal.visible = S.seal > 0.001
  })

  const sealPos: [number, number, number] = [W * 0.5, -0.1, 0.004]
  return (
    <group ref={outer}>
      <group position={[-W / 2, 0, 0]}>
        {/* soft contact shadow */}
        <mesh position={[W * 0.5 + 0.1, -0.16, -0.22]} scale={[2.3, 3.1, 1]}><planeGeometry /><meshBasicMaterial map={t.shadow} transparent opacity={1} depthWrite={false} /></mesh>
        {/* back cover (right) */}
        <mesh geometry={coverGeo} material={coverMat} position={[0, 0, -0.078]} />
        {/* right base block + right page face */}
        <mesh position={[W / 2 + 0.004, 0, -0.04 + 0.02]}><boxGeometry args={[W - 0.036, H - 0.05, 0.04]} />{<primitive object={paper} attach="material" />}</mesh>
        <mesh position={[W / 2 + 0.004, 0, 0.0004]}><planeGeometry args={[W - 0.04, H - 0.054]} /><primitive object={pageR} attach="material" /></mesh>
        {/* seal + bloom on the right page */}
        <mesh ref={bloomM} position={[sealPos[0], sealPos[1], 0.003]}><planeGeometry args={[0.9, 0.9]} /><meshBasicMaterial map={t.bloom} transparent depthWrite={false} opacity={0} /></mesh>
        <mesh ref={sealM} position={sealPos} rotation={[0, 0, THREE.MathUtils.degToRad(-6)]} visible={false}><planeGeometry args={[0.66, 0.66]} /><meshBasicMaterial map={t.seal} transparent depthWrite={false} opacity={0} /></mesh>
        {/* hinged page leaves */}
        {[0, 1, 2, 3].map(i => (
          <group key={i} ref={el => { if (el) leaves.current[i] = el }} position={[0, 0, 0.004 + i * 0.006]}>
            <mesh position={[W / 2 - 0.01, 0, 0]}><boxGeometry args={[W - 0.05 - i * 0.008, H - 0.07 - i * 0.01, 0.005]} /><primitive object={paper} attach="material" /></mesh>
            <mesh position={[W / 2 - 0.01, 0, -0.0028]} rotation={[0, Math.PI, 0]}><planeGeometry args={[W - 0.054 - i * 0.008, H - 0.074 - i * 0.01]} /><primitive object={pageL} attach="material" /></mesh>
          </group>
        ))}
        {/* front cover pivot: upper half of the block + cover, hinged at the spine */}
        <group ref={cover}>
          <mesh position={[W / 2 + 0.004, 0, 0.02]}><boxGeometry args={[W - 0.036, H - 0.05, 0.04]} /><primitive object={paper} attach="material" /></mesh>
          <mesh position={[W / 2 + 0.004, 0, -0.0004]} rotation={[0, Math.PI, 0]}><planeGeometry args={[W - 0.04, H - 0.054]} /><primitive object={pageL} attach="material" /></mesh>
          <mesh geometry={coverGeo} position={[0, 0, 0.044]}>
            <primitive object={embossMat} attach="material" />
          </mesh>
        </group>
        <Stamp stampRef={stampG as any} />
      </group>
    </group>
  )
}

function Rig() {
  useFrame(({ camera }) => {
    camera.position.set(0, 0, 7 - S.push * 0.5)
    camera.lookAt(0, 0, 0)
  })
  return null
}

export default function Scene({ visible }: { visible: boolean }) {
  const [tx, setTx] = useState<PassTextures | null>(null)
  const [ready, setReady] = useState(false)
  useEffect(() => { makeTextures().then(t => { setTx(t); setReady(true) }) }, [])
  const qa = typeof location !== 'undefined' && location.search.includes('qa')
  useEffect(() => { (window as any).__sceneReady = ready }, [ready])
  return (
    <Canvas
      dpr={[1, 2]} flat frameloop={reduced ? 'demand' : visible ? 'always' : 'never'}
      camera={{ fov: 32, near: 0.1, far: 40, position: [0, 0, 7] }}
      gl={{ antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: qa }}
    >
      <Field />
      <Rig />
      <hemisphereLight args={['#C9CED8', '#15171C', 0.35]} />
      <directionalLight position={[3, 4.5, 5]} intensity={2.1} color="#fff6ea" />
      <directionalLight position={[-4, 1.5, 2.5]} intensity={0.8} color="#8B93A3" />
      <directionalLight position={[-3, 3, -3]} intensity={1.4} color="#5B6475" />
      <Environment files="/hdri/studio_small_09_1k.hdr" environmentIntensity={0.5} />
      {tx && <Passport t={tx} />}
      {reduced && <Invalidate ready={ready} />}
    </Canvas>
  )
}

function Invalidate({ ready }: { ready: boolean }) {
  const inv = useThree(s => s.invalidate)
  useEffect(() => { if (!ready) return; const ids = [100, 500, 1500].map(ms => setTimeout(inv, ms)); return () => ids.forEach(clearTimeout) }, [ready, inv])
  return null
}
