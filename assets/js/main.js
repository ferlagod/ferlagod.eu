/* ferlagod.eu — interacciones básicas. Sin dependencias. */
(function () {
  'use strict';
  var root = document.documentElement;
  var body = document.body;

  /* Tema claro / oscuro */
  var themeBtn = document.querySelector('.theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('theme', next); } catch (e) {}
    });
  }

  /* Menú móvil */
  var menuBtn = document.querySelector('.menu-toggle');
  function closeMenu() {
    body.classList.remove('nav-open');
    if (menuBtn) { menuBtn.setAttribute('aria-expanded', 'false'); menuBtn.setAttribute('aria-label', 'Abrir menú'); }
  }
  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      var open = body.classList.toggle('nav-open');
      menuBtn.setAttribute('aria-expanded', String(open));
      menuBtn.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
    });
  }

  /* Submenús */
  var subs = document.querySelectorAll('.has-sub');
  subs.forEach(function (li) {
    var btn = li.querySelector('.nav-toggle-sub');
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = li.getAttribute('data-open') !== 'true';
      subs.forEach(function (o) { if (o !== li) { o.setAttribute('data-open', 'false'); o.querySelector('.nav-toggle-sub').setAttribute('aria-expanded', 'false'); } });
      li.setAttribute('data-open', String(open));
      btn.setAttribute('aria-expanded', String(open));
    });
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.has-sub') && window.innerWidth > 960) {
      subs.forEach(function (o) { o.setAttribute('data-open', 'false'); o.querySelector('.nav-toggle-sub').setAttribute('aria-expanded', 'false'); });
    }
  });

  /* Galería con visor (lightbox) */
  var galleries = document.querySelectorAll('.gallery');
  if (galleries.length) {
    var lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Visor de imágenes');
    var ico = function (d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; };
    lb.innerHTML =
      '<button class="lb-btn lb-close" type="button" aria-label="Cerrar">' + ico('M18 6 6 18M6 6l12 12') + '</button>' +
      '<button class="lb-btn lb-prev" type="button" aria-label="Anterior">' + ico('m15 18-6-6 6-6') + '</button>' +
      '<img alt="">' +
      '<button class="lb-btn lb-next" type="button" aria-label="Siguiente">' + ico('m9 18 6-6-6-6') + '</button>' +
      '<p class="lb-caption"></p>';
    body.appendChild(lb);
    var lbImg = lb.querySelector('img'), lbCap = lb.querySelector('.lb-caption');
    var items = [], idx = 0, lastFocus = null;

    function show(i) {
      idx = (i + items.length) % items.length;
      var im = items[idx];
      lbImg.src = im.currentSrc || im.src;
      lbImg.alt = im.alt;
      lbCap.textContent = im.alt;
      var multi = items.length > 1;
      lb.querySelector('.lb-prev').style.display = multi ? '' : 'none';
      lb.querySelector('.lb-next').style.display = multi ? '' : 'none';
    }
    function open(list, i) { items = list; lastFocus = document.activeElement; lb.classList.add('open'); body.style.overflow = 'hidden'; show(i); lb.querySelector('.lb-close').focus(); }
    function close() { lb.classList.remove('open'); body.style.overflow = ''; if (lastFocus) lastFocus.focus(); }

    galleries.forEach(function (g) {
      var imgs = Array.prototype.slice.call(g.querySelectorAll('img'));
      imgs.forEach(function (im, i) {
        var b = im.closest('button');
        if (b) b.addEventListener('click', function () { open(imgs, i); });
      });
    });
    lb.querySelector('.lb-close').addEventListener('click', close);
    lb.querySelector('.lb-prev').addEventListener('click', function () { show(idx - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function () { show(idx + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(idx - 1);
      if (e.key === 'ArrowRight') show(idx + 1);
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      closeMenu();
      subs.forEach(function (o) { o.setAttribute('data-open', 'false'); });
    }
  });

  /* Aparición al hacer scroll */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    root.classList.add('reveal-on');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  /* Volver arriba */
  var toTop = document.querySelector('.to-top');
  if (toTop) {
    window.addEventListener('scroll', function () { toTop.classList.toggle('show', window.scrollY > 700); }, { passive: true });
    toTop.addEventListener('click', function () { window.scrollTo({ top: 0 }); });
  }

  /* Año actual */
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
