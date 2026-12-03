/* Testy zachowań strony — uruchamiane w przeglądarce, na zbudowanych podstronach
 * i na stronie testowej tools/fixtures/zachowania.html.
 *
 * Użycie (konsola przeglądarki albo narzędzie do JS, strona z serwera lokalnego):
 *   await new Promise((ok, err) => { const s = document.createElement('script');
 *     s.src = 'tools/browser-checks.js?' + Date.now(); s.onload = ok; s.onerror = err; document.head.append(s); });
 *   await window.ARIHChecks();
 * Wynik: { page, width, pass: [...], fail: [...], skip: [...] }
 * „skip” = na tej stronie nie ma elementu, którego dotyczy test.
 * Błędy konsoli (noConsoleErrors) sprawdza osobno czytnik konsoli przeglądarki.
 */
window.ARIHChecks = async function ARIHChecks() {
  const pass = [];
  const fail = [];
  const skip = [];
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const visible = (el) => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const press = (key, target) =>
    (target || document.activeElement || document.body).dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, cancelable: true }));
  const jump = (top) => window.scrollTo({ top, behavior: 'instant' });
  // Czeka, aż warunek będzie spełniony (strona w tle może rysować tylko 2 klatki/s).
  const waitFor = async (fn, ms = 2500) => {
    for (let t = 0; t < ms; t += 50) { if (fn()) return true; await sleep(50); }
    return !!fn();
  };
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Klik, który nigdy nie wyprowadza ze strony: jeśli kod strony nie przejmie kliknięcia
  // (preventDefault), blokujemy przejście i zwracamy false.
  function safeClick(el) {
    let handled = true;
    const guard = (e) => {
      if (!e.defaultPrevented) {
        handled = false;
        e.preventDefault();
      }
    };
    window.addEventListener('click', guard);
    el.click();
    window.removeEventListener('click', guard);
    return handled;
  }

  async function check(name, fn) {
    try {
      const result = await fn();
      if (result === 'skip') skip.push(name);
      else if (result === true) pass.push(name);
      else fail.push(name + (typeof result === 'string' ? ': ' + result : ''));
    } catch (err) {
      fail.push(name + ': ' + err.message);
    }
  }

  await check('noHorizontalScroll', () => {
    // clientWidth, nie innerWidth: telefon (i jego emulacja) przy za szerokiej treści
    // poszerza innerWidth do szerokości strony, więc porównanie z nim niczego nie łapie
    const vw = document.documentElement.clientWidth;
    if (document.documentElement.scrollWidth <= vw) return true;
    const wide = Array.from(document.querySelectorAll('body *'))
      .filter((el) => el.getBoundingClientRect().right > vw + 1 && !el.closest('.marquee, .reel-strip, .table-wrap'))
      .slice(0, 3)
      .map((el) => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className ? '.' + el.className.split(' ')[0] : ''));
    return 'szerokość ' + document.documentElement.scrollWidth + ' > ' + vw + ' (' + wide.join(', ') + ')';
  });

  await check('headerScrolled', async () => {
    const header = document.querySelector('[data-header]');
    if (!header) return 'skip';
    if (document.documentElement.scrollHeight - window.innerHeight < 220) return 'skip';
    const y = window.scrollY;
    jump(200);
    const on = await waitFor(() => header.classList.contains('is-scrolled'));
    jump(0);
    const off = await waitFor(() => !header.classList.contains('is-scrolled'));
    jump(y);
    return (on && off) || 'po przewinięciu is-scrolled=' + on + ', na górze is-scrolled=' + !off;
  });

  await check('menuKeyboard', async () => {
    const toggle = document.querySelector('[data-nav-toggle]');
    const mobile = visible(toggle);
    const btn = mobile ? toggle : document.querySelector('.nav__drop > button[aria-expanded]');
    if (!btn) return 'skip';
    btn.focus();
    btn.click();
    await sleep(60);
    if (btn.getAttribute('aria-expanded') !== 'true') return 'klik nie otwiera';
    if (mobile) {
      const main = document.querySelector('main');
      if (!document.querySelector('#menu.is-open')) return 'menu nie dostało klasy is-open';
      if (main && !main.inert) return 'treść pod menu nie jest wyłączona (inert)';
    }
    press('Escape');
    await sleep(60);
    if (btn.getAttribute('aria-expanded') !== 'false') return 'Esc nie zamyka';
    if (mobile && document.querySelector('main') && document.querySelector('main').inert) return 'treść zostaje wyłączona po zamknięciu';
    if (document.activeElement !== btn) return 'fokus nie wrócił na przycisk';
    return true;
  });

  await check('ytFromDisk', async () => {
    // Strona otwarta z dysku (file://) nie wysyła nagłówka Referer, a odtwarzacz YouTube bez niego
    // pokazuje „Błąd 153” — z dysku filmy mają się otwierać w nowej karcie na youtube.com.
    // Test udaje dysk przez ARIH.fromDisk i podmienia window.open, żeby nie otwierać kart.
    const yt = document.querySelector('button.yt[data-yt]');
    const modal = document.querySelector('[data-yt-modal]');
    if (!yt && !modal) return 'skip';
    if (!window.ARIH) return 'brak window.ARIH';
    const opened = [];
    const origOpen = window.open;
    const origDisk = window.ARIH.fromDisk;
    window.open = (url) => { opened.push(String(url)); return null; };
    window.ARIH.fromDisk = true;
    let problem = '';
    try {
      if (yt) {
        const parent = yt.parentElement;
        yt.click();
        await sleep(60);
        const box = parent.querySelector('.yt.is-playing');
        if (box) {
          const frame = box.querySelector('iframe');
          if (frame) frame.src = 'about:blank';
          box.replaceWith(yt);
          problem = 'film z dysku wstawiony w stronę (YouTube pokaże Błąd 153)';
        }
      }
      if (modal && !problem) {
        if (!safeClick(modal)) problem = 'klik w film z dysku przechodzi pod adres linku w tej samej karcie';
        await sleep(60);
        const lb = document.querySelector('.lightbox');
        if (lb && !lb.hidden) {
          const frame = lb.querySelector('iframe');
          if (frame) frame.src = 'about:blank';
          press('Escape');
          await sleep(60);
          problem = problem || 'z dysku otwiera się okno z filmem (YouTube pokaże Błąd 153)';
        }
      }
    } finally {
      window.open = origOpen;
      window.ARIH.fromDisk = origDisk;
    }
    if (problem) return problem;
    const want = [yt && yt.dataset.yt, modal && modal.dataset.ytModal].filter(Boolean)
      .map((id) => 'https://www.youtube.com/watch?v=' + id);
    const missing = want.filter((w) => !opened.includes(w));
    return missing.length === 0 || 'nie otwiera filmu w nowej karcie: ' + missing.join(', ');
  });

  await check('ytFacade', async () => {
    const yt = document.querySelector('button.yt[data-yt]');
    if (!yt) return 'skip';
    const id = yt.dataset.yt;
    const parent = yt.parentElement;
    yt.click();
    await sleep(80);
    const iframe = parent.querySelector('iframe');
    if (!iframe) return 'brak iframe po kliknięciu';
    const src = iframe.src;
    iframe.src = 'about:blank'; // nie odtwarzaj filmu podczas testu
    if (!src.startsWith('https://www.youtube-nocookie.com/embed/' + id + '?') || !src.includes('autoplay=1')) return 'zły adres: ' + src;
    return !!iframe.title || 'iframe bez tytułu';
  });

  await check('showreelModal', async () => {
    const opener = document.querySelector('[data-yt-modal]');
    if (!opener) return 'skip';
    opener.focus();
    if (!safeClick(opener)) return 'klik nie otwiera okna (strona przeszłaby pod adres linku)';
    await sleep(80);
    const lb = document.querySelector('.lightbox');
    const iframe = lb && lb.querySelector('iframe');
    if (!lb || lb.hidden || !iframe) return 'okno z filmem się nie otwiera';
    const src = iframe.src;
    iframe.src = 'about:blank';
    if (!src.includes('youtube-nocookie.com/embed/' + opener.dataset.ytModal)) return 'zły film: ' + src;
    press('Escape');
    await sleep(80);
    if (!lb.hidden) return 'Esc nie zamyka';
    if (lb.querySelector('iframe')) return 'film nie został usunięty po zamknięciu';
    return document.activeElement === opener || 'fokus nie wrócił';
  });

  await check('lightboxEsc', async () => {
    const isImg = (a) => /\.(jpe?g|png|webp)$/i.test(a.getAttribute('href') || '');
    const links = Array.from(document.querySelectorAll('[data-lightbox] a')).filter((a) => isImg(a) && !a.closest('[hidden]'));
    if (!links.length) return 'skip';
    const first = links[0];
    first.focus();
    if (!safeClick(first)) return 'klik nie otwiera podglądu (strona przeszłaby do pliku zdjęcia)';
    await sleep(80);
    const lb = document.querySelector('.lightbox');
    if (!lb || lb.hidden) return 'podgląd się nie otwiera';
    const img = lb.querySelector('.lightbox__img');
    if (!img || !img.getAttribute('src')) return 'brak zdjęcia w podglądzie';
    if (lb.getAttribute('role') !== 'dialog' || lb.getAttribute('aria-modal') !== 'true') return 'podgląd bez role="dialog" aria-modal';
    if (!lb.contains(document.activeElement)) return 'fokus nie przeszedł do podglądu';
    let expected = first;
    if (links.length > 1) {
      press('ArrowRight');
      await sleep(80);
      const want = links[1].getAttribute('href').replace(/\.\w+$/, '');
      if (!(img.getAttribute('src') || '').includes(want)) return 'strzałka w prawo nie pokazuje następnego zdjęcia';
      expected = links[1];
    }
    press('Escape');
    await sleep(80);
    if (!lb.hidden) return 'Esc nie zamyka';
    if (document.querySelector('main') && document.querySelector('main').inert) return 'treść zostaje wyłączona po zamknięciu';
    return document.activeElement === expected || 'fokus nie wrócił na miniaturę oglądanego zdjęcia';
  });

  await check('filtersWork', async () => {
    const btn = document.querySelector('.filters [data-filter="drony"]');
    if (!btn) return 'skip';
    btn.click();
    await sleep(40);
    const items = Array.from(document.querySelectorAll('.portfolio-grid [data-cats]'));
    const wrong = items.filter((li) => li.dataset.cats.split(/\s+/).includes('drony') === li.hidden);
    const pressed = btn.getAttribute('aria-pressed') === 'true';
    const others = Array.from(document.querySelectorAll('.filters [data-filter]')).filter((b) => b !== btn && b.getAttribute('aria-pressed') === 'true');
    const all = document.querySelector('.filters [data-filter="wszystko"]');
    if (all) all.click();
    await sleep(40);
    if (!pressed) return 'przycisk nie ma aria-pressed="true"';
    if (others.length) return 'inne przyciski nadal wciśnięte';
    if (wrong.length) return wrong.length + ' elementów źle pokazanych/ukrytych';
    if (items.some((li) => li.hidden)) return '„wszystko” nie pokazuje wszystkiego';
    return items.some((li) => li.dataset.cats.split(/\s+/).includes('drony')) || 'brak elementów z kategorii drony';
  });

  await check('mailtoEncodesPolish', () => {
    // 404.html celowo nie ładuje main.js (samodzielna strona) — tam nie ma czego sprawdzać
    if (!document.querySelector('script[src*="assets/js/main.js"]')) return 'skip';
    const build = window.ARIH && window.ARIH.buildMailto;
    if (!build) return 'brak window.ARIH.buildMailto';
    const url = build({ name: 'Zażółć', message: 'Zażółć gęślą jaźń\nDruga linia' }, 'kontakt@pawelstec.eu');
    if (!url.startsWith('mailto:kontakt@pawelstec.eu?')) return 'zły początek: ' + url.slice(0, 40);
    if (/[ąęłóśżźćń\s]/i.test(url)) return 'polskie znaki albo spacje niezakodowane';
    if (!url.includes('%0D%0A')) return 'nowe linie nie jako %0D%0A';
    return decodeURIComponent(url).includes('Zażółć gęślą jaźń') || 'treść zgubiona';
  });

  await check('formBuildsMailto', async () => {
    const form = document.querySelector('form[data-mailto]');
    if (!form) return 'skip';
    if (!window.ARIH || typeof window.ARIH.openMailto !== 'function') return 'brak window.ARIH.openMailto';
    const status = form.querySelector('.form__status');
    const before = status ? status.textContent : '';
    const fields = Array.from(form.elements).filter((el) => el.name);
    const saved = fields.map((el) => [el, el.value, el.checked]);
    let opened = null;
    const orig = window.ARIH.openMailto;
    window.ARIH.openMailto = (u) => { opened = u; };
    const submit = () => (form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true })));
    try {
      fields.forEach((el) => { if (el.type === 'checkbox') el.checked = false; else el.value = ''; });
      submit();
      await sleep(40);
      if (opened) return 'pusty formularz też otwiera pocztę';
      const set = (n, v) => { if (form.elements[n]) form.elements[n].value = v; };
      set('name', 'Jan Testowy');
      set('email', 'jan@example.com');
      set('message', 'Proszę o wycenę: dron, ślub — sobota');
      fields.forEach((el) => {
        if (!el.required) return;
        if (el.type === 'checkbox') el.checked = true;
        else if (!el.value && el.tagName === 'SELECT') el.selectedIndex = el.options.length > 1 ? 1 : 0;
        else if (!el.value) el.value = 'Test';
      });
      submit();
      await waitFor(() => opened && (!status || status.textContent.trim() !== ''));
    } finally {
      window.ARIH.openMailto = orig;
      saved.forEach(([el, v, c]) => { el.value = v; el.checked = c; });
    }
    const after = status ? status.textContent.trim() : '';
    if (status) status.textContent = before;
    if (!opened) return 'wypełniony formularz nie zbudował wiadomości';
    if (!opened.startsWith('mailto:' + form.dataset.mailto + '?')) return 'zły adresat: ' + opened.slice(0, 50);
    const text = decodeURIComponent(opened);
    if (!text.includes('Jan Testowy') || !text.includes('jan@example.com') || !text.includes('dron, ślub — sobota')) return 'brak danych w wiadomości';
    return after.length > 0 || 'brak komunikatu po wysłaniu';
  });

  await check('mailtoLongMessage', async () => {
    // Każdy polski znak to w adresie mailto: 6 znaków, więc kilkaset słów daje adres na tysiące znaków;
    // część programów pocztowych ucina albo ignoruje adresy dłuższe niż ok. 2000 znaków. Wtedy pełna
    // treść idzie do schowka, a w mailu jest prośba o wklejenie; bez schowka zostaje pełna treść.
    // Test podmienia schowek i otwieranie poczty.
    const form = document.querySelector('form[data-mailto]');
    if (!form) return 'skip';
    if (!window.ARIH || typeof window.ARIH.openMailto !== 'function') return 'brak window.ARIH.openMailto';
    const status = form.querySelector('.form__status');
    const before = status ? status.textContent : '';
    const fields = Array.from(form.elements).filter((el) => el.name);
    const saved = fields.map((el) => [el, el.value, el.checked]);
    const long = 'Zażółć gęślą jaźń, prosimy o film z naszego wydarzenia. '.repeat(40).trim();
    const orig = window.ARIH.openMailto;
    const clip = navigator.clipboard;
    const submit = () => (form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true })));
    const run = async (copyWorks) => {
      let opened = null;
      let copied = null;
      window.ARIH.openMailto = (u) => { opened = u; };
      if (clip) clip.writeText = copyWorks ? async (t) => { copied = t; } : async () => { throw new Error('test'); };
      document.execCommand = () => copyWorks;
      if (status) status.textContent = '';
      fields.forEach((el) => { if (el.type === 'checkbox') el.checked = false; else el.value = ''; });
      const set = (n, v) => { if (form.elements[n]) form.elements[n].value = v; };
      set('name', 'Jan Testowy');
      set('email', 'jan@example.com');
      set('message', long);
      fields.forEach((el) => {
        if (!el.required) return;
        if (el.type === 'checkbox') el.checked = true;
        else if (!el.value && el.tagName === 'SELECT') el.selectedIndex = el.options.length > 1 ? 1 : 0;
        else if (!el.value) el.value = 'Test';
      });
      submit();
      await waitFor(() => opened && (!status || status.textContent.trim() !== ''));
      return { url: opened, text: status ? status.textContent : '', copied };
    };
    let a;
    let b;
    try {
      a = await run(true);
      b = await run(false);
    } finally {
      window.ARIH.openMailto = orig;
      if (clip) delete clip.writeText;
      delete document.execCommand;
      saved.forEach(([el, v, c]) => { el.value = v; el.checked = c; });
      if (status) status.textContent = before;
    }
    if (!a.url) return 'formularz nie zbudował wiadomości';
    if (a.url.length > 2000) return 'adres mailto ma ' + a.url.length + ' znaków (program pocztowy może go uciąć)';
    if (!decodeURIComponent(a.url).includes('schowk')) return 'w mailu brak prośby o wklejenie treści ze schowka';
    if (!a.copied || !a.copied.includes(long)) return 'pełna treść nie trafiła do schowka';
    if (!/schowk/i.test(a.text) || !/wklej/i.test(a.text)) return 'komunikat nie mówi, że treść trzeba wkleić ze schowka';
    if (!b.url || !decodeURIComponent(b.url).includes(long)) return 'bez schowka w mailu nie ma pełnej treści';
    return /skopiuj/i.test(b.text) || 'bez schowka komunikat nie radzi skopiować treści z formularza';
  });

  await check('mapLoadsOnClick', async () => {
    // spec §7: mapa ładuje się dopiero po kliknięciu — wcześniej żadnego połączenia z OpenStreetMap
    const btn = document.querySelector('button[data-map]');
    if (!btn) return 'skip';
    const box = btn.parentElement;
    const early = performance.getEntriesByType('resource').some((e) => e.name.includes('openstreetmap'));
    if (box.querySelector('iframe') || early) return 'mapa wczytana przed kliknięciem';
    const src = btn.dataset.map;
    btn.click();
    await sleep(60);
    const frame = box.querySelector('iframe');
    if (!frame) return 'po kliknięciu brak mapy';
    if (frame.getAttribute('src') !== src) return 'zły adres mapy: ' + frame.getAttribute('src');
    if (!frame.title) return 'mapa bez tytułu';
    return document.activeElement === frame || 'fokus nie przeszedł na mapę';
  });

  await check('heroFallsBackWithoutVideo', () => {
    const hero = document.querySelector('.hero');
    if (!hero) return 'skip';
    const video = hero.querySelector('video.hero__video');
    if (video && video.classList.contains('is-ready')) return true;
    const active = hero.querySelectorAll('.hero__slide.is-active');
    if (active.length !== 1) return 'aktywnych slajdów: ' + active.length;
    const img = active[0].querySelector('img');
    return (visible(active[0]) && img && img.complete && img.naturalWidth > 0) || 'slajd niewidoczny lub zdjęcie się nie wczytało';
  });

  await check('heroVideoSkippedOnPhones', () => {
    // README: na telefonach (ekran węższy niż 900 px) film w tle nagłówka się nie wczytuje —
    // to do 8 MB na danych komórkowych; zostaje pokaz zdjęć. Na stronie testowej film udaje
    // plik z assets/video/ (data-video-test), bo prawdziwego hero.mp4 jeszcze nie ma.
    const hero = document.querySelector('.hero');
    if (!hero || !(hero.querySelector('video.hero__video') || hero.hasAttribute('data-video-test'))) return 'skip';
    const requested = performance.getEntriesByType('resource').some((e) => e.name.includes('/assets/video/'));
    if (window.matchMedia('(max-width: 899px)').matches) return !requested || 'telefon pobiera film z nagłówka';
    if (reduced || (navigator.connection && navigator.connection.saveData)) return 'skip';
    return requested || 'na komputerze film się nie wczytuje';
  });

  await check('heroRotates', async () => {
    const hero = document.querySelector('.hero');
    const slides = hero ? hero.querySelectorAll('.hero__slide') : [];
    if (slides.length < 2 || reduced) return 'skip';
    if (hero.querySelector('video.hero__video.is-ready')) return 'skip';
    const y = window.scrollY;
    jump(0);
    const before = hero.querySelector('.hero__slide.is-active');
    const step = parseInt(hero.dataset.interval, 10) || 6000;
    let after = before;
    for (let waited = 0; waited < step * 2 + 800 && after === before; waited += 200) {
      await sleep(200);
      after = hero.querySelector('.hero__slide.is-active');
    }
    jump(y);
    if (after === before) return 'slajd nie zmienił się po ' + (step * 2 + 800) + ' ms';
    return hero.querySelectorAll('.hero__slide.is-active').length === 1 || 'kilka aktywnych slajdów naraz';
  });

  await check('revealOnScroll', async () => {
    const items = Array.from(document.querySelectorAll('.reveal'));
    if (!items.length) return 'skip';
    const y = window.scrollY;
    const last = items[items.length - 1];
    last.scrollIntoView({ block: 'center', behavior: 'instant' });
    const shown = await waitFor(() => last.classList.contains('is-visible'));
    jump(y);
    const inViewNow = () => items.filter((el) => { const r = el.getBoundingClientRect(); return r.top < window.innerHeight * 0.8 && r.bottom > 0; });
    await waitFor(() => inViewNow().every((el) => el.classList.contains('is-visible')));
    const stuck = inViewNow().filter((el) => !el.classList.contains('is-visible'));
    if (!shown) return 'element po przewinięciu nadal ukryty';
    return stuck.length === 0 || stuck.length + ' elementów w widoku nadal ukrytych';
  });

  await check('scrollSpy', async () => {
    const links = Array.from(document.querySelectorAll('.toc a[href^="#"]'));
    if (links.length < 2) return 'skip';
    const link = links[1];
    const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
    if (!target) return 'brak sekcji ' + link.hash;
    const y = window.scrollY;
    target.scrollIntoView({ block: 'start', behavior: 'instant' });
    await waitFor(() => link.classList.contains('is-active'));
    await sleep(100);
    const active = links.filter((a) => a.classList.contains('is-active'));
    jump(y);
    await sleep(100);
    if (active.length !== 1) return 'aktywnych pozycji spisu: ' + active.length;
    return active[0] === link || 'aktywna pozycja ' + active[0].hash + ' zamiast ' + link.hash;
  });

  await check('copyButtons', async () => {
    const btn = document.querySelector('[data-copy]');
    if (!btn) return 'skip';
    const before = btn.textContent;
    btn.click();
    const changed = await waitFor(() => btn.textContent !== before);
    return changed || 'przycisk nie pokazał wyniku kopiowania';
  });

  await check('mascotRenders', async () => {
    const all = Array.from(document.querySelectorAll('[data-mascot]'));
    if (!all.length) return 'skip';
    for (const el of all) {
      const v = el.dataset.mascot;
      const svg = el.querySelector('svg');
      if (!svg) return v + ': brak <svg>';
      if (!svg.querySelector('[data-prop="' + v + '"]')) return v + ': brak rekwizytu [data-prop="' + v + '"]';
      const glasses = !!svg.querySelector('[data-prop="okulary"]');
      if (v === 'drony' && glasses) return 'drony: okulary zamiast gogli';
      if (v !== 'drony' && !glasses) return v + ': brak okularów';
      const btn = el.querySelector('button.mascot__btn');
      const speech = el.querySelector('.speech');
      if (!btn || !speech) return v + ': brak przycisku albo dymka';
      if (!btn.getAttribute('aria-label')) return v + ': przycisk bez nazwy';
      if (speech.getAttribute('aria-live') !== 'polite') return v + ': dymek bez aria-live="polite"';
      btn.click();
      const said = await waitFor(() => speech.classList.contains('is-visible') && speech.textContent.trim() !== '', 1000);
      if (!said) return v + ': klik nie pokazuje dymka';
      const lines = (el.dataset.lines || '').split('|').map((s) => s.trim()).filter(Boolean);
      if (lines.length && speech.textContent.trim() !== lines[0]) return v + ': dymek nie mówi pierwszej kwestii z data-lines';
      if (lines.length > 1) {
        btn.click();
        await sleep(30);
        if (speech.textContent.trim() !== lines[1]) return v + ': drugi klik nie pokazuje następnej kwestii';
      }
    }
    return true;
  });

  await check('yearCurrent', () => {
    const els = Array.from(document.querySelectorAll('[data-year]'));
    if (!els.length) return 'skip';
    const year = String(new Date().getFullYear());
    return els.every((el) => el.textContent.trim() === year) || 'rok w stopce inny niż ' + year;
  });

  await check('noBrokenImages', async () => {
    await sleep(300);
    const broken = Array.from(document.images).filter((img) => img.complete && img.getAttribute('src') && img.naturalWidth === 0);
    return broken.length === 0 || 'zepsute: ' + broken.slice(0, 3).map((i) => i.getAttribute('src')).join(', ');
  });

  return { page: location.pathname.split('/').pop() || 'index.html', width: window.innerWidth, pass, fail, skip };
};
