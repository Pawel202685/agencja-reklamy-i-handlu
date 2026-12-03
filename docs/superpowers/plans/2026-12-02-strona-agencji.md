# Strona agencji ARiH — plan budowy

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Statyczna, wielostronicowa strona „Mobilna Agencja Reklamy i Handlu Dorota Stec" w kierunku C (hybryda), gotowa do GitHub Pages i późniejszego przeniesienia na agencjareklamyihandlu.pl.

**Architecture:** Źródła stron (`src/strony/*.html`, sama treść `<main>`) + wspólne fragmenty (`src/partials/`) + dane (`tools/site_data.py`) składa skrypt `tools/build.py` w gotowe pliki `*.html` w katalogu głównym. Wynik to zwykły HTML/CSS/JS bez zależności. Testy: `tools/test_build.py` (unittest dla generatora), `tools/check_site.py` (walidator gotowej strony), `tools/browser-checks.js` (testy zachowań uruchamiane w przeglądarce).

**Tech Stack:** HTML5, CSS (custom properties, grid, clamp), vanilla JS (ES2018, `defer`), Python 3.9 standard library (bez pakietów), `sips` (macOS) do zdjęć, Google Fonts (Bricolage Grotesque, Instrument Serif, Manrope).

**Spec:** `docs/projekt-strony.md` (wersja 2). Fakty do poradnika: `docs/poradnik-zrodla.md`.

**Bez commitów:** folder nie jest repozytorium git; commit/push dopiero na prośbę Pawła (przy publikacji na GitHubie).

## Global Constraints

- Język `pl`, poprawne polskie znaki; fonty z podzbiorem latin-ext.
- Wyłącznie ścieżki względne (żadnych `href="/…"`, `src="/…"`); strona działa z `file://`, z `nazwa.github.io/repo/` i z domeny.
- Kolory: `--ink #0F0E0D`, `--ink-2 #1A1918`, `--paper #F4F1EC`, `--paper-2 #EAE5DD`, `--rec #FF4D2E` (kształty, przyciski z ciemnym tekstem), `--rec-deep #C2341A` (tekst akcentu na jasnym), `--rec-soft #FF8A70` (kursywa na ciemnym), `--gold #C9A46A` (tylko nagrody/śluby/logo w stopce).
- Fonty: nagłówki Bricolage Grotesque 600–800, wyróżnienia Instrument Serif italic, tekst Manrope 400–700.
- Dane firmy: Mobilna Agencja Reklamy i Handlu Dorota Stec · Skowierzyn 221, 37-415 Skowierzyn · NIP 8652588236 · REGON 540436073 · tel. 608 751 340 · pn–pt 9:00–17:00 · e-mail tymczasowy kontakt@pawelstec.eu · domena https://agencjareklamyihandlu.pl/ · hasło „Twój sukces, nasza kreatywność".
- Wersja robocza: każda strona ma `<meta name="robots" content="noindex, nofollow">` (zdejmujemy przy starcie — README).
- Bez zmyśleń: żadnych cen, liczb klientów, opinii, certyfikatów; brakujące rzeczy = widoczny zastępnik `.ph` lub „ustalamy indywidualnie".
- Na podstronach innych niż `sluby.html`: zdjęcia bez rozpoznawalnych twarzy.
- Drony: bez certyfikatów i bez obietnic lotów nad tłumem; slot na numer operatora.
- YouTube tylko po kliknięciu (`youtube-nocookie.com`), żadnych skryptów śledzących.
- Animacje wyłączane przez `prefers-reduced-motion: reduce`.

## Review Focus

1. **Wąskie telefony (360 px):** długie słowa („Fotoprodukty", „Mobilna Agencja Reklamy i Handlu") i menu nie mogą wywoływać poziomego przewijania — test `noHorizontalScroll` w Task 4, uruchamiany na każdej stronie w Task 12.
2. **Brak pliku `assets/video/hero.mp4`:** nagłówek pokazuje pokaz zdjęć, bez pustego czarnego pola i bez błędów w konsoli — test `heroFallsBackWithoutVideo` w Task 4.
3. **Podkatalog GitHub Pages / `file://`:** linki i zasoby działają spod dowolnej ścieżki — test `no_root_relative_paths` w Task 1.
4. **Polskie znaki w formularzu:** wiadomość z „ąęłóśżźćń" trafia do programu pocztowego bez krzaków — test `mailtoEncodesPolish` w Task 4.
5. **Klawiatura:** menu mobilne, rozwijana „Oferta" i podgląd zdjęć otwierają się Enterem i zamykają Esc, fokus wraca na przycisk — testy `menuKeyboard`, `lightboxEsc` w Task 4.

