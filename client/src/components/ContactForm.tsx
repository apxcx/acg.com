import { useRef, useState, type FormEvent } from "react";
import { isWeb3FormsConfigured, WEB3FORMS_ACCESS_KEY } from "../contact-config";
import {
  CONTACT_FIELD_ORDER,
  validateContact,
  type ContactFieldErrors,
  type ContactFieldName,
  type ContactFormValues,
} from "../contact-validation";

const WEB3FORMS_ENDPOINT = "https://api.web3forms.com/submit";
const REQUEST_TIMEOUT_MS = 20_000;
const CONTACT_FALLBACK =
  "Please try again, or email info@acghumancapital.com or call +632-8652-0211.";

const EMPTY_VALUES: ContactFormValues = {
  fullName: "",
  email: "",
  phone: "",
  subject: "",
  message: "",
};

type SubmissionStatus = "idle" | "loading" | "success" | "error";

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export default function ContactForm() {
  const [values, setValues] = useState<ContactFormValues>(EMPTY_VALUES);
  const [errors, setErrors] = useState<ContactFieldErrors>({});
  const [status, setStatus] = useState<SubmissionStatus>("idle");
  const [statusMessage, setStatusMessage] = useState("");
  const [botcheck, setBotcheck] = useState(false);
  const submissionPending = useRef(false);
  const fieldRefs = useRef<
    Partial<Record<ContactFieldName, HTMLInputElement | HTMLTextAreaElement>>
  >({});
  const isLoading = status === "loading";
  const isConfigured = isWeb3FormsConfigured(WEB3FORMS_ACCESS_KEY);

  const updateField = (field: ContactFieldName, value: string) => {
    setValues(current => ({ ...current, [field]: value }));
    setErrors(current => {
      const next = { ...current };
      delete next[field];
      return next;
    });
    if (status === "error" || status === "success") {
      setStatus("idle");
      setStatusMessage("");
    }
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (isLoading || submissionPending.current) return;

    const nextErrors = validateContact(values);
    setErrors(nextErrors);
    const firstInvalidField = CONTACT_FIELD_ORDER.find(
      field => nextErrors[field]
    );
    if (firstInvalidField) {
      setStatus("idle");
      setStatusMessage("");
      fieldRefs.current[firstInvalidField]?.focus();
      return;
    }

    if (botcheck) {
      setStatus("error");
      setStatusMessage(`We could not submit this request. ${CONTACT_FALLBACK}`);
      return;
    }

    if (!isConfigured) {
      setStatus("error");
      setStatusMessage(
        "Online form delivery is awaiting setup. Please email info@acghumancapital.com or call +632-8652-0211."
      );
      return;
    }

    submissionPending.current = true;
    setStatus("loading");
    setStatusMessage("");

    const controller = new AbortController();
    const timeoutId = window.setTimeout(
      () => controller.abort(),
      REQUEST_TIMEOUT_MS
    );

    try {
      const response = await fetch(WEB3FORMS_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          access_key: WEB3FORMS_ACCESS_KEY,
          email: values.email.trim(),
          subject: values.subject.trim(),
          botcheck: false,
          from_name: "ACG Human Capital Solutions",
          name: values.fullName.trim(),
          phone: values.phone.trim(),
          message: values.message.trim(),
        }),
        signal: controller.signal,
      });

      let result: unknown;
      try {
        result = await response.json();
      } catch {
        throw new Error("invalid-response");
      }

      if (!response.ok || !isRecord(result) || result.success !== true) {
        throw new Error("submission-not-confirmed");
      }

      setValues({ ...EMPTY_VALUES });
      setErrors({});
      setBotcheck(false);
      setStatus("success");
      setStatusMessage(
        typeof result.message === "string" && result.message.trim()
          ? result.message
          : "Thank you. Your message was sent successfully."
      );
    } catch (error) {
      setStatus("error");
      if (controller.signal.aborted) {
        setStatusMessage(
          `The request timed out before delivery could be confirmed. ${CONTACT_FALLBACK}`
        );
      } else if (
        error instanceof TypeError ||
        (error instanceof Error && error.message === "Failed to fetch")
      ) {
        setStatusMessage(
          `We could not connect to the online form. ${CONTACT_FALLBACK}`
        );
      } else {
        setStatusMessage(
          `We could not confirm that your message was sent. ${CONTACT_FALLBACK}`
        );
      }
    } finally {
      submissionPending.current = false;
      window.clearTimeout(timeoutId);
    }
  };

  const inputProps = (field: ContactFieldName) => ({
    id: field,
    name: field,
    value: values[field],
    onChange: (
      event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
    ) => updateField(field, event.currentTarget.value),
    ref: (element: HTMLInputElement | HTMLTextAreaElement | null): void => {
      fieldRefs.current[field] = element ?? undefined;
    },
    "aria-invalid": Boolean(errors[field]),
    "aria-describedby": errors[field] ? `${field}-error` : undefined,
  });

  const fieldError = (field: ContactFieldName) =>
    errors[field] ? (
      <span className="acg-field-error" id={`${field}-error`}>
        {errors[field]}
      </span>
    ) : null;

  return (
    <form className="acg-form" noValidate onSubmit={handleSubmit}>
      {!isConfigured && (
        <p className="acg-form-notice">
          Online form delivery is awaiting setup. Please email{" "}
          <a href="mailto:info@acghumancapital.com">info@acghumancapital.com</a>{" "}
          or call <a href="tel:+63286520211">+632-8652-0211</a>.
        </p>
      )}

      <fieldset className="acg-form-fields" disabled={isLoading}>
        <div className="acg-form-grid">
          <div className="acg-field">
            <label htmlFor="fullName">
              Full Name <span aria-hidden="true">*</span>
            </label>
            <input
              {...inputProps("fullName")}
              autoComplete="name"
              className="acg-input"
              maxLength={120}
              required
              aria-required="true"
              ref={element => {
                fieldRefs.current.fullName = element ?? undefined;
              }}
            />
            {fieldError("fullName")}
          </div>

          <div className="acg-field">
            <label htmlFor="email">
              Email <span aria-hidden="true">*</span>
            </label>
            <input
              {...inputProps("email")}
              autoComplete="email"
              className="acg-input"
              inputMode="email"
              maxLength={254}
              required
              aria-required="true"
              type="email"
              ref={element => {
                fieldRefs.current.email = element ?? undefined;
              }}
            />
            {fieldError("email")}
          </div>

          <div className="acg-field">
            <label htmlFor="phone">
              Phone <span>(optional)</span>
            </label>
            <input
              {...inputProps("phone")}
              autoComplete="tel"
              className="acg-input"
              inputMode="tel"
              maxLength={40}
              type="tel"
              ref={element => {
                fieldRefs.current.phone = element ?? undefined;
              }}
            />
            {fieldError("phone")}
          </div>

          <div className="acg-field">
            <label htmlFor="subject">
              Subject <span aria-hidden="true">*</span>
            </label>
            <input
              {...inputProps("subject")}
              autoComplete="off"
              className="acg-input"
              maxLength={160}
              required
              aria-required="true"
              ref={element => {
                fieldRefs.current.subject = element ?? undefined;
              }}
            />
            {fieldError("subject")}
          </div>

          <div className="acg-field acg-field--full">
            <label htmlFor="message">
              Message <span aria-hidden="true">*</span>
            </label>
            <textarea
              {...inputProps("message")}
              className="acg-input"
              maxLength={5000}
              required
              aria-required="true"
              rows={6}
              ref={element => {
                fieldRefs.current.message = element ?? undefined;
              }}
            />
            {fieldError("message")}
          </div>
        </div>

        <div className="acg-honeypot" aria-hidden="true" hidden>
          <label htmlFor="contact-botcheck">Leave this box unchecked</label>
          <input
            id="contact-botcheck"
            name="botcheck"
            type="checkbox"
            tabIndex={-1}
            checked={botcheck}
            onChange={event => setBotcheck(event.currentTarget.checked)}
          />
        </div>
      </fieldset>

      {statusMessage && (
        <p
          className={`acg-form-status${status === "error" ? " acg-form-status--error" : ""}${status === "success" ? " acg-form-status--success" : ""}`}
          role={status === "error" ? "alert" : "status"}
          aria-live={status === "error" ? "assertive" : "polite"}
        >
          {statusMessage}
        </p>
      )}

      <button
        className="acg-button"
        type="submit"
        disabled={isLoading}
        aria-busy={isLoading}
      >
        {isLoading && <span className="acg-spinner" aria-hidden="true" />}
        {isLoading ? "Sending…" : "Send Message"}
      </button>
    </form>
  );
}
