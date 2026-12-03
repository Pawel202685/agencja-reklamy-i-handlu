#!/usr/bin/env python3
"""Składa strony: src/partials/*.html + src/strony/*.html + tools/site_data.py → *.html w katalogu głównym.
Do tego 404.html (z src/404.html: samodzielna, z CSS w pliku) i sitemap.xml (z listy PAGES).

Użycie:
    python3 tools/build.py           # buduje; NIE nadpisze strony zmienionej ręcznie
    python3 tools/build.py --force   # nadpisuje wszystko

Gotowe pliki *.html to zwykły HTML (nagłówek i stopka są w każdym pliku), więc stronę
można też poprawiać bez tego skryptu. Generator pamięta, co sam zapisał
(tools/.build-hashes.json), i pomija strony poprawione ręcznie, żeby ich nie skasować.

Skróty w src/strony/*.html:
    {{site.phone}} {{page.title}}                     dane z site_data.py
    {{yt id="..." title="..." meta="..." tall="1"}}   film YouTube (ładowany po kliknięciu)
    {{img name="photos/..." alt="..." sizes="..." class="..." loading="eager"}}
    {{ph label="Miejsce na zdjęcie: ..." ratio="4/3"}}
    {{mascot variant="aparat" lines="Zdanie 1|Zdanie 2"}}
    {{icon name="camera"}}  {{logo class="..."}}
    {{videos set="firmowe"}}  {{websites slots="2"}}  {{portfolio}}  {{badges set="nagrody"}}
    {{asset path="assets/css/style.css"}}             adres z wersją (?v=…) po zmianie pliku
    {{hero_video src="assets/video/hero.mp4"}}        film w tle nagłówka, tylko gdy plik istnieje
    {{gallery cat="drony"}}                           galeria zdjęć z PORTFOLIO (podgląd po kliknięciu)
    {{gallery set="sluby"}}                           galeria z GALLERIES (np. portrety par tylko na „Ślubach”)
    {{include name="projekty-graficzne"}}             wstawka z src/partials/ (te same skróty co strona)
    {{css part="maskotka"}}                           sekcja style.css wklejona do strony (404.html); part="root" to :root
    {{jsonld}}                                        dane firmy dla Google (schema.org) z SITE
"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import site_data as D  # noqa: E402

MANIFEST = None  # {"photos/nazwa": [szer, wys]} — wczytywany leniwie z assets/img/manifest.json

SHORTCODE = re.compile(r'\{\{(\w+)((?:\s+[\w-]+="[^"]*")*)\s*\}\}')
ATTR = re.compile(r'([\w-]+)="([^"]*)"')
VAR = re.compile(r"\{\{(site|page)\.(\w+)\}\}")
RAW_KEYS = {"robots", "head_extra"}  # wartości z gotowym HTML-em

GEN_NOTE = ("<!-- Źródło: {src} · złożone przez tools/build.py "
            "(ręcznych zmian w tym pliku generator nie nadpisze) -->\n")

# Kategorie Realizacji dla zestawów filmów.
SET_TO_CAT = {
    "firmowe": "filmy", "promo": "filmy", "teledyski": "filmy", "kolor": "filmy", "showreel": "filmy",
    "rolki": "rolki", "wydarzenia": "wydarzenia", "drony": "drony", "sluby": "sluby",
}


def esc(value):
    return html.escape(str(value), quote=True)


def manifest():
    global MANIFEST
    if MANIFEST is None:
        path = ROOT / "assets" / "img" / "manifest.json"
        MANIFEST = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return MANIFEST


# --- ikony (24×24, obrys) -------------------------------------------------------------
ICONS = {
    "camera": '<path d="M3 8.5A2.5 2.5 0 0 1 5.5 6h1.8l1.4-2h6.6l1.4 2h1.8A2.5 2.5 0 0 1 21 8.5v9a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 17.5z"/><circle cx="12" cy="13" r="3.8"/>',
    "film": '<rect x="2.5" y="6" width="13" height="12" rx="2.5"/><path d="m15.5 10.5 6-3.5v10l-6-3.5"/>',
    "reel": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="m11 9.5 3.5 2.5-3.5 2.5z"/>',
    "drone": '<circle cx="5.5" cy="5.5" r="2.5"/><circle cx="18.5" cy="5.5" r="2.5"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/><path d="M7.3 7.3 10 10m6.7-2.7L14 10m-6.7 6.7L10 14m6.7 2.7L14 14"/><rect x="9.5" y="9.5" width="5" height="5" rx="1.2"/>',
    "pen": '<path d="m4 20 1.2-4.6L15.6 5a2.1 2.1 0 0 1 3 0l.4.4a2.1 2.1 0 0 1 0 3L8.6 18.8z"/><path d="m13.5 7 3.5 3.5"/>',
    "web": '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M2.5 8.5h19M6 6.3h.01M8.5 6.3h.01"/><path d="m9 12.5-2 2 2 2m6-4 2 2-2 2"/>',
    "bag": '<path d="M5 8h14l-1 12.5H6z"/><path d="M9 10V6.5a3 3 0 0 1 6 0V10"/>',
    "rings": '<circle cx="9" cy="14.5" r="5.5"/><circle cx="15" cy="14.5" r="5.5"/><path d="m10 4.5 2-2 2 2-2 2z"/>',
    "play": '<path d="M8 5.5v13l10.5-6.5z"/>',
    "phone": '<path d="M5 3.5h3.2l1.6 4.2-2.1 1.3a11 11 0 0 0 5.3 5.3l1.3-2.1 4.2 1.6V17a2.5 2.5 0 0 1-2.5 2.5A15.5 15.5 0 0 1 2.5 6 2.5 2.5 0 0 1 5 3.5z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m3.5 7 8.5 6 8.5-6"/>',
    "pin": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    "check": '<path d="m5 12.5 4.2 4.2L19 7"/>',
    "arrow": '<path d="M5 12h14m-6-6 6 6-6 6"/>',
    "external": '<path d="M7 17 17 7M9 7h8v8"/>',
    "spark": '<path d="M12 3v4m0 10v4M3 12h4m10 0h4M5.6 5.6l2.8 2.8m7.2 7.2 2.8 2.8m-12.8 0 2.8-2.8m7.2-7.2 2.8-2.8"/>',
    "sphere": '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="9" ry="3.6"/><path d="M12 3c2.6 2.4 3.8 5.4 3.8 9s-1.2 6.6-3.8 9"/>',
    "building": '<path d="M4 21V5.5L12 3v18m0-13h8v13M2.5 21h19"/><path d="M7.5 8.5h1m-1 3.5h1m-1 3.5h1m7-4h1m-1 3.5h1"/>',
    "award": '<circle cx="12" cy="9" r="5.5"/><path d="m8.6 13.4-1.6 7.1 5-2.6 5 2.6-1.6-7.1"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.6a3.5 3.5 0 0 1 0 6.8m2.5 8.6a6.5 6.5 0 0 0-3-5.5"/>',
    "music": '<path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
    "printer": '<path d="M7 9V3.5h10V9"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v6.5H7z"/>',
    "heart": '<path d="M12 20s-7.5-4.4-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10z"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    "color": '<circle cx="9" cy="9.5" r="5"/><circle cx="15" cy="9.5" r="5"/><circle cx="12" cy="14.5" r="5"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
    "laptop": '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
    "album": '<rect x="5" y="3.5" width="14" height="17" rx="1.5"/><path d="M8.5 3.5v17M11.5 9h4.5m-4.5 3h3"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4m8-4v4"/>',
    "card": '<rect x="2.5" y="6" width="19" height="12" rx="2"/><path d="M6 10.5h6M6 13.5h9"/>',
    "banner": '<path d="M7 3h10v15H7z"/><path d="M12 18v3m-3.5 0h7"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
    "map": '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6z"/><path d="M9 4v14m6-12v14"/>',
    "car": '<path d="M3.5 16.5V12l2-5h13l2 5v4.5"/><path d="M3.5 12h17"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="16.5" cy="16.5" r="2"/>',
    "cut": '<circle cx="6" cy="6" r="2.8"/><circle cx="6" cy="18" r="2.8"/><path d="M8.2 7.8 20 18M8.2 16.2 20 6"/>',
    "idea": '<path d="M9 18h6m-5 3h4M12 3a6 6 0 0 0-3.5 10.9V16h7v-2.1A6 6 0 0 0 12 3z"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "wand": '<path d="M5 19 15 9m-1-5 1 2 2 1-2 1-1 2-1-2-2-1 2-1zm5 7 .6 1.4L21 13l-1.4.6L19 15l-.6-1.4L17 13l1.4-.6z"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
}


def icon(name, cls="icon"):
    body = ICONS[name]
    return (f'<svg class="{cls}" viewBox="0 0 24 24" width="24" height="24" fill="none" '
            'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true" focusable="false">{body}</svg>')


# --- skróty -----------------------------------------------------------------------------
def img_tag(name, alt, sizes="(min-width: 900px) 50vw, 100vw", cls="", loading="lazy"):
    w, h = manifest()[name]
    longest = max(w, h)
    w800 = round(w * 800 / longest) if longest > 800 else w
    base = f"assets/img/{name}"
    parts = [
        f'src="{base}-800.jpg"',
        f'srcset="{base}-800.jpg {w800}w, {base}.jpg {w}w"',
        f'sizes="{sizes}"',
        f'width="{w}" height="{h}"',
        f'alt="{esc(alt)}"',
    ]
    if loading == "eager":
        parts.append('fetchpriority="high"')
    else:
        parts.append('loading="lazy"')
    parts.append('decoding="async"')
    if cls:
        parts.append(f'class="{cls}"')
    return "<img " + " ".join(parts) + ">"


def sc_img(a, page):
    return img_tag(a["name"], a["alt"], a.get("sizes", "(min-width: 900px) 50vw, 100vw"),
                   a.get("class", ""), a.get("loading", "lazy"))


def yt_card(vid, title, meta="", tall=False, caption=True):
    btn_cls = "yt yt--tall" if tall else "yt"
    card_cls = "yt-card yt-card--tall" if tall else "yt-card"
    cap = ""
    if caption:
        cap = f"<figcaption><strong>{esc(title)}</strong>"
        cap += f"<span>{esc(meta)}</span>" if meta else ""
        cap += "</figcaption>"
    return (
        f'<figure class="{card_cls}">'
        f'<button type="button" class="{btn_cls}" data-yt="{esc(vid)}" aria-label="Odtwórz film: {esc(title)}">'
        f'<img src="https://i.ytimg.com/vi/{esc(vid)}/hqdefault.jpg" alt="" width="480" height="360" '
        'loading="lazy" decoding="async">'
        '<span class="yt__play" aria-hidden="true"></span></button>'
        f"{cap}</figure>"
    )


def sc_yt(a, page):
    return yt_card(a["id"], a.get("title", "Film"), a.get("meta", ""),
                   a.get("tall") == "1", a.get("caption", "1") != "0")


def sc_ph(a, page):
    label = a["label"]
    cls = "ph" + (" " + a["class"] if a.get("class") else "")
    return (
        f'<div class="{cls}" style="aspect-ratio:{esc(a.get("ratio", "4/3"))}" role="img" aria-label="{esc(label)}">'
        f'<span class="ph__icon">{icon(a.get("icon", "camera"))}</span>'
        f'<span class="ph__label">{esc(label)}</span></div>'
    )


# Warianty rysowane przez assets/js/mascot.js (test pilnuje zgodności obu list).
MASCOT_VARIANTS = ("aparat", "drony", "grafika", "www", "handel", "sluby", "muzyka", "kontakt", "zdziwiony")


def sc_mascot(a, page):
    variant = a.get("variant", page.get("mascot", "aparat"))
    if variant not in MASCOT_VARIANTS:
        raise KeyError(f"nieznany wariant maskotki: {variant!r}")
    cls = "mascot" + (" " + a["class"] if a.get("class") else "")
    return f'<div class="{cls}" data-mascot="{esc(variant)}" data-lines="{esc(a.get("lines", ""))}"></div>'


def sc_icon(a, page):
    return icon(a["name"], a.get("class", "icon"))


def sc_logo(a, page):
    svg = (ROOT / "assets" / "img" / "logo" / "arih-mark.svg").read_text(encoding="utf-8").strip()
    svg = re.sub(r"<\?xml[^>]*>\s*", "", svg)
    return svg.replace("<svg ", f'<svg class="{esc(a.get("class", "logo-mark"))}" aria-hidden="true" focusable="false" ', 1)


def sc_videos(a, page):
    wanted = a["set"]
    items = [v for v in D.VIDEOS if wanted in v["sets"]]
    if not items:
        raise KeyError(f"brak filmów w zestawie {wanted!r}")
    tall = all(v["tall"] for v in items)
    cls = a.get("class", "reel-strip" if tall else "video-grid")
    cards = "".join(f"<li>{yt_card(v['id'], v['title'], v['meta'], v['tall'])}</li>" for v in items)
    return f'<ul class="{cls}" role="list">{cards}</ul>'


def browser_card(site):
    host = re.sub(r"^https?://(www\.)?", "", site["url"]).rstrip("/")
    shot = img_tag(site["img"], f"Zrzut ekranu strony {site['name']}",
                   "(min-width: 900px) 33vw, 100vw", "browser__img")
    # Rok podajemy tylko, gdy jest znany (bez zmyśleń).
    meta = f'<p class="browser__meta">{esc(site["year"])}</p>' if site.get("year") else ""
    return (
        '<article class="browser">'
        '<div class="browser__bar" aria-hidden="true"><span></span><span></span><span></span>'
        f'<span class="browser__url">{esc(host)}</span></div>'
        f'<a class="browser__shot" href="{esc(site["url"])}" target="_blank" rel="noopener">{shot}'
        f'<span class="visually-hidden">Otwórz stronę {esc(site["name"])} (nowa karta)</span></a>'
        f'<div class="browser__body"><h3 class="browser__title">{esc(site["name"])}</h3>'
        f'<p>{esc(site["desc"])}</p>{meta}</div>'
        "</article>"
    )


# Kafel „miejsce na kolejną stronę” (spec §6: portfolio WWW „+ miejsca na kolejne”).
SLOT_CARD = (
    '<article class="browser browser--slot">'
    '<div class="browser__bar" aria-hidden="true"><span></span><span></span><span></span>'
    '<span class="browser__url">www.…</span></div>'
    f'<div class="browser__shot browser__shot--slot">{icon("web", "icon icon--xl")}'
    '<span>Miejsce na kolejną stronę</span></div>'
    '<div class="browser__body"><h3 class="browser__title">Kolejna strona</h3>'
    '<p>Tu pokażemy następną realizację.</p></div></article>'
)


def sc_websites(a, page):
    cards = "".join(browser_card(s) for s in D.WEBSITES) + SLOT_CARD * int(a.get("slots", "0"))
    cta = (
        '<article class="browser browser--you">'
        '<div class="browser__bar" aria-hidden="true"><span></span><span></span><span></span>'
        '<span class="browser__url">twoja-firma.pl</span></div>'
        '<a class="browser__shot browser__shot--you" href="kontakt.html#formularz">'
        f'{icon("web", "icon icon--xl")}<span>Tu może być Twoja strona</span></a>'
        '<div class="browser__body"><h3 class="browser__title">Twoja strona?</h3>'
        '<p>Opowiedz nam o firmie — zaproponujemy układ, zdjęcia i teksty.</p>'
        '<p class="browser__meta">Wycena indywidualna</p></div></article>'
    )
    return f'<div class="web-grid">{cards}{cta}</div>'


def spread(groups):
    """Przeplata listy równomiernie na całej długości: k-ty element listy o długości n
    trafia w miejsce (k + 0,5) / n. Przy remisie pierwsza jest lista podana wcześniej."""
    keyed = [((k + 0.5) / len(g), gi, item) for gi, g in enumerate(groups) for k, item in enumerate(g)]
    return [item for _, _, item in sorted(keyed, key=lambda x: (x[0], x[1]))]


def portfolio_items(page):
    photos = []
    for p in D.PORTFOLIO:
        style = f' style="--pos:{esc(p["pos"])}"' if p.get("pos") else ""
        photos.append(
            f'<li class="portfolio-item" data-cats="{" ".join(sorted(p["cats"]))}"{style}>'
            f'<a href="assets/img/{p["img"]}.jpg" data-caption="{esc(p["alt"])}">'
            f'{img_tag(p["img"], p["alt"], "(min-width: 1200px) 25vw, (min-width: 600px) 50vw, 100vw")}'
            f'<span class="portfolio-item__cap">{esc(p["alt"])}</span></a></li>'
        )
    videos = []
    for v in D.VIDEOS:
        cats = sorted({SET_TO_CAT[s] for s in v["sets"] if s in SET_TO_CAT})
        if cats:
            cls = "portfolio-item portfolio-item--video" + (" portfolio-item--tall" if v["tall"] else "")
            videos.append(f'<li class="{cls}" data-cats="{" ".join(cats)}">'
                          f'{yt_card(v["id"], v["title"], v["meta"], v["tall"])}</li>')
    sites = [
        f'<li class="portfolio-item portfolio-item--www" data-cats="www">{browser_card(s)}</li>'
        for s in D.WEBSITES
    ]
    designs = [
        f'<li class="portfolio-item portfolio-item--design" data-cats="grafika">'
        f'{sc_include({"name": name}, page).strip()}</li>'
        for name in D.DESIGNS
    ]
    return spread([photos, videos, sites, designs])


def sc_portfolio(a, page):
    return f'<ul class="portfolio-grid" role="list" data-lightbox>{"".join(portfolio_items(page))}</ul>'


def sc_gallery(a, page):
    """Galeria zdjęć (równa siatka, pierwsze zdjęcie duże): cat= z PORTFOLIO albo set= z GALLERIES.
    Każde zdjęcie otwiera się w podglądzie (data-lightbox); "pos" wybiera część kadru w miniaturze."""
    if "set" in a:
        photos = D.GALLERIES.get(a["set"], [])
    else:
        photos = [p for p in D.PORTFOLIO if a["cat"] in p["cats"]]
    if not photos:
        raise KeyError(f"brak zdjęć w galerii {a.get('set') or a.get('cat')!r}")
    items = []
    for i, p in enumerate(photos):
        style = f' style="--pos:{esc(p["pos"])}"' if p.get("pos") else ""
        sizes = "(min-width: 1000px) 50vw, 100vw" if i == 0 else "(min-width: 1000px) 25vw, 50vw"
        items.append(
            f'<li class="gallery__item"{style}>'
            f'<a href="assets/img/{p["img"]}.jpg" data-caption="{esc(p["alt"])}">'
            f'{img_tag(p["img"], p["alt"], sizes)}'
            f'<span class="gallery__cap" aria-hidden="true">{esc(p["alt"])}</span></a></li>'
        )
    return f'<ul class="gallery" role="list" data-lightbox>{"".join(items)}</ul>'


def sc_include(a, page):
    """Wstawka z src/partials/<name>.html (np. makiety projektów na dwóch stronach), złożona jak strona."""
    name = a["name"]
    path = ROOT / "src" / "partials" / f"{name}.html"
    if not re.fullmatch(r"[\w-]+", name) or not path.is_file():
        raise KeyError(f"brak wstawki {name!r}")
    return render(path.read_text(encoding="utf-8"), page)


def sc_badges(a, page):
    wanted = a.get("set")
    items = [b for b in D.BADGES if not wanted or wanted in b["sets"]]
    if not items:
        raise KeyError(f"brak odznak w zestawie {wanted!r}")
    lis = "".join(
        f'<li class="badge"><img src="assets/img/{b["file"]}" alt="" loading="lazy" decoding="async">'
        f'<span class="badge__label">{esc(b["label"])}</span></li>'
        for b in items
    )
    cls = "badge-row" + (" " + a["class"] if a.get("class") else "")
    return f'<ul class="{cls}" role="list">{lis}</ul>'


def css_part(name):
    """Fragment style.css do wklejenia w samodzielną stronę: „root” to blok :root, inna nazwa —
    sekcja od komentarza „/* --- <nazwa> ---” do następnego takiego komentarza (albo końca pliku)."""
    css = (ROOT / "assets" / "css" / "style.css").read_text(encoding="utf-8")
    if name == "root":
        m = re.search(r"^:root \{.*?^\}$", css, re.S | re.M)
    else:
        m = re.search(r"^/\* --- %s -.*?(?=^/\* --- |\Z)" % re.escape(name), css, re.S | re.M)
    if not m:
        raise KeyError(f"brak części arkusza: {name!r}")
    return m.group(0).strip()


def sc_css(a, page):
    return css_part(a["part"])


def sc_jsonld(a, page):
    """Dane firmy dla Google (schema.org) z SITE. json.dumps, nie esc(): w <script> encje (&amp;) nie działają."""
    s = D.SITE
    data = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": s["name_full"],
        "alternateName": s["name"],
        "slogan": s["slogan"],
        "url": s["domain"],
        "image": s["domain"] + "assets/img/og-image.jpg",
        "telephone": s["phone_href"],
        "email": s["email"],
        "taxID": s["nip"],
        "identifier": {"@type": "PropertyValue", "propertyID": "REGON", "value": s["regon"]},
        "foundingDate": s["since_iso"],
        "founder": {"@type": "Person", "name": s["owner"]},
        "address": {"@type": "PostalAddress", "streetAddress": s["street"], "postalCode": s["postal"],
                    "addressLocality": s["city"], "addressRegion": s["region"], "addressCountry": "PL"},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification", **s["opening"]},
        "areaServed": {"@type": "Country", "name": "Polska"},
    }
    text = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def sc_asset(a, page):
    """Adres pliku z wersją z zawartości (?v=…): po zmianie pliku przeglądarki nie biorą starej kopii."""
    path = a["path"]
    digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]
    return f"{path}?v={digest}"


def sc_hero_video(a, page):
    """Film w tle nagłówka — tylko gdy plik istnieje (bez pliku zostają slajdy i nie ma błędu 404).
    Adres jest w data-src: main.js wczytuje film, gdy gość nie ogranicza animacji ani danych
    i ma ekran o szerokości co najmniej 900 px (telefony zostają przy slajdach)."""
    src = a["src"]
    if not (ROOT / src).is_file():
        return ""
    return (f'<video class="hero__video" muted loop playsinline preload="none" '
            f'data-src="{esc(src)}" aria-hidden="true"></video>')


def sc_nav(a, page):
    return nav_html(page["nav"])


SHORTCODES = {
    "yt": sc_yt, "img": sc_img, "ph": sc_ph, "mascot": sc_mascot, "icon": sc_icon, "logo": sc_logo,
    "videos": sc_videos, "websites": sc_websites, "portfolio": sc_portfolio, "nav": sc_nav,
    "badges": sc_badges, "asset": sc_asset, "hero_video": sc_hero_video, "gallery": sc_gallery,
    "include": sc_include, "css": sc_css, "jsonld": sc_jsonld,
}


def shortcode(name, attrs, page):
    return SHORTCODES[name](attrs, page)


def render(text, page):
    def var(m):
        source = D.SITE if m.group(1) == "site" else page
        value = source[m.group(2)]
        return str(value) if m.group(2) in RAW_KEYS else esc(value)

    text = VAR.sub(var, text)
    return SHORTCODE.sub(lambda m: shortcode(m.group(1), dict(ATTR.findall(m.group(2))), page), text)


# --- menu ---------------------------------------------------------------------------------
def nav_html(active_file):
    def cur(f):
        return ' aria-current="page"' if f == active_file else ""

    offer_on = any(f == active_file for _, f in D.OFFER)
    sub = "".join(
        f'<li><a href="{f}"{cur(f)}><span class="nav__sub-label">{esc(label)}</span>'
        f'<span class="nav__sub-hint">{esc(D.OFFER_HINTS.get(f, ""))}</span></a></li>'
        for label, f in D.OFFER
    )
    links = "".join(f'<li><a class="nav__link" href="{f}"{cur(f)}>{esc(label)}</a></li>' for label, f in D.NAV)
    btn_cls = "nav__link nav__drop-btn" + (" is-active" if offer_on else "")
    s = D.SITE
    return (
        '<button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" aria-controls="menu">'
        '<span class="nav-toggle__bars" aria-hidden="true"><span></span></span>'
        '<span class="nav-toggle__label">Menu</span></button>\n'
        '<nav class="nav" aria-label="Menu główne">\n<div class="mobile-menu" id="menu">\n<ul class="nav__list">\n'
        f'<li class="nav__drop"><button type="button" class="{btn_cls}" aria-expanded="false" '
        f'aria-controls="menu-oferta">Oferta{icon("chevron", "nav__chev")}</button>\n'
        f'<ul class="nav__sub" id="menu-oferta">{sub}</ul></li>\n{links}\n</ul>\n'
        '<a class="btn btn--rec nav__cta" href="kontakt.html#formularz">'
        '<span class="rec-dot" aria-hidden="true"></span>Wycena</a>\n'
        f'<div class="mobile-menu__foot"><a href="tel:{s["phone_href"]}">{icon("phone")}{s["phone"]}</a>'
        f'<a href="mailto:{s["email"]}">{icon("mail")}{s["email"]}</a></div>\n'
        "</div>\n</nav>"
    )


# --- budowanie ----------------------------------------------------------------------------
def sha(data):
    return hashlib.sha256(data).hexdigest()


def page_url(page):
    """Adres strony na docelowej domenie (podgląd do udostępniania, mapa witryny)."""
    return D.SITE["domain"] + ("" if page["file"] == "index.html" else page["file"])


def sitemap_xml():
    urls = "".join(f"  <url><loc>{esc(page_url(p))}</loc></url>\n" for p in D.PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!-- Złożone przez tools/build.py z listy PAGES w tools/site_data.py -->\n"
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


# Strona błędu: GitHub Pages pokazuje 404.html pod każdym nieistniejącym adresem.
PAGE_404 = {"file": "404.html", "src": "404.html", "mascot": "zdziwiony"}


def page_context(page):
    ctx = dict(page)
    ctx.setdefault("slug", page["file"][:-5])
    ctx.setdefault("url", page_url(page))
    ctx.setdefault("robots", '<meta name="robots" content="noindex, nofollow">' if D.DRAFT else "")
    ctx.setdefault("head_extra", "")
    return ctx


def build(root=ROOT, out=None, force=False):
    root = Path(root)
    out = Path(out) if out else root
    parts = {n: (root / "src" / "partials" / f"{n}.html").read_text(encoding="utf-8")
             for n in ("head", "header", "footer")}
    hashes_path = out / "tools" / ".build-hashes.json"
    old = json.loads(hashes_path.read_text(encoding="utf-8")) if hashes_path.exists() else {}
    new = {}
    written = []

    def emit(name, text, source):
        target = out / name
        if target.exists() and not force and old.get(name) != sha(target.read_bytes()):
            print(f"POMINIĘTO {name}: plik zmieniony ręcznie. Przenieś zmiany do "
                  f"{source} albo zbuduj z --force.", file=sys.stderr)
            if name in old:
                new[name] = old[name]
            return
        data = text.encode("utf-8")
        target.write_bytes(data)
        new[name] = sha(data)
        written.append(target)

    def note(text, source):
        return text.replace("<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + GEN_NOTE.format(src=source), 1)

    for page in D.PAGES:
        source = f"src/strony/{page['src']}"
        body = (root / source).read_text(encoding="utf-8").strip()
        doc = parts["head"] + parts["header"] + '<main id="tresc">\n' + body + "\n</main>\n" + parts["footer"]
        emit(page["file"], note(render(doc, page_context(page)), source), source)
    emit("404.html", note(render((root / "src" / "404.html").read_text(encoding="utf-8"), PAGE_404), "src/404.html"),
         "src/404.html")
    emit("sitemap.xml", sitemap_xml(), "tools/site_data.py (PAGES)")
    hashes_path.parent.mkdir(parents=True, exist_ok=True)
    hashes_path.write_text(json.dumps(new, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return written


if __name__ == "__main__":
    done = build(ROOT, force="--force" in sys.argv[1:])
    pages = [p for p in done if p.suffix == ".html"]
    sitemap = any(p.name == "sitemap.xml" for p in done)
    print(f"Zbudowano {len(pages)} z {len(D.PAGES) + 1} stron" + (" i mapę witryny." if sitemap else "."))
