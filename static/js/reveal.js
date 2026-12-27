(function () {
  "use strict";

  var root = document.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var revealGroups = [
    { selector: ".ines-hero .ines-eyebrow, .ines-hero h1, .ines-hero-copy", type: "left", step: 110 },
    { selector: ".page-hero > *, .member-page-hero > *, .members-category-title > *, .category-hero-title > *, .about-hero-title > *", type: "left", step: 90 },
    { selector: ".ines-section-label, .ines-section-head, .ines-panel-head, .member-section-heading, .member-degree-head, .professor-section-head, .members-category-tabs, .about-hero-tabs, .about-section-head", type: "fade", step: 0 },
    { selector: ".ines-intro-content, .ines-resource-column, .section-local-nav, .member-filter-section", type: "fade", step: 90 },
    { selector: ".ines-research-item, .ines-project-card, .ines-news-item, .ines-paper-item", type: "up", step: 80 },
    { selector: ".section-block .surface-card, .publication-row, .member-profile-card, .member-directory-row, .professor-summary, .about-feature, .about-topic, .about-facility-grid article, .contact-panel, .project-detail-main, .project-facts, .project-media-grid figure", type: "scale", step: 70 },
    { selector: ".project-detail-intro, .project-media-section .project-detail-section-head", type: "up", step: 70 },
    { selector: ".professor-detail-row", type: "up", step: 70 }
  ];

  var registered = new Set();

  function syncMemberTab() {
    var tabs = document.querySelectorAll(".members-category-tabs [data-member-tab]");
    if (!tabs.length) return;

    var params = new URLSearchParams(window.location.search);
    var path = window.location.pathname;
    var current = params.get("section") || (path === "/members/" || path.indexOf("/advisors/") !== -1
      ? "professor"
      : (path.indexOf("/members/alumni/") !== -1 ? "alumni" : "students"));

    tabs.forEach(function (tab) {
      var active = tab.dataset.memberTab === current;
      tab.classList.toggle("is-current", active);
      if (active) {
        tab.setAttribute("aria-current", "page");
      } else tab.removeAttribute("aria-current");
    });
  }

  syncMemberTab();

  function syncAboutTab() {
    var tabs = document.querySelectorAll(".about-hero-tabs [data-about-tab]");
    if (!tabs.length) return;
    var current = window.location.hash.slice(1) || "laboratory";
    tabs.forEach(function (tab) {
      var active = tab.dataset.aboutTab === current;
      tab.classList.toggle("is-current", active);
      if (active) tab.setAttribute("aria-current", "location");
      else tab.removeAttribute("aria-current");
    });
  }

  syncAboutTab();
  window.addEventListener("hashchange", syncAboutTab);

  window.addEventListener("load", function () {
    var targetId = window.location.hash.slice(1);
    var supportedAnchors = ["students", "alumni", "laboratory"];
    if (supportedAnchors.indexOf(targetId) === -1) return;
    var target = document.getElementById(targetId);
    if (target) {
      window.setTimeout(function () {
        target.scrollIntoView({ block: "start" });
      }, 150);
    }
  });

  revealGroups.forEach(function (group) {
    document.querySelectorAll(group.selector).forEach(function (element, index) {
      if (registered.has(element) || element.classList.contains("publication-year-group")) return;
      registered.add(element);
      element.classList.add("scroll-reveal");
      element.dataset.reveal = group.type;
      element.style.setProperty("--reveal-delay", Math.min(index % 6, 5) * group.step + "ms");
    });
  });

  if (!registered.size) return;
  root.classList.add("reveal-ready");

  if (reduceMotion || window.matchMedia("(max-width: 767px)").matches || !("IntersectionObserver" in window)) {
    registered.forEach(function (element) { element.classList.add("is-visible"); });
    return;
  }

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-visible");
      observer.unobserve(entry.target);
    });
  }, {
    root: null,
    rootMargin: "0px 0px 24px 0px",
    threshold: 0.01
  });

  registered.forEach(function (element) { observer.observe(element); });
}());
