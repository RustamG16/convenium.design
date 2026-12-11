import { useEffect, useState } from 'react'
import Hero from './Hero'
import VideoHero from './VideoHero'

// Hero path: 'scrub' = pinned scrubbed 3D hero (T01, T02); 'video' = video-loop hero (T16). See README.
const HERO: 'scrub' | 'video' = 'scrub'
import Next from './Next'
import Cursor from './Cursor'
import { reduced } from './state'

export default function App() {
  const [visible, setVisible] = useState(true)
  useEffect(() => {
    const f = () => setVisible(!document.hidden)
    document.addEventListener('visibilitychange', f)
    return () => document.removeEventListener('visibilitychange', f)
  }, [])
  return (
    <div className={reduced ? 'reduced' : ''}>
      <Cursor />
      <div className="prog" id="prog" />
      {HERO === 'video' ? <VideoHero visible={visible} /> : <Hero visible={visible} />}
      <Next />
    </div>
  )
}