---

### Task 1: Generator i walidator

**Files:**
- Create: `tools/site_data.py`, `tools/build.py`, `tools/check_site.py`, `tools/test_build.py`
- Create: `src/partials/head.html`, `src/partials/header.html`, `src/partials/footer.html`, `src/strony/index.html` (tymczasowo jedno `<h1>`)

**Interfaces:**
- Produces (`tools/site_data.py`): `SITE: dict` (klucze: `name_full, name, short, owner, phone, phone_href, email, street, postal, city, nip, regon, hours, domain, youtube, slogan`), `PAGES: list[dict]` (`file, src, title, description, nav, mascot`), `NAV: list[tuple[label, file]]` + `OFFER: list[tuple[label, file]]`, `VIDEOS: list[dict]` (`id, title, meta, sets: set[str], tall: bool`), `WEBSITES: list[dict]` (`name, url, img, year, desc`), `PORTFOLIO: list[dict]` (`img, alt, cats: set[str]`).
- Produces (`tools/build.py`): `render(text: str, page: dict) -> str` (podstawia `{{site.KEY}}`, `{{page.KEY}}`, skróty), `shortcode(name: str, attrs: dict, page: dict) -> str`, `nav_html(active_file: str) -> str`, `build(root: Path) -> list[Path]`. Skróty: `yt id title meta tall`, `img name alt sizes class`, `ph label ratio`, `mascot variant lines`, `icon name`, `videos set`, `websites`, `portfolio`.
- Produces (`tools/check_site.py`): `check_page(path: Path, root: Path) -> list[str]`, `main(root: Path) -> int`.

- [ ] **Step 1: Napisz testy generatora** — `tools/test_build.py` (unittest):
  - `test_site_placeholders`: `render("{{site.phone}}", page)` == `"608 751 340"`.
  - `test_unknown_key_fails`: `render("{{site.nope}}", page)` rzuca `KeyError`.
  - `test_yt_shortcode`: wynik zawiera `data-yt="zwTnBG8vDq8"`, `i.ytimg.com/vi/zwTnBG8vDq8/hqdefault.jpg`, `type="button"`, `aria-label="Odtwórz film: …"`; dla `tall="1"` klasa `yt--tall`.
  - `test_nav_active`: `nav_html("drony.html")` zawiera `aria-current="page"` dokładnie raz, przy `drony.html`, a przycisk „Oferta" ma klasę `is-active`.
  - `test_no_leftover_braces`: po `render` całej strony brak `{{`.
- [ ] **Step 2: Napisz testy walidatora** — w tym samym pliku na małych stronach w katalogu tymczasowym: `test_missing_img_reported`, `test_root_relative_reported` (`href="/kontakt.html"` → błąd), `no_root_relative_paths`, `test_missing_alt_reported`, `test_two_h1_reported`, `test_bad_anchor_reported` (`kontakt.html#brak`), `test_bad_yt_id_reported` (`data-yt="abc"`).
- [ ] **Step 3: Uruchom** `python3 -m unittest tools/test_build.py -v` → FAIL (brak modułów).
- [ ] **Step 4: Zaimplementuj** `site_data.py`, `build.py`, `check_site.py` i partiale. Skróty: wyrażenie `\{\{(\w+)((?:\s+[\w-]+="[^"]*")*)\s*\}\}`; atrybuty `([\w-]+)="([^"]*)"`. `img` czyta wymiary z `assets/img/manifest.json` (`{"photos/nazwa": [w, h]}`), wypisuje `src` 800 px + `srcset` 800w/1920w, `width/height`, `loading="lazy" decoding="async"`. Walidator: `html.parser`, lista zezwolonych zewnętrznych źródeł zasobów: `fonts.googleapis.com`, `fonts.gstatic.com`, `i.ytimg.com`.
- [ ] **Step 5: Uruchom** testy → PASS; `python3 tools/build.py && python3 tools/check_site.py` → `0 problemów`.

### Task 2: Zdjęcia, odznaki, logo

**Files:**
- Create: `tools/fetch_assets.py`, `assets/img/manifest.json`, `assets/img/photos/*.jpg`, `assets/img/badges/*`, `assets/img/web/*.jpg`, `assets/img/logo/arih-mark.svg`, `assets/img/favicon.svg`, `assets/img/og-image.jpg`, `assets/video/README.txt`

**Interfaces:**
- Produces: nazwy w `manifest.json` w formie `photos/<nazwa>` (bez rozszerzenia), każda w dwóch plikach: `<nazwa>.jpg` (≤1920 px dłuższy bok, jakość 78) i `<nazwa>-800.jpg`. Logo jako `<svg viewBox="0 0 120 120">` z `stroke="currentColor"`.

