/**
 * The Web3Forms access key is intentionally browser-visible. Web3Forms keys are
 * designed for client-side use; create one for info@acghumancapital.com.
 *
 * Configure VITE_WEB3FORMS_ACCESS_KEY in the build environment, or replace the
 * placeholder below with the recipient-bound key. See docs/WEB3FORMS.md.
 */
export const WEB3FORMS_ACCESS_KEY =
  import.meta.env.VITE_WEB3FORMS_ACCESS_KEY?.trim() || "YOUR_WEB3FORMS_ACCESS_KEY_HERE";

const UUID_ACCESS_KEY_PATTERN = /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/i;

export function isWeb3FormsConfigured(
  accessKey: string = WEB3FORMS_ACCESS_KEY
): boolean {
  const candidate = accessKey.trim();

  // The placeholder and malformed values fail this test. Replacing the literal
  // above with a real recipient-bound UUID is enough to enable submissions.
  return candidate.length > 0 && UUID_ACCESS_KEY_PATTERN.test(candidate);
}
