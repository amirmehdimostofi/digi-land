(function () {
  function initGallery(root) {
    const main = root.querySelector("[data-gallery-main]");
    const thumbs = root.querySelectorAll("[data-gallery-thumb]");
    if (!main || !thumbs.length) return;

    thumbs.forEach((thumb) => {
      thumb.addEventListener("click", () => {
        const src = thumb.getAttribute("data-src");
        const alt = thumb.getAttribute("data-alt") || "";
        if (!src) return;
        main.src = src;
        main.alt = alt;
        thumbs.forEach((t) => t.classList.remove("ring-2", "ring-sky-500"));
        thumb.classList.add("ring-2", "ring-sky-500");
      });
    });

    const prev = root.querySelector("[data-gallery-prev]");
    const next = root.querySelector("[data-gallery-next]");
    const sources = Array.from(thumbs).map((t) => ({
      src: t.getAttribute("data-src"),
      alt: t.getAttribute("data-alt") || "",
      el: t,
    }));

    function currentIndex() {
      return sources.findIndex((s) => s.src === main.getAttribute("src"));
    }

    function go(delta) {
      if (!sources.length) return;
      let idx = currentIndex();
      if (idx < 0) idx = 0;
      idx = (idx + delta + sources.length) % sources.length;
      sources[idx].el.click();
    }

    if (prev) prev.addEventListener("click", () => go(-1));
    if (next) next.addEventListener("click", () => go(1));
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-product-gallery]").forEach(initGallery);
  });
})();