- [ ] **Step 1: Test** — `test_manifest_complete` w `tools/test_build.py`: każda pozycja `PORTFOLIO` i każde `{{img name=…}}` w `src/strony/*.html` ma wpis w manifeście i oba pliki istnieją.
- [ ] **Step 2: Uruchom** → FAIL.
- [ ] **Step 3: Zaimplementuj** `fetch_assets.py`: lista `(url, nazwa)` — pawelstec.eu `/wp-content/uploads/oferta/*` (dron, wnętrza, detale, studniówka, kadr z planu, portrety tylko do `sluby`), `/2020/01/ślubne_dron_fotograf_ślub_00NN.jpg`, agencjareklamyihandlu.pl: `DJI_0036…`, `DJI_0006…` (Sandomierz), `web1.jpg` (dj-wesele-z-klasa), `w3.jpg` (djmm), `web2.jpg` (pawelstec), odznaki z `/uploads/oferta/logo/`. Pobieranie `urllib`, konwersja i zmniejszanie `sips -s format jpeg -s formatOptions 78 -Z 1920`, wymiary `sips -g pixelWidth -g pixelHeight`. Logo: odrysowane wektorowo z obecnego PNG (koło + 5 budynków z liniami okien). OG 1200×630 kadrowane z ujęcia z drona.
- [ ] **Step 4: Uruchom** fetch, testy → PASS.

### Task 3: System wizualny i szkielet (CSS + nagłówek/stopka)

**Files:**
- Create: `assets/css/style.css`; Modify: `src/partials/*.html`

**Interfaces:**
- Produces klasy: `.container`, `.section`, `.section--dark`, `.section--paper`, `.section--white`, `.eyebrow` (z `.rec-dot`), `.lead`, `.it` (kursywa Instrument Serif), `.btn`, `.btn--rec`, `.btn--ghost`, `.btn--light`, `.grid-2/3/4`, `.card`, `.service-card`, `.frame` (narożniki wizjera), `.ph`, `.yt`, `.yt--tall`, `.reel-strip`, `.marquee`, `.badge-row`, `.browser`, `.gear`, `.steps`, `.faq`, `.cta-band`, `.form`, `.lightbox`, `.filters`, `.portfolio-grid`, `.mascot`, `.speech`, `.toc`, `.callout`, `.hero`, `.page-hero`, `.reveal`, `.site-header`, `.nav`, `.mobile-menu`, `.site-footer`.

- [ ] **Step 1: Test** — `test_css_contract` (unittest): `style.css` zawiera każdą klasę z listy powyżej, wszystkie zmienne kolorów z Global Constraints i blok `@media (prefers-reduced-motion: reduce)`.
- [ ] **Step 2: Uruchom** → FAIL. **Step 3:** napisz CSS (mobile-first; progi 600/900/1200 px; ziarno filmowe jako inline SVG w `background-image`). **Step 4:** test → PASS; zbuduj i obejrzyj `index.html` w przeglądarce (1440 px i 375 px): nagłówek przezroczysty nad ciemną sekcją, po przewinięciu pełny; stopka z danymi firmy.

### Task 4: Zachowania (main.js) + testy przeglądarkowe

**Files:**
- Create: `assets/js/main.js`, `tools/browser-checks.js`

**Interfaces:**
- Consumes: znaczniki z Task 3 i skróty z Task 1.
- Produces: `initHeader()`, `initNav()`, `initReveal()`, `initHero()`, `initYouTube()`, `initLightbox()`, `initFilters()`, `initForm()`, `initScrollSpy()`, `initYear()`; hooki HTML: `[data-nav-toggle]`, `#menu`, `.nav__drop > button[aria-expanded]`, `.hero__slide`, `video.hero__video`, `.yt[data-yt]`, `[data-lightbox] a`, `.filters [data-filter]`, `.portfolio-grid [data-cats]`, `form[data-mailto]` (pola `name, email, phone, service, date, message`), `[data-year]`, `.toc a`. Formularz: `buildMailto(fields: object, to: string) -> string` dostępne jako `window.ARIH.buildMailto`.
- `tools/browser-checks.js`: jedno wyrażenie async zwracające `{pass: string[], fail: string[]}`.

