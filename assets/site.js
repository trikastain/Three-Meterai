/* Situs GitHub Pages — pencarian, tema, dan navigasi samping.
   Dimuat sebagai berkas terpisah (bukan inline) supaya bisa di-cache. */
(function () {
  "use strict";

  var navLinks = Array.prototype.slice.call(document.querySelectorAll(".nav-group a"));
  var groups = Array.prototype.slice.call(document.querySelectorAll(".nav-group"));
  var searchInput = document.getElementById("search");
  var searchHint = document.querySelector(".search-hint");
  var navEmpty = document.getElementById("nav-empty");
  var btnMenu = document.getElementById("btn-menu");
  var btnTheme = document.getElementById("btn-theme");

  var hintDefault = searchHint ? searchHint.innerHTML : "";
  var query = "";
  var haystack = null;

  /* ---------- tema ------------------------------------------------------- */

  function setTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("tm-theme", theme);
    } catch (e) {
      /* diabaikan */
    }
  }

  try {
    var saved = localStorage.getItem("tm-theme");
    if (saved) setTheme(saved);
    else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)
      setTheme("dark");
  } catch (e) {
    /* diabaikan */
  }

  if (btnTheme) {
    btnTheme.addEventListener("click", function () {
      var now = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      setTheme(now);
    });
  }

  /* ---------- navigasi samping ------------------------------------------- */

  function closeNav() {
    document.body.classList.remove("nav-open");
    if (btnMenu) btnMenu.setAttribute("aria-expanded", "false");
  }

  if (btnMenu) {
    btnMenu.addEventListener("click", function () {
      var open = document.body.classList.toggle("nav-open");
      btnMenu.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  document.addEventListener("click", function (ev) {
    if (
      document.body.classList.contains("nav-open") &&
      !ev.target.closest(".sidebar") &&
      !ev.target.closest("#btn-menu")
    ) {
      closeNav();
    }
  });

  /* ---------- sorotan pencarian ------------------------------------------ */

  function clearMarks(root) {
    var marks = root.querySelectorAll("mark.hit");
    for (var i = 0; i < marks.length; i++) {
      var m = marks[i];
      var parent = m.parentNode;
      if (parent) {
        parent.replaceChild(document.createTextNode(m.textContent), m);
        parent.normalize();
      }
    }
  }

  function escapeRegExp(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function highlight(root, term) {
    clearMarks(root);
    if (term.length < 3) return;
    var re = new RegExp(escapeRegExp(term), "gi");
    var testRe = new RegExp(escapeRegExp(term), "i");
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (node) {
        if (!node.nodeValue || !testRe.test(node.nodeValue)) return NodeFilter.FILTER_REJECT;
        var tag = node.parentNode ? node.parentNode.nodeName : "";
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "MARK")
          return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    var nodes = [];
    var n;
    var count = 0;
    while ((n = walker.nextNode()) && count < 120) {
      nodes.push(n);
      count++;
    }
    nodes.forEach(function (node) {
      var text = node.nodeValue;
      var frag = document.createDocumentFragment();
      var last = 0;
      text.replace(re, function (match, offset) {
        if (offset > last) frag.appendChild(document.createTextNode(text.slice(last, offset)));
        var mark = document.createElement("mark");
        mark.className = "hit";
        mark.textContent = match;
        frag.appendChild(mark);
        last = offset + match.length;
        return match;
      });
      if (last < text.length) frag.appendChild(document.createTextNode(text.slice(last)));
      if (node.parentNode) node.parentNode.replaceChild(frag, node);
    });
  }

  /* ---------- pencarian judul bab ---------------------------------------- */

  function buildHaystack() {
    if (haystack) return haystack;
    haystack = navLinks.map(function (a) {
      return {
        no: a.getAttribute("data-no"),
        text: (a.textContent || "").toLowerCase(),
      };
    });
    return haystack;
  }

  function applyFilter() {
    var q = query.trim().toLowerCase();
    var visible = 0;

    if (q.length < 2) {
      navLinks.forEach(function (a) {
        a.parentNode.hidden = false;
      });
      groups.forEach(function (g) {
        g.hidden = false;
      });
      if (navEmpty) navEmpty.hidden = true;
      if (searchHint) searchHint.innerHTML = hintDefault;
      clearMarks(document);
      return;
    }

    var data = buildHaystack();
    var hits = {};
    data.forEach(function (row) {
      if (row.text.indexOf(q) !== -1) {
        hits[row.no] = true;
        visible++;
      }
    });

    navLinks.forEach(function (a) {
      a.parentNode.hidden = !hits[a.getAttribute("data-no")];
    });
    groups.forEach(function (g) {
      var any = g.querySelectorAll("li:not([hidden])").length > 0;
      g.hidden = !any;
      if (any) g.open = true;
    });

    if (navEmpty) navEmpty.hidden = visible > 0;
    if (searchHint) {
      searchHint.innerHTML =
        visible > 0
          ? "<strong>" + visible + "</strong> bab cocok \u00b7 <kbd>Enter</kbd> buka pertama"
          : "Tidak ditemukan \u00b7 <kbd>Esc</kbd> bersihkan";
    }

    if (q.length >= 3) highlight(document.querySelector(".content"), q);
  }

  var timer = null;
  if (searchInput) {
    searchInput.addEventListener("input", function () {
      query = searchInput.value;
      window.clearTimeout(timer);
      timer = window.setTimeout(applyFilter, 160);
    });

    searchInput.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") {
        var first = document.querySelector(".nav-group li:not([hidden]) a");
        if (first) window.location.href = first.getAttribute("href");
      }
      if (ev.key === "Escape") {
        searchInput.value = "";
        query = "";
        applyFilter();
        searchInput.blur();
      }
    });
  }

  /* ---------- pintasan papan tombol -------------------------------------- */

  document.addEventListener("keydown", function (ev) {
    var tag = document.activeElement ? document.activeElement.tagName : "";
    var typing = tag === "INPUT" || tag === "TEXTAREA";
    if (ev.key === "/" && !typing && searchInput) {
      ev.preventDefault();
      if (window.innerWidth <= 860) {
        document.body.classList.add("nav-open");
        if (btnMenu) btnMenu.setAttribute("aria-expanded", "true");
      }
      searchInput.focus();
      searchInput.select();
    }
    if (ev.key === "Escape") {
      closeNav();
    }
  });
})();
