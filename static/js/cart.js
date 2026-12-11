/**
 * AJAX add-to-cart handler — updates cart badge & fires DigiToast without reloading or jumping scroll.
 */
(function () {
  function updateCartBadge(count) {
    const badge = document.querySelector("[data-cart-badge]");
    if (!badge) return;
    badge.textContent = String(count);
    if (count > 0) {
      badge.classList.remove("hidden");
      badge.classList.add("inline-flex");
    } else {
      badge.classList.add("hidden");
      badge.classList.remove("inline-flex");
    }
  }

  document.addEventListener("submit", async (event) => {
    const form = event.target.closest("[data-add-to-cart-form]");
    if (!form) return;

    event.preventDefault();
    const submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) submitBtn.disabled = true;

    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          Accept: "application/json",
        },
        credentials: "same-origin",
      });

      if (!response.ok) {
        throw new Error("Request failed");
      }

      const data = await response.json();
      if (typeof data.cart_count === "number") {
        updateCartBadge(data.cart_count);
      }
      if (data.message && window.DigiToast) {
        window.DigiToast.success(data.message);
      }
    } catch (_err) {
      // Graceful fallback to normal form submission if AJAX fails
      form.submit();
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });
})();
