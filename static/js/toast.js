/**
 * Digi Land toast helper (SweetAlert2).
 * Usage anywhere:
 *   DigiToast.success("Added to cart")
 *   DigiToast.error("Something went wrong")
 *   DigiToast.fromDjangoMessages()
 */
(function (window) {
  const Toast = Swal.mixin({
    toast: true,
    position: document.documentElement.dir === "rtl" ? "top-start" : "top-end",
    showConfirmButton: false,
    timer: 3200,
    timerProgressBar: true,
    didOpen: (toast) => {
      toast.addEventListener("mouseenter", Swal.stopTimer);
      toast.addEventListener("mouseleave", Swal.resumeTimer);
    },
  });

  const levelMap = {
    debug: "info",
    info: "info",
    success: "success",
    warning: "warning",
    error: "error",
  };

  window.DigiToast = {
    show(icon, title) {
      return Toast.fire({ icon, title });
    },
    success(title) {
      return this.show("success", title);
    },
    error(title) {
      return this.show("error", title);
    },
    warning(title) {
      return this.show("warning", title);
    },
    info(title) {
      return this.show("info", title);
    },
    fromDjangoMessages() {
      const nodes = document.querySelectorAll("[data-django-message]");
      nodes.forEach((node) => {
        const level = levelMap[node.dataset.level] || "info";
        const text = node.textContent.trim();
        if (text) {
          this.show(level, text);
        }
      });
    },
  };

  document.addEventListener("DOMContentLoaded", () => {
    window.DigiToast.fromDjangoMessages();
  });
})(window);
