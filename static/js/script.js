// Enhancements only: every page can be read and used without this file.
(function () {
  "use strict";
  const root = document.documentElement;

  // Theme
  document.querySelector(".theme-toggle").addEventListener("click", () => {
    const current =
      root.dataset.theme ||
      (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = current === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try {
      localStorage.setItem("theme", next);
    } catch (error) {
      // The choice then lasts until the page is left.
    }
  });

  // Mobile menu
  const menuToggle = document.querySelector(".menu-toggle");
  const nav = document.getElementById("site-nav");

  function setMenu(open) {
    menuToggle.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("is-open", open);
  }

  menuToggle.addEventListener("click", () => {
    setMenu(menuToggle.getAttribute("aria-expanded") !== "true");
  });
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setMenu(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav.classList.contains("is-open")) {
      setMenu(false);
      menuToggle.focus();
    }
  });
  document.addEventListener("click", (event) => {
    if (!event.target.closest(".site-header")) setMenu(false);
  });

  // Current section in the navigation
  const navLinks = new Map(
    Array.from(nav.querySelectorAll("[data-section]"), (link) => [
      link.dataset.section,
      link,
    ])
  );
  const sectionObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        navLinks.forEach((link) => link.removeAttribute("aria-current"));
        const link = navLinks.get(entry.target.id);
        if (link) link.setAttribute("aria-current", "true");
      });
    },
    // A section is current while it crosses a line 40% down the window.
    { rootMargin: "-40% 0px -60% 0px" }
  );
  document
    .querySelectorAll("main > section[id]")
    .forEach((section) => sectionObserver.observe(section));

  // Reading progress and back to top
  const progressBar = document.querySelector(".progress-bar");
  const backToTop = document.querySelector(".back-to-top");
  let scheduled = false;

  function updateScroll() {
    scheduled = false;
    const range = root.scrollHeight - innerHeight;
    progressBar.style.transform = `scaleX(${range > 0 ? scrollY / range : 0})`;
    backToTop.classList.toggle("is-visible", scrollY > 600);
  }
  addEventListener(
    "scroll",
    () => {
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(updateScroll);
    },
    { passive: true }
  );
  updateScroll();

  // Project filter
  const filters = document.querySelector(".filters");
  if (filters) {
    filters.hidden = false;
    filters.addEventListener("click", (event) => {
      const chosen = event.target.closest("button");
      if (!chosen) return;
      filters.querySelectorAll("button").forEach((button) => {
        button.setAttribute("aria-pressed", String(button === chosen));
      });
      document.querySelectorAll(".project-group").forEach((group) => {
        const projects = Array.from(group.querySelectorAll("[data-category]"));
        projects.forEach((project) => {
          project.hidden = !["all", project.dataset.category].includes(
            chosen.dataset.filter
          );
        });
        group.hidden = projects.every((project) => project.hidden);
      });
    });
  }

  // Copy email address
  const copyButton = document.querySelector(".copy-email");
  if (copyButton && navigator.clipboard) {
    const feedback = document.querySelector(".copy-feedback");
    copyButton.hidden = false;
    copyButton.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(copyButton.dataset.email);
        feedback.textContent = "Copied";
      } catch (error) {
        feedback.textContent = "Could not copy";
      }
      setTimeout(() => (feedback.textContent = ""), 2000);
    });
  }

  // Contact form: prevent sending the same message twice
  const form = document.getElementById("contact-form");
  if (form) {
    const button = form.querySelector("[type=submit]");
    const label = button.textContent;
    form.addEventListener("submit", () => {
      button.disabled = true;
      button.textContent = "Sending…";
    });
    // Restore the button when the page returns from the back/forward cache.
    addEventListener("pageshow", () => {
      button.disabled = false;
      button.textContent = label;
    });
  }
})();
