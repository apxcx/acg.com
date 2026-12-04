/** Progressive enhancements for the static profile pages. Original Home controls keep their owners. */
const currentPath = window.location.pathname.replace(/index\.html$/, "").replace(/\/$/, "") || "/";

document.querySelectorAll<HTMLAnchorElement>("[data-acg-navigation] a[href]").forEach(anchor => {
  const target = new URL(anchor.href, window.location.origin);
  const targetPath = target.pathname.replace(/\/$/, "") || "/";
  if (targetPath === currentPath && !target.hash) anchor.setAttribute("aria-current", "page");
});

document.querySelectorAll<HTMLElement>("[data-nav-path]").forEach(item => {
  const path = item.dataset.navPath?.replace(/\/$/, "") || "/";
  if (path === currentPath || (path !== "/" && currentPath.startsWith(path + "/")) || (path === "/about" && currentPath === "/team")) {
    item.classList.add("breakdance-menu-item--active");
  }
});

document.querySelectorAll<HTMLButtonElement>(".acg-accordion-toggle").forEach(toggle => {
  const panel = document.getElementById(toggle.getAttribute("aria-controls") || "");
  if (!panel) return;
  toggle.addEventListener("click", () => {
    const expanded = toggle.getAttribute("aria-expanded") !== "true";
    toggle.setAttribute("aria-expanded", String(expanded));
    panel.classList.toggle("is-open", expanded);
    panel.inert = !expanded;
  });
});
