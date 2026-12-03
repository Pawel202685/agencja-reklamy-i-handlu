/* Zachowania strony Mobilnej Agencji Reklamy i Handlu.
 * Nagłówek, menu, animacje wejścia, hero ze slajdami i wideo, filmy YouTube po kliknięciu,
 * podgląd zdjęć, filtry realizacji, formularz (mailto), mapa po kliknięciu, spis treści, kopiowanie, rok w stopce.
 * Czysty JavaScript bez bibliotek. Każda funkcja działa tylko tam, gdzie jest jej element.
 * Testy: tools/browser-checks.js (strona testowa: tools/fixtures/zachowania.html). */
(function () {
  'use strict';

  var ARIH = (window.ARIH = window.ARIH || {});
  ARIH.ready = true; // sygnał dla awaryjnego skryptu w <head>: animacje wejścia mogą zostać
  // Strona otwarta wprost z dysku (file://): odtwarzacz YouTube nie dostaje adresu strony i pokazuje
  // „Błąd 153”, więc filmy otwierają się wtedy w nowej karcie na youtube.com.
  ARIH.fromDisk = location.protocol === 'file:';

  const $ = (sel, ctx) => (ctx || document).querySelector(sel);
  const $$ = (sel, ctx) => Array.from((ctx || document).querySelectorAll(sel));
  const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const onChange = (mq, fn) => (mq.addEventListener ? mq.addEventListener('change', fn) : mq.addListener(fn));

  const ICONS = {
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    chevron: '<path d="m6 9 6 6 6-6"/>',
  };
  const icon = (name) =>
    '<svg class="icon" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" ' +
    'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
    ICONS[name] + '</svg>';

  // Komunikaty dla czytników ekranu (np. „Skopiowano”, „Pokazane: 8 z 24”).
  let live = null;
  function announce(text) {
    if (!live) {
      live = document.createElement('div');
      live.className = 'visually-hidden';
      live.setAttribute('aria-live', 'polite');
      document.body.appendChild(live);
    }
    live.textContent = '';
    setTimeout(() => { live.textContent = text; }, 60);
  }

  // Wyłączenie reszty strony, gdy otwarte jest menu albo podgląd (Tab nie ucieka pod spód).
  function setInert(keep, on) {
    Array.from(document.body.children).forEach((el) => {
      if (el.contains(keep) || el.tagName === 'SCRIPT' || el === live) return;
      if (on) el.setAttribute('inert', '');
      else el.removeAttribute('inert');
    });
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (err) {
      /* niżej sposób zapasowy */
    }
    const before = document.activeElement;
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0;pointer-events:none';
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try {
      ok = document.execCommand('copy');
    } catch (err) {
      ok = false;
    }
    ta.remove();
    if (before && before.focus) before.focus();
    return ok;
  }

  /* --- animacje wejścia ------------------------------------------------------------------ */
  function initReveal() {
    const items = $$('.reveal');
    if (!items.length) return;
    if (!('IntersectionObserver' in window) || reduced()) {
      items.forEach((el) => el.classList.add('is-visible'));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        io.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -10% 0px' });
    items.forEach((el) => io.observe(el));
  }

  /* --- nagłówek: pełne tło po przewinięciu ----------------------------------------------- */
  function initHeader() {
    const header = $('[data-header]');
    if (!header) return;
    const update = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
    window.addEventListener('scroll', update, { passive: true });
    update();
  }

  /* --- menu: przycisk na telefonie, rozwijana „Oferta” ------------------------------------- */
  function initNav() {
    const toggle = $('[data-nav-toggle]');
    const menu = $('#menu');
    const label = toggle && $('.nav-toggle__label', toggle);
    const drops = $$('.nav__drop > button[aria-expanded]');
    const desktop = window.matchMedia('(min-width: 1000px)');
    const isOpen = () => !!toggle && toggle.getAttribute('aria-expanded') === 'true';

    const setDrop = (btn, open) => btn.setAttribute('aria-expanded', String(open));

    function setMenu(open, focusToggle) {
      if (!toggle || !menu) return;
      toggle.setAttribute('aria-expanded', String(open));
      menu.classList.toggle('is-open', open);
      document.body.classList.toggle('nav-open', open);
      if (label) label.textContent = open ? 'Zamknij' : 'Menu';
      setInert(menu, open);
      if (!open) drops.forEach((b) => setDrop(b, false));
      if (!open && focusToggle) toggle.focus();
    }

    if (toggle && menu) {
      toggle.addEventListener('click', () => setMenu(!isOpen()));
      menu.addEventListener('click', (e) => {
        if (e.target.closest('a') && isOpen()) setMenu(false);
      });
      onChange(desktop, (e) => { if (e.matches && isOpen()) setMenu(false); });
    }

    drops.forEach((btn) => {
      const item = btn.parentElement;
      btn.addEventListener('click', () => {
        const open = btn.getAttribute('aria-expanded') !== 'true';
        drops.forEach((b) => setDrop(b, false));
        setDrop(btn, open);
      });
      item.addEventListener('focusout', (e) => {
        if (desktop.matches && !item.contains(e.relatedTarget)) setDrop(btn, false);
      });
      item.addEventListener('mouseleave', () => {
        if (desktop.matches && !item.contains(document.activeElement)) setDrop(btn, false);
      });
    });

    document.addEventListener('click', (e) => {
      if (!desktop.matches) return;
      drops.forEach((btn) => { if (!btn.parentElement.contains(e.target)) setDrop(btn, false); });
    });

    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape' || ARIH.lightboxOpen) return;
      if (isOpen()) {
        setMenu(false, true);
        return;
      }
      const open = drops.find((b) => b.getAttribute('aria-expanded') === 'true');
      if (open) {
        setDrop(open, false);
        open.focus();
      }
    });

    // Powrót przyciskiem „Wstecz” (strona z pamięci przeglądarki) nie zostawia otwartego menu.
    window.addEventListener('pageshow', (e) => { if (e.persisted && isOpen()) setMenu(false); });
  }

  /* --- hero: slajdy, wideo, licznik czasu ------------------------------------------------- */
  function initHero() {
    const hero = $('.hero');
    if (!hero) return;
    const slides = $$('.hero__slide', hero);
    const tc = $('.hero__tc', hero);
    const video = $('video.hero__video', hero);
    const still = reduced();
    let inView = true;
    let timer = null;

    // Slajdy: zmiana co data-interval ms (domyślnie 6 s), tylko gdy hero jest na ekranie.
    let index = slides.findIndex((s) => s.classList.contains('is-active'));
    if (index < 0 && slides.length) {
      index = 0;
      slides[0].classList.add('is-active');
    }
    const loaded = (slide) => {
      const img = $('img', slide);
      return !img || (img.complete && img.naturalWidth > 0);
    };
    const advance = () => {
      if (!inView || document.hidden) return;
      for (let step = 1; step < slides.length; step++) {
        const i = (index + step) % slides.length;
        if (loaded(slides[i])) {
          slides[index].classList.remove('is-active');
          slides[i].classList.add('is-active');
          index = i;
          return;
        }
      }
    };
    const stopSlides = () => {
      clearInterval(timer);
      timer = null;
    };
    if (slides.length > 1 && !still) timer = setInterval(advance, parseInt(hero.dataset.interval, 10) || 6000);

    // Licznik czasu jak w kamerze: GG:MM:SS:klatki (25 kl./s).
    let raf = 0;
    const t0 = performance.now();
    const pad = (n) => (n < 10 ? '0' : '') + n;
    let lastFrame = -1;
    const draw = (now) => {
      const frames = Math.floor(((now - t0) / 1000) * 25);
      if (frames !== lastFrame) {
        lastFrame = frames;
        const secs = Math.floor(frames / 25);
        tc.textContent = pad(Math.floor(secs / 3600)) + ':' + pad(Math.floor(secs / 60) % 60) + ':' + pad(secs % 60) + ':' + pad(frames % 25);
      }
      raf = requestAnimationFrame(draw);
    };
    const startClock = () => { if (tc && !still && !raf) raf = requestAnimationFrame(draw); };
    const stopClock = () => {
      cancelAnimationFrame(raf);
      raf = 0;
    };
    if (tc) tc.setAttribute('aria-hidden', 'true');
    startClock();

    // Wideo: wczytywane dopiero przez skrypt (data-src), pomijane przy ograniczeniu animacji,
    // w trybie oszczędzania danych i na telefonach (ekran węższy niż 900 px — nie zużywamy im
    // danych komórkowych). Dopóki nie gra, widać slajdy; błąd = zostają slajdy.
    if (video) {
      const saveData = navigator.connection && navigator.connection.saveData;
      const phone = window.matchMedia('(max-width: 899px)').matches;
      if (still || saveData || phone) {
        video.remove();
      } else {
        video.muted = true;
        video.playsInline = true;
        video.addEventListener('playing', () => {
          video.classList.add('is-ready');
          stopSlides();
        }, { once: true });
        video.addEventListener('error', () => video.remove());
        if (video.dataset.src) video.src = video.dataset.src;
        const playing = video.play();
        if (playing && playing.catch) playing.catch(() => { /* autoodtwarzanie zablokowane: zostają slajdy */ });
      }
    }

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((entries) => {
        inView = entries[entries.length - 1].isIntersecting;
        const v = $('video.hero__video.is-ready', hero);
        if (v) {
          if (inView) v.play().catch(() => {});
          else v.pause();
        }
        if (inView) startClock();
        else stopClock();
      }).observe(hero);
    }
  }

  /* --- YouTube: miniatura, film dopiero po kliknięciu (youtube-nocookie) ------------------- */
  const facades = new WeakMap();

  function ytFrame(id, title) {
    const frame = document.createElement('iframe');
    frame.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1';
    frame.title = title || 'Film YouTube';
    frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    return frame;
  }

  // Zatrzymuje filmy grające w miejscu miniatur (przywraca miniatury).
  function stopInlineVideos(scope) {
    $$('.yt.is-playing', scope).forEach((box) => {
      const btn = facades.get(box);
      if (btn) box.replaceWith(btn);
    });
  }

  // Z dysku: film w nowej karcie na youtube.com zamiast odtwarzacza, który i tak pokazałby błąd.
  function openOnYouTube(id) {
    window.open('https://www.youtube.com/watch?v=' + encodeURIComponent(id), '_blank', 'noopener');
  }

  function initYouTube() {
    document.addEventListener('click', (e) => {
      const btn = e.target.closest('button.yt[data-yt]');
      if (!btn) return;
      if (ARIH.fromDisk) {
        openOnYouTube(btn.dataset.yt);
        return;
      }
      stopInlineVideos();
      const title = (btn.getAttribute('aria-label') || '').replace(/^Odtwórz film:\s*/, '') || 'Film';
      const box = document.createElement('div');
      box.className = btn.className + ' is-playing';
      const frame = ytFrame(btn.dataset.yt, title);
      box.appendChild(frame);
      facades.set(box, btn);
      btn.replaceWith(box);
      frame.focus();
    });
  }

  /* --- podgląd zdjęć i okno z filmem ------------------------------------------------------ */
  function initLightbox() {
    let box = null;
    let img;
    let frame;
    let cap;
    let count;
    let btnClose;
    let btnPrev;
    let btnNext;
    let items = [];
    let index = 0;
    let opener = null;
    let mode = null;
    const isImageLink = (a) => /\.(jpe?g|png|webp|avif|gif)(\?.*)?$/i.test(a.getAttribute('href') || '');

    function build() {
      box = document.createElement('div');
      box.className = 'lightbox';
      box.hidden = true;
      box.setAttribute('role', 'dialog');
      box.setAttribute('aria-modal', 'true');
      box.setAttribute('aria-label', 'Podgląd');
      // Stały szablon bez danych ze strony; podpisy, tytuły i adresy idą niżej przez textContent i atrybuty.
      box.innerHTML =
        '<p class="lightbox__count" aria-live="polite"></p>' +
        '<button type="button" class="lightbox__btn lightbox__close" aria-label="Zamknij podgląd (Esc)">' + icon('close') + '</button>' +
        '<button type="button" class="lightbox__btn lightbox__prev" aria-label="Poprzednie zdjęcie">' + icon('chevron') + '</button>' +
        '<button type="button" class="lightbox__btn lightbox__next" aria-label="Następne zdjęcie">' + icon('chevron') + '</button>' +
        '<figure class="lightbox__figure"><img class="lightbox__img" alt=""><div class="lightbox__frame" hidden></div>' +
        '<figcaption class="lightbox__cap"></figcaption></figure>';
      document.body.appendChild(box);
      img = $('.lightbox__img', box);
      frame = $('.lightbox__frame', box);
      cap = $('.lightbox__cap', box);
      count = $('.lightbox__count', box);
      btnClose = $('.lightbox__close', box);
      btnPrev = $('.lightbox__prev', box);
      btnNext = $('.lightbox__next', box);
      btnClose.addEventListener('click', close);
      btnPrev.addEventListener('click', () => go(-1));
      btnNext.addEventListener('click', () => go(1));
      box.addEventListener('click', (e) => {
        if (e.target === box || e.target.classList.contains('lightbox__figure')) close();
      });
      let x0 = null;
      box.addEventListener('touchstart', (e) => { x0 = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
      box.addEventListener('touchend', (e) => {
        if (x0 === null || mode !== 'image') return;
        const dx = e.changedTouches[0].clientX - x0;
        x0 = null;
        if (Math.abs(dx) > 50) go(dx < 0 ? 1 : -1);
      });
      window.addEventListener('resize', fit);
    }

    // Stały rozmiar zdjęcia (z wymiarów oryginału), żeby po podmianie miniatury na pełne
    // zdjęcie nic nie skakało.
    function fit() {
      if (!box || box.hidden || mode !== 'image') return;
      const thumb = $('img', items[index]);
      const w = thumb ? parseInt(thumb.getAttribute('width'), 10) : 0;
      const h = thumb ? parseInt(thumb.getAttribute('height'), 10) : 0;
      if (!w || !h) {
        img.style.width = img.style.height = '';
        return;
      }
      const cs = getComputedStyle(box);
      const availW = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      const availH = window.innerHeight - 150;
      const scale = Math.min(1, availW / w, availH / h);
      img.style.width = Math.round(w * scale) + 'px';
      img.style.height = Math.round(h * scale) + 'px';
    }

    function show() {
      const a = items[index];
      const thumb = $('img', a);
      const full = a.getAttribute('href');
      const small = thumb && thumb.currentSrc;
      frame.hidden = true;
      frame.textContent = '';
      img.hidden = false;
      img.alt = (thumb && thumb.alt) || a.dataset.caption || '';
      img.src = small || full; // najpierw wczytana już miniatura, potem pełne zdjęcie
      if (small && small !== full) {
        const pre = new Image();
        pre.onload = () => { if (items[index] === a && !box.hidden) img.src = full; };
        pre.src = full;
      }
      cap.textContent = a.dataset.caption || (thumb && thumb.alt) || '';
      cap.hidden = !cap.textContent;
      const many = items.length > 1;
      btnPrev.hidden = btnNext.hidden = !many;
      count.textContent = many ? index + 1 + ' / ' + items.length : '';
      fit();
      if (many) {
        [1, -1].forEach((d) => {
          const n = items[(index + d + items.length) % items.length];
          new Image().src = n.getAttribute('href');
        });
      }
    }

    function go(step) {
      if (mode !== 'image' || items.length < 2) return;
      index = (index + step + items.length) % items.length;
      show();
    }

    function open() {
      box.hidden = false;
      setInert(box, true);
      document.body.classList.add('lightbox-open');
      ARIH.lightboxOpen = true;
      btnClose.focus();
    }

    function close() {
      if (!box || box.hidden) return;
      box.hidden = true;
      frame.textContent = ''; // zatrzymuje film
      img.removeAttribute('src');
      setInert(box, false);
      document.body.classList.remove('lightbox-open');
      ARIH.lightboxOpen = false;
      // Fokus wraca na miniaturę ostatnio oglądanego zdjęcia (albo na przycisk filmu).
      const back = mode === 'image' ? items[index] : opener;
      if (back && back.isConnected) back.focus();
    }

    function openImages(link) {
      if (!box) build();
      const group = link.closest('[data-lightbox]');
      items = $$('a', group).filter((a) => isImageLink(a) && !a.closest('[hidden]'));
      index = Math.max(0, items.indexOf(link));
      opener = link;
      mode = 'image';
      box.setAttribute('aria-label', 'Podgląd zdjęcia');
      box.hidden = false; // fit() potrzebuje widocznego okna
      show();
      open();
    }

    function openVideo(trigger) {
      if (!box) build();
      stopInlineVideos();
      opener = trigger;
      mode = 'video';
      items = [];
      img.hidden = true;
      img.removeAttribute('src');
      img.style.width = img.style.height = '';
      const title = trigger.dataset.title || trigger.textContent.trim() || 'Film';
      frame.textContent = '';
      frame.appendChild(ytFrame(trigger.dataset.ytModal, title));
      frame.hidden = false;
      cap.textContent = trigger.dataset.caption || '';
      cap.hidden = !cap.textContent;
      btnPrev.hidden = btnNext.hidden = true;
      count.textContent = '';
      box.setAttribute('aria-label', 'Film: ' + title);
      open();
    }

    document.addEventListener('click', (e) => {
      if (e.defaultPrevented || e.button > 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      const trigger = e.target.closest('[data-yt-modal]');
      if (trigger) {
        e.preventDefault();
        if (ARIH.fromDisk) openOnYouTube(trigger.dataset.ytModal);
        else openVideo(trigger);
        return;
      }
      const link = e.target.closest('[data-lightbox] a');
      if (link && isImageLink(link)) {
        e.preventDefault();
        openImages(link);
      }
    });

    document.addEventListener('keydown', (e) => {
      if (!box || box.hidden) return;
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopImmediatePropagation();
        close();
      } else if (e.key === 'ArrowRight') {
        go(1);
      } else if (e.key === 'ArrowLeft') {
        go(-1);
      } else if (e.key === 'Tab') {
        const focusables = [btnClose, btnPrev, btnNext].filter((b) => !b.hidden);
        const iframe = $('iframe', frame);
        if (iframe) focusables.push(iframe);
        const first = focusables[0];
        const last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    });

    window.addEventListener('pageshow', (e) => { if (e.persisted) close(); });
  }

  /* --- filtry realizacji ------------------------------------------------------------------ */
  function initFilters() {
    $$('.filters').forEach((bar) => {
      const scope = bar.closest('section') || document;
      const grid = $('.portfolio-grid', scope);
      if (!grid) return;
      const buttons = $$('[data-filter]', bar);
      const items = $$('[data-cats]', grid);
      const status = $('[data-filter-status]', scope);
      const empty = $('[data-filter-empty]', scope);
      buttons.forEach((btn) => {
        btn.addEventListener('click', () => {
          const filter = btn.dataset.filter;
          buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
          let shown = 0;
          items.forEach((li) => {
            const match = filter === 'wszystko' || li.dataset.cats.split(/\s+/).includes(filter);
            if (!match) stopInlineVideos(li);
            li.hidden = !match;
            if (match) shown += 1;
          });
          if (status) status.textContent = 'Pokazane: ' + shown + ' z ' + items.length;
          else announce('Pokazane: ' + shown + ' z ' + items.length);
          if (empty) empty.hidden = shown > 0;
        });
      });
    });
  }

  /* --- formularz: gotowa wiadomość w programie pocztowym ------------------------------------ */
  function composeMessage(fields) {
    const f = fields || {};
    const subject = 'Zapytanie ze strony' + (f.service ? ' — ' + f.service : '') + (f.name ? ' (' + f.name + ')' : '');
    const details = [
      ['Imię i nazwisko', f.name],
      ['E-mail', f.email],
      ['Telefon', f.phone],
      ['Usługa', f.service],
      ['Termin', f.date],
    ].filter((row) => row[1]).map((row) => row[0] + ': ' + row[1]);
    const parts = [];
    if (f.message) parts.push(f.message);
    if (details.length) parts.push('—\n' + details.join('\n'));
    return { subject, body: parts.join('\n\n').replace(/\r?\n/g, '\r\n') };
  }

  function buildMailto(fields, to) {
    const msg = composeMessage(fields);
    return 'mailto:' + to + '?subject=' + encodeURIComponent(msg.subject) + '&body=' + encodeURIComponent(msg.body);
  }

  // Każdy polski znak zajmuje w adresie mailto: 6 znaków, a część programów pocztowych ucina albo
  // ignoruje adresy dłuższe niż ok. 2000 znaków. Dłuższa wiadomość idzie przez schowek.
  const MAILTO_MAX = 1800;
  const PASTE_NOTE = '[Treść wiadomości jest w schowku — wklej ją tutaj (Ctrl+V albo Cmd+V).]';

  const formatDate = (value) => {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value || '');
    return m ? m[3] + '.' + m[2] + '.' + m[1] : value;
  };

  function initForm() {
    $$('form[data-mailto]').forEach((form) => {
      const status = $('.form__status', form);
      if (status && !status.hasAttribute('aria-live')) status.setAttribute('aria-live', 'polite');
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!form.checkValidity()) {
          if (form.reportValidity) form.reportValidity();
          return;
        }
        const value = (name) => (form.elements[name] ? form.elements[name].value.trim() : '');
        const fields = {
          name: value('name'), email: value('email'), phone: value('phone'),
          service: value('service'), date: formatDate(value('date')), message: value('message'),
        };
        const to = form.dataset.mailto;
        const msg = composeMessage(fields);
        // Kopia treści w schowku — przydaje się, gdy ktoś pisze z poczty w przeglądarce.
        const copied = await copyText('Do: ' + to + '\nTemat: ' + msg.subject + '\n\n' + msg.body.replace(/\r\n/g, '\n'));
        const full = buildMailto(fields, to);
        const long = full.length > MAILTO_MAX;
        // Za długa i skopiowana: w mailu temat, dane i prośba o wklejenie; bez schowka — pełna treść.
        ARIH.openMailto(long && copied ? buildMailto(Object.assign({}, fields, { message: PASTE_NOTE }), to) : full);
        if (status) {
          const link = document.createElement('a');
          link.href = 'mailto:' + to;
          link.textContent = to;
          if (long && copied) {
            status.textContent = 'Wiadomość jest długa, więc program pocztowy otworzy się z tematem i Twoimi danymi, ' +
              'a pełną treść skopiowaliśmy do schowka — wklej ją w mailu (Ctrl+V albo Cmd+V). Nic się nie otworzyło? Napisz na ';
            status.append(link, ' i wklej tam treść.');
          } else if (long) {
            status.textContent = 'Otwieramy Twój program pocztowy z gotową wiadomością. Jest długa, więc niektóre programy ' +
              'mogą ją uciąć — sprawdź jej koniec, a w razie braków skopiuj treść z pola „Wiadomość” i wklej. Nic się nie otworzyło? Napisz na ';
            status.append(link, '.');
          } else {
            status.textContent = 'Otwieramy Twój program pocztowy z gotową wiadomością. Nic się nie otworzyło? Napisz na ';
            status.append(link, copied ? ' — treść wiadomości jest już w schowku, wystarczy ją wkleić.' : '.');
          }
        }
      });
    });
  }

  ARIH.buildMailto = buildMailto;
  ARIH.openMailto = (url) => { window.location.href = url; };

  /* --- mapa: wczytywana dopiero po kliknięciu (wcześniej żadnego połączenia z OpenStreetMap) ----- */
  function initMaps() {
    $$('button[data-map]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const frame = document.createElement('iframe');
        frame.className = 'map__frame';
        frame.src = btn.dataset.map;
        frame.title = btn.dataset.mapTitle || 'Mapa';
        btn.replaceWith(frame);
        frame.focus();
      });
    });
  }

  /* --- spis treści: podświetlenie bieżącej sekcji ------------------------------------------- */
  // Aktywna jest ostatnia sekcja, której początek minął linię tuż pod nagłówkiem
  // (scroll-margin-top z CSS + 60 px); na samym dole strony — ostatnia sekcja.
  function initScrollSpy() {
    const targets = [];
    $$('.toc a[href^="#"]').forEach((a) => {
      const el = document.getElementById(decodeURIComponent(a.hash.slice(1)));
      if (el) targets.push([el, a]);
    });
    if (!targets.length) return;
    let line = 0;
    let current = null;
    const measure = () => { line = (parseFloat(getComputedStyle(targets[0][0]).scrollMarginTop) || 0) + 60; };
    const update = () => {
      let hit = null;
      targets.forEach((t) => { if (t[0].getBoundingClientRect().top <= line) hit = t; });
      const doc = document.documentElement;
      if (window.innerHeight + window.scrollY >= doc.scrollHeight - 2) hit = targets[targets.length - 1];
      const link = hit ? hit[1] : null;
      if (link === current) return;
      current = link;
      targets.forEach((t) => {
        const active = t[1] === link;
        t[1].classList.toggle('is-active', active);
        if (active) t[1].setAttribute('aria-current', 'true');
        else t[1].removeAttribute('aria-current');
      });
    };
    measure();
    update();
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', () => { measure(); update(); });
  }

  /* --- przyciski „Kopiuj” (prompty w poradniku) ---------------------------------------------- */
  function initCopy() {
    const timers = new WeakMap();
    document.addEventListener('click', async (e) => {
      const btn = e.target.closest('[data-copy]');
      if (!btn) return;
      const id = btn.dataset.copy;
      const prompt = btn.closest('.prompt');
      const source = id ? document.getElementById(id) : prompt && $('pre', prompt);
      if (!source) return;
      if (!btn.dataset.label) btn.dataset.label = btn.textContent;
      const ok = await copyText(source.textContent.trim());
      btn.textContent = ok ? 'Skopiowano ✓' : 'Zaznacz i skopiuj ręcznie';
      announce(ok ? 'Skopiowano do schowka' : 'Nie udało się skopiować — zaznacz tekst i skopiuj ręcznie');
      clearTimeout(timers.get(btn));
      timers.set(btn, setTimeout(() => { btn.textContent = btn.dataset.label; }, 2200));
    });
  }

  /* --- rok w stopce ----------------------------------------------------------------------- */
  function initYear() {
    const year = String(new Date().getFullYear());
    $$('[data-year]').forEach((el) => { el.textContent = year; });
  }

  // Każda część osobno: błąd w jednej nie wyłącza pozostałych.
  [initReveal, initHeader, initNav, initHero, initYouTube, initLightbox, initFilters, initForm, initMaps, initScrollSpy, initCopy, initYear]
    .forEach((init) => {
      try {
        init();
      } catch (err) {
        console.error('[ARIH] ' + init.name, err);
      }
    });
})();
