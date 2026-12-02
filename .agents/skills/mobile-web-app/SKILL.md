---
name: mobile-web-app
description: Compose a page phone-first at 390 px and, when it is installed, make it behave as a home-screen web app. Owns the 390 px first viewport (what the first screen holds, the primary action in thumb reach, one declared navigation pattern), the manifest and Apple meta tags, the separate storage and sign-in state of an installed web app, safe areas, dynamic viewport units, the 16 px input rule, touch-only interaction, navigation without browser chrome, service worker scope and update flow, and the list of things only a real device can prove. Use for a new build or a redesign that must hold at phone resolutions, when a site will be opened from a home-screen icon, and before Gate M; to repair an already built site use mobile-app-shell.
---

# Mobile web app

The phone is the first screen, not the last. Design the 390 x 844 layout first; desktop is the adaptation. An
installed home-screen web app is also a different runtime from a browser tab: no address bar, no back button, its
own storage, and it is judged against native apps.

This skill owns the phone-first composition and the standalone behaviour. It points out for the rest: page
budgets, scroll-scrub media, the tab-bar kit and the emulation checks are `mobile-app-shell`; native platform
conventions are in `reference/impeccable-4.9.2/` (read its README first); component feel is `emil-design-eng`; the
finish review is `visual-qa`; the evidence rules are Gate M, `library/gates/mobile/README.md`.

Authored for Convenium.Design on 2026-12-02. It is original text. Facts about iPhone behaviour were checked
against primary sources on that date where such sources exist; the rest is marked "observed" and is on the device
list in section 9 (`reference/sources.md` has the detail).

## 0. Decide the mode first

- Write into `06-build-plan.md`: the display mode (`standalone` by default; `browser` when the site is not meant to
  be installed, and then sections 2, 3, 7 and 8 are skipped), the iOS and Android versions that matter, whether
  sign-in exists, and whether offline use is promised.
- Detect the mode at runtime with `matchMedia('(display-mode: standalone)')` plus `navigator.standalone` (an
  Apple-only property) and set `data-standalone` on `<html>`. Style from that attribute, never from user-agent
  strings.

## 1. Compose the 390 px first viewport

Write the section `## First viewport at 390 px` of `06-build-plan.md` before any wider layout (the template has it),
then build exactly that.

- **What the first screen holds:** the page title or mark, one headline, one supporting line, one primary action,
  and the next section peeking by 24 to 48 px so the page visibly continues. Decoration may not take more than
  40% of the height.
- **Numbers to commit:** headline 28 to 40 px (fluid with `clamp()`), body 16 to 18 px, body line height 1.5 to
  1.6 (a 16 px body at 1.5 gives the 24 px line that inline links need), side margin 16 to 24 px, tap targets 44 px
  or more, 8 to 12 px between neighbouring targets.
- **Primary action:** mark it `data-primary-action`. Put it in the lower 60% of the screen or in a fixed bottom bar
  padded by the bottom safe-area inset. That is the thumb zone Gate M tests.
- **Navigation pattern:** choose one and set it as `data-nav-pattern` on `<html>`.

  | Pattern | Use when |
  |---|---|
  | `bottom-tab-bar` | 2 to 5 destinations of equal weight; app-like products |
  | `hamburger-drawer` | many pages; content-led sites |
  | `top-bar-links` | at most 3 or 4 short links fit on one line at 320 px |
  | `segmented-tabs` | switching views inside one page |
  | `none-single-screen` | a one-screen flow |

- **Grow outward:** 320 px keeps the same layout with tighter margins (test the longest word and the longest
  label); 430 px keeps it with more air; 768 px and up is the desktop adaptation, written after the phone layout
  works, with `min-width` queries.
- **Never hide core function on the phone.** Reorder and disclose instead (`<details>`, snap rails); budgets are
  in `mobile-app-shell` section 1.

## 2. Manifest and head

- `manifest.webmanifest`: `name`, `short_name` (12 characters or fewer), `id`, `start_url` and `scope` relative
  to the deployed base, `display: "standalone"`, `background_color` and `theme_color` from `DESIGN.md`, `icons`
  192 and 512 (`any`) plus a 512 `maskable` icon with the mark inside the central 80%.
