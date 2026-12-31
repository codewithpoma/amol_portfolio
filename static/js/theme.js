// Loaded in <head> without defer, so that the saved theme applies before the first paint.
(function () {
  "use strict";
  const root = document.documentElement;
  root.classList.add("js");
  try {
    const saved = localStorage.getItem("theme");
    if (saved === "light" || saved === "dark") root.dataset.theme = saved;
  } catch (error) {
    // Storage can be blocked. The system theme applies then.
  }
})();
