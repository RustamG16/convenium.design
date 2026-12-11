# rayda-offer: Rayda offer page

Owner's own earlier project. Live https://rustamg16.github.io/rayda-concept/offer/ · source `C:/Users/marij/Projects/Rayda`
(`src/offer/*`, `src/pages/offer/App.tsx`, `DESIGN.md`) · seen 2026-12-11 · serves: offer-page.

## Structure (live order)

Header with lockup, three anchors and EN/AZ switch → thesis with two CTAs and a numbered point list → team → "their
proposal versus our read" (two cards) → audit (six finding cards, four dark stat tiles, an expected-versus-actual bar)
→ why (five alternating rows, one per gap the services close, with isometric UI mini-illustrations) → coded site
versus WordPress, with the honest counter-case → concept site in a browser frame → EU desk process (five steps) →
mascot gallery → lawful acquisition (consent first, sources) → seven-step workflow diagram on a dark section → deal
calculator → second revenue model → growth budget → first 90 days (five phases) → what we need from you (four cards)
→ next step with sender block.

## The calculator model

Left: service cards in two groups (setup once, monthly). Right: a sticky dark "Your selection" card; on phones a
floating totals bar while the board is in view. One checkbox per service, locked items pre-ticked with an "Included"
badge, EUR/AZN toggle, five payment plans (full, 50/50, 3, 6 or 12 instalments), copy-a-link. Per item three price
lines: your price "from", our price struck through, market average struck through, plus a sources disclosure. Pure
pricing functions with no DOM; totals rounded to 5 EUR and rows summing exactly; state in the URL hash, written with
`replaceState` after the first interaction; `aria-live` totals, `role="switch"` rows, `data-label` table stacking.

## Rules worth keeping

Sources under every price; an unknown cost reads "depends on scope; confirmed after our questionnaire" and is never
invented; legal items carry "needs confirmation by a lawyer or tax adviser"; print stylesheet so the deal prints as a
quote.

## Not the bar for motion

A clean light template: reveal-on-scroll only, no pin, no 3D. Use the skeleton and the honesty, not the surface.
