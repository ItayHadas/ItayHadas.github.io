const ninjaKeys = document.querySelector("ninja-keys");
let searchLoadPromise = null;

function syncSearchTheme() {
  if (!ninjaKeys) return;
  const theme = typeof determineComputedTheme === "function" ? determineComputedTheme() : document.documentElement.getAttribute("data-theme");
  ninjaKeys.classList.toggle("dark", theme === "dark");
}

function loadSearchAssets() {
  if (searchLoadPromise) return searchLoadPromise;
  if (!ninjaKeys) return Promise.resolve();

  const moduleSrc = ninjaKeys.getAttribute("data-module-src");
  const dataSrc = ninjaKeys.getAttribute("data-search-src");

  const loadScript = (src) =>
    new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.onload = resolve;
      s.onerror = reject;
      document.body.appendChild(s);
    });

  searchLoadPromise = Promise.all([
    moduleSrc ? import(moduleSrc).then(() => customElements.whenDefined("ninja-keys")) : Promise.resolve(),
    dataSrc ? loadScript(dataSrc) : Promise.resolve(),
  ]).then(() => {
    syncSearchTheme();
  });

  return searchLoadPromise;
}

const openSearchModal = () => {
  if (typeof $ !== "undefined") {
    const $navbarNav = $("#navbarNav");
    if ($navbarNav.hasClass("show")) {
      $navbarNav.collapse("hide");
    }
  }
  loadSearchAssets().then(() => {
    if (ninjaKeys && typeof ninjaKeys.open === "function") {
      ninjaKeys.open();
    }
  });
};

window.openSearchModal = openSearchModal;

// Intercept Cmd+K / Ctrl+K before ninja-keys is loaded so keyboard shortcut always works
document.addEventListener("keydown", (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    if (!searchLoadPromise) {
      event.preventDefault();
      openSearchModal();
    }
  }
});

syncSearchTheme();
