import { describe, expect, it } from "vitest";
import { validateContact, type ContactFormValues } from "./contact-validation";

const validValues: ContactFormValues = {
  fullName: "Alex Morgan",
  email: "alex@example.com",
  phone: "+63 (2) 8652-0211",
  subject: "Website inquiry",
  message: "I would like to learn more about your services.",
};

function withValues(overrides: Partial<ContactFormValues>): ContactFormValues {
  return { ...validValues, ...overrides };
}

describe("validateContact", () => {
  it("accepts valid values and an omitted optional phone number", () => {
    expect(validateContact(withValues({ phone: "" }))).toEqual({});
    expect(validateContact(validValues)).toEqual({});
  });

  it("requires a full name between 2 and 120 characters", () => {
    expect(validateContact(withValues({ fullName: "  " })).fullName).toMatch(
      /full name/i
    );
    expect(
      validateContact(withValues({ fullName: "a" })).fullName
    ).toBeTruthy();
    expect(
      validateContact(withValues({ fullName: "A".repeat(121) })).fullName
    ).toMatch(/120/);
    expect(
      validateContact(withValues({ fullName: "A".repeat(120) })).fullName
    ).toBeUndefined();
  });

  it("requires an email address in a basic valid format and within 254 characters", () => {
    expect(validateContact(withValues({ email: "" })).email).toBeTruthy();
    expect(
      validateContact(withValues({ email: "not-an-email" })).email
    ).toMatch(/valid email/i);
    expect(
      validateContact(withValues({ email: `${"a".repeat(249)}@b.co` })).email
    ).toBeUndefined();
    expect(
      validateContact({
        ...validValues,
        email: `${"a".repeat(250)}@b.co`,
      }).email
    ).toMatch(/254/);
  });

  it("allows a blank phone but validates a supplied phone", () => {
    expect(validateContact(withValues({ phone: "   " })).phone).toBeUndefined();
    expect(validateContact(withValues({ phone: "123456" })).phone).toMatch(
      /7 digits/i
    );
    expect(validateContact(withValues({ phone: "1234567abc" })).phone).toMatch(
      /only digits/i
    );
    expect(
      validateContact(withValues({ phone: `1${" ".repeat(34)}234567` })).phone
    ).toMatch(/40/);
    expect(
      validateContact(withValues({ phone: "+1 (234) 567-8901" })).phone
    ).toBeUndefined();
  });

  it("requires a subject between 2 and 160 characters", () => {
    expect(validateContact(withValues({ subject: " " })).subject).toBeTruthy();
    expect(
      validateContact(withValues({ subject: "x".repeat(161) })).subject
    ).toMatch(/160/);
    expect(
      validateContact(withValues({ subject: "x".repeat(160) })).subject
    ).toBeUndefined();
  });

  it("requires a message between 10 and 5,000 characters", () => {
    expect(validateContact(withValues({ message: "short" })).message).toMatch(
      /10 characters/i
    );
    expect(
      validateContact(withValues({ message: "x".repeat(5001) })).message
    ).toMatch(/5,000/);
    expect(
      validateContact(withValues({ message: "x".repeat(5000) })).message
    ).toBeUndefined();
  });
});
