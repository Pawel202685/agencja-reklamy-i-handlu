# Strona Mobilnej Agencji Reklamy i Handlu

Strona firmy **Mobilna Agencja Reklamy i Handlu Dorota Stec** (Skowierzyn 221, NIP 8652588236):
foto i film dla firm, drony, grafika i druk, strony WWW, handel, śluby, realizacje, poradnik o muzyce z AI
i kontakt. Zwykły HTML, CSS i JavaScript, bez bibliotek i bez serwera.

**To wersja robocza.** Każda strona ma znacznik `noindex` (Google jej nie pokaże), a w kilku miejscach
są widoczne zastępniki „Miejsce na…”. Co zrobić przed startem: [Start na domenie](#start-na-domenie-lista-startowa).

## Jak obejrzeć stronę

- Najprościej: otwórz `index.html` w przeglądarce (działa wprost z dysku). Filmy z YouTube otwierają się wtedy
  w nowej karcie na youtube.com — odtwarzacz w stronie działa dopiero z serwera (podgląd niżej albo GitHub Pages).
- Z podglądem bez pamięci podręcznej (każda zmiana widoczna po odświeżeniu):

  ```bash
  python3 tools/serve.py
  ```

  i otwórz http://localhost:8080/

## Jak zmieniać treść

Gotowe strony (`*.html` w głównym folderze) składa skrypt z trzech części:

| Co zmieniasz | Gdzie |
|---|---|
| treść podstrony | `src/strony/<strona>.html` |
| nagłówek, stopka, `<head>` | `src/partials/` |
| dane firmy, pozycje menu, tytuły i opisy podstron, filmy YouTube, zdjęcia w realizacjach, odznaki | `tools/site_data.py` |
| strona błędu 404 | `src/404.html` |
| wygląd (kolory, fonty, układ) | `assets/css/style.css` (kolory i fonty na początku, w `:root`) |

Po zmianie zbuduj strony:

```bash
python3 tools/build.py
```

Gotowe pliki to zwykły HTML, więc można je też poprawiać ręcznie. Generator pamięta, co sam zapisał,
i **nie nadpisze strony zmienionej ręcznie** (wypisze „POMINIĘTO …”). Przenieś wtedy zmianę do `src/`
albo zbuduj wszystko od nowa: `python3 tools/build.py --force` (ręczne zmiany znikną).

Sprawdzenie, czy wszystko gra:

```bash
python3 -m unittest tools/test_build.py
```

```bash
python3 tools/check_site.py
```

Pierwsze polecenie uruchamia testy generatora i treści, drugie sprawdza gotowe strony: brakujące zdjęcia,
złe linki i kotwice, opisy zdjęć, jeden nagłówek `h1` na stronę. Wynik ma brzmieć „0 problemów”.
Testy zachowań w przeglądarce (menu, formularz, podgląd zdjęć, mapa) są w `tools/browser-checks.js`;
jak je uruchomić, piszemy na początku tego pliku.

## Podmiana zdjęć

Zdjęcia są w `assets/img/photos/`, każde w dwóch rozmiarach: `nazwa.jpg` (dłuższy bok do 1920 px)
i `nazwa-800.jpg` (800 px). Wymiary dużej wersji są w `assets/img/manifest.json`, np. `"photos/dron-07": [1920, 1281]`.

**Podmiana na inne zdjęcie pod tą samą nazwą:**

1. Wyeksportuj zdjęcie (np. z Lightrooma) w dwóch rozmiarach: 1920 px i 800 px na dłuższym boku, JPG około 75–80%,
   **bez danych o lokalizacji** (GPS) — najlepiej z metadanymi „tylko prawa autorskie”.
2. Nadpisz oba pliki pod tymi samymi nazwami.
3. Jeśli zmieniły się proporcje, popraw wymiary w `assets/img/manifest.json` (sprawdzisz je poleceniem
   `sips -g pixelWidth -g pixelHeight assets/img/photos/nazwa.jpg`) i zbuduj strony.

Skrypt `tools/fetch_assets.py` robi to samo automatycznie (zmniejsza, usuwa metadane, zapisuje wymiary),
ale pobiera od nowa wszystkie zdjęcia z listy `PHOTOS` — dopisz tam ścieżkę do swojego pliku i uruchom go,
gdy zmieniasz więcej zdjęć naraz.

**Nowe zdjęcie na stronie:** w `src/strony/<strona>.html` wstaw `{{img name="photos/nazwa" alt="Co widać na zdjęciu"}}`.
Zdjęcia w Realizacjach i galeriach dopisujesz do `PORTFOLIO` w `tools/site_data.py`.

**Twarze:** zdjęcia z rozpoznawalnymi twarzami (lista `FACE_PHOTOS` w `tools/site_data.py`) są tylko na
podstronie „Śluby”. Test pilnuje, żeby nie trafiły nigdzie indziej. Więcej portretów dodajcie tylko wtedy,
gdy zgody par obejmują agencję.

**Zastępniki do podmiany** (widoczne na stronie jako „Miejsce na…”):

| Strona | Co brakuje |
|---|---|
| Strona główna | logo Fundacji „Z Serca dla Serca” i trzech instytucji |
| Dla firm | zdjęcia: portret biznesowy w biurze, packshot na białym tle |
| Drony | numer operatora i uprawnienia pilota (wpisujemy tylko potwierdzone) |
| Grafika i druk | album lub fotoksiążka z realizacji; projekty: logo i identyfikacja, ulotka lub plakat, zaproszenia ślubne |
| Strony WWW | miejsce na kolejną stronę w portfolio |
| Handel | album lub fotoksiążka z realizacji |
| O nas | zdjęcia Doroty i Pawła, role i krótkie opisy, logo fundacji i instytucji, imię psa |

W kodzie zastępnik to `{{ph label="Miejsce na …"}}` albo `<span class="ph-inline">…</span>`: zastąp go zdjęciem
(`{{img …}}`) albo tekstem. Wszystkie znajdziesz poleceniem:

```bash
grep -rniE "miejsce na|wkrótce" src/strony
```

Inne rzeczy do podmiany, gdy będą gotowe:

- **Zrzuty ekranu stron w portfolio WWW** (`assets/img/web/`, 1920×1200): `dj-wesele-z-klasa` i `pawelstec` to na razie
  zdjęcia laptopa ze starej strony agencji, nie zrzuty ekranu. Lista stron jest w `WEBSITES` w `tools/site_data.py`.
- **Przykładowe projekty graficzne** (wizytówka, kalendarz, roll-up na przykładzie agencji) są podpisane
  „Przykładowy projekt”. Prawdziwe projekty dla klientów pokażcie tylko za ich zgodą.
- **Maskotka:** kolor sierści zmienisz w `assets/css/style.css`, w regule `.mascot` (`--fur`, `--fur-dark`, `--fur-light`).
  Imię psa wpiszesz w `src/strony/o-nas.html`.

## Filmy z drona

**Film w tle nagłówka strony głównej:** wgraj plik `assets/video/hero.mp4` (zalecenia są w `assets/video/README.txt`:
8–15 s, płynna pętla, bez dźwięku, 1920×1080, H.264, do ok. 8 MB) i **zbuduj strony** — generator wstawia film tylko
wtedy, gdy plik istnieje. Do tego czasu nagłówek pokazuje pokaz zdjęć z drona. Na telefonach (ekran węższy niż 900 px),
przy ustawieniu „ogranicz ruch” i w trybie oszczędzania danych film się nawet nie wczytuje — zostają zdjęcia.

**Filmy z YouTube** (ładowane dopiero po kliknięciu, z domeny youtube-nocookie.com) są na liście `VIDEOS`
w `tools/site_data.py`. Każdy ma:

- `id` — 11 znaków z adresu filmu (`youtube.com/watch?v=…`),
- `title`, `meta` — tytuł i podpis,
- `sets` — w których miejscach się pokazuje: `drony`, `firmowe`, `promo`, `rolki`, `wydarzenia`, `instytucje`,
  `teledyski`, `kolor`, `sluby`,
- `tall` — `True` dla filmów pionowych (shorts, rolki).

Nowy film z drona: dopisz pozycję z `"sets": {"drony"}` i zbuduj strony. Przycisk „Showreel” na stronie głównej
pokazuje film z `SITE["showreel"]` — podmień go na showreel firmowy, gdy będzie gotowy.

## Dane i e-mail

Wszystkie dane firmy są w jednym miejscu: `SITE` w `tools/site_data.py` (nazwa, adres, NIP, REGON, telefon,
godziny, e-mail, domena). Po zmianie zbuduj strony — dane zmienią się w stopce, w menu na telefonie, na stronie Kontakt,
w formularzach i w danych dla Google.

- **E-mail jest tymczasowy:** `kontakt@pawelstec.eu`. Gdy agencja będzie miała własny adres, wpisz go w `"email"`.
- **Godziny** są w dwóch miejscach: `"hours"` (tekst na stronie) i `"opening"` (te same godziny dla Google). Zmieniaj oba.
- **Formularze** (strona główna i Kontakt) nie wysyłają niczego na serwer: otwierają program pocztowy z gotową
  wiadomością, a jej treść kopiują też do schowka. Długiej wiadomości (powyżej ok. 1800 znaków w adresie `mailto:`)
  część programów pocztowych nie przyjmuje — wtedy mail otwiera się z tematem i danymi, a treść trzeba wkleić
  ze schowka (strona to podpowiada). Później można podpiąć usługę w rodzaju Formspree — wtedy
  trzeba zmienić formularz i dopisać informację o przetwarzaniu danych.
- **Mapa** na stronie Kontakt pokazuje okolicę (Sandomierz, Tarnobrzeg, Stalowa Wola), nie adres domu,
  i wczytuje się z OpenStreetMap dopiero po kliknięciu.

## Start na domenie (lista startowa)

Przed przeniesieniem strony na **agencjareklamyihandlu.pl**:

1. **Zdejmij noindex:** w `tools/site_data.py` ustaw `DRAFT = False` i zbuduj strony. (Strona 404 zostaje z `noindex` —
   tak ma być.)
2. **Ustaw e-mail agencji** w `SITE["email"]` (teraz tymczasowo `kontakt@pawelstec.eu`).
3. **Sprawdź ofertę Apple** na podstronie Handel: tekst powstał na podstawie wpisu ze stycznia 2025 na obecnej stronie
   agencji. Potwierdź, że oferta jest aktualna — albo zmień, albo usuń tę sekcję.
4. **Uprawnienia do lotów dronem:** wpisz numer operatora i potwierdzone uprawnienia pilota na podstronie Drony.
   Nic ponad to, co potwierdzone; nie obiecujemy lotów nad tłumem.
5. **Zgody na wizerunek:** portrety par są tylko na podstronie „Śluby”. Zanim dodacie zdjęcia z twarzami gdziekolwiek
   indziej, sprawdźcie, czy zgody obejmują agencję.
6. **Zastępniki:** podmień albo usuń wszystkie „Miejsce na…” (tabela w [Podmianie zdjęć](#podmiana-zdjęć)).
7. **Domena na GitHub Pages:** w ustawieniach repozytorium (Settings → Pages) wpisz domenę, ustaw rekordy DNS
   według aktualnej instrukcji GitHuba („Managing a custom domain for your GitHub Pages site”) i włącz „Enforce HTTPS”.
8. **Google Search Console:** dodaj domenę i zgłoś mapę witryny `https://agencjareklamyihandlu.pl/sitemap.xml`.
9. **Podgląd do udostępniania:** wklej adres w narzędziu do podglądu linków (np. Facebook Sharing Debugger)
   i sprawdź obrazek `assets/img/og-image.jpg`.

Stare adresy z obecnej strony na WordPressie po przenosinach pokażą stronę 404 z psem i linkami do nowych podstron.

## Publikacja na GitHub Pages (wersja testowa)

1. Załóż publiczne repozytorium i wgraj do niego zawartość tego folderu (z `index.html` na górze).
2. Settings → Pages → „Deploy from a branch”, gałąź `main`, folder `/ (root)`.
3. Strona będzie pod adresem `nazwa.github.io/repozytorium/`. Wszystkie linki są względne, więc działa tam tak samo
   jak na domenie. Strona 404 sama liczy adres startowy dla obu wariantów.

Plik `.nojekyll` mówi GitHubowi, żeby podał pliki bez przerabiania. Uwaga: w publicznym repozytorium każdy może
przeczytać wszystkie pliki — także `docs/` (projekt strony i źródła poradnika), `src/` i `tools/`. Jeśli projekt
ma zostać tylko u Was, nie wgrywajcie folderu `docs/`.

## Poradnik o muzyce z AI

- Opisuje stan na 2 grudnia 2026 r. (najważniejsze twierdzenia prawne i licencyjne sprawdzone ponownie 3 grudnia).
  Ceny narzędzi, licencje i przepisy szybko się zmieniają — przejrzyjcie go przynajmniej raz w roku i zmieńcie daty
  „stan na” razem z treścią.
- Przypisy to zwykły HTML w `src/strony/poradnik.html`: odnośnik `<sup class="fn"><a href="#zr-5" …>5</a></sup>`
  i źródło `<li id="zr-5">` na liście w części „Źródła”. Numery idą w kolejności pierwszego użycia, więc nowe źródło
  w środku tekstu oznacza przenumerowanie dalszych.
- Testy pilnują przypisów: każdy prowadzi do źródła, każde źródło jest użyte, numery są w kolejności, a każde źródło
  ma link `https://`.

## Brakujące dane

Nie blokują strony (są zastępniki), ale przydadzą się przed startem:

1. E-mail agencji.
2. Logo w wektorze (SVG, AI albo PDF), jeśli istnieje — teraz jest znak odrysowany na nowo (`assets/img/logo/arih-mark.svg`).
3. Zdjęcia Doroty i Pawła oraz role w zespole (kto prowadzi grafikę i strony, kto foto i film).
4. Imię psa, umaszczenie, najlepiej zdjęcie.
5. Dokładna nazwa i logo Fundacji „Z Serca dla Serca” oraz nazwy i logo instytucji, z którymi współpracujecie.
6. Numer operatora drona i potwierdzone uprawnienia.
7. Ujęcia z drona do tła (`hero.mp4`) i showreel firmowy.
8. Profile społecznościowe agencji (jeśli są inne niż Pawła).
9. Warunki współpracy do FAQ: terminy oddania, prawa do materiałów, dojazd, faktury, poprawki.
10. Kolejne strony do portfolio WWW i prawdziwe zrzuty ekranu dj-wesele-z-klasa.net.pl i pawelstec.eu.
11. Potwierdzenie, że oferta sprzętu Apple jest aktualna.
12. Zdjęcia i projekty z tabeli zastępników (portret w biurze, packshot, album, projekty graficzne).
