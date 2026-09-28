(() => {
  "use strict";

  const storageGet = (key) => {
    try { return window.localStorage.getItem(key); } catch (_) { return null; }
  };
  const storageSet = (key, value) => {
    try { window.localStorage.setItem(key, value); } catch (_) { /* file:// puede bloquear storage */ }
  };
  const groups = [...document.querySelectorAll("[data-tab-group]")];
  const groupFor = (name) => groups.find((group) => group.dataset.tabGroup === name);
  const buttonsFor = (group) => group ? [...group.querySelectorAll('[role="tab"][data-tab-target]')] : [];
  const activeButton = (group) => buttonsFor(group).find((button) => button.getAttribute("aria-selected") === "true");
  const storageKey = (group) => `phonetics.active${group.dataset.tabGroup[0].toUpperCase()}${group.dataset.tabGroup.slice(1)}Tab`;

  function activateTab(group, selected) {
    const buttons = buttonsFor(group);
    if (!buttons.includes(selected)) return;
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
    storageSet(storageKey(group), selected.dataset.tabTarget);
  }

  function routeForView() {
    const main = groupFor("main");
    const current = main && activeButton(main);
    const prefix = current && current.dataset.tabRoutePrefix;
    const inner = prefix && groupFor(prefix);
    const innerButtons = buttonsFor(inner);
    const currentInner = activeButton(inner);
    const selected = innerButtons.includes(currentInner) ? currentInner : innerButtons[0];
    return selected && selected.dataset.tabRoute;
  }

  function updateHash() {
    const route = routeForView();
    if (!route) return;
    try { history.replaceState(null, "", `#${route}`); } catch (_) { /* navegación degradada */ }
  }

  function activateRoute(route) {
    const [view, ...parts] = route.split("/");
    const main = groupFor("main");
    const mainTab = buttonsFor(main).find((button) => button.dataset.tabRoutePrefix === view);
    const inner = groupFor(view);
    const innerTab = buttonsFor(inner).find((button) => button.dataset.tabRoute === route);
    if (!mainTab || !innerTab || parts.length !== 1) return false;
    activateTab(main, mainTab);
    activateTab(inner, innerTab);
    return true;
  }

  function activateInitialState() {
    const route = window.location.hash.slice(1);
    for (const group of groups) {
      const buttons = buttonsFor(group);
      const saved = buttons.find((button) => button.dataset.tabTarget === storageGet(storageKey(group)));
      const marked = activeButton(group);
      activateTab(group, saved || marked || buttons[0]);
    }
    if (route) activateRoute(route);
  }

  function setupGroup(group) {
    const buttons = buttonsFor(group);
    group.addEventListener("click", (event) => {
      const button = event.target.closest('[role="tab"][data-tab-target]');
      if (!button || !group.contains(button)) return;
      activateTab(group, button);
      updateHash();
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
        activateTab(group, next);
        updateHash();
      }
    });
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
    activateInitialState();
    for (const group of groups) setupGroup(group);
    window.addEventListener("hashchange", () => activateRoute(window.location.hash.slice(1)));
    setupTheme();
  });
})();
