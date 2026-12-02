# Sources and confidence (checked 2026-12-02)

What `SKILL.md` states about iPhone and mobile web behaviour, and what a primary source said on that date. "Observed"
means widely reported and consistent with practice but not stated on a page we could open; those items are also on
the device list in `SKILL.md` section 9. Re-check before relying on a detail for a client launch.

| Statement in the skill | Result | Source |
|---|---|---|
| `viewport-fit=cover` with `env(safe-area-inset-*)` handles the notch and rounded corners | confirmed | MDN env(), MDN viewport meta |
| `svh`, `lvh`, `dvh` mean small, large and dynamic viewport height | confirmed (browser versions not on the fetched page) | MDN length |
| A service worker's default scope is the folder of the worker file; `Service-Worker-Allowed` widens it | confirmed | MDN ServiceWorkerContainer.register, MDN Using Service Workers |
| `(display-mode: standalone)` detects standalone mode; `navigator.standalone` is Apple's read-only flag | confirmed | MDN display-mode; Apple "Configuring Web Applications" (archived, 2016) |
| iOS reads manifest `display` (standalone or fullscreen) and `icons` (since 15.4); `id` came with 16.4 | partly: `name`, `scope`, `start_url` not confirmed | WebKit blog "Web Push for Web Apps on iOS and iPadOS", "WebKit Features in Safari 16.4" |
| Web Push on iPhone is offered to Home Screen web apps (16.4 and later) | partly: "only" is an inference | same WebKit posts |
| `apple-mobile-web-app-status-bar-style` takes `default`, `black`, `black-translucent` | partly: the archived Apple page shows only `black` | Apple "Configuring Web Applications" |
| A 180 x 180 px touch icon, opaque and square, iOS applies the mask | partly: 180 x 180 is only an example size there; rounding and transparency handling not stated | Apple "Configuring Web Applications" |
| An installed web app has storage and sign-in separate from Safari | observed: the WebKit storage post covers quota and persistence, not separation | WebKit blog "Updates to Storage Policy" |
| iOS Safari zooms into a focused field below 16 px | observed: no Apple or WebKit page states it | none found |
| A link outside the manifest `scope` opens in an in-app browser or Safari | observed: no primary source found; differs by iOS version | none found |
| iOS honours manifest `orientation` | not established: MDN marks it limited availability | MDN manifest orientation |

Not primary sources and not relied on: forum threads and blog posts about iOS Home Screen quirks.
