// Gate M capture runner (optional; the repo does not install Playwright and does not run this file).
//
//   node capture.mjs --base <url> --routes / /menu --out <evidence dir> [--dpr 2] [--project <name>]
//
// Run it from the website project, where `npm i -D playwright` and `npx playwright install chromium` were done
// (see docs/upgrade/NEEDS-OWNER.md). For every route and each of the four phone sizes it writes a first-viewport
// screenshot to <out>/07-mobile/<slug>--<width>.png, evaluates probe.js in the page at scroll position 0, and
// writes <out>/07-mobile-probe.json. Then run: python mobile_gate.py <project>
import { chromium } from 'playwright';
import { execSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SIZES = [[320, 568], [375, 667], [390, 844], [430, 932]];
const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (name, fallback) => { const i = args.indexOf(name); return i >= 0 && args[i + 1] ? args[i + 1] : fallback; };
const list = name => { const i = args.indexOf(name); if (i < 0) return []; const out = []; for (let j = i + 1; j < args.length && !args[j].startsWith('--'); j++) out.push(args[j]); return out; };

const base = opt('--base', '').replace(/\/+$/, '');
const routes = list('--routes');
const out = opt('--out', '');
const dpr = Number(opt('--dpr', '2'));
if (!base || !routes.length || !out || ![1, 2, 3].includes(dpr)) {
  console.error('usage: node capture.mjs --base <url> --routes / /menu --out <evidence dir> [--dpr 1|2|3] [--project <name>]');
  process.exit(2);
}
const project = opt('--project', basename(process.cwd()));
const probe = readFileSync(join(here, 'probe.js'), 'utf8');
const slugOf = route => route.replace(/^\/+|\/+$/g, '').replace(/[^A-Za-z0-9]+/g, '-').toLowerCase() || 'home';
let buildId = 'none';
try { buildId = 'git:' + execSync('git rev-parse --short=12 HEAD', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); } catch { /* not a git folder */ }

mkdirSync(join(out, '07-mobile'), { recursive: true });
const browser = await chromium.launch();
const result = [];
for (const route of routes) {
  const slug = slugOf(route);
  const entry = { route, slug, navigation_pattern: '', viewports: [] };
  for (const [width, height] of SIZES) {
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: dpr, isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    const url = base + (route.startsWith('/') ? route : '/' + route);
    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(400);
    const rel = `07-mobile/${slug}--${width}.png`;
    await page.screenshot({ path: join(out, rel), fullPage: false });
    const m = await page.evaluate(probe);
    if (width === 390) entry.navigation_pattern = m.navigation_pattern;
    delete m.navigation_pattern;
    entry.viewports.push({ ...m, width, height, dpr, url, captured_at: new Date().toISOString(), screenshot: rel });
    await ctx.close();
  }
  result.push(entry);
}
await browser.close();
const doc = {
  schema: 'convenium.mobile-probe/1', project, base_url: base, build_id: buildId, tool: 'playwright',
  composed_first: 390, captured_at: new Date().toISOString(), routes: result,
};
writeFileSync(join(out, '07-mobile-probe.json'), JSON.stringify(doc, null, 2) + '\n');
console.log(`wrote ${join(out, '07-mobile-probe.json')} and ${routes.length * SIZES.length} screenshots`);
