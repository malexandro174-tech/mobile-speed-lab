'use strict';
document.addEventListener('DOMContentLoaded', () => {
  const el = selector => document.querySelector(selector);
  const menu = el('#menu'), nav = el('nav');
  function openMenu(on) {
    menu.setAttribute('aria-expanded', String(on));
    nav.classList.toggle('open', on);
    menu.textContent = on ? 'Закрыть ×' : 'Меню ☰';
  }
  menu.addEventListener('click', () => openMenu(!nav.classList.contains('open')));
  nav.addEventListener('click', () => openMenu(false));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && nav.classList.contains('open')) {
      openMenu(false);
      menu.focus();
    }
  });
  document.querySelectorAll('[data-filter]').forEach(button => {
    button.addEventListener('click', () => {
      document.querySelectorAll('[data-filter]').forEach(x => x.setAttribute('aria-pressed',String(x === button)));
      const group = button.dataset.filter;
      document.querySelectorAll('article').forEach(x => x.hidden = group !== 'all' && x.dataset.group !== group);
    });
  });
  const form = el('form'), out = el('output'), dl = el('#download');
  form.addEventListener('change', () => {
    out.textContent = '';
    dl.hidden = true;
    dl.removeAttribute('href');
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    out.textContent = 'РМ-12,5 · 12,5 т. Пролёт ' + el('#span').value + ' м, высота подъёма ' + el('#height').value + ' м.';
    dl.href = 'data:text/plain;charset=utf-8,' + encodeURIComponent('\uFEFFОпросный лист. Демонстрационный пример.\n' + out.textContent + '\n');
    dl.hidden = false;
  });
});
