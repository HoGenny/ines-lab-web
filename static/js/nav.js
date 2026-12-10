// 작은 화면에서는 위 메뉴가 가로 탭이 된다.
// About·Projects·News는 하위 메뉴를 열지 않고 대표 페이지로 바로 간다.
(function () {
  var compact = window.matchMedia("(max-width: 767.98px)");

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

  // 메뉴가 넘칠 때만 가려진 쪽 끝을 흐리게 한다.
  function edges() {
    if (!nav) return;
    var more = nav.scrollLeft + nav.clientWidth < nav.scrollWidth - 2;
    nav.classList.toggle("has-more", more);
    nav.classList.toggle("is-scrolled", nav.scrollLeft > 2);
  }
  if (nav) {
    nav.addEventListener("scroll", edges, { passive: true });
    window.addEventListener("resize", edges);
    edges();
  }
})();
