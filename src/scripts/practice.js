(() => {
  "use strict";
  const get = (key) => { try { return localStorage.getItem(key); } catch (_) { return null; } };
  const set = (key, value) => { try { localStorage.setItem(key, value); } catch (_) { /* storage no disponible */ } };
  const IPA_SCALE_KEY = "phonetics.ipaScale";
  const IPA_LAYOUT_KEY = "phonetics.ipaLayout";
  const IPA_SCALE_MIN = 100;
  const IPA_SCALE_MAX = 200;
  const IPA_SCALE_STEP = 10;

  function normalizeIpaScale(value) {
    const parsed = Number(value);
    if (!Number.isInteger(parsed) || parsed < IPA_SCALE_MIN || parsed > IPA_SCALE_MAX) return IPA_SCALE_MIN;
    return (parsed - IPA_SCALE_MIN) % IPA_SCALE_STEP === 0 ? parsed : IPA_SCALE_MIN;
  }

  function applyIpaScale(scale) {
    const root = document.documentElement;
    root.style.setProperty("--ipa-font-scale", String(scale / 100));
    const output = document.querySelector("[data-ipa-font-scale-output]");
    if (output) output.value = `${scale}%`;
  }

  function applyIpaLayout(layout) {
    document.body.classList.toggle("ipa-lines-mode", layout === "paired");
  }

  function setupWordPreviews() {
    const preview = document.getElementById("ipa-word-preview");
    const controls = document.querySelector(".controls[data-preview-definitions]");
    if (!preview || !controls) return;
    let definitions;
    try { definitions = JSON.parse(controls.dataset.previewDefinitions); } catch (_) { return; }
    let active = null;
    let closeTimer;

    function close() {
      clearTimeout(closeTimer);
      if (active) active.removeAttribute("aria-describedby");
      active = null;
      preview.hidden = true;
    }

    function position() {
      if (!active || preview.hidden) return;
      if (!active.getClientRects().length) { close(); return; }
      const rect = active.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > window.innerHeight) { close(); return; }
      const width = preview.getBoundingClientRect().width;
      const height = preview.getBoundingClientRect().height;
      preview.style.left = `${Math.max(12, Math.min(rect.left, window.innerWidth - width - 12))}px`;
      preview.style.top = `${rect.bottom + height + 8 < window.innerHeight ? rect.bottom + 8 : Math.max(8, rect.top - height - 8)}px`;
    }

    function show(word) {
      if (!word || !word.closest(".tab-panel:not([hidden]) .reading-section")) return;
      clearTimeout(closeTimer);
      if (active) active.removeAttribute("aria-describedby");
      active = word;
      preview.replaceChildren();
      const heading = document.createElement("strong");
      const spelling = document.createElement("span");
      spelling.lang = "en-US";
      spelling.textContent = word.dataset.previewWord;
      const transcription = document.createElement("span");
      transcription.className = "preview-ipa";
      transcription.textContent = `[${word.dataset.previewIpa}]`;
      heading.append(spelling, " · ", transcription);
      preview.append(heading);
      const effects = word.dataset.previewEffects.split(" ").filter(Boolean);
      if (effects.length) {
        const list = document.createElement("ul");
        for (const key of effects) {
          const definition = definitions[key];
          if (!definition) continue;
          const item = document.createElement("li");
          const label = document.createElement("b");
          label.textContent = definition.label;
          const explanation = document.createElement("small");
          explanation.textContent = definition.explanation;
          item.append(label, explanation);
          list.append(item);
        }
        preview.append(list);
      } else {
        const note = document.createElement("small");
        note.textContent = "Sin fenómenos marcados para esta palabra.";
        preview.append(note);
      }
      preview.hidden = false;
      word.setAttribute("aria-describedby", preview.id);
      position();
    }

    document.addEventListener("pointerover", (event) => {
      if (event.pointerType === "mouse") show(event.target.closest(".read-block [data-preview-word]"));
    });
    document.addEventListener("pointerout", (event) => {
      if (event.pointerType !== "mouse" || !active || !active.contains(event.target)) return;
      if (active.contains(event.relatedTarget) || preview.contains(event.relatedTarget)) return;
      if (document.activeElement !== active) closeTimer = setTimeout(close, 180);
    });
    preview.addEventListener("pointerenter", () => clearTimeout(closeTimer));
    preview.addEventListener("pointerleave", (event) => {
      if (active && !active.contains(event.relatedTarget) && document.activeElement !== active) close();
    });
    document.addEventListener("focusin", (event) => {
      const word = event.target.closest(".read-block [data-preview-word]");
      if (word) show(word);
    });
    document.addEventListener("focusout", (event) => {
      if (event.target === active && !active.contains(event.relatedTarget)) close();
    });
    document.addEventListener("click", (event) => {
      const word = event.target.closest(".read-block [data-preview-word]");
      if (word) show(word);
      else if (!preview.contains(event.target)) close();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") close();
      if (event.target.closest('[role="tab"]')) close();
      if ((event.key === "Enter" || event.key === " ") && event.target.matches(".read-block [data-preview-word]")) {
        event.preventDefault();
        show(event.target);
      }
    });
    document.addEventListener("change", (event) => {
      if (event.target.matches("[data-ipa-layout], [data-show-ipa]")) close();
    });
    window.addEventListener("scroll", position, { passive: true });
    window.addEventListener("resize", position);
    window.addEventListener("hashchange", close);
  }

  document.addEventListener("DOMContentLoaded", () => {
    setupWordPreviews();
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

    const ipaScale = document.querySelector("[data-ipa-font-scale]");
    if (ipaScale) {
      const saved = get(IPA_SCALE_KEY);
      const initial = normalizeIpaScale(saved ?? ipaScale.value);
      ipaScale.value = String(initial);
      applyIpaScale(initial);
      ipaScale.addEventListener("input", () => {
        const scale = normalizeIpaScale(ipaScale.value);
        ipaScale.value = String(scale);
        applyIpaScale(scale);
        set(IPA_SCALE_KEY, String(scale));
      });
    }

    const layoutControls = [...document.querySelectorAll("[data-ipa-layout]")];
    if (layoutControls.length) {
      const saved = get(IPA_LAYOUT_KEY);
      const initial = saved === "interlinear" ? "interlinear" : "paired";
      for (const control of layoutControls) {
        control.checked = control.value === initial;
        control.addEventListener("change", () => {
          if (!control.checked) return;
          applyIpaLayout(control.value);
          set(IPA_LAYOUT_KEY, control.value);
        });
      }
      applyIpaLayout(initial);
    }
  });
})();
