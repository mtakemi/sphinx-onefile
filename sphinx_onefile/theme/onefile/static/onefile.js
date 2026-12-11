/* sphinx-onefile: optional enhancements (nothing happens where JS does not run)
 *  - Filter the sidebar TOC
 *  - Highlight the heading being read in the TOC
 *  - Collapse the TOC initially on narrow screens
 */
(function () {
  "use strict";
  var toc = document.querySelector(".of-toc");
  if (!toc) return;

  // On wide screens the toggle (summary) is hidden by CSS, so always reopen when the width grows again
  // (otherwise, loading narrow and then widening would leave the TOC closed with no way to open it)
  if (window.matchMedia) {
    var narrow = window.matchMedia("(max-width: 960px)");
    var sync = function () { toc.open = !narrow.matches; };
    sync();
    if (narrow.addEventListener) narrow.addEventListener("change", sync);
    else if (narrow.addListener) narrow.addListener(sync);
  }

  // ---- TOC filter ----
  var input = toc.querySelector(".of-filter");
  var items = Array.prototype.slice.call(toc.querySelectorAll("li"));
  if (input) {
    input.hidden = false;
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase();
      items.forEach(function (li) {
        li.style.display = !q || li.textContent.toLowerCase().indexOf(q) >= 0 ? "" : "none";
      });
    });
  }

  // ---- Highlight the current position ----
  var pairs = [];
  Array.prototype.forEach.call(toc.querySelectorAll("a[href^='#']"), function (a) {
    var id = a.getAttribute("href").slice(1);
    try { id = decodeURIComponent(id); } catch (e) { /* use as is if it contains an invalid % */ }
    var el = id && document.getElementById(id);
    if (el) pairs.push([el, a]);
  });
  if (!pairs.length) return;

  var current = null;
  function update() {
    var best = null;
    var limit = window.innerHeight * 0.25;
    for (var i = 0; i < pairs.length; i++) {
      var top = pairs[i][0].getBoundingClientRect().top;
      if (top <= limit && (!best || top >= best.top)) best = { top: top, a: pairs[i][1] };
    }
    var a = best ? best.a : pairs[0][1];
    if (a === current) return;
    if (current) current.classList.remove("of-active");
    a.classList.add("of-active");
    current = a;
    var side = document.querySelector(".of-sidebar");
    if (side && side.scrollHeight > side.clientHeight) {
      var r = a.getBoundingClientRect(), s = side.getBoundingClientRect();
      if (r.top < s.top + 40 || r.bottom > s.bottom - 40) {
        side.scrollTop += r.top - s.top - side.clientHeight / 3;
      }
    }
  }
  var ticking = false;
  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () { ticking = false; update(); });
  }, { passive: true });
  update();
})();
