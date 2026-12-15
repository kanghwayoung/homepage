/* 미추홀 소식 & 쇼츠 배너 — 화살표·점·스와이프 전환 (미리보기 /preview-banner/ 전용)
   바깥 라이브러리 없이 순수 JS. 가로 스크롤 + scroll-snap 으로 두어
   손가락 스와이프는 브라우저가 그대로 처리하고, 화살표·점만 여기서 움직인다. */
(function () {
  "use strict";

  var slider = document.querySelector("[data-banner-slider]");
  if (!slider) return;

  var viewport = slider.querySelector(".banner-viewport");
  var slides = Array.prototype.slice.call(slider.querySelectorAll(".banner-slide"));
  var dotsWrap = slider.querySelector(".banner-dots");
  var prevBtn = slider.querySelector(".bnav--prev");
  var nextBtn = slider.querySelector(".bnav--next");
  if (!viewport || !slides.length || !dotsWrap || !prevBtn || !nextBtn) return;

  var index = 0;
  var dots = [];
  var scrollTimer = null;

  function pad(n) { return String(n).padStart(2, "0"); }

  slides.forEach(function (slide, i) {
    var dot = document.createElement("button");
    dot.type = "button";
    dot.className = "banner-dot";
    dot.setAttribute("aria-label", (i + 1) + "번째 배너 보기");
    dot.addEventListener("click", function () { go(i); });
    dotsWrap.appendChild(dot);
    dots.push(dot);

    if (!slide.getAttribute("role")) {
      slide.setAttribute("role", "group");
      slide.setAttribute("aria-roledescription", "슬라이드");
      slide.setAttribute("aria-label", (i + 1) + " / " + slides.length);
    }
  });

  function maxIndex() { return slides.length - 1; }

  function go(target, smooth) {
    if (target < 0) target = maxIndex();
    if (target > maxIndex()) target = 0;
    index = target;
    viewport.scrollTo({
      left: viewport.clientWidth * index,
      behavior: smooth === false ? "auto" : "smooth"
    });
    sync();
  }

  function sync() {
    dots.forEach(function (dot, i) {
      var on = i === index;
      dot.classList.toggle("is-active", on);
      if (on) {
        dot.setAttribute("aria-current", "true");
      } else {
        dot.removeAttribute("aria-current");
      }
    });
    slider.setAttribute("data-index", String(index));
    slider.setAttribute("data-current", pad(index + 1) + " / " + pad(slides.length));
  }

  prevBtn.addEventListener("click", function () { go(index - 1); });
  nextBtn.addEventListener("click", function () { go(index + 1); });

  /* 스와이프·트랙패드로 넘겼을 때 점 표시를 따라오게 한다 */
  viewport.addEventListener("scroll", function () {
    window.clearTimeout(scrollTimer);
    scrollTimer = window.setTimeout(function () {
      var w = viewport.clientWidth || 1;
      var current = Math.round(viewport.scrollLeft / w);
      if (current < 0) current = 0;
      if (current > maxIndex()) current = maxIndex();
      if (current !== index) {
        index = current;
        sync();
      }
    }, 90);
  }, { passive: true });

  /* 화살표 키 */
  slider.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") { e.preventDefault(); go(index - 1); }
    if (e.key === "ArrowRight") { e.preventDefault(); go(index + 1); }
  });

  /* 창 크기가 바뀌면 현재 배너 위치를 다시 맞춘다 */
  var resizeTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(function () { go(index, false); }, 120);
  });

  go(0, false);
})();
