(function () {
  function initProductTabs(root) {
    const buttons = root.querySelectorAll("[data-tab-btn]");
    const panels = root.querySelectorAll("[data-tab-panel]");
    if (!buttons.length || !panels.length) return;

    const activeClasses = [
      "bg-gradient-to-r",
      "from-sky-600",
      "to-cyan-600",
      "text-white",
    ];
    const inactiveClasses = ["text-slate-600", "hover:text-sky-700"];

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-tab-btn");

        buttons.forEach((b) => {
          const isCurrent = b === btn;
          b.setAttribute("aria-selected", isCurrent ? "true" : "false");
          if (isCurrent) {
            b.classList.remove(...inactiveClasses);
            b.classList.add(...activeClasses);
          } else {
            b.classList.remove(...activeClasses);
            b.classList.add(...inactiveClasses);
          }
        });

        panels.forEach((panel) => {
          const match = panel.getAttribute("data-tab-panel") === target;
          if (match) {
            panel.classList.remove("hidden");
            panel.classList.add("grid");
          } else {
            panel.classList.add("hidden");
            panel.classList.remove("grid");
          }
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-product-tabs]").forEach(initProductTabs);
  });
})();
