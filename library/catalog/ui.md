# UI catalogue

Sources, not endorsements. Open the licence page again before client use. Columns, trap words and rules: [README.md](README.md). A `verified` row means a reader opened the licence page named in its Licence column on that date and the row says what the page says; it is a check of that day, not a legal opinion.

Covers component sources and registries, unstyled primitives, phone components, tokens and helpers. Last full check: 2026-12-02 (23 of 25 rows in this file verified; the other 2 stay `to verify`).

## Component sources and registries

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| shadcn/ui | https://ui.shadcn.com | MIT ([LICENSE](https://github.com/shadcn-ui/ui/blob/main/LICENSE.md)) | copy-in components on Radix or Base UI | `npx shadcn@latest add <component>` (the `shadcn` package is published on npm) | free | yes: the command line tool writes source into the project and installs dependencies | verified 2026-12-02 |
| shadcn registry directory | https://ui.shadcn.com/docs/directory | no licence statement on [the page](https://ui.shadcn.com/docs/directory); it says community registries are maintained by third-party developers and that you should review the code on installation. TRAP: licence per registry and per item; review what it writes | community registries | `npx shadcn add @<registry>/<component>` | varies | yes: review the code it writes | verified 2026-12-02 |
| 21st.dev | https://21st.dev | Terms of Service ([page](https://21st.dev/terms), 20 Jul 2026): content is owned by its authors and 21st Labs and is for use through the official platform; no redistribution, resale or sublicensing, and no AI training or scraping without written consent; the terms state no licence for components you copy, so check each author's licence. The Magic tool is now called 21st MCP and needs an API key created at 21st.dev/mcp | component marketplace | command line tool, or the 21st MCP server with an API key | free tier with a daily limit, paid plans | yes | verified 2026-12-02 |
| Magic UI | https://magicui.design | MIT for the repository ([LICENSE](https://github.com/magicuidesign/magicui/blob/main/LICENSE.md)). The site also offers paid templates (not checked) | animated marketing components | the shadcn command line tool | free, paid | yes | verified 2026-12-02 |
| Aceternity UI | https://ui.aceternity.com | item licence ([page](https://ui.aceternity.com/licence)): non-exclusive, worldwide, unlimited end products for yourself or clients, which may be sold or distributed. TRAP: no redistribution as stock or source files, no resale on marketplaces, no templates for sale; the free components are free for any React or Next.js project while Pro and All-Access items are paid; the site terms ([page](https://ui.aceternity.com/terms)) speak of personal use and conflict with the licence page, so read both | animated components | copy, or the command line tool | free components; Pro and All-Access paid | yes | verified 2026-12-02 |
| React Bits | https://reactbits.dev | MIT + Commons Clause ([LICENSE](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md)): use it, commercially too, in an application, website or product. TRAP: you may not sell, sublicense or redistribute the components themselves; what the tools export is yours | animated components | copy, or the command line tool | free | yes | verified 2026-12-02 |
| Tailwind Plus | https://tailwindcss.com/plus | commercial. Its licence page needs a sign-in, so it was not read; the catalogue lead says no redistribution and never commit the source into a public repository, unconfirmed | paid UI blocks | manual | paid | no | to verify |

## Unstyled primitives

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| Radix Primitives | https://www.radix-ui.com/primitives | MIT ([LICENSE](https://github.com/radix-ui/primitives/blob/main/LICENSE)) | unstyled accessible primitives | `npm i radix-ui` | free | yes: npm package in the build | verified 2026-12-02 |
| Base UI | https://base-ui.com | MIT ([LICENSE](https://github.com/mui/base-ui/blob/master/LICENSE)) | unstyled primitives | `npm i @base-ui/react` (the older `@base-ui-components/react` is deprecated) | free | yes: npm package in the build | verified 2026-12-02 |
| React Aria Components | https://react-spectrum.adobe.com/react-aria | Apache-2.0 ([LICENSE](https://github.com/adobe/react-spectrum/blob/main/LICENSE)) | accessible primitives with strong touch behaviour | `npm i react-aria-components` | free | yes: npm package in the build | verified 2026-12-02 |
| Headless UI | https://headlessui.com | MIT ([LICENSE](https://github.com/tailwindlabs/headlessui/blob/main/LICENSE)) | unstyled components | `npm i @headlessui/react` | free | yes: npm package in the build | verified 2026-12-02 |
| Ark UI | https://ark-ui.com | MIT ([LICENSE](https://github.com/chakra-ui/ark/blob/main/LICENSE)) | headless components for several frameworks | `npm i @ark-ui/react` | free | yes: npm package in the build | verified 2026-12-02 |

