/*
 * Scroll reading-position indicator.
 * Uses passive scroll listeners + requestAnimationFrame to avoid scroll jank
 * and avoids mutating body padding-top after load (preventing CLS).
 */
(function () {
  const progressBar = document.getElementById("progress");
  if (!progressBar) return;

  let maxScroll = 0;
  let ticking = false;

  function updateMetrics() {
    const navbar = document.getElementById("navbar");
    if (navbar) {
      progressBar.style.top = navbar.offsetHeight + "px";
    }
    maxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    progressBar.max = maxScroll || 1;
    progressBar.value = Math.min(window.scrollY, maxScroll);
  }

  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () {
      progressBar.value = Math.min(window.scrollY, maxScroll);
      ticking = false;
    });
  }

  function init() {
    updateMetrics();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", updateMetrics, { passive: true });
    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(updateMetrics).observe(document.documentElement);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
