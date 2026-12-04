# Web3Forms contact form setup

The Contact page uses React `useState` and browser `fetch` to submit JSON directly to `https://api.web3forms.com/submit`. No custom backend or Resend integration is needed. Web3Forms access keys are intended to be browser-visible; no unrelated private credentials are included in the frontend.

## Activate delivery

Create a Web3Forms Access Key for the intended recipient email. The existing company inbox is **info@acghumancapital.com**. Web3Forms links the recipient to the Access Key; the form must use a key created for that inbox, not a made-up `to` field.

Replace `YOUR_WEB3FORMS_ACCESS_KEY_HERE` in `client/src/contact-config.ts` with the recipient-bound UUID key. Alternatively, set `VITE_WEB3FORMS_ACCESS_KEY` in the build environment. For local development it may be set in `.env.local` (ignored by Git); restart Vite afterward. For a Cloudflare Workers build, use the build environment variable or set it in the shell before running the static build. It is a **build-time** value, not a Wrangler runtime secret.

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm test
pnpm build:cloudflare
pnpm deploy:cloudflare
```

Once deployed with the real key, submit a real test message and verify receipt in the configured inbox and that Reply uses the visitor’s email. Delivery is not active until a recipient-bound key is installed; the current placeholder intentionally blocks requests and shows an honest setup notice.

## Submission behavior

The form validates Full Name, Email, optional Phone, Subject and Message, uses a hidden honeypot, prevents duplicate clicks, and shows loading, success and error states. Inputs remain available after every error. A 20-second timeout shows unconfirmed-delivery feedback rather than claiming success.

The JSON request includes `access_key`, `name`, `email`, `phone`, `subject`, `message`, `from_name` and `botcheck`. Success requires an OK HTTP response **and** `success: true` from Web3Forms. This confirms provider acceptance, not that the recipient has read the message. No form data is stored by this website.

The normal test suite includes client validation tests. Browser checks may use intercepted provider responses to exercise loading, success and failure without sending real email; such checks do not verify live delivery.

## Official references

[Web3Forms API reference](https://docs.web3forms.com/getting-started/api-reference) defines the client-side endpoint, request fields and response contract. [React integration](https://web3forms.com/platforms/react-contact-form) and [installation](https://docs.web3forms.com/getting-started/installation) describe obtaining and installing the recipient-bound Access Key.
