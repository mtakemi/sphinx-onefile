/* sphinx-onefile: helpers for click-to-zoom (without JS, zoom.css opens/closes via :checked alone)
 *  - Esc closes. The page does not scroll while a figure is open
 *  - Wheel / pinch to zoom, drag to pan, double-click toggles between 1x and 2.5x
 *  - Clicking the figure itself does not close it (to tell it from dragging). Click the background or x
 */
(function () {
  "use strict";
  var boxes = document.querySelectorAll(".of-zoom");
  if (!boxes.length) return;

  var MIN = 1, MAX = 12;
  var HINT = "__OF_ZOOM_HINT__";  // replaced with the translated text by zoom.py
  var cur = null;          // the open .of-zoom
  var img = null;
  var s = 1, tx = 0, ty = 0;
  var hint = null;

  function apply() {
    img.style.transform = s === 1 && !tx && !ty ? "" : "translate(" + tx + "px," + ty + "px) scale(" + s + ")";
    cur.classList.toggle("of-zoom-scaled", s > 1);
  }

  // Set the scale to next, centred on client coordinates (cx, cy) (transform-origin: 0 0)
  function zoomAt(next, cx, cy) {
    next = Math.min(MAX, Math.max(MIN, next));
    var r = img.getBoundingClientRect();
    var bx = r.left - tx, by = r.top - ty;  // top-left before the transform
    var lx = (cx - bx - tx) / s, ly = (cy - by - ty) / s;
    tx = cx - bx - lx * next;
    ty = cy - by - ly * next;
    s = next;
    if (s === 1) { tx = 0; ty = 0; }
    apply();
  }

  function onOpen(box) {
    if (cur && cur !== box) {
      cur.querySelector(".of-zoom-toggle").checked = false;
      onClose(cur);
    }
    cur = box;
    img = box.querySelector(".of-zoom-open img");
    s = 1; tx = 0; ty = 0;
    box.classList.add("of-zoom-on");
    document.documentElement.classList.add("of-zoom-lock");
    hint = document.createElement("span");
    hint.className = "of-zoom-hint";
    hint.textContent = HINT;
    box.appendChild(hint);
  }

  function onClose(box) {
    if (cur !== box) return;
    if (hint && hint.parentNode) hint.parentNode.removeChild(hint);
    if (img) img.style.transform = "";
    box.classList.remove("of-zoom-on", "of-zoom-scaled", "of-zoom-dragging");
    document.documentElement.classList.remove("of-zoom-lock");
    cur = null; img = null; hint = null;
  }

  Array.prototype.forEach.call(boxes, function (box) {
    var toggle = box.querySelector(".of-zoom-toggle");
    var opener = box.querySelector(".of-zoom-open");
    if (!toggle || !opener) return;

    toggle.addEventListener("change", function () {
      if (toggle.checked) onOpen(box); else onClose(box);
    });

    // While open, clicking the figure itself does not close it (background / x close it via the label's default action)
    opener.addEventListener("click", function (e) {
      if (toggle.checked && e.target.tagName === "IMG") e.preventDefault();
    });

    box.addEventListener("wheel", function (e) {
      if (cur !== box) return;
      e.preventDefault();
      zoomAt(s * Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0015)), e.clientX, e.clientY);
    }, { passive: false });

    box.addEventListener("dblclick", function (e) {
      if (cur !== box || e.target !== img) return;
      e.preventDefault();
      zoomAt(s > 1 ? 1 : 2.5, e.clientX, e.clientY);
    });

    // Drag to pan / two-finger pinch to zoom
    var pts = {}, lastDist = 0;
    box.addEventListener("pointerdown", function (e) {
      if (cur !== box || e.target !== img) return;
      e.preventDefault();  // stop the browser's default image drag (copy)
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      box.setPointerCapture(e.pointerId);
      box.classList.add("of-zoom-dragging");
    });
    box.addEventListener("pointermove", function (e) {
      var p = pts[e.pointerId];
      if (!p || cur !== box) return;
      var ids = Object.keys(pts);
      if (ids.length === 2) {
        var a = pts[ids[0]], b = pts[ids[1]];
        p.x = e.clientX; p.y = e.clientY;
        var d = Math.hypot(a.x - b.x, a.y - b.y);
        if (lastDist) zoomAt(s * d / lastDist, (a.x + b.x) / 2, (a.y + b.y) / 2);
        lastDist = d;
      } else if (s > 1) {
        tx += e.clientX - p.x; ty += e.clientY - p.y;
        p.x = e.clientX; p.y = e.clientY;
        apply();
      }
    });
    function up(e) {
      delete pts[e.pointerId];
      lastDist = 0;
      if (!Object.keys(pts).length) box.classList.remove("of-zoom-dragging");
    }
    box.addEventListener("pointerup", up);
    box.addEventListener("pointercancel", up);

    // Sync when the checked state is restored by back/forward navigation
    if (toggle.checked) onOpen(box);
  });

  document.addEventListener("keydown", function (e) {
    if (cur && (e.key === "Escape" || e.key === "Esc")) {
      var box = cur;
      box.querySelector(".of-zoom-toggle").checked = false;
      onClose(box);
    }
  });
})();