- iOS reads `display` (standalone or fullscreen makes the page a web app) and manifest `icons`; `id` arrived with
  iOS 16.4. Keep the Apple tags too: `<link rel="apple-touch-icon" href="...">` as a 180 x 180 px PNG, square,
  opaque, without pre-rounded corners (iOS applies its own mask; observed: transparent areas turn black);
  `<meta name="apple-mobile-web-app-title">`; `<meta name="mobile-web-app-capable" content="yes">` together with
  the `apple-` prefixed form.
- The status bar style (`apple-mobile-web-app-status-bar-style`, values `default`, `black`, `black-translucent`)
  is a layout decision. `default` keeps a bar above the page; `black-translucent` draws the page under the status
  bar, so the top safe-area inset becomes mandatory. State the choice in the plan.
- `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`. Never
  `user-scalable=no` or `maximum-scale=1`: blocking zoom is an accessibility failure.
- `theme-color` once per colour scheme, with `media="(prefers-color-scheme: ...)"`.
- Do not rely on `scope` or `orientation` being enforced on iOS. Treat both as hints and design for either
  orientation.

## 3. Storage and sign-in are separate from the browser

- Treat the installed app's storage as separate from the browser tab. Observed on iPhone: a visitor who is signed
  in in Safari is signed out in the installed app, and a cart filled in Safari is empty there. WebKit's storage
  post describes quota and persistence for Home Screen web apps but does not state the separation, so confirm it on
  a device (section 9).
- The first standalone launch must work signed out. `start_url` must not depend on a session. Never assume state
  from the tab; hand over through the URL the manifest starts at, or ask the user to sign in again.
- Sign-in flows that leave the scope (OAuth, magic links opened from the mail app) may not return to the app.
  Prefer a code the user types, or a redirect inside the scope, and test the whole round trip on hardware.
- Storage can be evicted. Treat local data as a cache of the server. Ask `navigator.storage.persist()` only where
  the product depends on it, and treat the answer as advice.

## 4. Safe areas and viewport units

- Pad all four sides: `padding-top: max(var(--margin), env(safe-area-inset-top))`, and the same for right, bottom
  and left. A fixed bar adds the inset to its own height, not to the page.
- Units by job: first screen `100svh`; full-height app shells and sticky stages `100dvh`; never bare `100vh` for
  anything that must fit the screen. Put a `vh` line before the `dvh` line as the fallback.
- In standalone there is no collapsing toolbar, so `svh`, `dvh` and `lvh` agree; the same CSS must also be right
  in a tab, where they differ. Test both.
- Landscape: on notched phones the left and right insets are not zero. Support landscape with those insets or
  say in the plan that it is not supported.
- The home indicator overlaps the bottom of the screen: no tap target inside `env(safe-area-inset-bottom)`.

## 5. Inputs, keyboard and zoom

- Every `input`, `select` and `textarea` computes to 16 px or more, or iOS Safari zooms in on focus and does not
  zoom back (observed behaviour, widely reported; Apple does not document it). Fix the font size; never disable
  zoom. Gate M requires 16 px.
- Set `inputmode`, `autocomplete` and `enterkeyhint` on every field; one-time codes use
  `autocomplete="one-time-code"`.
- The on-screen keyboard does not resize the layout viewport on iOS. Keep the focused field and its submit control
  visible with the `visualViewport` API or `scroll-margin-bottom`; never pin a bar under the keyboard.
- Tap targets are CSS px on the web. Gate M asks 44 x 44 or more for every target; only a link inside running text
  is exempt, and its line must be 24 px or more. The 24 x 24 floor with 8 px clearance in `mobile-app-shell`
  section 5 is the repair-lane minimum. The 44 pt and 48 dp figures belong to native iOS and Android.

## 6. Touch, not hover

- No information or action exists only on hover. Wrap hover styles in `@media (hover: hover) and (pointer: fine)`.
- Every control gets an `:active` state that answers within 100 ms. Remove the grey tap flash only where a
  designed pressed state replaces it.
