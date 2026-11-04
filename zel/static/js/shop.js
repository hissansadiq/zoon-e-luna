/* Shop filters. Progressive enhancement: without JS every product is visible. */
(function () {
  var box = document.querySelector('[data-filters]');
  var grid = document.querySelector('[data-grid]');
  if (!box || !grid) return;
  var cards = [].slice.call(grid.children);
  var state = { tier: '', category: '' };
  var countEl = document.querySelector('[data-count]');
  var emptyEl = document.querySelector('[data-empty]');

  function apply() {
    var shown = 0;
    cards.forEach(function (card) {
      var ok = (!state.tier || card.dataset.tier === state.tier) &&
               (!state.category || card.dataset.category === state.category);
      card.hidden = !ok;
      if (ok) shown++;
    });
    if (countEl) countEl.textContent = shown;
    if (emptyEl) emptyEl.hidden = shown !== 0;
  }

  [].forEach.call(box.querySelectorAll('[data-filter]'), function (group) {
    var key = group.getAttribute('data-filter');
    [].forEach.call(group.querySelectorAll('.chip'), function (chip) {
      chip.addEventListener('click', function () {
        state[key] = chip.getAttribute('data-value');
        [].forEach.call(group.querySelectorAll('.chip'), function (c) {
          c.setAttribute('aria-pressed', c === chip ? 'true' : 'false');
        });
        apply();
      });
    });
  });
  box.hidden = false;
})();
