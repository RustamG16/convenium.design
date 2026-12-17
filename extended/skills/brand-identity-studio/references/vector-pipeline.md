# Vector pipeline (open-source, Windows, command line)

Researched and checked 2026-12-11. On the machine where this was written, Node v26, npm 11, Python 3.12 (with Pillow and numpy) were present; `svgo`, `vtracer`, `potrace`, `inkscape`, `resvg`, `magick`, `cargo` and `fonttools` were not installed. Check with `--version` before relying on any tool.

## Tools

| Tool | Job | Install (Windows) | Licence | Verified |
|---|---|---|---|---|
| SVGO | Minify and normalise SVG | `npm install -g svgo` | MIT | Fetched (github.com/svg/svgo) |
| vtracer | Colour raster to SVG (also black and white) | `pip install vtracer` (README also shows a `1.0.0a3` pin), `cargo install vtracer-cli`, `npm install @visioncortex/vtracer` (WASM), or a release binary | MIT | Fetched (github.com/visioncortex/vtracer) |
| potrace | Black and white bitmap to smooth SVG | Download the Windows zip from potrace.sourceforge.net (v1.16) | GPL v2 or later | Fetched; check output-licence position before redistributing the binary |
| Inkscape CLI | Object to path, text to path, plain SVG, batch export | Installer from inkscape.org (or `winget install Inkscape.Inkscape`, not tested) | GPL | Man page not fetched; test flags on your version |
| fonttools | Read glyph outlines, subset fonts, text to path in Python | `pip install fonttools` | MIT | Fetched; SVG pen API is from its docs (not fetched) |
| opentype.js | Text to SVG path data in Node | `npm install opentype.js` | MIT | Fetched |
| sharp | SVG to PNG and resizing | `npm install sharp` (Node 20.9+; no extra Windows runtime) | Apache-2.0 | Fetched |
| resvg | Fast, dependency-free SVG renderer (CLI) | Release binary from github.com/linebender/resvg or `cargo install resvg` | Apache-2.0 or MIT | Licence fetched; install and flags not verified |
| favicons (npm) | Favicon and icon set from one source | `npm install favicons` | MIT | Fetched; or build the six-file set by hand (below) |

## Steps and commands

### 0. Work folder

One folder per client mark: `exploration/` (PNG contact sheets), `source/` (approved raster and native SVG), `build/` (cleaned SVG), `export/`.

### 1. Native SVG from a vector model

Use the SVG that the model returns as the starting file. If only a raster exists, Recraft's vectorize endpoint (POST /v1/images/vectorize, PNG/JPG/WEBP up to 10 MB and 16 MP) is the paid route; the open route is below.

### 2. Trace an approved raster

Flatten first: no gradients, one background colour, at least 1024 px on the long side.

```
# colour mark (vtracer 1.0 README syntax; older 0.6.x uses --input/--output; check vtracer --help)
vtracer source/mark.png build/mark-trace.svg --preset poster --filter-speckle 8 --color-precision 4 --mode spline

# one-colour mark: threshold to a bitmap, then potrace (potrace reads PBM/PGM/PPM/BMP)
python -c "from PIL import Image; im=Image.open('source/mark.png').convert('L'); im.point(lambda p:0 if p<128 else 255,'1').save('source/mark.bmp')"
potrace -b svg source/mark.bmp -o build/mark-trace.svg --turdsize 10 --alphamax 1.0 --opttolerance 0.4
```

`--turdsize`, `--alphamax`, `--opttolerance` are potrace's standard speckle, corner and curve-optimisation options (not re-fetched). vtracer options verified: `--preset bw|poster|photo`, `--filter-speckle`, `--color-precision`, `--mode pixel|polygon|spline`, `--simplify`, `--max-colors`, `--palette`.

### 3. Construct and clean (the step that decides quality)

Open the trace in Inkscape (or Figma/Illustrator if the owner has them) and rebuild, or script it:

- Lay a grid and keylines (circle, square, 2:3 rectangle). Snap anchor points to it.
- Delete nodes until the curve still holds; target well under the trace's node count; keep nodes at extrema.
- Mirror one half of symmetrical marks (eyes, ears); never leave two asymmetric halves.
- Equalise stroke weights; set one corner radius; remove hairlines.
- Optical corrections: round shapes overshoot flat edges slightly; the visual centre is above the geometric centre; judge by eye at 32 px.
- Merge to flat fills, convert strokes to outlines, expand all, remove clip paths, hidden layers and metadata.

### 4. Wordmark to outlines

Set the name in an OFL font that has the scripts needed (see `open-asset-libraries.md`), then convert to paths so the logo never depends on an installed font.

```js
// outline.mjs  (npm i opentype.js)
import opentype from 'opentype.js';
import fs from 'node:fs';
const [,, fontFile, text, size = '120'] = process.argv;
const buf = fs.readFileSync(fontFile);
const font = opentype.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
const path = font.getPath(text, 0, Number(size), Number(size), { kerning: true });
console.log(path.toPathData({ decimalPlaces: 2 }));
```

Run `node outline.mjs fonts/Onest-Variable.ttf "Name" 120` and paste the path data into the lockup SVG. Variable fonts: instance a static weight first (fonttools `fonttools varLib.instancer`). Inkscape alternative: `inkscape in.svg --export-type=svg --export-text-to-path -o out.svg` (an old bug combined this flag with plain-SVG export; test on your version).

### 5. Optimise

```
# svgo.config.mjs
export default { plugins: [{ name: 'preset-default', params: { overrides: { removeViewBox: false } } }] };

svgo -i build/logo-mark.svg -o export/logo-mark.svg --config svgo.config.mjs
svgo -rf build -o export
```

Keep `viewBox`; remove `width` and `height` only if the page sets size in CSS.

### 6. Render PNGs

```
node -e "require('sharp')('export/logo-mark.svg',{density:384}).resize(1024).png().toFile('export/logo-mark-1024.png')"
resvg -w 512 export/logo-mark.svg export/logo-mark-512.png
```

Resvg flags `-w` and `--background` are standard but were not verified in this run. Preview the 16, 32, 64 px renders next to each other for the small-size test.

### 7. Favicon set (six files, from Evil Martians' minimal set)

`favicon.ico` (32 px), `icon.svg`, `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`, `icon-mask.png` (512, logo inside the central 409 px safe zone). HTML: `<link rel="icon" href="/favicon.ico" sizes="32x32">`, `<link rel="icon" href="/icon.svg" type="image/svg+xml">`, `<link rel="apple-touch-icon" href="/apple-touch-icon.png">`. Use `sharp` to make the PNGs; `favicons` (npm) can generate the lot.

### 8. Tests to script

- One-colour: render the mark with `fill:#000` forced, white background; compare visually with the colour version.
- Small size: render at 16, 24, 32 px; the owner looks at it at 100 percent zoom.
- Reversed: white fill on the brand's darkest colour.
