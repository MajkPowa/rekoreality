(() => {
  const legacyPreview = (location.origin === "https://majkpowa.github.io" && location.pathname.startsWith("/rekoreality/")) || location.origin === "http://127.0.0.1:4173" || location.origin === "http://localhost:4173";
  if (legacyPreview) document.getElementById("public-intake-banner")?.setAttribute("hidden", "");
  const button = document.querySelector('#burger');
  const menu = document.querySelector('#navsheet');
  const header = button.closest('header');

  function setOpen(open) {
    menu.hidden = !open;
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', open ? 'Zavřít menu' : 'Otevřít menu');
  }
  button.addEventListener('click', () => setOpen(menu.hidden));
  menu.addEventListener('click', event => {
    if (event.target.closest('a')) setOpen(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !menu.hidden) {
      setOpen(false);
      button.focus();
    }
  });
  for (const type of ['pointerdown', 'focusin']) {
    document.addEventListener(type, event => {
      if (!menu.hidden && !header.contains(event.target)) setOpen(false);
    });
  }
  matchMedia('(min-width:961px)').addEventListener('change', () => setOpen(false));
  window.addEventListener('pageshow', () => setOpen(false));
})();
