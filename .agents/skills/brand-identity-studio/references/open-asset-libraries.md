# Open and free-licence asset libraries

Checked 2026-12-11. "Fetched" means the licence text or repository metadata was read in this run; "from memory" means it was not and must be confirmed before shipping. A licence summary is not legal advice. Record the source URL and licence of every asset used in the project's asset manifest.

## Fonts (all OFL via Google Fonts `METADATA.pb`, fetched)

| Role | Font | Scripts (subsets listed) | Notes |
|---|---|---|---|
| Display, geometric | Unbounded (NaN) | Latin, Cyrillic, Cyrillic Ext, Vietnamese | Wide, rounded display face; variable weight. |
| Text and UI | Onest (Dmitri Voloshin, Andrey Kudryavtsev) | Latin, Cyrillic, Cyrillic Ext | Neutral grotesque, good for body and UI. |
| Text alternative | Manrope (Mikhail Sharanda) | Latin, Cyrillic, Cyrillic Ext, Greek | Friendly modern sans. |
| Display serif | Playfair Display (Claus Eggers Sorensen) | Latin, Cyrillic | High-contrast editorial serif. |
| Chinese text | Noto Sans SC and Noto Serif SC | Simplified Chinese, Cyrillic, Latin | Needed for any Chinese name lockup. Large files: subset with `pyftsubset` (fonttools). |
| Mono, passport and machine-readable lines | IBM Plex Mono (Mike Abbink, Bold Monday); JetBrains Mono | Latin, Cyrillic (both) | Use all caps, wide letter-spacing and `<` fillers for a machine-readable-zone look. True OCR-B is not on Google Fonts; not verified whether a free OFL OCR-B exists. |

OFL notes (from memory, confirm in each font's `OFL.txt`): fonts may be used commercially and embedded; text converted to outlines in a logo is normal use; do not sell the font file by itself; modified versions may not use a Reserved Font Name. Some Noto families use other licences, so check the family.

## Icons (the shortlist: Lucide for UI, Phosphor or Tabler when more breadth is needed)

| Library | Licence | Size | Install | URL |
|---|---|---|---|---|
| Lucide | ISC | 1,600+ (README) | `npm i lucide` / `lucide-static` | https://github.com/lucide-icons/lucide |
| Tabler Icons | MIT | 6,934 (5,561 outline, 1,373 filled) | `npm i @tabler/icons` | https://github.com/tabler/tabler-icons |
| Phosphor | MIT | about 1,250 names, six weights incl. duotone | `npm i @phosphor-icons/core` | https://github.com/phosphor-icons/core |
| Iconoir | MIT | 1,383 (288 with solid variants) | `npm i iconoir` | https://github.com/iconoir-icons/iconoir |
| Heroicons | MIT | not stated on page | `npm i @heroicons/react` or copy SVG | https://github.com/tailwindlabs/heroicons |

Do not use an icon as the logo mark itself: many people use the same set, so it fails the distinctiveness check.

## Illustration and patterns

| Source | Licence | Flags | URL |
|---|---|---|---|
| Open Peeps | CC0 | People illustrations; fine for onboarding art, not a logo. | https://www.openpeeps.com/ |
| unDraw | Custom (fetched) | Free for commercial use, no credit. Forbidden: redistributing in packs, scraping, use for AI/ML training or datasets, making it central to a product. Not for logos. | https://undraw.co/license |
| Hero Patterns, Haikei, SVG Backgrounds | from memory: CC BY 4.0 (Hero Patterns); others mixed | Confirm per pattern; attribution may be required. | not fetched |
| Hand-made SVG patterns | project-owned | Construct from the brand mark's own shapes for ownable texture. | - |

## Photo and video

| Source | Terms (fetched) | Flags |
|---|---|---|
| Pexels (photo and video) | Free, modifiable, no attribution. | Not allowed as part of a trademark, design mark, trade name, business name or service mark; no implied endorsement; no selling unaltered copies; no redistributing on other stock sites. https://www.pexels.com/license/ |
| Pixabay | Free, modifiable, no attribution. | Not allowed as part of a trademark or business name; no standalone resale; recognisable logos or brands in content are not for commercial goods or services; recognisable people restrictions. https://pixabay.com/service/license-summary/ |
| Unsplash | Free commercial use, no permission needed. | No selling unmodified images; no compiling images to compete with Unsplash. https://unsplash.com/license |
| Mixkit (video, music) | Own licence per item type (page fetched, terms not shown). | Read the Stock Video Free License before use. https://mixkit.co/license/ |

Rule: stock imagery is never part of a logo, wordmark or other trademark asset.

## 3D (three.js)

| Source | Licence | Notes |
|---|---|---|
| Kenney | CC0 (fetched) | Commercial use fine, credit optional. Do not use the Kenney logo separately. https://kenney.nl/ |
| Quaternius | CC0 (site states it; fetched); formats glb, fbx, blend | Characters, animals, nature, buildings. https://quaternius.com/ |
| Poly Pizza | Mixed CC0 and CC-BY (fetched: over 7,000 models, per-model licence) | Check each model; CC-BY needs attribution. https://poly.pizza/ |
| glTF Transform | MIT (fetched) | `npm i -g @gltf-transform/cli`; `gltf-transform optimize in.glb out.glb --texture-compress webp`; meshopt, draco, KTX2 commands available. https://gltf-transform.dev/ |
| three.js, drei | MIT (from memory) | Confirm. |

## Animation and UI primitives

| Source | Licence | Flags |
|---|---|---|
| LottieFiles free animations | Lottie Simple License (fetched) | Commercial use allowed, attribution optional; modified versions are derivative works that carry the same terms; no compiling to compete. https://lottiefiles.com/page/license |
| lottie-web, dotLottie | from memory: MIT | Confirm. |
| Open-source UI primitives and CSS | Radix, Ark UI, Open Props (from memory: MIT) | No framework required: Open Props is plain CSS custom properties. Confirm licence per package before shipping. |

## Licence red lines for this skill

- Stock photos, video and CC-BY or custom-licence art never enter a trademark asset.
- Anything with "no AI use" or "no redistribution" terms (unDraw) stays out of generation inputs and packaged kits.
- Never feed a third party's logo or character into a generator as the style reference for a client mark.
- CC-BY needs visible attribution; put it in the credits file of the deliverable.