- [ ] **Step 1: Napisz** `browser-checks.js` z testami: `noHorizontalScroll` (`scrollWidth <= innerWidth`), `menuKeyboard` (klik toggle → `aria-expanded="true"`, Esc → `"false"` i fokus na przycisku), `ytFacade` (klik `.yt` → iframe z `youtube-nocookie.com/embed/<id>?autoplay=1`), `lightboxEsc` (otwarcie, Esc zamyka, fokus wraca), `filtersWork` (filtr „drony" ukrywa elementy bez kategorii), `mailtoEncodesPolish` (`decodeURIComponent` z `buildMailto({message:"Zażółć gęślą jaźń"})` zawiera ten tekst), `heroFallsBackWithoutVideo` (bez pliku wideo widoczny `.hero__slide.is-active`), `noConsoleErrors` (sprawdzane przez czytnik konsoli).
- [ ] **Step 2:** uruchom na `index.html` → FAIL. **Step 3:** napisz `main.js`. **Step 4:** testy → PASS (testy zależne od treści przechodzą na stronach, które mają dany element).

### Task 5: Maskotka

**Files:** Create: `assets/js/mascot.js`

**Interfaces:** `window.ARIH.mascot.render(el: HTMLElement) -> void` — czyta `data-mascot` ∈ `{aparat, drony, grafika, www, sluby, muzyka, kontakt, handel, zdziwiony}`, `data-lines` (rozdzielone `|`); kolor sierści przez `--fur`, `--fur-dark`, `--fur-light` (domyślnie złoto-rudy cocker).

- [ ] **Step 1: Test** w `browser-checks.js`: `mascotRenders` — każdy `[data-mascot]` ma `<svg>` z grupą `[data-prop="<wariant>"]`, okulary `[data-prop="okulary"]` we wszystkich wariantach poza `drony` (tam gogle FPV); klik → `.speech` z tekstem, `aria-live="polite"`.
- [ ] **Step 2:** FAIL. **Step 3:** narysuj psa (głowa, długie falujące uszy, pysk, nos, oczy z błyskiem, łapy), rekwizyty, mruganie (CSS), ruch uszu po najechaniu. **Step 4:** PASS + obejrzenie wszystkich wariantów na jednej stronie testowej w przeglądarce.

### Task 6: Strona główna

**Files:** Modify: `src/strony/index.html`, `tools/site_data.py` (VIDEOS, WEBSITES)

- [ ] **Step 1:** test `test_home_sections` (unittest): zbudowany `index.html` ma sekcje o id `hero, uslugi, korzenie, filmy, rolki, drony, www, grafika, nagrody, sprzet, maskotka, proces, faq, kontakt` w tej kolejności.
- [ ] **Step 2:** FAIL. **Step 3:** treść wg spec §6 (strona główna, 15 punktów). Hero: slajdy z ujęć dronowych i wnętrz (bez twarzy), `<video class="hero__video">` z `assets/video/hero.mp4`, przyciski „Zamów wycenę" (→ `kontakt.html`) i „▶ Showreel" (`.yt` z filmem `5uKmi5SuaZA`). Filmy firmowe: `zwTnBG8vDq8, qel6f2Tt6aw, yedyL7U-MDM, 8kKFbJrIL1k, IB8OJrPq42E`. Rolki: `wAdY1t8OZ2c, 5OR7ZEbxOoI, IcVpGAJWk9k, p1i9M2wtu4g, bJaCt7YG59Q, m4BiA6-ZQMg`. WWW: djmm.pl, dj-wesele-z-klasa.net.pl, pawelstec.eu + kafel „Twoja strona?". **Step 4:** PASS, walidator 0 problemów, oglądanie 1440/375.

### Task 7: Dla firm + Drony

**Files:** Create: `src/strony/dla-firm.html`, `src/strony/drony.html`

- [ ] Testy `test_page_has(dla-firm.html: ids foto, wideo, wydarzenia, postprodukcja, proces, faq)`, `test_page_has(drony.html: ids flota, zastosowania, galeria, filmy, bezpieczenstwo)`; FAIL → treść (spec §6; wydarzenia: `a5SUQwZuKx4`, `IB8OJrPq42E`; teledyski Level Band: `_cgzj8y4A-o, P7MbJIY6YyU, YFyp9b9VrdI, 8kKFbJrIL1k, SGuNRsEFTdY`; kolor: `dBiIC1a07r0`; drony: `Po9ePSSH9Ko, xR44lRRoObI, pxyMrMsv-BI`; flota ze specyfikacją: Inspire 2 + Zenmuse X5S — matryca Micro 4/3, 5.2K CinemaDNG/ProRes; Avata 360 — 360° w 8K/60 kl./s, FPV; Mini 5 Pro — 1-calowa matryca, kompakt) → PASS + walidator.

### Task 8: Grafika i druk + Strony WWW + Handel

**Files:** Create: `src/strony/grafika.html`, `src/strony/strony-www.html`, `src/strony/handel.html`

- [ ] Testy `test_page_has` (grafika: `identyfikacja, druk, social, fotoprodukty, projekty`; strony-www: `co-dostajesz, proces, portfolio`; handel: `apple, fotoprodukty, druk`); FAIL → treść (projekty-koncepcje wizytówki/kalendarza/banera jako HTML+CSS w barwach agencji, podpisane „przykładowy projekt"; Apple bez cen i bez zdjęć produktów, z dopiskiem o aktualności oferty w README) → PASS + walidator.

### Task 9: Śluby + Realizacje + O nas

**Files:** Create: `src/strony/sluby.html`, `src/strony/realizacje.html`, `src/strony/o-nas.html`; Modify: `tools/site_data.py` (PORTFOLIO)

- [ ] Testy: `sluby.html` ids `korzenie, filmy, galeria, nagrody` i link do `https://www.pawelstec.eu/`; `realizacje.html` ma filtry `wszystko, filmy, rolki, wydarzenia, drony, sluby, zdjecia, grafika, www` i każdy element `[data-cats]` ma co najmniej jedną z tych kategorii; `o-nas.html` ids `historia, zespol, sprzet, nagrody, wspolprace, maskotka`. FAIL → treść (śluby: `TolWCqFZxlk, 5uKmi5SuaZA, pxyMrMsv-BI, OPVAfhJt6wM, 65Yx9uiZyJU, 1M4XlApc7QM`; sprzęt: Nikon Z8, ZR, Zf, 2× Z6 III, obiektywy, DJI Osmo Pocket 4P, 3 drony; nagrody: Orły Fotografii 2025 złoto i 2026 laureat, Wesele z Klasą 2025/2026, ISPWP, MyWed, WEVA, Wevsy; współprace: Fundacja „Z Serca dla Serca", realizacje dla szkoły i orkiestry jako realizacje) → PASS + walidator.

### Task 10: Poradnik — muzyka z AI

**Files:** Create: `src/strony/poradnik.html`

- [ ] **Step 1:** Sprawdź w źródłach (WebFetch/przeglądarka) twierdzenia oznaczone w `docs/poradnik-zrodla.md` jako prawne/licencyjne, które trafią do tekstu: Suno v6 i limity pobrań, brak pobrań w Udio, art. 50 AI Act od 2.08.2026, wyrok SO Warszawa 13.11.2026 (nieprawomocny), zasady YouTube dla treści syntetycznych. Odrzuć to, czego nie da się potwierdzić.
- [ ] **Step 2:** test `test_page_has(poradnik.html: ids narzedzia, krok-po-kroku, prompty, po-polsku, licencje, prawo, platformy, bledy, faq)` + spis treści z linkami do tych id; FAIL → treść (data „stan na 2 grudnia 2026", zastrzeżenie „to nie porada prawna", źródła w przypisach) → PASS + walidator.

### Task 11: Kontakt, 404, README, mapa witryny

**Files:** Create: `src/strony/kontakt.html`, `404.html` (samodzielny: wbudowany CSS, linki przez `<base>` liczone skryptem), `README.md`, `sitemap.xml`, `.nojekyll`

- [ ] Testy: `kontakt.html` ma `form[data-mailto]` z polami `name, email, message` (required), dane firmy (NIP, REGON, adres, telefon `tel:+48608751340`), JSON-LD z `"@type": "ProfessionalService"` parsujące się jako JSON; `sitemap.xml` zawiera każdą stronę z `PAGES` pod `https://agencjareklamyihandlu.pl/`; README ma sekcje „Podmiana zdjęć", „Filmy z drona", „Dane i e-mail", „Start na domenie" (lista: zdjąć noindex, ustawić e-mail, sprawdzić ofertę Apple, uprawnienia dronów, zgody na wizerunek). FAIL → implementacja → PASS + walidator.

### Task 12: Weryfikacja całości

- [ ] `python3 -m unittest tools/test_build.py -v` → wszystkie PASS.
- [ ] `python3 tools/build.py && python3 tools/check_site.py` → `0 problemów`.
- [ ] Serwer lokalny (`.claude/launch.json`, `python3 -m http.server 8080`), dla każdej z 12 stron: `browser-checks.js` przy 1440 px i 360 px → brak `fail`; czytnik konsoli bez błędów; zrzuty ekranu strony głównej, Dron, Dla firm i Kontaktu (desktop + telefon).
- [ ] Przegląd całości przez świeżego recenzenta (subagent) pod kątem zgodności ze spec i anty-celów (zmyślone treści, twarze par poza „Śluby", obietnice dronowe).
