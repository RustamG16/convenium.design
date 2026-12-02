(() => {
  // Gate M probe: one expression, run in the page at scroll position 0 after load, at each of the four widths.
  // Returns the per-viewport object of convenium.mobile-probe/1. The caller adds url, captured_at, screenshot, dpr
  // and moves navigation_pattern to the route. Rule and schema: library/gates/mobile/README.md
  const d = document.documentElement, iw = window.innerWidth, ih = window.innerHeight;
  // A phone browser widens the layout viewport past the screen when the content is wider than the screen, so
  // innerWidth then exceeds screen.width. Work in the screen's own CSS pixels (dw x dh) so that overflow is
  // still seen as overflow, and report zoomed_out so the checker can name it.
  const scw = (window.screen && window.screen.width) || iw;
  const zoomed = iw > scw + 1;
  const dw = zoomed ? scw : iw, dh = zoomed ? Math.round(ih * scw / iw) : ih;
  const vis = e => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  const hidden = e => !!e.closest('[aria-hidden="true"],[inert]');
  const sel = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '')).slice(0, 80);
  const clipped = e => {
    for (let p = e.parentElement; p && p !== document.body && p !== d; p = p.parentElement) {
      const o = getComputedStyle(p).overflowX;
      if ((o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') && p.getBoundingClientRect().right <= dw + 1) return true;
    }
    return false;
  };
  const culprits = [...document.querySelectorAll('body *')]
    .filter(e => vis(e) && getComputedStyle(e).position !== 'fixed' && e.getBoundingClientRect().right > dw + 1 && !clipped(e))
    .slice(0, 8).map(e => ({ sel: sel(e), right: Math.round(e.getBoundingClientRect().right) }));
  const targets = [...document.querySelectorAll('a[href],button,select,textarea,summary,input:not([type=hidden]),[role=button],[role=link],[role=tab],[onclick]')]
    .filter(e => vis(e) && !e.disabled && !hidden(e));
  const inline = e => e.tagName === 'A' && getComputedStyle(e).display === 'inline' && !!e.closest('p,li,dd,blockquote,figcaption,td');
  const box = e => {
    let r = e.getBoundingClientRect(), l = r.left, t = r.top, rt = r.right, b = r.bottom;
    if (e.tagName === 'INPUT' && /^(checkbox|radio)$/.test(e.type)) {
      const lab = (e.labels && e.labels[0]) || e.closest('label');
      if (lab) { const q = lab.getBoundingClientRect(); l = Math.min(l, q.left); t = Math.min(t, q.top); rt = Math.max(rt, q.right); b = Math.max(b, q.bottom); }
    }
    return { sel: sel(e), w: Math.round(rt - l), h: Math.round(b - t) };
  };
  const block = targets.filter(e => !inline(e)).map(box), inl = targets.filter(inline).map(box);
  const ctrls = [...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color]):not([type=file]):not([type=submit]):not([type=button]),select,textarea')]
    .filter(e => vis(e) && !e.disabled && !hidden(e))
    .map(e => ({ sel: sel(e), px: parseFloat(getComputedStyle(e).fontSize) }));
  let css = '', unreadable = 0, minW = 0, maxW = 0;
  for (const sh of document.styleSheets) {
    try {
      for (const r of sh.cssRules) {
        css += r.cssText + '\n';
        if (r.media) { const m = r.media.mediaText; if (/min-width/.test(m)) minW++; if (/max-width/.test(m)) maxW++; }
      }
    } catch (e) { unreadable++; }
  }
  document.querySelectorAll('[style]').forEach(e => { css += e.getAttribute('style') + '\n'; });
  const sides = ['top', 'right', 'bottom', 'left'].filter(s => css.includes('safe-area-inset-' + s));
  const meta = document.querySelector('meta[name=viewport]');
  const pa = [...document.querySelectorAll('[data-primary-action]')].find(e => vis(e) && !hidden(e));
  let primary = { found: false, selector: '[data-primary-action]', top: null, bottom: null, fixed: false, in_first_viewport: false, in_thumb_zone: false };
  if (pa) {
    const r = pa.getBoundingClientRect();
    let fixed = false;
    for (let e = pa; e && e !== d; e = e.parentElement) {
      const p = getComputedStyle(e).position;
      if (p === 'fixed' || p === 'sticky') { fixed = true; break; }
    }
    const tol = 1; // layout positions are often fractional (667.33 on a 667 px screen)
    const inFirst = r.top >= -tol && r.bottom <= dh + tol && r.left >= -tol && r.right <= dw + tol;
    const zone = inFirst && ((r.top + r.bottom) / 2 >= dh * 0.4 || (fixed && dh - r.bottom <= 120));
    primary = { found: true, selector: sel(pa), top: Math.round(r.top + window.scrollY), bottom: Math.round(r.bottom + window.scrollY), fixed, in_first_viewport: inFirst, in_thumb_zone: zone };
  }
  return {
    width: dw, height: dh, inner_width: iw, screen_width: scw, zoomed_out: zoomed,
    scroll_width: d.scrollWidth, scroll_y: Math.round(window.scrollY),
    horizontal_overflow: d.scrollWidth > dw || zoomed, overflow_culprits: culprits,
    overflow_x_root: { html: getComputedStyle(d).overflowX, body: getComputedStyle(document.body).overflowX },
    navigation_pattern: d.dataset.navPattern || '',
    tap_targets: {
      total: targets.length, min_px: block.length ? Math.min(...block.map(b => Math.min(b.w, b.h))) : null,
      under_44: block.filter(b => b.w < 44 || b.h < 44), inline_exempt: inl.length, inline_under_24: inl.filter(b => b.h < 24)
    },
    form_controls: { total: ctrls.length, min_font_px: ctrls.length ? Math.min(...ctrls.map(c => c.px)) : null, under_16: ctrls.filter(c => c.px < 16) },
    safe_area: { viewport_fit_cover: !!meta && /viewport-fit\s*=\s*cover/.test(meta.content), env_sides: sides, unreadable_sheets: unreadable },
    primary_action: primary, media_queries: { min_width: minW, max_width: maxW }
  };
})()
