import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import ContactForm from "./components/ContactForm";

const mount = document.getElementById("acg-contact-form");

if (mount) {
  createRoot(mount).render(
    <StrictMode>
      <ContactForm />
    </StrictMode>
  );
}
