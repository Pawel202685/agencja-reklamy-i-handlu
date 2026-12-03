# Projekt strony — agencja reklamy i handlu Doroty

Wersja 2 · 2 grudnia 2026 · kierunek wyglądu: **C (hybryda)** · po recenzji i po danych firmy

Dokument opisuje, co budujemy i dlaczego, tak żeby dało się z niego zaplanować pracę bez dopytywania. Oznaczenia: **[Wasze]** — ustalone przez Pawła; **[propozycja]** — moja decyzja, do poprawienia.

---

## 1. Po co ta strona

- **[Wasze]** Strona firmy Doroty: **Mobilna Agencja Reklamy i Handlu Dorota Stec**, Skowierzyn 221, 37-415 Skowierzyn, NIP 8652588236, REGON 540436073, jednoosobowa działalność od 4 stycznia 2025. Docelowo zastąpi obecną stronę na **agencjareklamyihandlu.pl** (dziś szablon WordPressa z treściami demo). Ma **przyciągać klientów, głównie biznesowych**.
- Z obecnej strony agencji bierzemy: telefon **608 751 340**, godziny pracy (pn–pt 9:00–17:00), hasło „Twój sukces, nasza kreatywność", logo ARiH, realizacje WWW i zdjęcia „Sandomierz z lotu drona" oraz ofertę sprzętu Apple (wpis ze stycznia 2025).
- **[Wasze]** Śluby to Wasze korzenie: zanim powstała firma, fotografowaliście i filmowaliście śluby. Na śluby macie już osobne strony (pawelstec.eu), więc tu ślubny dorobek jest **dowodem profesjonalizmu**, a nie główną ofertą. Klient biznesowy, który widzi film ślubny w 8K, widzi jakość.
- **[Wasze]** Strona ma być „dowalona" — wszystko, co może być: pełna oferta, portfolio, nagrody, współprace, sprzęt, poradnik, maskotka.
- **[Wasze]** Na start hosting na GitHubie (GitHub Pages). Prawdziwe zdjęcia firmowe dojdą później — do tego czasu zastępniki.

**Sukces:** właściciel firmy, który wejdzie na stronę, w kilka sekund rozumie: „robią foto, film, drony, grafikę i strony na najwyższym poziomie, sprawdzili się w najtrudniejszych warunkach (śluby na żywo, bez dubli), łatwo się z nimi skontaktować" — i wysyła zapytanie. A Wy patrzycie na stronę i mówicie „genialna".

## 2. Cele, nie-cele, anty-cele

**Cele**
1. Prowadzić ofertą dla firm: foto (portret, architektura i wnętrza, produkt i detal, reportaż z wydarzeń), wideo (filmy reklamowe, rolki, filmy promocyjne, nagrania wydarzeń i koncertów, teledyski), drony, grafika i druk, strony WWW.
2. Udowodnić jakość: filmy z kanału YouTube, zdjęcia z pawelstec.eu, nagrody (Orły Fotografii 2025 i 2026), certyfikaty i członkostwa, współprace (fundacja, instytucje), portfolio stron WWW **na stronie głównej**.
3. Pokazać sprzęt (Nikon Z8, ZR, Zf, 2× Z6 III, obiektywy, DJI Osmo Pocket 4P, drony DJI Inspire 2 + Zenmuse X5S, DJI Avata 360, DJI Mini 5 Pro).
4. Dać stronie charakter: spaniel-maskotka w okularach, który „coś robi" na każdej podstronie.
5. Poradnik „Jak stworzyć muzykę z AI".
6. Łatwa podmiana treści: dane firmy w jednym schemacie, zastępniki wyraźnie oznaczone, instrukcja w README.

**Nie-cele** [propozycja]
- Nie robimy strony rezerwacji ślubów ani cennika ślubnego (od tego jest pawelstec.eu — linkujemy tam).
- Bez panelu do edycji (CMS), bez sklepu i płatności online, mimo „handlu" w nazwie.
- Bez bloga z wieloma wpisami — poradnik to jeden obszerny artykuł (struktura pozwala dodać kolejne).
- Na razie tylko po polsku.

