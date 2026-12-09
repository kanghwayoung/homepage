(function () {
  "use strict";

  // 모바일 메뉴
  var body = document.body;
  var toggle = document.getElementById("navToggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = body.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && body.classList.contains("nav-open")) {
      body.classList.remove("nav-open");
      if (toggle) {
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", "메뉴 열기");
      }
    }
  });

  // 스크롤 상태
  var header = document.getElementById("siteHeader");
  var headerBar = document.getElementById("headerBar");
  var toTop = document.getElementById("toTop");
  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle("is-scrolled", y > 8);
    if (headerBar) headerBar.classList.toggle("is-scrolled", y > 8);
    if (toTop) toTop.classList.toggle("is-on", y > 600);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  // 검색
  var input = document.getElementById("searchInput");
  if (!input) return;
  var results = document.getElementById("searchResults");
  var count = document.getElementById("searchCount");
  var data = null;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function render(q) {
    if (!data) return;
    var key = q.trim();
    if (!key) {
      count.textContent = "검색어를 입력하세요.";
      results.innerHTML = "";
      return;
    }
    var lk = key.toLowerCase();
    var hits = data.filter(function (p) {
      return (p.t + " " + p.x).toLowerCase().indexOf(lk) !== -1;
    });
    count.textContent = "‘" + key + "’ 검색 결과 " + hits.length + "건";
    if (!hits.length) {
      results.innerHTML = '<li class="search-empty">검색 결과가 없습니다.</li>';
      return;
    }
    results.innerHTML = hits.map(function (p) {
      return '<li><a href="../' + p.u + '">' +
        '<span class="sr-board">' + esc(p.b) + "</span>" +
        '<span class="sr-title">' + esc(p.t) + "</span>" +
        '<span class="sr-date">' + esc(p.d) + "</span></a></li>";
    }).join("");
  }

  fetch("../assets/search-index.json")
    .then(function (r) { return r.json(); })
    .then(function (json) {
      data = json;
      var q = new URLSearchParams(location.search).get("q");
      if (q) {
        input.value = q;
        render(q);
      }
    })
    .catch(function () {
      count.textContent = "검색 자료를 불러오지 못했습니다.";
    });

  var timer;
  input.addEventListener("input", function () {
    clearTimeout(timer);
    var v = input.value;
    timer = setTimeout(function () { render(v); }, 120);
  });
})();
