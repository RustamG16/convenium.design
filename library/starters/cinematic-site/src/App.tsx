import { useEffect, useState } from 'react'
import Hero from './Hero'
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
      <Hero visible={visible} />
      <Next />
    </div>
  )
}
