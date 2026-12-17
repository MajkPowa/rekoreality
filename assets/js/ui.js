(() => {
  "use strict";

  function hashTarget() {
    try {
      return document.getElementById(decodeURIComponent(location.hash.slice(1)));
    } catch {
      return null;
    }
  }

  // With scripting disabled, all three cases and their links stay readable.
  const tabList = document.querySelector(".situation-tabs");
  if (tabList) {
    const tabs = Array.from(tabList.querySelectorAll('[role="tab"]'));
    const panels = tabs.map((tab) => document.getElementById(tab.getAttribute("aria-controls")));

    function select(index, focus = false) {
      tabs.forEach((tab, i) => {
        tab.setAttribute("aria-selected", String(index === i));
        tab.tabIndex = index === i ? 0 : -1;
        panels[i].hidden = index !== i;
      });
      if (focus) tabs[index].focus();
    }

    tabs.forEach((tab, index) => {
      const panel = panels[index];
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      panel.tabIndex = 0;
      tab.addEventListener("click", () => select(index));
      tab.addEventListener("keydown", (event) => {
        let next;
        switch (event.key) {
          case "ArrowUp":
          case "ArrowLeft":
            next = (index + tabs.length - 1) % tabs.length;
            break;
          case "ArrowDown":
          case "ArrowRight":
            next = (index + 1) % tabs.length;
            break;
          case "Home": next = 0; break;
          case "End": next = tabs.length - 1; break;
          default: return;
        }
        event.preventDefault();
        select(next, true);
      });
    });
    tabList.hidden = false;
    function openSituation() {
      const target = hashTarget();
      const index = Math.max(tabs.indexOf(target), panels.indexOf(target));
      if (index >= 0) select(index);
    }
    select(0);
    openSituation();
    window.addEventListener("hashchange", openSituation);
  }

  const search = document.getElementById("faq-search");
  if (!search) return;
  const clear = document.getElementById("search-clear");
  const status = document.getElementById("search-status");
  const empty = document.getElementById("search-empty");
  const groups = Array.from(document.querySelectorAll(".faq-group"));
  const links = Array.from(document.querySelectorAll(".faq-sidebar nav a"));
  const questions = Array.from(document.querySelectorAll(".faq-group details"));
  const normalize = (text) => text.toLocaleLowerCase("cs-CZ")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, " ").trim();
  const answers = questions.map((item) => normalize(item.textContent).split(" "));

  // Find common Czech forms ("hypotéka" also matches "hypotéku").
  const stems = [
    "zastav", "hypotek", "rekonstruk", "rozpoc", "naklad", "odmen",
    "vlastn", "dedic", "oprav", "prodej", "proviz", "dan", "ztrat",
    "cen", "peniz", "makler", "zadost", "investic", "dluh", "rizik",
  ];
  function filter() {
    const words = normalize(search.value).split(" ").filter(Boolean);
    const terms = words.map((word) => stems.find((stem) => word.startsWith(stem)) || word);
    let count = 0;
    questions.forEach((question, i) => {
      const match = terms.every((term) => answers[i].some((word) => word.startsWith(term)));
      question.hidden = !match;
      question.open = terms.length ? match : i === 0;
      if (match) count++;
    });
    groups.forEach((group) => {
      group.hidden = !group.querySelector("details:not([hidden])");
    });
    empty.hidden = count > 0;
    clear.hidden = !search.value;
    status.textContent = terms.length ? "Počet odpovědí pro tento dotaz je " + count + "." : "";
    markTopic();
  }

  function reset() {
    search.value = "";
    filter();
    search.focus();
  }

  // Selecting a topic always reveals all of its questions, even during search.
  function resetIfSearching() {
    if (!search.value) return;
    search.value = "";
    filter();
  }
  function revealHash() {
    const target = hashTarget();
    if (!target?.closest(".faq-group")) return;
    resetIfSearching();
    if (target.matches("details")) target.open = true;
    target.scrollIntoView({block: "start"});
  }
  search.closest(".faq-search").hidden = false;
  search.addEventListener("input", filter);
  clear.addEventListener("click", reset);
  document.getElementById("search-reset").addEventListener("click", reset);
  links.forEach((link) => link.addEventListener("click", resetIfSearching));
  window.addEventListener("hashchange", revealHash);

  function markTopic() {
    let index = 0;
    groups.forEach((group, i) => {
      if (group.getBoundingClientRect().top <= window.innerHeight * .42) index = i;
    });
    links.forEach((link, i) => {
      if (!search.value && i === index) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(markTopic, {rootMargin: "0px 0px -58% 0px"});
    groups.forEach((group) => observer.observe(group));
  }
  if (search.value) filter();
  revealHash();
  markTopic();
})();