- `touch-action: manipulation` on controls; `overscroll-behavior: contain` on sheets and rails so they do not drag
  the page; decide pull-to-refresh on purpose (standalone has no reload button, so offer a refresh control).
- No action that exists only as a long press. Switch off `-webkit-touch-callout` and text selection on chrome only,
  never on content.

## 7. Navigation without browser chrome

- There is no back button in a standalone iOS app. Every screen below a tab root shows its own back control,
  top left, 44 px or more, and the history stack must make it work (`history.back()` with a fallback route when
  the stack is empty, as after a cold launch on a deep link).
- Links that leave `scope` leave the app. What happens next differs by iOS version (an in-app browser sheet or
  Safari) and no primary source states it, so test on a device. Mark such links as external in the design, never
  use one for a primary flow, and never `target="_blank"` an in-scope link.
- There is no reload and no address to copy: give a share action (`navigator.share`) where sharing matters, and
  restore scroll position and tab state on relaunch.
- The tab bar rules, sizes and kit are `mobile-app-shell` section 3; do not restate them.

## 8. Service worker: scope and updates

- Add one only if the plan promises offline use, repeat-visit speed or push. Web Push on iPhone is offered to Home
  Screen web apps (iOS 16.4 and later). A service worker is not what makes a page installable on iOS.
- The default scope is the folder that holds the worker file; a wider scope needs the `Service-Worker-Allowed`
  header. Serve the worker from the scope root and keep its scope equal to the manifest `scope`.
- Cache by kind: the app shell is precached with revisioned file names; HTML is network-first with an offline
  page; images are stale-while-revalidate with a size cap; the API is never cached by default.
- Write the update flow down before coding: a new worker installs and waits; the page shows "Update available";
  on tap, `postMessage('SKIP_WAITING')`; on `controllerchange`, one reload. Never call `skipWaiting()`
  unconditionally on a site with multi-step forms.
- Version the cache name, delete old caches in `activate`, and ship a kill switch (a worker that unregisters
  itself) with the first release.
- Serve `sw.js` and the manifest with `Cache-Control: no-cache`.

## 9. What a real device must prove

Gate M checks numbers in an emulated phone. These need hardware, and each one that was not run is listed under
"not verified" in `07-qa.md`, one line each. Never write "verified on iPhone" from an emulator run.

| Check | Why emulation cannot show it |
|---|---|
| Status bar style and the real top inset | insets are 0 in plain emulation |
| Home-indicator overlap with the bottom bar | same |
| Keyboard covering a field or a bottom bar | the emulated keyboard is absent |
| Zoom on focus below 16 px | engine-specific (WebKit) |
| Separate storage: sign in in Safari, open from the icon, confirm signed out | needs an installed app |
| Link out of scope: where it opens, and the way back | differs by iOS version |
| OAuth or magic-link round trip | needs the mail app and the installed app |
| Icon and splash on the home screen and in the app switcher | rendered by the OS |
| Update flow after a second deploy | needs a real install |
| Scroll momentum, rubber-banding, 120 Hz smoothness | no real input pipeline |
| GPU load and heat on a mid-range phone | no real GPU |
| Push permission in an installed app | iOS only, needs a device |

Emulation that is still worth doing first: the `mobile-app-shell` section 6 list and device matrix, then Gate M.

## Before you finish

| Symptom | Fix |
|---|---|
| The page is composed at desktop width and squeezed down | section 1: write the 390 px section, rebuild from it |
| Signed out after install | section 3 |
| Content under the clock | status bar style plus the top inset |
| The page zooms on focus | 16 px inputs |
| Dead end with no back control | section 7 |
| A bottom bar sits under the keyboard | `visualViewport` |
| The `100vh` shell is taller than the screen | `100dvh` with a `vh` fallback |
| Users stay on an old version | the update flow in section 8 |
| A hover-only menu | section 6 |
| The primary link opens Safari | keep it inside the scope |
| The touch icon is transparent or pre-rounded | opaque square 180 x 180 PNG |
| `maximum-scale=1` in the viewport tag | remove it |
| "Verified on device" claimed from an emulator | list it as not verified |
