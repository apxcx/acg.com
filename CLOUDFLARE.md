# Cloudflare Workers deployment

This project deploys as a static-assets Worker; it does not use a custom contact backend. Vite builds the homepage and each supported page as a separate HTML entry into `dist/public`. Wrangler serves those static files and uses `client/404.html` for unknown routes rather than falling back to the homepage.

The repository configuration is in `wrangler.toml`:

- Build command: `pnpm run build:static`
- Static assets directory: `./dist/public`
- Missing-route behavior: `404-page`
- Worker name: `acg-com`
- Compatibility date: `2026-10-27`

## Build and local verification

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm test
pnpm run build:cloudflare
pnpm exec wrangler dev
```

To test the Wrangler deployment bundle without publishing:

```sh
pnpm exec wrangler deploy --dry-run
```

## Deploy

Use a Cloudflare-authenticated CLI session and run:

```sh
pnpm install --frozen-lockfile
pnpm run deploy:cloudflare
```

Wrangler runs the configured static build before deploying. Cloudflare account credentials are intentionally not stored in this repository.

## Web3Forms activation

The Contact page uses a browser-side Web3Forms integration. Delivery stays disabled while the placeholder key is present. To enable it, supply `VITE_WEB3FORMS_ACCESS_KEY` in the build environment (for a direct Wrangler deploy, export it in the shell before `pnpm run deploy:cloudflare`) or replace the documented placeholder in `client/src/contact-config.ts` with the Access Key created for the intended recipient. The key is a browser-visible provider token by design; do not put unrelated secrets in the client bundle. See [`docs/WEB3FORMS.md`](docs/WEB3FORMS.md) for recipient setup and safe testing instructions.

The GitHub build should use `pnpm install --frozen-lockfile` and `pnpm run build:cloudflare`, with the same `VITE_WEB3FORMS_ACCESS_KEY` build variable configured in its Worker build environment when email delivery is activated. A real provider key and recipient inbox receipt are not configured or verified as part of this change.
