# UI catalogue

Sources, not endorsements. Open the licence page again before client use. Columns, trap words and rules: [README.md](README.md).

Covers component sources and registries, unstyled primitives, phone components, tokens and helpers. Last full check: not yet: every row is `to verify`.

## Component sources and registries

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| shadcn/ui | https://ui.shadcn.com | MIT | copy-in components on Radix or Base UI | `npx shadcn@latest add <component>` | free | yes: the command line tool writes source into the project and installs dependencies | to verify |
| shadcn registry directory | https://ui.shadcn.com/docs/directory | TRAP: per-item; a third-party registry ships arbitrary code | community registries | `npx shadcn@latest add @<registry>/<item>` | varies | yes: review the code it writes | to verify |
| 21st.dev | https://21st.dev | TRAP: per-item; the Magic MCP needs an API key (see `config/MCP-SETUP.md`) | component marketplace | command line tool or MCP | free tier | yes | to verify |
| Magic UI | https://magicui.design | MIT for the free set. TRAP: paid-tier-only templates | animated marketing components | the shadcn command line tool | free, paid | yes | to verify |
| Aceternity UI | https://ui.aceternity.com | to read. TRAP: paid-tier-only parts | animated components | copy, or the command line tool | free, paid | yes | to verify |
| React Bits | https://reactbits.dev | to read (a no-resale clause is possible) | animated components | copy, or the command line tool | free | yes | to verify |
| Tailwind Plus | https://tailwindcss.com/plus | commercial. TRAP: no-redistribution; never commit the source into a public repository | paid UI blocks | manual | paid | no | to verify |

## Unstyled primitives

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| Radix Primitives | https://www.radix-ui.com/primitives | MIT | unstyled accessible primitives | `npm i radix-ui` | free | yes: npm package in the build | to verify |
| Base UI | https://base-ui.com | MIT | unstyled primitives | `npm i @base-ui-components/react` (check the current package name) | free | yes: npm package in the build | to verify |
| React Aria Components | https://react-spectrum.adobe.com/react-aria | Apache-2.0 | accessible primitives with strong touch behaviour | `npm i react-aria-components` | free | yes: npm package in the build | to verify |
| Headless UI | https://headlessui.com | MIT | unstyled components | `npm i @headlessui/react` | free | yes: npm package in the build | to verify |
| Ark UI | https://ark-ui.com | MIT | headless components for several frameworks | `npm i @ark-ui/react` | free | yes: npm package in the build | to verify |

## Phone components

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| Vaul | https://vaul.emilkowal.ski | MIT | bottom sheet and drawer | `npm i vaul` | free | yes: npm package in the build | to verify |
| Sonner | https://sonner.emilkowal.ski | MIT | toasts | `npm i sonner` | free | yes: npm package in the build | to verify |
| Embla Carousel | https://www.embla-carousel.com | MIT | touch carousel | `npm i embla-carousel` | free | yes: npm package in the build | to verify |
| Swiper | https://swiperjs.com | MIT | touch slider | `npm i swiper` | free | yes: npm package in the build | to verify |
| Konsta UI | https://konstaui.com | MIT | iOS and Material styled phone components for Tailwind | `npm i konsta` | free | yes: npm package in the build | to verify |
| Ionic Framework | https://ionicframework.com | MIT | phone app components and gestures | `npm i @ionic/core` | free | yes: npm package in the build | to verify |
| Material Web | https://github.com/material-components/material-web | Apache-2.0 | Material 3 web components; read its README for the project's maintenance status before adopting | `npm i @material/web` | free | yes: npm package in the build | to verify |
| TanStack Virtual | https://tanstack.com/virtual | MIT | long lists on phones | `npm i @tanstack/react-virtual` | free | yes: npm package in the build | to verify |
| cmdk | https://cmdk.paco.me | MIT | command menu | `npm i cmdk` | free | yes: npm package in the build | to verify |

## Tokens, styling and motion

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| daisyUI | https://daisyui.com | MIT | Tailwind component classes without JavaScript | `npm i -D daisyui` | free | yes: build plugin | to verify |
| Open Props | https://open-props.style | MIT | CSS custom-property tokens | `npm i open-props` | free | yes: CSS only | to verify |
| Motion | https://motion.dev | MIT. TRAP: paid-tier-only extras | springs, layout animation, exit animation | `npm i motion` | free, paid extras | yes: npm package in the build | to verify |

## Reference only

| Name | URL | Licence | For | Pull | Cost | Runs code | Verified |
|---|---|---|---|---|---|---|---|
| SF Symbols | https://developer.apple.com/sf-symbols/ | Apple licence. TRAP: for apps and mockups on Apple platforms, not for web pages or logos | native icon vocabulary, as a reference | none | free | no | to verify |

