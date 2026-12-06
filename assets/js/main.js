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
    if (!e.target.closest('.has-sub') && window.innerWidth > 1100) {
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

  /* Paleta de búsqueda (Ctrl/⌘ + K) */
  var dlg = document.querySelector('.cmdk');
  var dataEl = document.getElementById('cmdk-data');
  if (dlg && dataEl && typeof dlg.showModal === 'function') {
    var all = [];
    try { all = JSON.parse(dataEl.textContent); } catch (e) {}
    var input = dlg.querySelector('input'), list = dlg.querySelector('.cmdk-list');
    var sel = 0, shown = [];
    var norm = function (s) { return (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
    all.forEach(function (it) { it.k = norm(it.t + ' ' + it.d + ' ' + it.g + ' ' + it.u); });
    var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

    function paint() {
      var words = norm(input.value).split(/\s+/).filter(Boolean);
      shown = all.filter(function (it) { return words.every(function (w) { return it.k.indexOf(w) !== -1; }); });
      if (!shown.length) { list.innerHTML = '<li class="empty">Nada por aquí… prueba con otra palabra 🤔</li>'; return; }
      sel = Math.min(sel, shown.length - 1);
      var html = '', g = null;
      shown.forEach(function (it, i) {
        if (it.g !== g) { g = it.g; html += '<li class="grp" role="presentation">' + esc(g) + '</li>'; }
        html += '<li role="presentation"><a role="option" id="cmdk-' + i + '" href="' + esc(it.u) + '" aria-selected="' + (i === sel) + '"><strong>' + esc(it.t) + '</strong><span>' + esc(it.d) + '</span></a></li>';
      });
      list.innerHTML = html;
      input.setAttribute('aria-activedescendant', 'cmdk-' + sel);
    }
    function move(d) {
      if (!shown.length) return;
      sel = (sel + d + shown.length) % shown.length;
      list.querySelectorAll('a').forEach(function (a, i) { a.setAttribute('aria-selected', String(i === sel)); });
      var cur = document.getElementById('cmdk-' + sel);
      if (cur) cur.scrollIntoView({ block: 'nearest' });
      input.setAttribute('aria-activedescendant', 'cmdk-' + sel);
    }
    function openK() { if (dlg.open) return; closeMenu(); input.value = ''; sel = 0; paint(); dlg.showModal(); input.focus(); }

    document.querySelectorAll('[data-cmdk-open]').forEach(function (b) { b.addEventListener('click', openK); });
    document.addEventListener('keydown', function (e) {
      if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K')) { e.preventDefault(); dlg.open ? dlg.close() : openK(); }
      else if (e.key === '/' && !dlg.open && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { e.preventDefault(); openK(); }
    });
    input.addEventListener('input', function () { sel = 0; paint(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      else if (e.key === 'Enter' && shown[sel]) { e.preventDefault(); window.location.href = shown[sel].u; }
    });
    list.addEventListener('mousemove', function (e) {
      var a = e.target.closest('a'); if (!a) return;
      var i = +a.id.slice(5); if (i !== sel) { sel = i; move(0); }
    });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  } else if (dlg) {
    document.querySelectorAll('[data-cmdk-open]').forEach(function (b) { b.hidden = true; });
  }

  /* Año actual */
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
