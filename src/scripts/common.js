(() => {
  "use strict";

  const storageGet = (key) => {
    try { return window.localStorage.getItem(key); } catch (_) { return null; }
  };
  const storageSet = (key, value) => {
    try { window.localStorage.setItem(key, value); } catch (_) { /* file:// puede bloquear storage */ }
  };

  function activateTab(group, panelId, updateHash = true) {
    const buttons = [...group.querySelectorAll('[role="tab"][data-tab-target]')];
    const selected = buttons.find((button) => button.dataset.tabTarget === panelId) || buttons[0];
    if (!selected) return;
    for (const button of buttons) {
      const active = button === selected;
      button.setAttribute("aria-selected", String(active));
      button.tabIndex = active ? 0 : -1;
      const panel = document.getElementById(button.getAttribute("aria-controls"));
      if (panel) {
        panel.hidden = !active;
        panel.classList.toggle("active", active);
      }
    }
    const key = `phonetics.active${group.dataset.tabGroup === "guide" ? "Guide" : "Practice"}Tab`;
    storageSet(key, selected.dataset.tabTarget);
    if (updateHash) {
      try { history.replaceState(null, "", `#${selected.dataset.tabTarget}`); } catch (_) { /* navegación degradada */ }
    }
  }

  function setupTabs() {
    for (const group of document.querySelectorAll("[data-tab-group]")) {
      const buttons = [...group.querySelectorAll('[role="tab"][data-tab-target]')];
      const groupName = group.dataset.tabGroup === "guide" ? "Guide" : "Practice";
      const storageKey = `phonetics.active${groupName}Tab`;
      const hashId = decodeURIComponent(window.location.hash.slice(1));
      const initial = buttons.find((button) => button.dataset.tabTarget === hashId)
        || buttons.find((button) => button.dataset.tabTarget === storageGet(storageKey))
        || buttons.find((button) => button.getAttribute("aria-selected") === "true")
        || buttons[0];
      if (initial) activateTab(group, initial.dataset.tabTarget, false);
      group.addEventListener("click", (event) => {
        const button = event.target.closest('[role="tab"][data-tab-target]');
        if (button && group.contains(button)) activateTab(group, button.dataset.tabTarget);
      });
      group.addEventListener("keydown", (event) => {
        const current = event.target.closest('[role="tab"][data-tab-target]');
        if (!current || !group.contains(current)) return;
        const index = buttons.indexOf(current);
        let next = null;
        if (event.key === "ArrowRight") next = buttons[(index + 1) % buttons.length];
        if (event.key === "ArrowLeft") next = buttons[(index - 1 + buttons.length) % buttons.length];
        if (event.key === "Home") next = buttons[0];
        if (event.key === "End") next = buttons[buttons.length - 1];
        if (next) {
          event.preventDefault();
          next.focus();
          activateTab(group, next.dataset.tabTarget);
        }
      });
    }
  }

  function setupTheme() {
    const root = document.documentElement;
    const button = document.querySelector("[data-theme-toggle]");
    const saved = storageGet("phonetics.theme");
    const initial = saved === "dark" || saved === "light"
      ? saved
      : (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    root.dataset.theme = initial;
    if (!button) return;
    button.setAttribute("aria-pressed", String(initial === "dark"));
    button.addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      button.setAttribute("aria-pressed", String(next === "dark"));
      storageSet("phonetics.theme", next);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    setupTabs();
    setupTheme();
  });
})();
