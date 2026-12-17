(() => {
  const compare = document.querySelector('.compare');
  const range = compare.querySelector('input');
  const before = compare.querySelector('.left');
  const after = compare.querySelector('.right');
  function reveal() {
    const value = Number(range.value);
    compare.style.setProperty('--pos', value + '%');
    const labelWidth = Math.min(49, 100 * (compare.clientWidth < 480 ? 145 : 190) / compare.clientWidth);
    before.hidden = value < labelWidth;
    after.hidden = value > 100 - labelWidth;
    range.setAttribute('aria-valuetext', value + ' % před, ' + (100 - value) + ' % po opravách');
  }
  range.hidden = false;
  range.addEventListener('input', reveal);
  window.addEventListener('pageshow', reveal);
  new ResizeObserver(reveal).observe(compare);

  const dialog = document.querySelector('#movie');
  const video = dialog.querySelector('video');
  if (typeof dialog.showModal === 'function') {
    document.querySelector('.movie-link').addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      dialog.showModal();
      if (matchMedia('(prefers-reduced-motion: no-preference)').matches) {
        video.play().catch(() => video.focus());
      }
    });
    dialog.addEventListener('close', () => video.pause());
    dialog.addEventListener('click', event => {
      if (event.target.closest('button,a')) dialog.close();
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
  }

  const price = document.querySelector('#sale-price');
  const presets = document.querySelector('.model-presets');
  const buttons = presets.querySelectorAll('button');
  const money = n => Math.round(n).toLocaleString('cs-CZ') + ' Kč';
  const base = 3800000;
  function refresh() {
    const value = Number(price.value);
    const result = window.RekoModel.calculate(value, base, 900000, 3.7);
    price.style.setProperty('--fill', (value - price.min) / (price.max - price.min) * 100 + '%');
    price.setAttribute('aria-valuetext', money(value));
    document.querySelector('#sale-label').textContent = money(value);
    document.querySelector('#sale-costs').textContent = '−' + money(result.fees);
    document.querySelector('#sale-share').textContent = (result.rekoShare ? '−' : '') + money(result.rekoShare);
    document.querySelector('#sale-owner').textContent = money(result.owner);
    const delta = Math.round(result.owner - base);
    document.querySelector('#sale-delta').textContent = delta === 0
      ? 'Stejně jako původní hodnota domu.'
      : 'O ' + money(Math.abs(delta)) + (delta < 0 ? ' méně' : ' více') + ' než původní hodnota domu.';
    document.querySelector('#full-model').href = 'kalkulacka.html?cena=' + value;
    buttons[0].hidden = value <= 4800000;
    buttons[1].hidden = value > 4800000;
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    price.value = button.dataset.price;
    refresh();
    price.focus({preventScroll:true});
    if (matchMedia('(max-width:860px)').matches) price.scrollIntoView({block:'start'});
  }));
  presets.hidden = price.hidden = false;
  price.addEventListener('input', refresh);
  window.addEventListener('pageshow', refresh);
})();
