(() => {
  "use strict";
  const get = (key) => { try { return localStorage.getItem(key); } catch (_) { return null; } };
  const set = (key, value) => { try { localStorage.setItem(key, value); } catch (_) { /* storage no disponible */ } };

  document.addEventListener("DOMContentLoaded", () => {
    const ipa = document.querySelector("[data-show-ipa]");
    const stress = document.querySelector("[data-show-stress]");
    if (ipa) {
      const saved = get("phonetics.showIpa");
      ipa.checked = saved !== "false";
      document.body.classList.toggle("hide-ipa", !ipa.checked);
      ipa.addEventListener("change", () => {
        document.body.classList.toggle("hide-ipa", !ipa.checked);
        set("phonetics.showIpa", String(ipa.checked));
      });
    }
    if (stress) {
      const saved = get("phonetics.showStress");
      stress.checked = saved !== "false";
      document.body.classList.toggle("no-stress", !stress.checked);
      stress.addEventListener("change", () => {
        document.body.classList.toggle("no-stress", !stress.checked);
        set("phonetics.showStress", String(stress.checked));
      });
    }
  });
})();
