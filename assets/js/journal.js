(() => {
  "use strict";
  const toc = document.querySelector(".article-toc");
  if (!toc) return;

  // Native chapter links and the full contents remain available with JS off.
  const compact = window.matchMedia("(max-width: 960px)");
  function fitContents() {
    toc.open = !compact.matches;
  }
  fitContents();
  compact.addEventListener("change", fitContents);

  if ("IntersectionObserver" in window) {
    const links = Array.from(toc.querySelectorAll("a[href^='#']"));
    const sections = links.map((link) => document.getElementById(link.hash.slice(1)));
    const observer = new IntersectionObserver(() => {
      const current = sections.findLastIndex((section) =>
        section.getBoundingClientRect().top <= window.innerHeight * .42
      );
      links.forEach((link, index) => {
        if (index === current) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      });
    }, {rootMargin: "0px 0px -58% 0px"});
    sections.forEach((section) => observer.observe(section));
  }
})();
