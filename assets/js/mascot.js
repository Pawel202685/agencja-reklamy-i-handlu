/* Maskotka: spaniel w okularach, „Dyrektor ds. morale”.
 * Rysunek wektorowy (SVG) wstawiany w <div class="mascot" data-mascot="…" data-lines="kwestia|kwestia">.
 * Warianty: aparat, drony, grafika, www, handel, sluby, muzyka, kontakt, zdziwiony
 * (lista zgodna z MASCOT_VARIANTS w tools/build.py).
 * Umaszczenie: zmienne CSS --fur, --fur-dark, --fur-light (domyślnie złoto-rudy cocker).
 * Mruga i rusza uszami (CSS), po kliknięciu mówi kolejną kwestię w dymku.
 * Test: tools/browser-checks.js → mascotRenders (strona testowa tools/fixtures/maskotka.html). */
(function () {
  'use strict';

  var ARIH = (window.ARIH = window.ARIH || {});

  // --- części wspólne -------------------------------------------------------------------
  const BODY =
    '<path class="m-fur" d="M58 252C58 206 82 176 120 176s62 30 62 76z"/>' +
    '<path class="m-fur-l" d="M96 252c2-36 12-54 24-54s22 18 24 54z"/>';

  const HEAD =
    '<path class="m-fur" d="M120 40C158 40 176 68 176 104C176 140 154 168 120 168C86 168 64 140 64 104C64 68 82 40 120 40Z"/>' +
    '<path class="m-fur-d" d="M90 56C90 40 104 32 114 40C118 28 136 28 140 40C152 34 162 46 156 58C144 50 102 50 90 56Z"/>' +
    '<path class="m-curl" d="M102 46q5-4 10 0M123 41q5-4 10 0M141 47q4-3 8 1"/>';

  const EARS =
    '<g class="mascot__ear mascot__ear--l"><g class="mascot__twitch">' +
    '<path class="m-fur-d" d="M80 62C60 64 48 84 50 108C44 120 50 130 46 142C40 156 50 166 44 180C42 196 56 208 72 204C84 202 90 192 88 180C92 166 84 156 88 142C92 128 86 118 90 104C92 88 92 72 80 62Z"/>' +
    '<path class="m-curl" d="M56 116q7 5 14 0M52 146q7 5 14 0M54 176q7 5 14 0M62 196q6 4 12 0"/></g></g>' +
    '<g class="mascot__ear mascot__ear--r"><g class="mascot__twitch">' +
    '<path class="m-fur-d" d="M160 62C180 64 192 84 190 108C196 120 190 130 194 142C200 156 190 166 196 180C198 196 184 208 168 204C156 202 150 192 152 180C148 166 156 156 152 142C148 128 154 118 150 104C148 88 148 72 160 62Z"/>' +
    '<path class="m-curl" d="M184 116q-7 5-14 0M188 146q-7 5-14 0M186 176q-7 5-14 0M178 196q-6 4-12 0"/></g></g>';

  const BROWS = {
    calm: '<path class="m-brow" d="M88 80q10-7 20-1M132 79q10-6 20 1"/>',
    up: '<path class="m-brow" d="M86 72q11-10 22-3M132 69q11-7 22 3"/>',
  };

  const EYES =
    '<g class="mascot__eyes"><circle class="m-ink" cx="100" cy="104" r="8.5"/><circle class="m-ink" cx="140" cy="104" r="8.5"/>' +
    '<circle class="m-white" cx="103" cy="101" r="2.8"/><circle class="m-white" cx="143" cy="101" r="2.8"/></g>';

  const MUZZLE =
    '<ellipse class="m-fur-l" cx="120" cy="140" rx="34" ry="26"/>' +
    '<ellipse class="m-blush" cx="88" cy="136" rx="7" ry="4"/><ellipse class="m-blush" cx="152" cy="136" rx="7" ry="4"/>' +
    '<path class="m-ink" d="M107 127C107 119 133 119 133 127C133 135 125 140 120 140C115 140 107 135 107 127Z"/>' +
    '<ellipse class="m-white m-shine" cx="114" cy="124" rx="4" ry="2.2"/>';

  const MOUTH = {
    happy:
      '<path class="m-pink" d="M113 150C113 162 127 162 127 150Z"/><path class="m-tongue" d="M120 152v6"/>' +
      '<path class="m-line" d="M120 140v6M120 146c-3 6-11 8-16 3M120 146c3 6 11 8 16 3"/>',
    smile: '<path class="m-line" d="M120 140v6M120 146c-3 6-11 8-16 3M120 146c3 6 11 8 16 3"/>',
    oh: '<path class="m-line" d="M120 140v5"/><ellipse class="m-ink" cx="120" cy="153" rx="5" ry="6.5"/>',
  };

  const GLASSES = (transform) =>
    '<g data-prop="okulary" class="mascot__glasses"' + (transform ? ' transform="' + transform + '"' : '') + '>' +
    '<path class="m-frame" d="M84 100L66 95M156 100L174 95M116 101q4-5 8 0"/>' +
    '<circle class="m-lens" cx="100" cy="104" r="16"/><circle class="m-lens" cx="140" cy="104" r="16"/>' +
    '<path class="m-glint" d="M90 98q4-6 10-7M130 98q4-6 10-7"/></g>';

  const paw = (p) =>
    '<g transform="translate(' + p[0] + ' ' + p[1] + ') rotate(' + p[2] + ')">' +
    '<ellipse class="m-fur" rx="17" ry="12.5"/><ellipse class="m-fur-l m-soft" cy="3" rx="11" ry="6"/>' +
    '<path class="m-toe" d="M-6 -6v7M0 -7v8M6 -6v7"/></g>';

  const heart = (x, y, s, cls) =>
    '<path class="' + cls + '" transform="translate(' + x + ' ' + y + ') scale(' + s + ')" ' +
    'd="M0 4C0-2 8-2 8 4C8-2 16-2 16 4C16 10 8 14 8 17C8 14 0 10 0 4Z"/>';

  const note = (x, y, delay) =>
    '<g class="mascot__float" style="animation-delay:' + delay + 's"><g transform="translate(' + x + ' ' + y + ')">' +
    '<ellipse class="m-ink" rx="6" ry="4.5" transform="rotate(-20)"/><path class="m-line" d="M5-1v-22l9 4"/></g></g>';

  // --- warianty: front = przed tułowiem (rekwizyt w łapach), head = na głowie (rusza się z głową) ---
  const VARIANTS = {
    aparat: {
      mouth: 'happy',
      paws: [[78, 214, -25], [162, 214, 25]],
      front:
        '<g data-prop="aparat">' +
        '<path class="m-strap" d="M80 182C70 162 72 150 78 138M160 182C170 162 168 150 162 138"/>' +
        '<path class="m-ink" d="M102 179l6-11h24l6 11z"/>' +
        '<rect class="m-ink-2" x="82" y="171" width="14" height="7" rx="2"/>' +
        '<rect class="m-ink" x="74" y="176" width="92" height="52" rx="10"/>' +
        '<circle class="m-ring" cx="120" cy="202" r="22"/><circle class="m-glass" cx="120" cy="202" r="15"/>' +
        '<circle class="m-glass-2" cx="120" cy="202" r="7"/><path class="m-glint" d="M111 195q4-5 10-5"/>' +
        '<circle class="m-rec mascot__rec" cx="154" cy="186" r="4"/>' +
        '<path class="m-flash mascot__flash" d="M70 160l5 11 12 2-9 8 2 12-10-6-10 6 2-12-9-8 12-2z"/></g>',
    },
    drony: {
      mouth: 'happy',
      glasses: false,
      paws: [[84, 218, -15], [156, 218, 15]],
      head:
        '<g data-part="gogle"><path class="m-strap" d="M64 101C70 95 78 93 82 95M158 95C162 93 170 95 176 101"/>' +
        '<rect class="m-ink" x="80" y="86" width="80" height="36" rx="13"/>' +
        '<rect class="m-visor" x="86" y="92" width="31" height="24" rx="7"/><rect class="m-visor" x="123" y="92" width="31" height="24" rx="7"/>' +
        '<path class="m-glint" d="M91 98l9-2M128 98l9-2"/><path class="m-line" d="M152 86l5-11"/>' +
        '<circle class="m-rec mascot__rec" cx="158" cy="73" r="3.2"/></g>',
      front:
        '<g data-prop="drony">' +
        '<rect class="m-ink" x="74" y="182" width="92" height="42" rx="15"/>' +
        '<circle class="m-ink-2" cx="98" cy="203" r="10"/><circle class="m-stick" cx="98" cy="201" r="5"/>' +
        '<circle class="m-ink-2" cx="142" cy="203" r="10"/><circle class="m-stick" cx="142" cy="201" r="5"/>' +
        '<rect class="m-screen" x="111" y="192" width="18" height="12" rx="2"/>' +
        '<path class="m-line" d="M156 184l12-24"/><circle class="m-rec" cx="169" cy="158" r="3.5"/>' +
        '<g class="mascot__hover"><g transform="translate(38 42)">' +
        '<path class="m-line" d="M-18 0h36M-18 0v-6M18 0v-6"/><rect class="m-ink" x="-9" y="-5" width="18" height="11" rx="4"/>' +
        '<ellipse class="m-prop mascot__spin" cx="-18" cy="-7" rx="11" ry="2.2"/>' +
        '<ellipse class="m-prop mascot__spin" cx="18" cy="-7" rx="11" ry="2.2"/>' +
        '<circle class="m-rec" cy="0.5" r="2"/></g></g></g>',
    },
    grafika: {
      mouth: 'smile',
      paws: [[86, 228, -15], [150, 192, 30]],
      front:
        '<g data-prop="grafika">' +
        '<g transform="rotate(-6 112 204)"><rect class="m-paper" x="70" y="176" width="84" height="56" rx="6"/>' +
        '<path class="m-line" d="M80 177v-7M92 177v-7M104 177v-7M116 177v-7M128 177v-7M140 177v-7"/>' +
        '<circle class="m-sketch" cx="96" cy="204" r="12"/><path class="m-sketch" d="M90 206l5-7 5 7M114 198h26M114 208h18M114 218h22"/></g>' +
        '<g transform="translate(118 214) rotate(-39)">' +
        '<path class="m-ink" d="M0 0L6-2.5V2.5Z"/><path class="m-wood" d="M6-2.5L16-6V6L6 2.5Z"/>' +
        '<rect class="m-rec" x="16" y="-6" width="44" height="12"/><path class="m-pencil-line" d="M16 0h44"/>' +
        '<rect class="m-metal" x="60" y="-6" width="5" height="12"/><rect class="m-pink" x="65" y="-6" width="8" height="12" rx="2"/></g></g>',
    },
    www: {
      mouth: 'happy',
      paws: [[92, 233, -8], [148, 233, 8]],
      front:
        '<g data-prop="www">' +
        '<rect class="m-ink" x="66" y="166" width="108" height="64" rx="7"/>' +
        '<rect class="m-display" x="72" y="172" width="96" height="52" rx="3"/>' +
        '<rect class="m-ink" x="72" y="172" width="96" height="8"/><circle class="m-rec" cx="78" cy="176" r="2"/>' +
        '<rect class="m-site" x="78" y="186" width="40" height="5" rx="2"/><rect class="m-site m-soft" x="78" y="195" width="30" height="3" rx="1.5"/>' +
        '<rect class="m-rec" x="78" y="204" width="22" height="8" rx="4"/>' +
        '<rect class="m-site-img" x="124" y="186" width="38" height="28" rx="3"/><path class="m-glass" d="M126 212l10-12 8 8 6-5 10 9z"/>' +
        '<path class="m-ink" d="M146 200v12l3-3 3 6 2.5-1.2-3-6h4.5z"/>' +
        '<path class="m-base" d="M54 230h132l-10 12H64z"/></g>',
    },
    handel: {
      mouth: 'happy',
      paws: [[80, 222, -20], [160, 222, 20]],
      front:
        '<g data-prop="handel">' +
        '<g transform="rotate(-10 114 180)"><rect class="m-ink" x="106" y="164" width="17" height="30" rx="3.5"/>' +
        '<rect class="m-screen" x="108.5" y="168" width="12" height="20" rx="1.5"/></g>' +
        '<g transform="rotate(12 137 177)"><rect class="m-paper" x="125" y="166" width="24" height="20" rx="1"/>' +
        '<path class="m-glass" d="M128 183l6-7 5 5 3-3 5 5z"/></g>' +
        '<path class="m-strap" d="M98 188C98 168 142 168 142 188"/>' +
        '<path class="m-bag" d="M82 186h76l6 50H76z"/><path class="m-line m-soft" d="M82 194h76"/>' +
        '<circle class="m-rec" cx="120" cy="214" r="11"/>' +
        '<path class="m-white" d="M120 208l1.9 3.8 4.2.6-3 3 .7 4.2-3.8-2-3.8 2 .7-4.2-3-3 4.2-.6z"/></g>',
    },
    sluby: {
      mouth: 'happy',
      paws: [[100, 228, -10], [140, 228, 10]],
      front:
        '<g data-prop="sluby">' +
        '<path class="m-gold" d="M120 178l-21-11v22zM120 178l21-11v22z"/><rect class="m-gold-d" x="114" y="172" width="12" height="12" rx="3"/>' +
        '<path class="m-ink-2" d="M102 208l4-15h28l4 15z"/><rect class="m-ink" x="100" y="207" width="40" height="25" rx="4"/>' +
        '<rect class="m-velvet" x="106" y="210" width="28" height="8" rx="3"/>' +
        '<circle class="m-ring-gold" cx="120" cy="201" r="7"/><path class="m-white" d="M120 189l4 4-4 4-4-4z"/>' +
        '<path class="m-spark" d="M134 186l4-4M138 194h5M131 180v-5"/>' +
        '<g class="mascot__float" style="animation-delay:.3s">' + heart(40, 60, 1, 'm-rec') + '</g>' +
        '<g class="mascot__float" style="animation-delay:1.6s">' + heart(184, 48, 0.8, 'm-gold') + '</g></g>',
    },
    muzyka: {
      mouth: 'happy',
      paws: [[96, 230, -8], [144, 230, 8]],
      head:
        '<g data-prop="muzyka"><path class="m-band" d="M60 104C54 8 186 8 180 104"/>' +
        '<rect class="m-ink" x="47" y="86" width="25" height="42" rx="11"/><rect class="m-ink" x="168" y="86" width="25" height="42" rx="11"/>' +
        '<rect class="m-cup" x="52" y="92" width="15" height="30" rx="7"/><rect class="m-cup" x="173" y="92" width="15" height="30" rx="7"/></g>',
      front: note(194, 78, 0) + note(36, 64, 1.4) + note(204, 44, 2.2),
    },
    kontakt: {
      mouth: 'happy',
      paws: [[82, 220, -20], [158, 220, 20]],
      front:
        '<g data-prop="kontakt">' +
        '<rect class="m-env" x="78" y="180" width="84" height="54" rx="6"/><path class="m-line" d="M80 185l40 28 40-28"/>' +
        heart(112, 206, 1, 'm-rec') +
        '<g class="mascot__hover"><path class="m-env" d="M176 64l34-14-12 26-8-7z"/><path class="m-line" d="M190 69l8-19"/></g></g>',
    },
    zdziwiony: {
      mouth: 'oh',
      brows: 'up',
      glassesTransform: 'rotate(-10 120 104) translate(-2 8)',
      paws: [[96, 228, -8], [144, 228, 8]],
      front:
        '<g data-prop="zdziwiony">' +
        '<g class="mascot__hover"><path class="m-q" d="M38 34c0-9 15-9 15-1 0 6-7 7-7 13"/><circle class="m-rec" cx="46" cy="54" r="2.6"/></g>' +
        '<g class="mascot__hover" style="animation-delay:-1.2s"><path class="m-q" d="M184 24c0-9 15-9 15-1 0 6-7 7-7 13"/><circle class="m-rec" cx="192" cy="44" r="2.6"/></g></g>',
    },
  };

  const LINES = {
    aparat: ['Hau! Jestem Dyrektorem ds. morale.', 'Uśmiech! Ja też się staram.', 'Psst… przycisk „Wycena” jest na górze strony.'],
    drony: ['Lecę! Ale nie nad tłumem — takie są zasady.', 'Z góry widać więcej. Na przykład smakołyki.'],
    grafika: ['Rysuję logo. Na razie wychodzi kość.', 'Kolory dobieramy razem. Ja głosuję na rudy.'],
    www: ['Klik, klik — i strona gotowa. Prawie.', 'Ta strona też jest nasza. Podoba się?'],
    handel: ['Pilnuję paczek. Nikt nie ruszy, nawet kurier.', 'Zamówienie? Merdam na „tak”.'],
    sluby: ['Od ślubów wszystko się zaczęło.', 'Na weselach byłem pierwszy w kolejce do tortu.'],
    muzyka: ['Ten bit to ja wyszczekałem.', 'AI pisze muzykę, ja oceniam: hau = dobre.'],
    kontakt: ['Wiadomość dostarczę osobiście. W zębach.', 'Telefon odbierają ludzie. Ja tylko merdam.'],
    zdziwiony: ['Hau? Tej strony nie ma.', 'Zgubiłem ją jak piłkę w krzakach.'],
  };

  function svg(name) {
    const v = VARIANTS[name];
    const glasses = v.glasses === false ? '' : GLASSES(v.glassesTransform);
    const delay = -(Math.random() * 5).toFixed(2);
    return (
      '<svg viewBox="0 0 240 252" aria-hidden="true" focusable="false" style="--blink-delay:' + delay + 's">' +
      BODY +
      '<g class="mascot__head">' + HEAD + EARS + BROWS[v.brows || 'calm'] + EYES + MUZZLE + MOUTH[v.mouth] +
      glasses + (v.head || '') + '</g>' +
      (v.front || '') +
      v.paws.map(paw).join('') +
      '</svg>'
    );
  }

  function render(el) {
    if (!el || el.dataset.ready) return;
    const name = VARIANTS[el.dataset.mascot] ? el.dataset.mascot : 'aparat';
    const own = (el.dataset.lines || '').split('|').map((s) => s.trim()).filter(Boolean);
    const lines = own.length ? own : LINES[name];
    el.dataset.ready = '1';
    // Stały szablon (warianty i tekst etykiety z tego pliku); kwestie z data-lines idą przez textContent.
    el.innerHTML =
      '<button type="button" class="mascot__btn" aria-label="Dyrektor ds. morale — kliknij, coś powie">' + svg(name) + '</button>' +
      '<p class="speech" aria-live="polite"></p>';
    const btn = el.querySelector('.mascot__btn');
    const speech = el.querySelector('.speech');
    let next = 0;
    let hide = null;
    btn.addEventListener('click', () => {
      speech.textContent = lines[next % lines.length];
      next += 1;
      speech.classList.add('is-visible');
      el.classList.remove('is-talking');
      void el.offsetWidth; // ponowne uruchomienie animacji
      el.classList.add('is-talking');
      clearTimeout(hide);
      hide = setTimeout(() => {
        speech.classList.remove('is-visible');
        el.classList.remove('is-talking');
      }, 5000);
    });
  }

  ARIH.mascot = { render: render, variants: Object.keys(VARIANTS) };
  document.querySelectorAll('[data-mascot]').forEach(render);
})();
