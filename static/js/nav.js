// 작은 화면에서는 위 메뉴가 가로 탭이 된다.
// About·Projects·News는 하위 메뉴를 열지 않고 대표 페이지로 바로 간다.
(function () {
  var compact = window.matchMedia("(max-width: 1199.98px)");

  document.querySelectorAll(".qe-nav .dropdown-toggle").forEach(function (link) {
    link.addEventListener("click", function (event) {
      if (!compact.matches) return;
      // 문서에 걸린 Bootstrap 드롭다운 처리기까지 가지 않게 막는다.
      event.stopPropagation();
    });
  });

  // 지금 페이지 탭이 화면 밖에 있으면 보이도록 옮긴다.
  var nav = document.querySelector(".qe-nav");
  var active = nav && nav.querySelector(".nav-link.is-active");
  if (compact.matches && active) {
    var item = active.parentElement;
    nav.scrollLeft = Math.max(0, item.offsetLeft - 40);
  }

  // 양쪽 끝 흐림: 왼쪽으로 밀려 있으면 왼쪽도, 끝까지 가면 오른쪽은 선명하게.
  function edges() {
    if (!nav) return;
    var end = nav.scrollLeft + nav.clientWidth >= nav.scrollWidth - 2;
    nav.classList.toggle("is-end", nav.scrollLeft > 2 && end);
    nav.classList.toggle("is-scrolled", nav.scrollLeft > 2 && !end);
  }
  if (nav) {
    nav.addEventListener("scroll", edges, { passive: true });
    window.addEventListener("resize", edges);
    edges();
  }
})();
