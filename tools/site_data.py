"""Dane strony w jednym miejscu: firma, podstrony, menu, filmy, strony WWW, portfolio.

Zmieniasz telefon, e-mail albo tytuł podstrony? Popraw tutaj i uruchom:
    python3 tools/build.py
"""

# Wersja robocza: każda strona dostaje <meta name="robots" content="noindex, nofollow">.
# Przy starcie na domenie ustaw False i zbuduj ponownie (lista w README).
DRAFT = True

SITE = {
    "name_full": "Mobilna Agencja Reklamy i Handlu Dorota Stec",
    "name": "Mobilna Agencja Reklamy i Handlu",
    "short": "ARiH",
    "owner": "Dorota Stec",
    "phone": "608 751 340",
    "phone_href": "+48608751340",
    # Tymczasowo e-mail Pawła — podmień na adres agencji (README: „Dane i e-mail”).
    "email": "kontakt@pawelstec.eu",
    "street": "Skowierzyn 221",
    "postal": "37-415",
    "city": "Skowierzyn",
    "region": "podkarpackie",
    "nip": "8652588236",
    "regon": "540436073",
    "since": "4 stycznia 2025",
    "since_iso": "2025-01-04",
    "hours": "pn–pt 9:00–17:00",
    # te same godziny dla Google (dane strukturalne na stronie Kontakt) — zmieniasz godziny, popraw oba
    "opening": {"dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "opens": "09:00", "closes": "17:00"},
    "domain": "https://agencjareklamyihandlu.pl/",
    "youtube": "https://www.youtube.com/@pawestec2837",
    "weddings": "https://www.pawelstec.eu/",
    "reviews": "https://www.weselezklasa.pl/ogloszenia-weselne/photographers-studio,23874/",
    "slogan": "Twój sukces, nasza kreatywność",
    # Przycisk „▶ Showreel” na stronie głównej (do czasu montażu showreelu firmowego).
    "showreel": "5uKmi5SuaZA",
    "showreel_caption": "Kamila & Kacper — Dwór Olimp · trailer cinematic 8K",
}

_SUFFIX = " | Agencja Reklamy i Handlu"

PAGES = [
    {
        "file": "index.html", "src": "index.html", "nav": "index.html", "mascot": "aparat",
        "title": "Foto, film, drony, grafika i strony WWW dla firm" + _SUFFIX,
        "description": "Mobilna agencja reklamy z Podkarpacia: zdjęcia i filmy reklamowe dla firm, "
                       "rolki, ujęcia z drona, grafika, druk i strony WWW. Sandomierz, Stalowa Wola, "
                       "Tarnobrzeg i cała Polska.",
    },
    {
        "file": "dla-firm.html", "src": "dla-firm.html", "nav": "dla-firm.html", "mascot": "aparat",
        "title": "Zdjęcia i filmy dla firm — reklama, rolki, wydarzenia" + _SUFFIX,
        "description": "Sesje wizerunkowe, zdjęcia wnętrz i architektury, produkt i detal, reportaż "
                       "z wydarzeń, filmy reklamowe, rolki, koncerty i teledyski. Dojeżdżamy do Ciebie.",
    },
    {
        "file": "drony.html", "src": "drony.html", "nav": "drony.html", "mascot": "drony",
        "title": "Drony — zdjęcia i filmy z powietrza, FPV i 360°" + _SUFFIX,
        "description": "Ujęcia z drona dla firm, gmin i nieruchomości: DJI Inspire 2 z Zenmuse X5S, "
                       "DJI Avata 360 (przeloty FPV i 360°) i DJI Mini 5 Pro. Kościoły, inwestycje, "
                       "okolica, wydarzenia plenerowe.",
    },
    {
        "file": "grafika.html", "src": "grafika.html", "nav": "grafika.html", "mascot": "grafika",
        "title": "Grafika i druk — logo, wizytówki, kalendarze, banery" + _SUFFIX,
        "description": "Logo i identyfikacja, wizytówki, kalendarze firmowe, banery i roll-upy, "
                       "ulotki, plakaty, grafiki do social mediów oraz druk i fotoprodukty.",
    },
    {
        "file": "strony-www.html", "src": "strony-www.html", "nav": "strony-www.html", "mascot": "www",
        "title": "Strony WWW dla firm — projekt i wykonanie" + _SUFFIX,
        "description": "Szybkie, czytelne strony internetowe z własnymi zdjęciami i filmami. "
                       "Zobacz nasze realizacje: djmm.pl, dj-wesele-z-klasa.net.pl, pawelstec.eu.",
    },
    {
        "file": "handel.html", "src": "handel.html", "nav": "handel.html", "mascot": "handel",
        "title": "Handel — sprzęt Apple na zamówienie, fotoprodukty, druk" + _SUFFIX,
        "description": "„Handel” w nazwie agencji: nowe urządzenia Apple na zamówienie z legalnych "
                       "źródeł, albumy i fotoprodukty, druk materiałów reklamowych.",
    },
    {
        "file": "sluby.html", "src": "sluby.html", "nav": "sluby.html", "mascot": "sluby",
        "title": "Śluby — nasze korzenie" + _SUFFIX,
        "description": "Zanim powstała agencja, fotografowaliśmy i filmowaliśmy śluby. Najlepsze filmy "
                       "w 8K, zdjęcia i nagrody — ta sama niezawodność pracuje dziś dla firm.",
    },
    {
        "file": "realizacje.html", "src": "realizacje.html", "nav": "realizacje.html", "mascot": "aparat",
        "title": "Realizacje — filmy, rolki, drony, zdjęcia, grafika, WWW" + _SUFFIX,
        "description": "Portfolio agencji: filmy dla firm, rolki, wydarzenia i koncerty, ujęcia "
                       "z drona, zdjęcia, grafika i strony WWW. Filtruj i oglądaj.",
    },
    {
        "file": "o-nas.html", "src": "o-nas.html", "nav": "o-nas.html", "mascot": "aparat",
        "title": "O nas — zespół, sprzęt, nagrody" + _SUFFIX,
        "description": "Dorota i Paweł Stec: od ślubów do agencji reklamy. Sprzęt Nikon i DJI, "
                       "nagrody Orły Fotografii 2025 i 2026, współprace i nasz Dyrektor ds. morale.",
    },
    {
        "file": "poradnik.html", "src": "poradnik.html", "nav": "poradnik.html", "mascot": "muzyka",
        "title": "Jak stworzyć muzykę z AI — poradnik" + _SUFFIX,
        "description": "Poradnik krok po kroku: narzędzia do muzyki z AI, prompty, tekst po polsku, "
                       "licencje i prawo w Polsce i UE, YouTube i Spotify. Stan na grudzień 2026.",
    },
    {
        "file": "kontakt.html", "src": "kontakt.html", "nav": "kontakt.html", "mascot": "kontakt",
        "title": "Kontakt i wycena" + _SUFFIX,
        "description": "Zadzwoń: 608 751 340 albo napisz. Mobilna Agencja Reklamy i Handlu Dorota Stec, "
                       "Skowierzyn 221, 37-415 Skowierzyn. Dojeżdżamy w całej Polsce.",
    },
]

# Menu: „Oferta ▾” rozwija OFFER, potem pozycje NAV.
OFFER = [
    ("Dla firm", "dla-firm.html"),
    ("Drony", "drony.html"),
    ("Grafika i druk", "grafika.html"),
    ("Strony WWW", "strony-www.html"),
    ("Handel", "handel.html"),
    ("Śluby", "sluby.html"),
]
OFFER_HINTS = {
    "dla-firm.html": "zdjęcia, filmy, rolki",
    "drony.html": "z powietrza, FPV, 360°",
    "grafika.html": "logo, druk, social media",
    "strony-www.html": "projekt i wykonanie",
    "handel.html": "Apple, fotoprodukty",
    "sluby.html": "nasze korzenie",
}
NAV = [
    ("Realizacje", "realizacje.html"),
    ("O nas", "o-nas.html"),
    ("Poradnik", "poradnik.html"),
    ("Kontakt", "kontakt.html"),
]

# Filmy z kanału YouTube (tytuły z YouTube, skrócone). sets: gdzie film się pojawia —
# zestawy dla {{videos set="..."}}; kolejność w zestawie = kolejność na tej liście.
# „instytucje”: filmy z wydarzeń szkoły i orkiestry w „O nas” → Współprace (pokazane jako realizacje).
# tall: film pionowy (rolka). Nowy film = nowa linijka; identyfikator to 11 znaków po „v=”.
VIDEOS = [
    # strona główna: filmy dla firm
    {"id": "zwTnBG8vDq8", "title": "wez-mnie.pl — wypożyczalnia motocykli sportowych",
     "meta": "Film promocyjny · Zakrzówek", "sets": {"firmowe", "promo"}, "tall": False},
    {"id": "qel6f2Tt6aw", "title": "Domki Imielty Ług — altana na imprezy okolicznościowe",
     "meta": "Film promocyjny obiektu", "sets": {"firmowe", "promo"}, "tall": False},
    {"id": "yedyL7U-MDM", "title": "Wiki — Park Linowy w Janowie Lubelskim",
     "meta": "Film promocyjny", "sets": {"firmowe", "promo"}, "tall": False},
    {"id": "8kKFbJrIL1k", "title": "Level Band — „By coś zostało”",
     "meta": "Teledysk", "sets": {"firmowe", "teledyski"}, "tall": False},
    {"id": "IB8OJrPq42E", "title": "Orkiestra Dęta Radomyśl nad Sanem — Koncert Kolęd",
     "meta": "Koncert · 8K · 26 stycznia 2025", "sets": {"firmowe", "wydarzenia", "instytucje"}, "tall": False},
    # strona główna: rolki (pionowe)
    {"id": "wAdY1t8OZ2c", "title": "Dobry Album — albumy ze skóry naturalnej",
     "meta": "Rolka produktowa", "sets": {"rolki"}, "tall": True},
    {"id": "5OR7ZEbxOoI", "title": "Dekoracje na ślubie K&B",
     "meta": "Rolka · dekoracje", "sets": {"rolki"}, "tall": True},
    {"id": "IcVpGAJWk9k", "title": "Kamila & Kacper — Dwór Olimp",
     "meta": "Rolka cinematic", "sets": {"rolki"}, "tall": True},
    {"id": "p1i9M2wtu4g", "title": "Dębowy Dwór",
     "meta": "Rolka · 4K", "sets": {"rolki"}, "tall": True},
    {"id": "bJaCt7YG59Q", "title": "Plener w Baranowie Sandomierskim",
     "meta": "Rolka · 8K", "sets": {"rolki"}, "tall": True},
    {"id": "m4BiA6-ZQMg", "title": "Pałac Popielów w Kurozwękach",
     "meta": "Rolka ślubna", "sets": {"rolki"}, "tall": True},
    # dla firm: wydarzenia, teledyski, kolor
    {"id": "a5SUQwZuKx4", "title": "Polonez — Studniówka 2026, ZSP im. gen. Wł. Sikorskiego",
     "meta": "Wydarzenie · 8K · Rezydencja Sosnowa, Janów Lubelski", "sets": {"wydarzenia", "instytucje"}, "tall": False},
    {"id": "_cgzj8y4A-o", "title": "Level Band — „Coś na ludowo”",
     "meta": "Teledysk", "sets": {"teledyski"}, "tall": False},
    {"id": "P7MbJIY6YyU", "title": "Level Band — „Stare disco”",
     "meta": "Teledysk", "sets": {"teledyski"}, "tall": False},
    {"id": "YFyp9b9VrdI", "title": "Level Band — „Dystans odeszłaś”",
     "meta": "Teledysk", "sets": {"teledyski"}, "tall": False},
    {"id": "SGuNRsEFTdY", "title": "Level Band — „Noc z Renatą”",
     "meta": "Teledysk", "sets": {"teledyski"}, "tall": False},
    {"id": "dBiIC1a07r0", "title": "Obróbka kolorystyczna w DaVinci — zakładanie obrączek",
     "meta": "Postprodukcja · kolor", "sets": {"kolor"}, "tall": False},
    # drony
    {"id": "Po9ePSSH9Ko", "title": "Zamek w 24 sekundy — Baranów Sandomierski",
     "meta": "Kamila & Kacper", "sets": {"drony"}, "tall": False},
    {"id": "xR44lRRoObI", "title": "Plener w Baranowie Sandomierskim",
     "meta": "Patrycja & Mateusz · 8K", "sets": {"drony"}, "tall": False},
    # śluby
    {"id": "TolWCqFZxlk", "title": "Ślub w minutę — Kamila & Kacper, Dwór Olimp",
     "meta": "Wedding highlights · 8K", "sets": {"sluby"}, "tall": False},
    {"id": "5uKmi5SuaZA", "title": "Kamila & Kacper — trailer cinematic",
     "meta": "Dwór Olimp · 8K", "sets": {"sluby"}, "tall": False},
    {"id": "pxyMrMsv-BI", "title": "Wesele na wyspie — Dębowy Dwór",
     "meta": "Anna & Jonathan · 8K", "sets": {"drony", "sluby"}, "tall": False},
    {"id": "OPVAfhJt6wM", "title": "Teledysk ślubny — Iza i Wojciech, Ruda Różaniecka",
     "meta": "8K", "sets": {"sluby"}, "tall": False},
    {"id": "65Yx9uiZyJU", "title": "Teledysk ślubny — Villa Anna",
     "meta": "K&A · 8K", "sets": {"sluby"}, "tall": False},
    {"id": "1M4XlApc7QM", "title": "Pierwszy taniec — Dwór Olimp",
     "meta": "K&K · 8K", "sets": {"sluby"}, "tall": False},
]

# Portfolio stron WWW (img: zrzut w assets/img/, bez rozszerzenia; year: tylko gdy znany).
WEBSITES = [
    {"name": "djmm.pl", "url": "https://djmm.pl/", "img": "web/djmm", "year": "",
     "desc": "DJ na wesele z Sandomierza: oprawa muzyczna wesel, poprawin i studniówek."},
    {"name": "dj-wesele-z-klasa.net.pl", "url": "https://dj-wesele-z-klasa.net.pl/",
     "img": "web/dj-wesele-z-klasa", "year": "",
     "desc": "Profesjonalny DJ na wesele ze Stalowej Woli — klubowy klimat od pierwszego ekranu."},
    {"name": "pawelstec.eu", "url": "https://www.pawelstec.eu/", "img": "web/pawelstec", "year": "",
     "desc": "Nasza strona ślubna: zdjęcia i filmy w eleganckiej, ciemnej oprawie."},
]

# Zdjęcia w Realizacjach ({{portfolio}}) i w galeriach ({{gallery cat=…}}) — bez rozpoznawalnych twarzy.
# cats (filtry Realizacji): filmy, rolki, wydarzenia, drony, sluby, zdjecia, grafika, www — każde zdjęcie
# ma „zdjecia”. pos: która część kadru widać w kafelku (cały kadr jest w podglądzie). Podpisy: tylko to, co widać.
PORTFOLIO = [
    {"img": "photos/sandomierz-z-drona", "alt": "Sandomierz zimą: Brama Opatowska i Stare Miasto z drona",
     "cats": {"drony", "zdjecia"}},
    {"img": "photos/dron-12", "alt": "Zespół klasztorny na zalesionym wzgórzu nad miastem", "cats": {"drony", "zdjecia"}},
    {"img": "photos/dron-07", "alt": "Dwór w otoczeniu parku, widok z drona", "cats": {"drony", "zdjecia"}},
    {"img": "photos/dron-10", "alt": "Zamek wśród jesiennych drzew, w tle miasteczko i rzeka", "cats": {"drony", "zdjecia"}},
    {"img": "photos/dron-03", "alt": "Przystań z żaglówkami nad jeziorem", "cats": {"drony", "zdjecia"}},
    {"img": "photos/dron-pomost", "alt": "Pomost i łódka na jeziorze z góry — plener ślubny",
     "cats": {"drony", "sluby", "zdjecia"}},
    {"img": "photos/dron-05", "alt": "Drewniany pomost nad ciemną wodą z góry — plener ślubny",
     "cats": {"drony", "sluby", "zdjecia"}, "pos": "50% 100%"},
    {"img": "photos/dron-01", "alt": "Pomost wśród liści lilii wodnych — plener ślubny z drona",
     "cats": {"drony", "sluby", "zdjecia"}},
    {"img": "photos/dron-jezioro", "alt": "Jezioro i trzciny o zachodzie słońca — plener ślubny z drona",
     "cats": {"drony", "sluby", "zdjecia"}},
    # wnętrza, detal i plan zdjęciowy (spec §7: „wnętrza i architektura…, detal…, kadr z planu wywiadu”)
    {"img": "photos/wnetrze-schody", "alt": "Czarno-białe wnętrze sali balowej: kryształowe żyrandole i schody z balustradą",
     "cats": {"zdjecia"}, "pos": "50% 30%"},
    {"img": "photos/wnetrze-sala-galerie", "alt": "Sala balowa w czasie przyjęcia: żyrandol, drewniane galerie i światła sceniczne",
     "cats": {"zdjecia"}},
    {"img": "photos/detal-telefon", "alt": "Czarny telefon z tarczą na lśniącym stole", "cats": {"zdjecia"}},
    {"img": "photos/plan-zdjeciowy", "alt": "Plan wywiadu: obraz z kamery na monitorze podglądowym",
     "cats": {"zdjecia"}},
]

# Galerie spoza PORTFOLIO ({{gallery set=…}}). „sluby”: portrety par — wolno je pokazać tylko na sluby.html
# (spec §7). 17 zdjęć: pierwsze duże (2×2) + 16 = pełne rzędy w 2 i w 4 kolumnach.
GALLERIES = {
    "sluby": [
        {"img": "photos/slub-gory", "alt": "Para młoda na górskiej grani, welon na wietrze"},
        {"img": "photos/slub-portret-pary", "alt": "Portret pary młodej, policzek przy policzku", "pos": "50% 30%"},
        {"img": "photos/slub-londyn", "alt": "Sesja w Londynie, w tle Tower Bridge"},
        {"img": "photos/slub-lodka", "alt": "Para młoda w łódce na jeziorze"},
        {"img": "photos/slub-mgla", "alt": "Para młoda we mgle w szklarni"},
        {"img": "photos/slub-zachod-slonca", "alt": "Para młoda o zachodzie słońca nad doliną"},
        {"img": "photos/slub-ceremonia", "alt": "Ceremonia ślubna w czerni i bieli"},
        {"img": "photos/slub-konfetti", "alt": "Para młoda pod deszczem konfetti"},
        {"img": "photos/slub-noc", "alt": "Nocna sesja pary młodej w ciepłym świetle"},
        {"img": "photos/slub-ruiny", "alt": "Ruiny zamku i długi welon w słońcu"},
        {"img": "photos/slub-kadr-okno", "alt": "Sylwetki pary młodej przy oknie, w czerni i bieli"},
        {"img": "photos/slub-welon", "alt": "Panna młoda w koronkowym welonie", "pos": "50% 30%"},
        {"img": "photos/slub-parkiet", "alt": "Zabawa na parkiecie w sali weselnej"},
        {"img": "photos/slub-pierwszy-taniec", "alt": "Pierwszy taniec w czerni i bieli"},
        {"img": "photos/dron-z-gory", "alt": "Para młoda z bukietem, widok z drona prosto z góry"},
        {"img": "photos/efekty-dym", "alt": "Pocałunek w kolorowym dymie"},
        {"img": "photos/detal-tort", "alt": "Krojenie tortu przy fontannach iskier"},
    ],
}

# Przykładowe projekty graficzne w Realizacjach (filtr „grafika”): wstawki z src/partials/, te same
# co na stronie głównej i w grafika.html (każda z dopiskiem „Przykładowy projekt”).
DESIGNS = ["projekt-wizytowka", "projekt-kalendarz", "projekt-rollup"]

# Zdjęcia z rozpoznawalnymi twarzami: tylko na sluby.html (spec §7). Dotyczy też wszystkich photos/slub-*.
FACE_PHOTOS = {
    "dron-02", "dron-04", "dron-06", "dron-08", "dron-09", "dron-11", "dron-z-gory",
    "studniowka", "efekty-dym", "noc-zimne-ognie", "detal-bukiet", "detal-tort",
    # goście wesela (także dzieci) zwróceni do aparatu — w pełnym rozmiarze rozpoznawalni;
    # poza „Ślubami” jest wycinek bez ludzi: wnetrze-sala-galerie
    "wnetrze-sala-zyrandol",
}

# Nagrody, członkostwa i publikacje (pliki z pawelstec.eu, assets/img/badges/).
BADGES = [
    {"file": "badges/orly-fotografii-gold-medal-2025.png", "label": "Orły Fotografii 2025 · złoty medal", "sets": {"nagrody"}},
    {"file": "badges/orly-fotografii-laureate-medal-2026.png", "label": "Orły Fotografii 2026 · laureat", "sets": {"nagrody"}},
    {"file": "badges/wesele-z-klasa-certyfikat-2025.svg", "label": "Wesele z Klasą · Firma z klasą 2025", "sets": {"nagrody"}},
    {"file": "badges/wesele-z-klasa-certyfikat-2026.svg", "label": "Wesele z Klasą · Firma z klasą 2026", "sets": {"nagrody"}},
    {"file": "badges/mywed-awards.png", "label": "MyWed Awards", "sets": {"nagrody"}},
    {"file": "badges/ispwp.png", "label": "ISPWP · członek", "sets": {"organizacje"}},
    {"file": "badges/mywed.png", "label": "MyWed · Photographer Member", "sets": {"organizacje"}},
    {"file": "badges/weva.png", "label": "WEVA", "sets": {"organizacje"}},
    {"file": "badges/wevsy.svg", "label": "Wevsy", "sets": {"organizacje"}},
    {"file": "badges/junebug-weddings.png", "label": "Junebug Weddings · publikacja", "sets": {"publikacje"}},
    {"file": "badges/lookslikefilm.png", "label": "LooksLikeFilm · publikacja", "sets": {"publikacje"}},
    {"file": "badges/zankyou.png", "label": "Rekomendacja Zankyou", "sets": {"publikacje"}},
]
