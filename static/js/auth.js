(function () {
  function extractDialCode(label) {
    const match = /\((\+\d+)\)\s*$/.exec(label || "");
    return match ? match[1] : "";
  }

  function updateDialBadge(select, badge) {
    if (!select || !badge) return;
    const option = select.options[select.selectedIndex];
    badge.textContent = extractDialCode(option ? option.text : "") || "—";
  }

  function initCountryPicker() {
    const select = document.getElementById("id_country");
    const filter = document.getElementById("id_country_filter");
    const badge = document.getElementById("dial-code-badge");
    const national = document.getElementById("id_national_number");
    if (!select) return;

    // Cache original options for filtering
    const allOptions = Array.from(select.options).map((opt) => ({
      value: opt.value,
      text: opt.text,
      selected: opt.selected,
    }));

    updateDialBadge(select, badge);
    select.addEventListener("change", () => updateDialBadge(select, badge));

    if (filter) {
      filter.addEventListener("input", () => {
        const query = filter.value.trim().toLowerCase();
        const current = select.value;
        select.innerHTML = "";

        allOptions.forEach((item) => {
          if (!item.value && query) return;
          if (query && !item.text.toLowerCase().includes(query)) return;
          const opt = document.createElement("option");
          opt.value = item.value;
          opt.textContent = item.text;
          select.appendChild(opt);
        });

        if ([...select.options].some((o) => o.value === current)) {
          select.value = current;
        } else if (select.options.length) {
          select.selectedIndex = 0;
        }
        updateDialBadge(select, badge);
      });
    }

    if (national) {
      national.addEventListener("input", () => {
        national.value = national.value.replace(/[^\d\s-]/g, "");
      });
      national.focus();
    }
  }

  function initOtpInput() {
    const codeInput = document.querySelector("#id_code");
    if (!codeInput) return;
    codeInput.focus();
    codeInput.addEventListener("input", () => {
      codeInput.value = codeInput.value.replace(/\D/g, "").slice(0, 5);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initCountryPicker();
    initOtpInput();
  });
})();
