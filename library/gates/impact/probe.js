// Gate G presence probe. One expression: evaluate it in the built page (and in the reference) after scrolling
// the page once to the bottom and back, at desktop width. It returns the `presence` entry for
// .olympus/11-impact-gate.json minus `route`, which the caller adds. Read-only; changes nothing in the page.
// Rule: library/gates/impact/README.md.
(() => {
  const all = Array.from(document.querySelectorAll('body *'));
  const visible = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  // 1. motion: CSS/WAAPI animations running, plus GSAP tweens when GSAP is on the page
  let running = 0;
  try { running = document.getAnimations().filter(a => a.playState === 'running').length; } catch (e) { running = 0; }
  let gsapTweens = 0;
  try { if (window.gsap && gsap.globalTimeline) gsapTweens = gsap.globalTimeline.getChildren(true, true, false).filter(t => t.isActive() || t.progress() < 1).length; } catch (e) { gsapTweens = 0; }
  const videosPlaying = Array.from(document.querySelectorAll('video')).filter(v => !v.paused).length;
  // 2. canvas / WebGL (three.js, OGL, Spline, model-viewer)
  const canvases = Array.from(document.querySelectorAll('canvas')).filter(visible);
  const webgl = canvases.some(c => { try { return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })
    || !!document.querySelector('model-viewer, spline-viewer');
  // 3. distinct component types actually on screen
  const kinds = {
    'navigation': 'nav, [role=navigation]', 'button': 'button, [role=button], a[class*=btn], a[class*=button]',
    'form-input': 'input:not([type=hidden]), select, textarea', 'slider-range': 'input[type=range], [role=slider]',
    'tabs': '[role=tablist], [role=tab]', 'accordion': 'details, [aria-expanded]', 'dialog': 'dialog, [role=dialog]',
    'table': 'table, [role=table], [role=grid]', 'chart-svg': 'svg path[d], svg rect + rect, svg circle + circle',
    'image': 'img, picture', 'video': 'video', 'canvas': 'canvas', 'icon': 'svg[class*=icon], i[class*=icon], [data-lucide]',
    'list': 'ul li + li, ol li + li', 'badge-chip': '[class*=badge], [class*=chip], [class*=tag], [class*=pill]',
    'progress-meter': 'progress, meter, [role=progressbar], [role=meter]', 'marquee-ticker': '[class*=marquee], [class*=ticker]',
    'card': '[class*=card]', 'counter-stat': '[class*=stat], [class*=counter], [class*=metric]', 'map': '[class*=map] svg, [class*=globe]',
    'carousel': '[class*=carousel], [class*=slider], [class*=swiper]', 'tooltip': '[role=tooltip], [data-tooltip]',
  };
  const present = Object.entries(kinds).filter(([, sel]) => { try { return Array.from(document.querySelectorAll(sel)).some(visible); } catch (e) { return false; } }).map(([k]) => k);
  // 4. a page made only of headings, paragraphs, links and boxes
  const rich = new Set(['image', 'video', 'canvas', 'chart-svg', 'table', 'form-input', 'slider-range', 'tabs', 'map', 'carousel', 'progress-meter']);
  const textCardOnly = !present.some(k => rich.has(k)) && !webgl;
  // 5. libraries visible from the page
  const libs = [];
  if (window.gsap) libs.push('gsap'); if (window.ScrollTrigger || (window.gsap && gsap.plugins && gsap.plugins.scrollTrigger)) libs.push('scrolltrigger');
  if (window.Lenis || document.documentElement.classList.contains('lenis')) libs.push('lenis');
  if (window.THREE || window.__THREE__) libs.push('three'); if (window.lottie || document.querySelector('lottie-player, dotlottie-player')) libs.push('lottie');
  if (document.querySelector('model-viewer')) libs.push('model-viewer'); if (document.querySelector('[data-lucide], svg.lucide')) libs.push('lucide');
  Array.from(document.scripts).forEach(s => { const m = (s.src || '').match(/(three|gsap|lenis|lottie|swiper|motion|ogl|pixi|rive)/i); if (m) libs.push(m[1].toLowerCase()); });
  return {
    animations_running: running + gsapTweens + videosPlaying,
    canvas_or_webgl: canvases.length > 0 || webgl,
    component_types: present.length,
    component_list: present,
    text_card_only: textCardOnly,
    libraries_detected: Array.from(new Set(libs)),
  };
})()
