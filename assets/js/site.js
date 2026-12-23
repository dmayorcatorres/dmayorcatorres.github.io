/* Dagoberto Mayorca — progressive enhancement only. The site is fully usable without JavaScript. */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.remove("no-js");
  doc.classList.add("js");
  var lang = doc.getAttribute("lang") || "es";
  var T = {
    es: { results: "resultados", result: "resultado", copied: "Cita copiada", menu: "Menú", close: "Cerrar" },
    en: { results: "results", result: "result", copied: "Citation copied", menu: "Menu", close: "Close" }
  }[lang.slice(0, 2)] || {};

  /* ---------- Mobile navigation (disclosure pattern) ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("primary-nav");
  if (toggle && nav) {
    var label = toggle.querySelector(".nav-toggle-label");
    var setOpen = function (open) {
      toggle.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("is-open", open);
      if (label) label.textContent = open ? T.close : T.menu;
    };
    toggle.addEventListener("click", function () { setOpen(toggle.getAttribute("aria-expanded") !== "true"); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") { setOpen(false); toggle.focus(); }
    });
    window.matchMedia("(min-width: 1241px)").addEventListener("change", function (m) { if (m.matches) setOpen(false); });
  }

  /* ---------- Publications filter ---------- */
  var list = document.querySelector("[data-publications]");
  if (list) {
    var items = Array.prototype.slice.call(list.querySelectorAll(".pub"));
    var groups = Array.prototype.slice.call(list.querySelectorAll(".year-group"));
    var q = document.getElementById("pub-q");
    var fy = document.getElementById("pub-year");
    var ft = document.getElementById("pub-type");
    var fs = document.getElementById("pub-scope");
    var chips = Array.prototype.slice.call(document.querySelectorAll("[data-topic-chip]"));
    var count = document.getElementById("pub-count");
    var empty = document.getElementById("pub-empty");
    var clear = document.getElementById("pub-clear");
    var topic = "";
    var norm = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); };

    var apply = function (pushState) {
      var needle = norm(q.value.trim());
      var shown = 0;
      items.forEach(function (li) {
        var ok = (!fs.value || li.dataset.group === fs.value) &&
                 (!fy.value || li.dataset.year === fy.value) &&
                 (!ft.value || li.dataset.type === ft.value) &&
                 (!topic || (" " + li.dataset.topics + " ").indexOf(" " + topic + " ") > -1) &&
                 (!needle || norm(li.textContent).indexOf(needle) > -1);
        li.hidden = !ok;
        if (ok) shown++;
      });
      groups.forEach(function (g) { g.hidden = !g.querySelector(".pub:not([hidden])"); });
      count.textContent = shown + " " + (shown === 1 ? T.result : T.results);
      empty.hidden = shown !== 0;
      chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c.dataset.topicChip === topic)); });
      if (pushState && window.history && history.replaceState) {
        var p = new URLSearchParams();
        if (topic) p.set("tema", topic);
        if (fy.value) p.set("anio", fy.value);
        if (ft.value) p.set("tipo", ft.value);
        if (q.value.trim()) p.set("q", q.value.trim());
        if (fs.value !== "sci") p.set("ambito", fs.value || "todo");
        var s = p.toString();
        history.replaceState(null, "", location.pathname + (s ? "?" + s : ""));
      }
    };
    var params = new URLSearchParams(location.search);
    topic = params.get("tema") || params.get("topic") || "";
    if (params.get("anio")) fy.value = params.get("anio");
    if (params.get("tipo")) ft.value = params.get("tipo");
    var amb = params.get("ambito");
    if (amb) fs.value = amb === "todo" ? "" : amb;
    var techTypes = ["patent", "software", "prototype", "technical"];
    if (ft.value && techTypes.indexOf(ft.value) > -1 && fs.value === "sci") fs.value = "tech";
    if (ft.value && techTypes.indexOf(ft.value) === -1 && fs.value === "tech") fs.value = "sci";
    if (params.get("q")) q.value = params.get("q");
    q.addEventListener("input", function () { apply(true); });
    fy.addEventListener("change", function () { apply(true); });
    ft.addEventListener("change", function () {
      if (ft.value) fs.value = ["patent", "software", "prototype", "technical"].indexOf(ft.value) > -1 ? "tech" : "sci";
      apply(true);
    });
    fs.addEventListener("change", function () { if (ft.value) ft.value = ""; apply(true); });
    chips.forEach(function (c) {
      c.addEventListener("click", function () { topic = (topic === c.dataset.topicChip) ? "" : c.dataset.topicChip; apply(true); });
    });
    clear.addEventListener("click", function () { q.value = ""; fy.value = ""; ft.value = ""; fs.value = "sci"; topic = ""; apply(true); q.focus(); });
    document.getElementById("pub-controls").hidden = false;
    apply(false);
  }

  /* ---------- Copy citation ---------- */
  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest(".copy-cite") : null;
    if (!b) return;
    var text = b.getAttribute("data-cite");
    var done = function () {
      var old = b.textContent; b.textContent = T.copied;
      var live = document.getElementById("live"); if (live) live.textContent = T.copied;
      setTimeout(function () { b.textContent = old; }, 2000);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () {});
  });

  /* ---------- Project area filter ---------- */
  var pchips = Array.prototype.slice.call(document.querySelectorAll("[data-area-chip]"));
  if (pchips.length) {
    var projects = Array.prototype.slice.call(document.querySelectorAll(".project"));
    var pcount = document.getElementById("proj-count");
    document.getElementById("project-filter").hidden = false;
    pchips.forEach(function (c) {
      c.addEventListener("click", function () {
        var area = c.dataset.areaChip, n = 0;
        pchips.forEach(function (x) { x.setAttribute("aria-pressed", String(x === c)); });
        projects.forEach(function (p) { var ok = !area || p.dataset.area === area; p.hidden = !ok; if (ok) n++; });
        if (pcount) pcount.textContent = n + " " + (n === 1 ? T.result : T.results);
      });
    });
  }
})();
