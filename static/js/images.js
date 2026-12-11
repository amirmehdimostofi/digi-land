(function () {
  const FALLBACK = "/static/img/product-fallback.svg";

  function applyFallback(img) {
    if (img.dataset.fallbackApplied === "1") return;
    img.dataset.fallbackApplied = "1";
    img.src = FALLBACK;
  }

  document.addEventListener(
    "error",
    (event) => {
      const target = event.target;
      if (target && target.tagName === "IMG") {
        applyFallback(target);
      }
    },
    true
  );
})();
