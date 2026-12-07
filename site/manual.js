(function () {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#menu-mobile");
  if (!toggle || !nav) return;
  toggle.addEventListener("click", () => {
    const open = nav.hasAttribute("hidden");
    nav.toggleAttribute("hidden", !open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
  });
  nav.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => {
    nav.setAttribute("hidden", "");
    toggle.setAttribute("aria-expanded", "false");
  }));
})();
