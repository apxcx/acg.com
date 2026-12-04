export const CONTACT_FIELD_ORDER = [
  "fullName",
  "email",
  "phone",
  "subject",
  "message",
] as const;

export type ContactFieldName = (typeof CONTACT_FIELD_ORDER)[number];

export type ContactFormValues = Record<ContactFieldName, string>;
export type ContactFieldErrors = Partial<Record<ContactFieldName, string>>;

/** Return per-field messages; an empty object means the values are valid. */
export function validateContact(values: ContactFormValues): ContactFieldErrors {
  const errors: ContactFieldErrors = {};
  const fullName = values.fullName.trim();
  const email = values.email.trim();
  const phone = values.phone.trim();
  const subject = values.subject.trim();
  const message = values.message.trim();

  if (fullName.length < 2) {
    errors.fullName = "Enter your full name (at least 2 characters).";
  } else if (values.fullName.length > 120) {
    errors.fullName = "Your name must be 120 characters or fewer.";
  }

  if (!email) {
    errors.email = "Enter your email address.";
  } else if (values.email.length > 254) {
    errors.email = "Your email address must be 254 characters or fewer.";
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    errors.email = "Enter a valid email address.";
  }

  if (phone) {
    if (values.phone.length > 40) {
      errors.phone = "Your phone number must be 40 characters or fewer.";
    } else if (!/^[+\d()\s-]+$/.test(phone)) {
      errors.phone = "Use only digits, spaces, +, hyphens, or parentheses.";
    } else if ((phone.match(/\d/g) ?? []).length < 7) {
      errors.phone = "Enter at least 7 digits, or leave this field blank.";
    }
  }

  if (subject.length < 2) {
    errors.subject = "Enter a subject (at least 2 characters).";
  } else if (values.subject.length > 160) {
    errors.subject = "Your subject must be 160 characters or fewer.";
  }

  if (message.length < 10) {
    errors.message = "Enter a message of at least 10 characters.";
  } else if (values.message.length > 5000) {
    errors.message = "Your message must be 5,000 characters or fewer.";
  }

  return errors;
}
