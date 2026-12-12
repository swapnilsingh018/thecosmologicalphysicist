/* Periastra Air-Gapped Engineering Workbench — Live Category Filter & Instant Search
 * Zero-dependency client-side filter over all 19 live browser tools & studios.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-wb-directory]");
  if (!root) return;

  var cards = Array.from(root.querySelectorAll("[data-wb-card]"));
  var pills = Array.from(root.querySelectorAll("[data-wb-cat]"));
  var search = root.querySelector("#wb-search");
  var countEl = root.querySelector("#wb-count");
  var emptyEl = root.querySelector("#wb-empty");
  var resetBtn = root.querySelector("#wb-reset");
  var activeCat = "all";

  function apply() {
    var q = (search ? search.value : "").trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (card) {
      var cats = (card.getAttribute("data-wb-cats") || "").split(" ");
      var hay = (card.getAttribute("data-wb-text") || "").toLowerCase();
      var okCat = activeCat === "all" || cats.indexOf(activeCat) !== -1;
      var okQuery = !q || hay.indexOf(q) !== -1;
      var vis = okCat && okQuery;
      card.hidden = !vis;
      if (vis) shown++;
    });
    if (countEl) {
      countEl.textContent = "Showing " + shown + " of " + cards.length + " live float64 tools & studios";
    }
    if (emptyEl) emptyEl.hidden = shown > 0;
  }

  pills.forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeCat = btn.getAttribute("data-wb-cat") || "all";
      pills.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      apply();
    });
  });

  if (search) {
    search.addEventListener("input", apply);
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement !== search && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || "")) {
        e.preventDefault();
        search.focus();
      }
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", function () {
      activeCat = "all";
      if (search) search.value = "";
      pills.forEach(function (b) {
        var on = b.getAttribute("data-wb-cat") === "all";
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      apply();
    });
  }

  apply();
})();
