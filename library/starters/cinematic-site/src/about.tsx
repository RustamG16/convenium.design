import { createRoot } from 'react-dom/client'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import './styles.css'
import Next from './Next'
import Cursor from './Cursor'

// A second page of the multi-page build: each deliverable or audience gets its own route (rule: separate deliverables).
gsap.registerPlugin(ScrollTrigger)
createRoot(document.getElementById('root')!).render(<><Cursor /><Next /></>)