**Anty-cele** — porażka, nawet jeśli strona „działa":
- Strona wygląda jak romantyczna strona fotografa ślubnego i klient biznesowy ucieka.
- Zmyślone treści udające prawdziwe: opinie, statystyki („500 realizacji"), ceny, logotypy klientów, zdjęcia stockowe podpisane jako Wasze realizacje. Czego nie wiemy — zostaje widocznym zastępnikiem.
- Wolne ładowanie (filmy 8K wgrane na stronę, ciężkie skrypty). YouTube ładuje się dopiero po kliknięciu.
- Rozjeżdża się na telefonie.

## 3. Ograniczenia

- Statyczne HTML + CSS + JavaScript bez frameworków; działa na GitHub Pages, także pod adresem `nazwa.github.io/repozytorium/` (tylko linki względne).
- Język polski z poprawnymi znakami (fonty z polskimi znakami).
- Edycja bez narzędzi do budowania — zwykłe pliki.
- Zdjęcia: z pawelstec.eu (zgoda Pawła), zmniejszone i skompresowane. Filmy: osadzone z kanału YouTube @pawestec2837 (bez pobierania). Ujęcia z drona do tła Paweł przygotuje sam — strona ma na nie gotowe miejsca (`assets/video/…`, z obrazkiem zastępczym, dopóki pliku nie ma).
- Formularz kontaktowy bez serwera: otwiera program pocztowy z gotową wiadomością; później można podpiąć usługę typu Formspree.
- Prywatność: YouTube dopiero po kliknięciu (domena youtube-nocookie), bez śledzenia i bez ciasteczek analitycznych → nie potrzeba banera cookies.
- Dostępność: kontrast, obsługa klawiaturą, opisy zdjęć, ograniczenie animacji dla osób, które to wyłączyły w systemie.
- **[propozycja]** Dopóki są zastępniki (dane firmy, zdjęcia), strona ma znacznik „nie indeksuj" dla Google — link można wysyłać klientom, ale wersja robocza nie trafi do wyszukiwarki. Zdejmujemy go przy starcie (lista startowa w README).
- Adres docelowy: `https://agencjareklamyihandlu.pl/` — używamy go w podglądach do udostępniania, danych dla Google i mapie witryny; linki między podstronami zostają względne, więc wersja na GitHub Pages też działa.

## 4. Rozważone podejścia

**Wygląd**
| | Kierunek | Plusy | Minusy |
|---|---|---|---|
| A | Kino — ciemno, złoto | robi wrażenie przy filmie i dronach | ciężkie przy długiej ofercie i poradniku; blisko ślubnej marki Pawła (złoto) |
| B | Studio — jasno, duże litery | czytelne, „agencyjne", dobre dla grafiki i WWW | mniej kinowe, filmy i drony tracą dramaturgię |
| **C** | **Hybryda — ciemne sekcje filmowe + jasne sekcje z ofertą** | wrażenie tam, gdzie obraz; czytelność tam, gdzie tekst | wymaga konsekwencji, żeby nie wyglądało na dwie strony |

**Wybrany: C** [Wasze, 2 grudnia 2026].

**Technika** [propozycja]
1. **Ręcznie pisana strona statyczna (HTML/CSS/JS)** — wybrana: od razu działa na GitHub Pages, szybka, każdy może poprawić tekst w pliku.
2. Generator stron (Astro/Eleventy) — odrzucony: wymaga Node.js (brak na tym Macu) i budowania po każdej zmianie.
3. Kreator typu WordPress/Wix — odrzucony: nie pasuje do GitHuba, wolniejszy, stałe opłaty.

## 5. System wizualny (C) [propozycja]

- **Kolory:** atrament `#0F0E0D` (sekcje ciemne), papier `#F4F1EC` (sekcje jasne), biel na karty; akcent **„REC" `#FF4D2E`** — czerwona kropka nagrywania jako znak rozpoznawczy agencji (odróżnia od złotej marki ślubnej). Na jasnym tle tekst akcentu w ciemniejszym odcieniu `#C2341A` (czytelność). Złoto `#C9A46A` tylko w sekcji nagród i ślubów — ukłon w stronę korzeni.
- **Typografia:** nagłówki Bricolage Grotesque (mocny, nowoczesny), wyróżnienia kursywą Instrument Serif (np. „Foto. Film. Drony. *Grafika.*"), tekst Manrope. Wszystkie z polskimi znakami. Na start z Google Fonts.
- **Motywy:** etykiety „● REC", narożniki kadru wizjera na zdjęciach, numeracja sekcji w stylu kodu czasowego, delikatne ziarno filmowe na ciemnych sekcjach, przewijany pasek usług, znak logo w kształcie przysłony.
- **Ruch:** łagodne pojawianie się elementów przy przewijaniu, powolny „Ken Burns" na zdjęciach w nagłówku, powiększenie kafli przy najechaniu. Wyłączane przy ustawieniu „ogranicz ruch".
- **Logo [propozycja]:** zostaje Wasze logo ARiH (koło z budynkami + „Agencja Reklamy i Handlu"). Obecny plik ma tylko 150 px, więc odtwarzam je wektorowo (ostre na każdym ekranie): w nagłówku jednobarwne (jasne na ciemnym, ciemne na jasnym), złote w stopce i sekcji nagród. Obok w nagłówku napis „Mobilna Agencja Reklamy i Handlu". Słowo „Mobilna" wykorzystujemy w tekstach: dojeżdżamy do klienta z aparatami, kamerami i dronami.

## 6. Struktura strony [propozycja]

Menu: **Oferta ▾** (Dla firm · Drony · Grafika i druk · Strony WWW · Handel · Śluby) · **Realizacje** · **O nas** · **Poradnik** · **Kontakt** · przycisk **● Wycena**. Na telefonie menu pełnoekranowe.

| Plik | Strona | Zawartość |
|---|---|---|
| `index.html` | Strona główna | patrz niżej |
| `dla-firm.html` | Foto i wideo dla firm | portret i sesje wizerunkowe, architektura i wnętrza, produkt i detal, reportaż z wydarzeń; filmy reklamowe, rolki, filmy promocyjne, wydarzenia i koncerty, teledyski; proces; FAQ dla firm |
| `drony.html` | Drony | flota (Inspire 2 + X5S, Avata 360 — 360° w 8K i przeloty FPV, Mini 5 Pro), zastosowania: kościoły i domy weselne, okolica i miejscowości, nieruchomości, inwestycje i postęp budowy, gminy i turystyka, wydarzenia plenerowe; bezpieczeństwo lotów; galeria i filmy |
| `grafika.html` | Grafika i druk | logo i identyfikacja, wizytówki, kalendarze, banery i roll-upy, ulotki i plakaty, zaproszenia i papeteria ślubna, grafiki do social mediów; **druk i fotoprodukty** (albumy, fotoksiążki, odbitki — „handel") |
| `strony-www.html` | Strony WWW | co dostaje klient, proces, pełne portfolio stron (djmm.pl, dj-wesele-z-klasa.net.pl, pawelstec.eu + miejsca na kolejne) |
| `handel.html` | Handel | **[propozycja]** „handel" z nazwy firmy: sprzęt Apple na zamówienie (jak w obecnym wpisie: nowe urządzenia, legalne źródła, gwarancja producenta, oferta pod konkretny model — bez cen), fotoprodukty i albumy, druk i materiały reklamowe |
| `sluby.html` | Śluby — nasze korzenie | historia, najlepsze filmy i zdjęcia ślubne, nagrody; link do pawelstec.eu po rezerwacje |
| `realizacje.html` | Realizacje | portfolio z filtrami: Filmy dla firm · Rolki · Wydarzenia · Drony · Śluby · Zdjęcia · Grafika · WWW; podgląd zdjęć na pełnym ekranie |
| `o-nas.html` | O nas | historia (od ślubów do agencji), Dorota i Paweł + ekipa (do 2 fotografów i 3 operatorów), pełna lista sprzętu, nagrody i członkostwa, współprace, profil maskotki |
| `poradnik.html` | Poradnik: muzyka z AI | artykuł ze spisem treści (patrz pkt 9) |
| `kontakt.html` | Kontakt | telefon, e-mail, formularz, dane firmy z CEIDG, obszar działania, mapa ładowana po kliknięciu |
| `404.html` | Błąd 404 | zdezorientowany pies: „Hau! Tej strony nie ma" |

**Strona główna, kolejno:**
1. **Nagłówek (ciemny):** zdjęcia w tle (potem film z drona), „● REC · Agencja reklamy", tytuł „Foto. Film. Drony. *Grafika.*", podtytuł o reklamie dla firm „z ziemi, z powietrza i w 8K", przyciski „Zamów wycenę" i „▶ Showreel"; pod spodem pasek: Orły Fotografii 2025 · 8K · 3 drony DJI · 5 aparatów Nikon.
2. Przewijany pasek usług.
3. **Co robimy** — kafle usług z linkami.
4. **Śluby nauczyły nas wszystkiego** — dlaczego doświadczenie ślubne = niezawodność dla firm (bez dubli, emocje, wiele kamer naraz, kolor i montaż).
5. **Filmy (ciemne)** — wybrane realizacje firmowe z YouTube.
6. **Rolki** — pionowe filmy w poziomym pasku.
7. **Drony (ciemne)** — duże ujęcie z powietrza + flota → drony.html.
8. **Strony WWW** — portfolio w ramkach przeglądarki.
9. **Grafika** — przykładowe projekty (wizytówka, kalendarz, baner).
10. **Nagrody i zaufanie** — Orły Fotografii, Wesele z Klasą, ISPWP, WEVA, Wevsy, MyWed; „Współpracujemy" — fundacja + miejsca na instytucje.
11. **Sprzęt** — pasek sprzętu.
12. **Maskotka** — „Dyrektor ds. morale".
13. **Jak pracujemy** — 4 kroki.
14. **Pytania firm (FAQ)**.
15. **Wezwanie do kontaktu** + krótki formularz, stopka.

## 7. Treści i zasady

- **Realizacje z YouTube** (prawdziwe, z kanału): reklama wez-mnie.pl, Domki Imielty Ług, Park Linowy w Janowie Lubelskim, teledyski Level Band, Koncert Kolęd Orkiestry Dętej z Radomyśla nad Sanem, polonez studniówkowy 2026, rolki: Dobry Album, dekoracje (Kateflowerbox / Kwiaciarnia Adriana), oraz najlepsze filmy ślubne 8K. Pokazujemy je jako **realizacje**, nie jako logotypy „zaufali nam" (nie wiemy, kto był zleceniodawcą).
- **Zdjęcia z pawelstec.eu** pokazują też umiejętności „firmowe": wnętrza i architektura (sale weselne, schody, kościoły), detal (obrączki, bukiet), reportaż, drony, kadr z planu wywiadu. Podpisujemy zgodnie z prawdą.
- **[propozycja] Wizerunek par:** na podstronach dla firm, na głównej i w realizacjach używamy zdjęć **bez rozpoznawalnych twarzy** (wnętrza, detale, drony, ujęcia z daleka, sylwetki). Portrety par tylko na podstronie „Śluby — nasze korzenie". Pary widać też w osadzonych filmach z YouTube, które już są publiczne. Jeśli Wasze zgody obejmują agencję, łatwo dodamy więcej portretów.
- **[propozycja] Drony bez obietnic ponad uprawnienia:** nie wpisujemy certyfikatów ani lotów nad tłumem czy imprezą. Sekcja bezpieczeństwa opisuje przygotowanie lotu (strefy, pogoda, bezpieczne miejsce startu, zgody tam, gdzie są wymagane) i ma miejsce na numer operatora i uprawnienia, gdy je podacie.
- **Kontakt:** telefon agencji 608 751 340 (z obecnej strony agencji). **[propozycja]** Agencja nie ma znanego adresu e-mail, więc do czasu podania własnego e-mail i formularz tymczasowo prowadzą na kontakt@pawelstec.eu (widoczny zastępnik w README do podmiany).
- **[propozycja] Muzyka z AI** nie trafia do oferty — poradnik jest wiedzą, kończy się zaproszeniem do rozmowy o filmie lub reklamie.
- **Zdjęcia firmowe, których nie ma** (np. packshot na białym tle, portret biznesowy w biurze): eleganckie, wyraźnie oznaczone zastępniki „Miejsce na zdjęcie…", wypisane w README do podmiany.
- **Grafika:** projekty-koncepcje (wizytówka, kalendarz, baner w barwach agencji) opisane jako przykładowe; miejsca na prawdziwe projekty.
- **Nagrody i odznaki:** z pawelstec.eu, podpisane jako osiągnięcia zespołu.
- **Bez zmyśleń:** żadnych cen, liczb klientów, opinii ani certyfikatów, których nie potwierdziliście. Opinie — link do Waszego profilu na WeseleZKlasą zamiast cytatów.
- Teksty pisane prosto, „Ty" do firm, ciepło, konkretnie.
- **[propozycja] Opisy usług, proces i FAQ bez obietnic, których nie potwierdziliście.** Opisuję, co robimy i jak pracujemy (rozmowa → plan → realizacja → montaż i oddanie), ale terminy oddania, zakres praw do zdjęć i filmów, ceny, dojazd, liczba poprawek czy pakiet strony WWW (domena, hosting, opieka) brzmią „ustalamy indywidualnie" albo mają widoczny zastępnik. Lista do uzupełnienia trafia do README.
- **Obszar działania** (z pawelstec.eu, do potwierdzenia): najczęściej Sandomierz, Stalowa Wola, Tarnobrzeg i okolice; także Rzeszów, Kraków, Kielce, Lublin, Warszawa — dojazd w całej Polsce i za granicę. Na tym opieramy tytuły stron i opisy dla Google.
- **[propozycja] Adres i mapa:** adres z CEIDG w danych firmy (i tak jest publiczny); mapa pokazuje okolicę, nie pinezkę domu, i ładuje się dopiero po kliknięciu; spotkania „po umówieniu".
- **[propozycja] Ludzie i sprzęt:** w „O nas" Dorota i Paweł bez przypisywania ról, dopóki ich nie podacie; obiektywy jako „szeroka gama obiektywów" bez marek.

## 8. Maskotka [propozycja]

- Spaniel w okularach narysowany jako grafika wektorowa (ostra na każdym ekranie, lekka). Domyślnie złoto-rudy cocker, kolor łatwy do zmiany po zdjęciu psa.
- Na każdej podstronie inna rola: aparat (główna, dla firm), gogle FPV i aparatura (drony), ołówek (grafika), laptop (strony WWW), słuchawki (poradnik), muszka (śluby), koperta (kontakt), zdziwiony (404).
- Mruga, rusza uszami; po kliknięciu „dymek" z zabawną podpowiedzią.
- Dopóki nie znamy imienia — tytuł „Dyrektor ds. morale" zamiast imienia.

## 9. Poradnik „Jak stworzyć muzykę z AI" [propozycja]

Jeden artykuł, stan na grudzień 2026: czym jest muzyka z AI; narzędzia (Suno, ElevenLabs, Stable Audio, Google Flow Music, Mureka, biblioteki AIVA/Soundraw — z uwagą, że Udio nie pozwala pobierać utworów); krok po kroku (pomysł → opis stylu → tekst ze znacznikami [Zwrotka]/[Refren] → warianty → poprawki → pobranie); tekst po polsku (akcenty, liczby słownie); licencje (komercyjnie tylko z płatnym planem, brak gwarancji praw autorskich); prawo w Polsce i UE (ochrona wymaga twórcy-człowieka, oznaczanie treści z AI od sierpnia 2026, wyrok ws. podrobionego głosu lektora); YouTube i Spotify; jak AI muzyka sprawdza się w filmach i reklamach; najczęstsze błędy; FAQ. Fakty ze źródłami są w `docs/poradnik-zrodla.md` (stan na 2 grudnia 2026). Przed publikacją sprawdzam w źródłach najważniejsze twierdzenia prawne i licencyjne; przy każdym takim fragmencie data „stan na…". Poradnik nie jest poradą prawną — mówi to wprost.

## 10. Technika [propozycja]

- Pliki: strony `.html` w katalogu głównym, `assets/css/style.css`, `assets/js/main.js`, `assets/img/…`, `assets/video/…`, `README.md`, `.nojekyll`.
- Wspólny nagłówek i stopka powtórzone w każdym pliku (bez narzędzi do budowania).
- YouTube: miniatura + przycisk, odtwarzacz wstawiany po kliknięciu.
- Galeria z podglądem na pełnym ekranie, filtry realizacji, menu mobilne, animacje — czysty JavaScript.
- SEO: tytuł i opis każdej podstrony, podgląd do udostępniania (Open Graph), dane firmy w formacie dla Google (po danych z CEIDG), favicon, mapa witryny po ustaleniu domeny.

## 11. Zostawione wykonawcy

Dokładne brzmienie tekstów, wybór i kadrowanie zdjęć, przydział filmów do sekcji (z listy wyżej), szczegóły animacji i komponentów, rysunek maskotki, ikony.

## 12. Brakujące dane (nie blokują budowy — są zastępniki)

1. ~~Dane firmy z CEIDG~~ — są (wersja 2).
2. E-mail agencji (telefon jest: 608 751 340) i oryginalny plik logo w wektorze (SVG, AI, PDF), jeśli istnieje.
3. Imię psa, umaszczenie, najlepiej zdjęcie.
4. Kolejne strony do portfolio WWW (trzy już są) i czy oferta sprzętu Apple jest aktualna.
5. Dokładna nazwa fundacji „Z Serca dla Serca" (+ logo) i nazwy instytucji, z którymi współpracujecie.
6. Ewentualne certyfikaty (np. uprawnienia operatora drona) — wpiszemy tylko potwierdzone.
7. Ujęcia z drona i krótki showreel do tła (Paweł).
8. Profile społecznościowe agencji (jeśli są inne niż Pawła).
9. Role w zespole (kto prowadzi grafikę i strony WWW, kto foto i film) i ewentualnie lista obiektywów.
10. Warunki współpracy do FAQ: terminy oddania, prawa do materiałów, dojazd, faktury, poprawki.