## Phone components

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| Vaul | https://vaul.emilkowal.ski | MIT ([LICENSE](https://github.com/emilkowalski/vaul/blob/main/LICENSE.md)) | bottom sheet and drawer | `npm i vaul` | free | yes: npm package in the build | verified 2026-12-02 |
| Sonner | https://sonner.emilkowal.ski | MIT ([LICENSE](https://github.com/emilkowalski/sonner/blob/main/LICENSE.md)) | toasts | `npm i sonner` | free | yes: npm package in the build | verified 2026-12-02 |
| Embla Carousel | https://www.embla-carousel.com | MIT ([LICENSE](https://github.com/davidjerleke/embla-carousel/blob/master/LICENSE)) | touch carousel | `npm i embla-carousel` | free | yes: npm package in the build | verified 2026-12-02 |
| Swiper | https://swiperjs.com | MIT ([LICENSE](https://github.com/nolimits4web/swiper/blob/master/LICENSE)) | touch slider | `npm i swiper` | free | yes: npm package in the build | verified 2026-12-02 |
| Konsta UI | https://konstaui.com | MIT ([LICENSE](https://github.com/konstaui/konsta/blob/master/LICENSE)) | iOS and Material styled phone components for Tailwind | `npm i konsta` | free | yes: npm package in the build | verified 2026-12-02 |
| Ionic Framework | https://ionicframework.com | MIT ([LICENSE](https://github.com/ionic-team/ionic-framework/blob/main/LICENSE)) | phone app components and gestures | `npm i @ionic/core` | free | yes: npm package in the build | verified 2026-12-02 |
| Material Web | https://github.com/material-components/material-web | Apache-2.0 ([LICENSE](https://github.com/material-components/material-web/blob/main/LICENSE)) | Material 3 web components; its README says the project is in maintenance mode pending new maintainers | `npm i @material/web` | free | yes: npm package in the build | verified 2026-12-02 |
| TanStack Virtual | https://tanstack.com/virtual | MIT ([LICENSE](https://github.com/TanStack/virtual/blob/main/LICENSE)) | long lists on phones | `npm i @tanstack/react-virtual` | free | yes: npm package in the build | verified 2026-12-02 |
| cmdk | https://cmdk.paco.me | MIT ([LICENSE](https://github.com/dip/cmdk/blob/main/LICENSE.md)) | command menu | `npm i cmdk` | free | yes: npm package in the build | verified 2026-12-02 |

## Tokens, styling and motion

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| daisyUI | https://daisyui.com | MIT ([LICENSE](https://github.com/saadeghi/daisyui/blob/master/LICENSE)) | Tailwind component classes without JavaScript | `npm i -D daisyui` | free | yes: build plugin | verified 2026-12-02 |
| Open Props | https://open-props.style | MIT ([LICENSE](https://github.com/argyleink/open-props/blob/main/LICENSE)) | CSS custom-property tokens | `npm i open-props` | free | yes: CSS only | verified 2026-12-02 |
| Motion | https://motion.dev | MIT ([LICENSE](https://github.com/motiondivision/motion/blob/main/LICENSE.md)). The vendor site also sells paid extras (not checked) | springs, layout animation, exit animation | `npm i motion` | free; paid extras exist | yes: npm package in the build | verified 2026-12-02 |

## Reference only

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| SF Symbols | https://developer.apple.com/sf-symbols/ | Apple licence. Apple's pages read on 2 Dec 2026 state no usage terms for the symbols; check the licence shown when the app is downloaded and Apple's guidelines before any use outside an Apple-platform app | native icon vocabulary, as a reference | none | free | no | to verify |

