# ACG source-faithful website and company-profile extension

## Product and source constraints

Continue the existing ACG project using the supplied reference website as the homepage design and behavior contract. Preserve its source HTML structure, original copy, images, interactions, scripts, fonts, animations, slider/accordion behavior and logo marquee. Only make the authorized shared-navigation and supported CTA-link updates needed for the page extension; do not redesign unrelated homepage sections.

Use the supplied 38-page 2026 ACG Human Capital Solutions company profile as the primary factual and visual source for new pages. Do not invent company information, staff credentials, programs, statistics, results, upcoming schedules or unsupported content. Genuine supplied PDF images and existing website assets are used in their original aspect ratios.

## Supported pages and routing

The supported routes are `/`, `/about/`, `/team/`, `/services/`, `/services/life-orientations/`, `/services/innovative-thinking-system/`, `/services/service-quality-solutions/`, `/services/future-fit-collab/`, `/partners/`, `/activities/` and `/contact/`. The Activities page contains historical speaking engagements documented on PDF pages 34–35, not an invented upcoming calendar. Gallery, Blog, Case Studies and unsupported legal destinations remain out of navigation and no unsupported page is created.

## Visual and interaction system

This is an extension, not a redesign. Reuse the established Inter headings, DM Sans body, green palette (#0D5901 primary, #113F1F headings), #383F3E body, #F8FAFC pale background, source header/footer, generous spacing, rounded buttons and original reveal behavior. Preserve completed homepage interactions and content. New pages use semantic HTML, responsive layouts, working supported links, accessible form labels and validation, and keyboard-operable service accordions.

## Architecture and deployment

The site is a Vite multipage static project rooted at `client/`; each real page is a separate HTML build entry under `client/<route>/index.html`. `scripts/build-profile-pages.py` generates ten profile-backed routes and the shared navigation shell. New-page presentation rules live in `client/public/site-pages.css`; `client/src/site.ts` enhances navigation and service accordions. `client/public/manus-routes.json` lists every supported route. `client/404.html` handles missing pages, with no SPA fallback. Build output is `dist/public`, deployed as Cloudflare Workers Static Assets through `wrangler.toml`; no custom contact backend or database is required.

## Contact form

The Contact form uses React `useState` and browser `fetch` to submit to `https://api.web3forms.com/submit`. It includes Full Name, Email, optional Phone, Subject and Message; required indicators; validation; honeypot; duplicate-submit prevention; loading, success, error and timeout feedback; and preserves values after failures. The placeholder key intentionally blocks sending and displays a truthful setup notice. A valid key must be generated for the intended recipient inbox (`info@acghumancapital.com`); Web3Forms binds the destination to that key, so the request does not invent a `to` field. The key can be supplied as `VITE_WEB3FORMS_ACCESS_KEY` at build time. No Resend integration, custom Contact server, or unrelated secret is used. Provider acceptance is not proof of recipient reading, and live email delivery remains unverified until the real key is configured and tested.

## Source discrepancy

The PDF page 2 office address ends in postcode 1239; the pre-existing website footer listed 1200. The PDF address is used on the new Contact page and shared details; the discrepancy is recorded in `docs/profile-content-map.md`.

## Delivery state

The implementation is prepared for review and static Cloudflare deployment. Keep auto-publication disabled unless explicitly requested. Save the completed project by updating the canonical repository checkpoint and synchronize the already-authorized GitHub mirror without force-pushing or discarding existing repository history.
