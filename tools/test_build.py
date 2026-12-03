"""Testy generatora (build.py), danych (site_data.py) i walidatora (check_site.py).

Uruchom:  python3 -m unittest tools/test_build.py -v
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import build  # noqa: E402
import check_site  # noqa: E402
import site_data  # noqa: E402

PAGE = {
    "file": "index.html",
    "src": "index.html",
    "title": "Test",
    "description": "Opis testowy",
    "nav": "index.html",
    "mascot": "aparat",
}


def built_page(name):
    """Zbudowana strona z katalogu głównego (po python3 tools/build.py)."""
    return (ROOT / name).read_text(encoding="utf-8")


def ids_in_order(html):
    return re.findall(r'<section[^>]*\sid="([\w-]+)"', html)


_SITE = {}


def built_site():
    """Wszystkie strony zbudowane od zera do katalogu tymczasowego (raz na przebieg testów)."""
    if not _SITE:
        with tempfile.TemporaryDirectory() as tmp:
            build.build(ROOT, Path(tmp))
            _SITE.update({p.name: p.read_text(encoding="utf-8") for p in Path(tmp).glob("*.html")})
    return _SITE


def section_html(html, sid):
    m = re.search(r'<section[^>]*\sid="%s"[^>]*>(.*?)</section>' % sid, html, re.S)
    return m.group(1) if m else None


def yt_ids(html):
    return re.findall(r'data-yt="([\w-]{11})"', html)


class RenderTests(unittest.TestCase):
    def test_site_placeholders(self):
        self.assertEqual(build.render("{{site.phone}}", PAGE), "608 751 340")

    def test_page_placeholders(self):
        self.assertEqual(build.render("{{page.title}}", PAGE), "Test")

    def test_unknown_key_fails(self):
        with self.assertRaises(KeyError):
            build.render("{{site.nope}}", PAGE)

    def test_unknown_shortcode_fails(self):
        with self.assertRaises(KeyError):
            build.render('{{nieznany a="b"}}', PAGE)

    def test_yt_shortcode(self):
        out = build.render(
            '{{yt id="zwTnBG8vDq8" title="Reklama wez-mnie.pl" meta="Reklama"}}', PAGE
        )
        self.assertIn('data-yt="zwTnBG8vDq8"', out)
        self.assertIn("i.ytimg.com/vi/zwTnBG8vDq8/hqdefault.jpg", out)
        self.assertIn('type="button"', out)
        self.assertIn('aria-label="Odtwórz film: Reklama wez-mnie.pl"', out)
        self.assertNotIn("yt--tall", out)
        tall = build.render('{{yt id="wAdY1t8OZ2c" title="Rolka" tall="1"}}', PAGE)
        self.assertIn("yt--tall", tall)

    def test_img_shortcode(self):
        saved = build.MANIFEST
        build.MANIFEST = {"photos/dron-zamek": [1920, 1280]}
        try:
            out = build.render(
                '{{img name="photos/dron-zamek" alt="Zamek z lotu drona" sizes="100vw"}}', PAGE
            )
        finally:
            build.MANIFEST = saved
        self.assertIn('src="assets/img/photos/dron-zamek-800.jpg"', out)
        self.assertIn("assets/img/photos/dron-zamek-800.jpg 800w", out)
        self.assertIn("assets/img/photos/dron-zamek.jpg 1920w", out)
        self.assertIn('width="1920" height="1280"', out)
        self.assertIn('loading="lazy"', out)
        self.assertIn('alt="Zamek z lotu drona"', out)

    def test_img_unknown_fails(self):
        saved = build.MANIFEST
        build.MANIFEST = {}
        try:
            with self.assertRaises(KeyError):
                build.render('{{img name="photos/brak" alt="x"}}', PAGE)
        finally:
            build.MANIFEST = saved

    def test_ph_shortcode(self):
        out = build.render('{{ph label="Miejsce na zdjęcie: portret w biurze" ratio="4/5"}}', PAGE)
        self.assertIn('class="ph', out)
        self.assertIn("Miejsce na zdjęcie: portret w biurze", out)
        self.assertIn("aspect-ratio:4/5", out)

    def test_mascot_shortcode(self):
        out = build.render('{{mascot variant="drony" lines="Hau!|Lecę"}}', PAGE)
        self.assertIn('data-mascot="drony"', out)
        self.assertIn('data-lines="Hau!|Lecę"', out)
        self.assertIn('data-mascot="aparat"', build.render('{{mascot lines="Hau!"}}', PAGE))

    def test_asset_shortcode_versions(self):
        out = build.render('{{asset path="assets/css/style.css"}}', PAGE)
        self.assertRegex(out, r"^assets/css/style\.css\?v=[0-9a-f]{8}$")
        with self.assertRaises(FileNotFoundError):
            build.render('{{asset path="assets/css/brak.css"}}', PAGE)
        head = (build.ROOT / "src" / "partials" / "head.html").read_text(encoding="utf-8")
        for path in ("assets/css/style.css", "assets/js/main.js", "assets/js/mascot.js"):
            self.assertIn('{{asset path="%s"}}' % path, head, f"{path} bez wersji w head.html")

    def test_mascot_unknown_variant_fails(self):
        with self.assertRaises(KeyError):
            build.render('{{mascot variant="dronny"}}', PAGE)
        for page in site_data.PAGES:
            self.assertIn(page["mascot"], build.MASCOT_VARIANTS, page["file"])
        js = (build.ROOT / "assets" / "js" / "mascot.js").read_text(encoding="utf-8")
        for variant in build.MASCOT_VARIANTS:
            self.assertRegex(js, r"\b%s:\s*\{" % variant, f"mascot.js nie rysuje wariantu {variant}")

    def test_icon_shortcode(self):
        out = build.render('{{icon name="drone"}}', PAGE)
        self.assertTrue(out.startswith("<svg"))
        self.assertIn('aria-hidden="true"', out)
        with self.assertRaises(KeyError):
            build.render('{{icon name="brak"}}', PAGE)

    def test_videos_shortcode(self):
        saved = site_data.VIDEOS
        site_data.VIDEOS = [
            {"id": "zwTnBG8vDq8", "title": "A", "meta": "m", "sets": {"firmowe"}, "tall": False},
            {"id": "wAdY1t8OZ2c", "title": "B", "meta": "m", "sets": {"rolki"}, "tall": True},
        ]
        try:
            out = build.render('{{videos set="rolki"}}', PAGE)
        finally:
            site_data.VIDEOS = saved
        self.assertIn('data-yt="wAdY1t8OZ2c"', out)
        self.assertNotIn("zwTnBG8vDq8", out)
        self.assertIn("yt--tall", out)

    def test_websites_shortcode(self):
        saved_w, saved_m = site_data.WEBSITES, build.MANIFEST
        site_data.WEBSITES = [
            {"name": "djmm.pl", "url": "https://djmm.pl/", "img": "web/djmm", "year": "2024", "desc": "Strona DJ-a"}
        ]
        build.MANIFEST = {"web/djmm": [1200, 800]}
        try:
            out = build.render("{{websites}}", PAGE)
        finally:
            site_data.WEBSITES, build.MANIFEST = saved_w, saved_m
        self.assertIn('href="https://djmm.pl/"', out)
        self.assertIn('class="browser', out)
        self.assertIn('rel="noopener"', out)
        self.assertIn('href="kontakt.html', out)  # kafel „Twoja strona?”

    def test_websites_without_year(self):
        saved_w, saved_m = site_data.WEBSITES, build.MANIFEST
        site_data.WEBSITES = [
            {"name": "djmm.pl", "url": "https://djmm.pl/", "img": "web/djmm", "year": "", "desc": "Strona DJ-a"}
        ]
        build.MANIFEST = {"web/djmm": [1200, 800]}
        try:
            out = build.render("{{websites}}", PAGE)
        finally:
            site_data.WEBSITES, build.MANIFEST = saved_w, saved_m
        # nieznany rok = brak linijki (została tylko ta z kafla „Twoja strona?”)
        self.assertEqual(out.count('class="browser__meta"'), 1)

    def test_websites_slots(self):
        saved_w, saved_m = site_data.WEBSITES, build.MANIFEST
        site_data.WEBSITES = [
            {"name": "djmm.pl", "url": "https://djmm.pl/", "img": "web/djmm", "year": "", "desc": "Strona DJ-a"}
        ]
        build.MANIFEST = {"web/djmm": [1200, 800]}
        try:
            out = build.render('{{websites slots="2"}}', PAGE)
            plain = build.render("{{websites}}", PAGE)
        finally:
            site_data.WEBSITES, build.MANIFEST = saved_w, saved_m
        # spec §6: portfolio stron „+ miejsca na kolejne” — przed kaflem „Twoja strona?”
        self.assertEqual(out.count('class="browser browser--slot"'), 2)
        self.assertIn("Miejsce na kolejną stronę", out)
        self.assertLess(out.rindex("browser--slot"), out.index("browser--you"))
        self.assertNotIn("browser--slot", plain)

    def test_include_shortcode(self):
        saved = build.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "src" / "partials").mkdir(parents=True)
            (Path(tmp) / "src" / "partials" / "kawalek.html").write_text(
                '<p>{{site.phone}}</p>{{icon name="check"}}', encoding="utf-8")
            build.ROOT = Path(tmp)
            try:
                out = build.render('{{include name="kawalek"}}', PAGE)
                for bad in ("nie-ma", "../kawalek"):
                    with self.assertRaises(KeyError, msg=bad):
                        build.render('{{include name="%s"}}' % bad, PAGE)
            finally:
                build.ROOT = saved
        self.assertIn("<p>608 751 340</p>", out)  # wstawka przechodzi przez te same skróty co strona
        self.assertIn('<svg class="icon"', out)

    def test_hero_video_only_when_file_exists(self):
        saved = build.ROOT
        code = '{{hero_video src="assets/video/hero.mp4"}}'
        with tempfile.TemporaryDirectory() as tmp:
            build.ROOT = Path(tmp)
            try:
                self.assertEqual(build.render(code, PAGE), "")  # brak pliku = brak <video>, brak 404
                (Path(tmp) / "assets" / "video").mkdir(parents=True)
                (Path(tmp) / "assets" / "video" / "hero.mp4").write_bytes(b"\0")
                out = build.render(code, PAGE)
            finally:
                build.ROOT = saved
        self.assertIn('class="hero__video"', out)
        self.assertIn('data-src="assets/video/hero.mp4"', out)
        self.assertIn(" muted", out)
        self.assertNotIn(' src="', out)  # plik wczytuje dopiero skrypt

    def test_portfolio_shortcode(self):
        saved = site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES, site_data.DESIGNS, build.MANIFEST
        site_data.PORTFOLIO = [{"img": "photos/dron-zamek", "alt": "Zamek", "cats": {"drony", "zdjecia"}}]
        site_data.VIDEOS = [{"id": "zwTnBG8vDq8", "title": "A", "meta": "m", "sets": {"firmowe"}, "tall": False}]
        site_data.WEBSITES, site_data.DESIGNS = [], []
        build.MANIFEST = {"photos/dron-zamek": [1920, 1280]}
        try:
            out = build.render("{{portfolio}}", PAGE)
        finally:
            site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES, site_data.DESIGNS, build.MANIFEST = saved
        self.assertIn('data-cats="drony zdjecia"', out)
        self.assertIn('data-cats="filmy"', out)
        self.assertIn("data-lightbox", out)
        self.assertIn('href="assets/img/photos/dron-zamek.jpg"', out)

    def test_gallery_shortcode(self):
        saved = site_data.PORTFOLIO, build.MANIFEST
        site_data.PORTFOLIO = [
            {"img": "photos/a", "alt": "Zamek z drona", "cats": {"drony"}},
            {"img": "photos/b", "alt": "Detal", "cats": {"zdjecia"}},
            {"img": "photos/c", "alt": "Pomost z góry", "cats": {"drony"}, "pos": "50% 100%"},
        ]
        build.MANIFEST = {"photos/a": [1920, 1080], "photos/b": [800, 1000], "photos/c": [1496, 1840]}
        try:
            out = build.render('{{gallery cat="drony"}}', PAGE)
            with self.assertRaises(KeyError):
                build.render('{{gallery cat="nic"}}', PAGE)
        finally:
            site_data.PORTFOLIO, build.MANIFEST = saved
        self.assertIn("data-lightbox", out)
        self.assertIn('href="assets/img/photos/a.jpg" data-caption="Zamek z drona"', out)
        self.assertNotIn("photos/b", out)
        self.assertEqual(out.count('<li class="gallery__item"'), 2)
        # pionowy kadr w równej siatce: wybieramy, którą część pokazać (cały kadr jest w podglądzie)
        self.assertIn('<li class="gallery__item" style="--pos:50% 100%">', out)
        self.assertIn('<li class="gallery__item"><a href="assets/img/photos/a.jpg"', out)

    def test_gallery_set_shortcode(self):
        # galerie spoza PORTFOLIO (np. portrety par tylko na „Ślubach”): {{gallery set="…"}}
        saved = getattr(site_data, "GALLERIES", {}), build.MANIFEST
        site_data.GALLERIES = {"sluby": [{"img": "photos/a", "alt": "Para na grani"},
                                         {"img": "photos/b", "alt": "Welon", "pos": "50% 30%"}]}
        build.MANIFEST = {"photos/a": [1920, 1280], "photos/b": [1280, 1600]}
        try:
            out = build.render('{{gallery set="sluby"}}', PAGE)
            with self.assertRaises(KeyError):
                build.render('{{gallery set="nie-ma"}}', PAGE)
        finally:
            site_data.GALLERIES, build.MANIFEST = saved
        self.assertIn("data-lightbox", out)
        self.assertEqual(out.count('<li class="gallery__item"'), 2)
        self.assertIn('href="assets/img/photos/a.jpg" data-caption="Para na grani"', out)
        self.assertIn('<li class="gallery__item" style="--pos:50% 30%">', out)

    def test_portfolio_design_items(self):
        # makiety projektów (wstawki z src/partials/) jako kategoria „grafika” w Realizacjach
        saved = (site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES,
                 getattr(site_data, "DESIGNS", []), build.ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "src" / "partials").mkdir(parents=True)
            (Path(tmp) / "src" / "partials" / "projekt-a.html").write_text(
                '<figure class="design"><p>{{site.phone}}</p></figure>\n', encoding="utf-8")
            site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES = [], [], []
            site_data.DESIGNS = ["projekt-a"]
            build.ROOT = Path(tmp)
            try:
                out = build.render("{{portfolio}}", PAGE)
            finally:
                (site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES,
                 site_data.DESIGNS, build.ROOT) = saved
        self.assertIn('<li class="portfolio-item portfolio-item--design" data-cats="grafika">'
                      '<figure class="design"><p>608 751 340</p></figure></li>', out)

    def test_portfolio_photo_position(self):
        # wysoki kadr w kafelku 4:3: "pos" wybiera widoczną część (cały kadr jest w podglądzie)
        saved = (site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES,
                 getattr(site_data, "DESIGNS", []), build.MANIFEST)
        site_data.PORTFOLIO = [{"img": "photos/a", "alt": "Schody", "cats": {"zdjecia"}, "pos": "50% 30%"},
                               {"img": "photos/b", "alt": "Detal", "cats": {"zdjecia"}}]
        site_data.VIDEOS, site_data.WEBSITES, site_data.DESIGNS = [], [], []
        build.MANIFEST = {"photos/a": [501, 1320], "photos/b": [1200, 800]}
        try:
            out = build.render("{{portfolio}}", PAGE)
        finally:
            (site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES,
             site_data.DESIGNS, build.MANIFEST) = saved
        self.assertIn('<li class="portfolio-item" data-cats="zdjecia" style="--pos:50% 30%">', out)
        self.assertIn('<li class="portfolio-item" data-cats="zdjecia"><a href="assets/img/photos/b.jpg"', out)

    def test_portfolio_spreads_kinds_evenly(self):
        # zdjęcia i filmy przeplatane równo na całej długości (bez długiego ogona samych filmów)
        saved = (site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES,
                 getattr(site_data, "DESIGNS", []), build.MANIFEST)
        site_data.PORTFOLIO = [{"img": f"photos/p{i}", "alt": f"Zdjęcie {i}", "cats": {"drony"}} for i in range(4)]
        site_data.VIDEOS = [{"id": f"AAAAAAAAAA{i}", "title": f"Film {i}", "meta": "", "sets": {"firmowe"},
                             "tall": False} for i in range(2)]
        site_data.WEBSITES, site_data.DESIGNS = [], []
        build.MANIFEST = {f"photos/p{i}": [1200, 800] for i in range(4)}
        try:
            out = build.render("{{portfolio}}", PAGE)
        finally:
            (site_data.PORTFOLIO, site_data.VIDEOS, site_data.WEBSITES,
             site_data.DESIGNS, build.MANIFEST) = saved
        kinds = ["V" if "--video" in c else "P" for c in re.findall(r'<li class="(portfolio-item[^"]*)"', out)]
        self.assertEqual("".join(kinds), "PVPPVP")

    def test_nav_active(self):
        html = build.nav_html("drony.html")
        self.assertEqual(html.count('aria-current="page"'), 1)
        self.assertRegex(html, r'href="drony\.html"[^>]*aria-current="page"')
        self.assertRegex(html, r'<button[^>]*class="[^"]*is-active[^"]*"[^>]*>\s*Oferta')

    def test_nav_offer_inactive_elsewhere(self):
        self.assertNotRegex(build.nav_html("kontakt.html"), r"<button[^>]*is-active")


class BuildTests(unittest.TestCase):
    def test_no_leftover_braces(self):
        with tempfile.TemporaryDirectory() as tmp:
            outs = build.build(ROOT, Path(tmp))
            expected = [p["file"] for p in site_data.PAGES] + ["404.html", "sitemap.xml"]
            self.assertEqual(sorted(p.name for p in outs), sorted(expected))
            for p in outs:
                self.assertNotIn("{{", p.read_text(encoding="utf-8"), p.name)

    def test_no_root_relative_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            for p in build.build(ROOT, Path(tmp)):
                text = p.read_text(encoding="utf-8")
                self.assertIsNone(
                    re.search(r'(?:href|src|srcset|poster)="/(?!/)', text), p.name
                )

    def test_build_keeps_hand_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            target = build.build(ROOT, out)[0]
            target.write_text(
                target.read_text(encoding="utf-8") + "<!-- ręczna zmiana -->", encoding="utf-8"
            )
            build.build(ROOT, out)
            self.assertIn("ręczna zmiana", target.read_text(encoding="utf-8"))
            build.build(ROOT, out, force=True)
            self.assertNotIn("ręczna zmiana", target.read_text(encoding="utf-8"))


class HomeTests(unittest.TestCase):
    """Strona główna wg spec §6 (15 punktów), zbudowana od zera do katalogu tymczasowego."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        build.build(ROOT, Path(cls.tmp.name))
        cls.html = (Path(cls.tmp.name) / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def section(self, sid):
        m = re.search(r'<section[^>]*\sid="%s"[^>]*>(.*?)</section>' % sid, self.html, re.S)
        self.assertIsNotNone(m, f"brak sekcji #{sid}")
        return m.group(1)

    def test_home_sections(self):
        self.assertEqual(ids_in_order(self.html), [
            "hero", "uslugi", "korzenie", "filmy", "rolki", "drony", "www", "grafika",
            "nagrody", "sprzet", "maskotka", "proces", "faq", "kontakt",
        ])

    def test_home_videos(self):
        self.assertIn('data-yt-modal="5uKmi5SuaZA"', self.section("hero"))
        films = re.findall(r'data-yt="([\w-]{11})"', self.section("filmy"))
        self.assertEqual(films, ["zwTnBG8vDq8", "qel6f2Tt6aw", "yedyL7U-MDM", "8kKFbJrIL1k", "IB8OJrPq42E"])
        reels = self.section("rolki")
        self.assertEqual(re.findall(r'data-yt="([\w-]{11})"', reels),
                         ["wAdY1t8OZ2c", "5OR7ZEbxOoI", "IcVpGAJWk9k", "p1i9M2wtu4g", "bJaCt7YG59Q", "m4BiA6-ZQMg"])
        self.assertEqual(reels.count('class="yt yt--tall"'), 6)

    def test_home_websites(self):
        www = self.section("www")
        for url in ("https://djmm.pl/", "https://dj-wesele-z-klasa.net.pl/", "https://www.pawelstec.eu/"):
            self.assertIn(f'href="{url}"', www)
        self.assertIn("Twoja strona?", www)

    def test_home_contact_form(self):
        kontakt = self.section("kontakt")
        self.assertIn(f'data-mailto="{site_data.SITE["email"]}"', kontakt)
        for name in ("name", "email", "message"):
            self.assertRegex(kontakt, r'<(?:input|textarea)[^>]*name="%s"[^>]*required' % name)
        self.assertIn(f'href="tel:{site_data.SITE["phone_href"]}"', kontakt)

    def test_form_labels_keep_asterisk_inline(self):
        # .form label to siatka: goły tekst + <span class="req"> to dwa wiersze (gwiazdka spada pod tekst)
        self.assertEqual(re.findall(r'<label>([^<]+)<span class="req">', self.html), [])

    def test_home_service_links_to_sections(self):
        uslugi = self.section("uslugi")
        self.assertIn('href="dla-firm.html#foto"', uslugi)
        self.assertIn('href="dla-firm.html#wideo"', uslugi)

    def test_home_travel_faq_follows_spec(self):
        faq = self.section("faq")
        # spec §7: obszar działania jak na pawelstec.eu, koszt dojazdu „ustalamy indywidualnie”
        for city in ("Sandomierz", "Stalowa Wola", "Tarnobrzeg", "Rzeszów", "Kraków", "Kielce", "Lublin", "Warszawa"):
            self.assertIn(city, faq)
        self.assertIn("Koszt dojazdu ustalamy indywidualnie", faq)

    def test_home_design_samples_labelled(self):
        # spec §7: projekty-koncepcje w barwach agencji „opisane jako przykładowe”
        self.assertGreaterEqual(self.section("grafika").lower().count("przykładowy projekt"), 3)

    def test_home_gear_links_full_list(self):
        self.assertIn('href="o-nas.html#sprzet"', self.section("sprzet"))


class SubpageTests(unittest.TestCase):
    """Podstrony wg spec §6, zbudowane od zera do katalogu tymczasowego."""

    def page(self, name):
        return built_site()[name]

    def section(self, name, sid):
        body = section_html(self.page(name), sid)
        self.assertIsNotNone(body, f"{name}: brak sekcji #{sid}")
        return body

    def assert_page_has(self, name, ids):
        found = ids_in_order(self.page(name))
        self.assertEqual([i for i in found if i in ids], ids, f"{name}: sekcje {found}")

    # --- Dla firm -------------------------------------------------------------------------
    def test_dla_firm_sections(self):
        self.assert_page_has("dla-firm.html", ["foto", "wideo", "wydarzenia", "postprodukcja", "proces", "faq"])

    def test_dla_firm_photo_services(self):
        foto = self.section("dla-firm.html", "foto")
        for title in ("Portret i sesje wizerunkowe", "Architektura i wnętrza", "Produkt i detal", "Reportaż z wydarzeń"):
            self.assertIn(title, foto)
        # zdjęć firmowych, których jeszcze nie ma, nie udajemy: widoczne zastępniki (spec §7)
        self.assertIn('aria-label="Miejsce na zdjęcie: portret biznesowy w biurze"', foto)
        self.assertIn('aria-label="Miejsce na zdjęcie: packshot na białym tle"', foto)

    def test_dla_firm_videos(self):
        name = "dla-firm.html"
        wideo = yt_ids(self.section(name, "wideo"))
        for vid in ("zwTnBG8vDq8", "qel6f2Tt6aw", "yedyL7U-MDM",                                 # filmy promocyjne
                    "_cgzj8y4A-o", "P7MbJIY6YyU", "YFyp9b9VrdI", "8kKFbJrIL1k", "SGuNRsEFTdY",  # teledyski
                    "wAdY1t8OZ2c", "5OR7ZEbxOoI", "IcVpGAJWk9k", "p1i9M2wtu4g", "bJaCt7YG59Q", "m4BiA6-ZQMg"):
            self.assertIn(vid, wideo)
        self.assertEqual(sorted(yt_ids(self.section(name, "wydarzenia"))), ["IB8OJrPq42E", "a5SUQwZuKx4"])
        self.assertEqual(yt_ids(self.section(name, "postprodukcja")), ["dBiIC1a07r0"])

    def test_dla_firm_no_video_twice(self):
        ids = yt_ids(self.page("dla-firm.html"))
        self.assertEqual(sorted({i for i in ids if ids.count(i) > 1}), [])

    def test_dla_firm_faq_terms_individual(self):
        faq = self.section("dla-firm.html", "faq")
        # spec §7: ceny, terminy, prawa, dojazd i liczba poprawek = „ustalamy indywidualnie”
        for topic in ("kosztuje", "Termin", "prawa", "dojazd", "poprawek"):
            self.assertIn(topic, faq)
        self.assertGreaterEqual(faq.count("ustalamy indywidualnie"), 5)

    # --- Drony ----------------------------------------------------------------------------
    def test_drony_sections(self):
        self.assert_page_has("drony.html", ["flota", "zastosowania", "galeria", "filmy", "bezpieczenstwo"])

    def test_drony_fleet_specs(self):
        flota = self.section("drony.html", "flota")
        for text in ("Inspire 2", "Zenmuse X5S", "Micro 4/3", "5.2K", "CinemaDNG", "ProRes",
                     "Avata 360", "360° w 8K", "60 kl./s", "FPV", "Mini 5 Pro", "1 cal"):
            self.assertIn(text, flota)

    def test_drony_uses(self):
        uses = self.section("drony.html", "zastosowania")
        for text in ("Kościoły i domy weselne", "Okolica i miejscowości", "Nieruchomości",
                     "Inwestycje i postęp budowy", "Gminy i turystyka", "Wydarzenia plenerowe"):
            self.assertIn(text, uses)

    def test_drony_gallery_opens_in_lightbox(self):
        gallery = self.section("drony.html", "galeria")
        self.assertIn("data-lightbox", gallery)
        links = re.findall(r'<a href="assets/img/photos/[\w-]+\.jpg" data-caption="[^"]+"', gallery)
        self.assertGreaterEqual(len(links), 6)
        # serce z ludzi widziane z góry to lot nad grupą osób — przeczyłoby sekcji o bezpieczeństwie
        self.assertNotIn("photos/dron-serce", gallery)

    def test_drony_films(self):
        self.assertEqual(yt_ids(self.section("drony.html", "filmy")), ["Po9ePSSH9Ko", "xR44lRRoObI", "pxyMrMsv-BI"])

    def test_drony_safety_without_promises(self):
        safety = self.section("drony.html", "bezpieczenstwo")
        for text in ("stref", "pogod", "miejsce startu", "zgod", "Nie latamy nad"):
            self.assertIn(text, safety)
        self.assertIn("numer operatora", safety)  # miejsce na numer operatora i uprawnienia (spec §7)
        self.assertNotIn("certyfikat", self.page("drony.html").lower())

    # --- Grafika i druk -------------------------------------------------------------------
    def test_grafika_sections(self):
        self.assert_page_has("grafika.html", ["identyfikacja", "druk", "social", "fotoprodukty", "projekty"])

    def test_grafika_services(self):
        # spec §6: logo i identyfikacja, druk, social media, fotoprodukty
        self.assertIn("Logo", self.section("grafika.html", "identyfikacja"))
        druk = self.section("grafika.html", "druk")
        for name in ("Wizytówki", "Kalendarze", "Banery i roll-upy", "Ulotki i plakaty", "Zaproszenia i papeteria ślubna"):
            self.assertIn(name, druk)
        self.assertIn("social mediów", self.section("grafika.html", "social"))
        foto = self.section("grafika.html", "fotoprodukty")
        for name in ("Albumy", "Fotoksiążki", "Odbitki"):
            self.assertIn(name, foto)
        self.assertIn('href="handel.html#fotoprodukty"', foto)

    def test_grafika_sample_projects_labelled(self):
        projekty = self.section("grafika.html", "projekty")
        for cls in ("biz-card", "cal", "rollup"):
            self.assertIn(f'class="{cls}', projekty)
        self.assertGreaterEqual(projekty.lower().count("przykładowy projekt"), 3)
        self.assertRegex(projekty, r'class="ph[" ]')  # miejsca na prawdziwe projekty (spec §7)
        for sid in ("identyfikacja", "social"):
            self.assertIn("przykładowy projekt", self.section("grafika.html", sid).lower(), sid)

    # --- Strony WWW -----------------------------------------------------------------------
    def test_strony_www_sections(self):
        self.assert_page_has("strony-www.html", ["co-dostajesz", "proces", "portfolio"])

    def test_strony_www_portfolio(self):
        portfolio = self.section("strony-www.html", "portfolio")
        for url in ("https://djmm.pl/", "https://dj-wesele-z-klasa.net.pl/", "https://www.pawelstec.eu/"):
            self.assertIn(f'href="{url}"', portfolio)
        self.assertIn("Miejsce na kolejną stronę", portfolio)
        self.assertIn("Twoja strona?", portfolio)

    def test_strony_www_package_individual(self):
        offer = self.section("strony-www.html", "co-dostajesz")
        for word in ("domen", "hosting", "opiek"):
            self.assertIn(word, offer)
        self.assertIn("ustalamy indywidualnie", offer)

    # --- Handel ---------------------------------------------------------------------------
    def test_handel_sections(self):
        self.assert_page_has("handel.html", ["apple", "fotoprodukty", "druk"])

    def test_handel_apple_without_prices_or_photos(self):
        apple = self.section("handel.html", "apple")
        low = apple.lower()
        # jak we wpisie ze stycznia 2025: nowe urządzenia, legalne źródła, gwarancja, konkretny model
        for word in ("nowe", "legaln", "gwarancj", "model", "faktur"):
            self.assertIn(word, low)
        self.assertIn("Apple Inc.", apple)  # nota o znakach towarowych
        self.assertNotIn("<img", apple)
        self.assertEqual(re.findall(r"\d[\d\s]*(?:zł|PLN)(?!\w)", self.page("handel.html")), [])

    def test_handel_photo_products_and_print(self):
        foto = self.section("handel.html", "fotoprodukty")
        for name in ("Albumy", "Fotoksiążki", "Odbitki"):
            self.assertIn(name, foto)
        self.assertIn('href="grafika.html#druk"', self.section("handel.html", "druk"))

    # --- Śluby ----------------------------------------------------------------------------
    def test_sluby_sections(self):
        self.assert_page_has("sluby.html", ["korzenie", "filmy", "galeria", "nagrody"])

    def test_sluby_roots_lessons(self):
        korzenie = self.section("sluby.html", "korzenie")
        for text in ("Bez dubli", "Emocje", "Wiele kamer", "Kolor i montaż"):
            self.assertIn(text, korzenie)
        self.assertIn('href="dla-firm.html"', korzenie)

    def test_sluby_films_and_booking_link(self):
        self.assertEqual(yt_ids(self.section("sluby.html", "filmy")),
                         ["TolWCqFZxlk", "5uKmi5SuaZA", "pxyMrMsv-BI", "OPVAfhJt6wM", "65Yx9uiZyJU", "1M4XlApc7QM"])
        # rezerwacje ślubów: pawelstec.eu (spec §6) — w nagłówku strony, nie tylko w stopce
        self.assertIn('href="https://www.pawelstec.eu/"', self.section("sluby.html", "start"))

    def test_sluby_gallery_opens_in_lightbox(self):
        gallery = self.section("sluby.html", "galeria")
        self.assertIn("data-lightbox", gallery)
        links = re.findall(r'<a href="assets/img/photos/([\w-]+)\.jpg" data-caption="[^"]+"', gallery)
        self.assertGreaterEqual(len(links), 12)
        self.assertGreaterEqual(len([n for n in links if n.startswith("slub-")]), 8)
        self.assertEqual(len(links), len(set(links)))

    def test_sluby_awards(self):
        awards = self.section("sluby.html", "nagrody")
        for label in ("Orły Fotografii 2025", "Orły Fotografii 2026", "Firma z klasą 2025", "Firma z klasą 2026"):
            self.assertIn(label, awards)
        self.assertIn('href="%s"' % site_data.SITE["reviews"], awards)

    # --- Realizacje -----------------------------------------------------------------------
    REALIZACJE_FILTERS = ["wszystko", "filmy", "rolki", "wydarzenia", "drony", "sluby", "zdjecia", "grafika", "www"]

    def test_realizacje_filters(self):
        page = self.page("realizacje.html")
        self.assertEqual(re.findall(r'data-filter="([\w-]+)"', page), self.REALIZACJE_FILTERS)
        self.assertEqual(re.findall(r'data-filter="([\w-]+)" aria-pressed="true"', page), ["wszystko"])
        cats = [set(c.split()) for c in re.findall(r'data-cats="([^"]*)"', page)]
        self.assertGreater(len(cats), 20)
        known = set(self.REALIZACJE_FILTERS[1:])
        self.assertEqual([c for c in cats if not c & known], [])
        # żaden filtr nie zostawia pustej siatki
        self.assertEqual([f for f in self.REALIZACJE_FILTERS[1:] if not any(f in c for c in cats)], [])

    def test_realizacje_photos_open_full_screen(self):
        page = self.page("realizacje.html")
        self.assertIn('class="portfolio-grid" role="list" data-lightbox', page)
        self.assertGreaterEqual(len(re.findall(r'<a href="assets/img/photos/[\w-]+\.jpg" data-caption=', page)), 10)

    def test_realizacje_designs_labelled(self):
        page = self.page("realizacje.html")
        self.assertGreaterEqual(page.count('class="portfolio-item portfolio-item--design" data-cats="grafika"'), 3)
        self.assertGreaterEqual(page.lower().count("przykładowy projekt"), 3)

    # --- O nas ----------------------------------------------------------------------------
    def test_o_nas_sections(self):
        self.assert_page_has("o-nas.html", ["historia", "zespol", "sprzet", "nagrody", "wspolprace", "maskotka"])

    def test_o_nas_history(self):
        historia = self.section("o-nas.html", "historia")
        for text in ("4 stycznia 2025", "Orły Fotografii", "śluby"):
            self.assertIn(text, historia)

    def test_o_nas_team_without_roles(self):
        team = self.section("o-nas.html", "zespol")
        for text in ("Dorota", "Paweł", "do 2 fotografów i 3 operatorów"):
            self.assertIn(text, team)
        # role dopiero, gdy je podacie (spec §7)
        for role in ("właściciel", "prezes", "ceo", "założyciel", "kierownik"):
            self.assertNotIn(role, team.lower())

    def test_o_nas_gear(self):
        gear = self.section("o-nas.html", "sprzet")
        for text in ("Nikon Z8", "Nikon ZR", "Nikon Zf", "Nikon Z6 III", "×2", "Szeroka gama obiektywów",
                     "DJI Osmo Pocket 4P", "Inspire 2", "Zenmuse X5S", "Avata 360", "Mini 5 Pro"):
            self.assertIn(text, gear)
        for brand in ("NIKKOR", "Sigma", "Tamron", "Viltrox", "Samyang"):  # obiektywy bez marek (spec §7)
            self.assertNotIn(brand, gear)

    def test_o_nas_awards_and_memberships(self):
        awards = self.section("o-nas.html", "nagrody")
        for label in ("Orły Fotografii 2025 · złoty medal", "Orły Fotografii 2026 · laureat",
                      "Firma z klasą 2025", "Firma z klasą 2026", "ISPWP", "MyWed", "WEVA", "Wevsy"):
            self.assertIn(label, awards)

    def test_o_nas_cooperation(self):
        coop = self.section("o-nas.html", "wspolprace")
        self.assertIn("Z Serca dla Serca", coop)
        # szkoła i orkiestra jako realizacje (filmy), nie logotypy „zaufali nam” (spec §7)
        self.assertEqual(sorted(yt_ids(coop)), ["IB8OJrPq42E", "a5SUQwZuKx4"])

    def test_o_nas_mascot_profile(self):
        profile = self.section("o-nas.html", "maskotka")
        self.assertIn("data-mascot=", profile)
        self.assertIn("Dyrektor ds. morale", profile)

    # --- Poradnik (spec §9) ---------------------------------------------------------------
    PORADNIK_IDS = ["narzedzia", "krok-po-kroku", "prompty", "po-polsku", "licencje", "prawo", "platformy", "bledy", "faq"]

    def test_poradnik_sections(self):
        self.assert_page_has("poradnik.html", self.PORADNIK_IDS)

    def test_poradnik_toc_links_sections(self):
        html = self.page("poradnik.html")
        toc = re.search(r'<nav class="toc"[^>]*>(.*?)</nav>', html, re.S)
        self.assertIsNotNone(toc, "poradnik.html: brak spisu treści")
        links = re.findall(r'href="#([\w-]+)"', toc.group(1))
        self.assertEqual([i for i in links if i in self.PORADNIK_IDS], self.PORADNIK_IDS)
        # każda pozycja spisu prowadzi do sekcji na tej stronie
        self.assertEqual([i for i in links if i not in ids_in_order(html)], [])

    def test_poradnik_date_and_disclaimer(self):
        html = self.page("poradnik.html")
        self.assertIn("nie jest poradą prawną", html)
        # data „stan na…” w nagłówku i przy każdym fragmencie prawnym i licencyjnym
        self.assertIn("stan na 2 grudnia 2026", self.section("poradnik.html", "start").lower())
        for sid in ("narzedzia", "licencje", "prawo", "platformy"):
            self.assertIn("stan na 2 grudnia 2026", self.section("poradnik.html", sid).lower(), sid)

    def test_poradnik_key_facts(self):
        tools = self.section("poradnik.html", "narzedzia")
        for name in ("Suno", "ElevenLabs", "Stable Audio", "Flow Music", "Mureka", "AIVA", "Soundraw", "Udio"):
            self.assertIn(name, tools)
        self.assertIn("nie pozwala pobierać", tools)  # uwaga o Udio
        self.assertIn("płatn", self.section("poradnik.html", "licencje"))  # komercyjnie tylko z płatnym planem
        law = self.section("poradnik.html", "prawo")
        for fact in ("art. 50", "2 sierpnia 2026", "13 listopada 2026", "nieprawomocn"):
            self.assertIn(fact, law)

    def test_poradnik_sources_numbered_and_cited(self):
        html = self.page("poradnik.html")
        notes = re.findall(r'<li id="zr-(\d+)"', html)
        self.assertGreaterEqual(len(notes), 20)
        self.assertEqual(notes, [str(n) for n in range(1, len(notes) + 1)])
        cited = list(dict.fromkeys(re.findall(r'href="#zr-(\d+)"', html)))
        self.assertEqual(sorted(set(cited) - set(notes), key=int), [], "przypisy bez źródła")
        self.assertEqual(sorted(set(notes) - set(cited), key=int), [], "źródła bez przypisu")
        self.assertEqual(cited, sorted(cited, key=int), "numeracja w kolejności pierwszego przywołania")
        for n, body in re.findall(r'<li id="zr-(\d+)">(.*?)</li>', html, re.S):
            self.assertIn('href="https://', body, f"źródło {n}")

    def test_poradnik_sources_in_fact_sheet(self):
        # docs/poradnik-zrodla.md to spis sprawdzonych faktów: każde źródło z przypisów musi tam być,
        # żeby dało się sprawdzić, skąd jest każde zdanie poradnika
        page = self.page("poradnik.html")
        sheet = (ROOT / "docs" / "poradnik-zrodla.md").read_text(encoding="utf-8")
        urls = [u.replace("&amp;", "&") for u in re.findall(r'<li id="zr-\d+"><a href="([^"]+)"', page)]
        self.assertGreaterEqual(len(urls), 20)
        self.assertEqual([u for u in urls if u not in sheet], [], "źródła spoza docs/poradnik-zrodla.md")

    def test_poradnik_ends_with_film_invitation(self):
        # spec §7: muzyka z AI nie jest w ofercie; poradnik kończy się zaproszeniem do rozmowy o filmie lub reklamie
        html = self.page("poradnik.html")
        cta = self.section("poradnik.html", ids_in_order(html)[-1])
        self.assertIn('href="kontakt.html#formularz"', cta)
        self.assertRegex(cta, r"film|reklam")

    # --- Kontakt (spec §6: telefon, e-mail, formularz, dane z CEIDG, obszar działania, mapa) ----
    def test_kontakt_sections(self):
        self.assert_page_has("kontakt.html", ["start", "formularz", "dane", "obszar"])

    def test_kontakt_form_fields(self):
        form = re.search(r'<form[^>]*\sdata-mailto="([^"]+)"[^>]*>(.*?)</form>', self.page("kontakt.html"), re.S)
        self.assertIsNotNone(form, "kontakt.html: brak form[data-mailto]")
        self.assertEqual(form.group(1), site_data.SITE["email"])
        body = form.group(2)
        for name in ("name", "email", "message"):
            tag = re.search(r'<(?:input|textarea)[^>]*\sname="%s"[^>]*>' % name, body)
            self.assertIsNotNone(tag, f"brak pola {name}")
            self.assertRegex(tag.group(0), r"\srequired\b", f"pole {name} nie jest wymagane")
        # pola dodatkowe, które main.js wpisuje do wiadomości (composeMessage)
        for name in ("phone", "service", "date"):
            self.assertRegex(body, r'<(?:input|select)[^>]*\sname="%s"' % name)
        self.assertIn('class="form__status"', body)

    def test_kontakt_company_data(self):
        dane = self.section("kontakt.html", "dane")
        for fact in (site_data.SITE["name_full"], "Skowierzyn 221", "37-415", "8652588236", "540436073"):
            self.assertIn(fact, dane)
        html = self.page("kontakt.html")
        self.assertIn('href="tel:+48608751340"', html)
        self.assertIn('href="mailto:%s"' % site_data.SITE["email"], html)

    def test_kontakt_json_ld(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.page("kontakt.html"), re.S)
        self.assertEqual(len(blocks), 1, "kontakt.html: jeden blok JSON-LD")
        data = json.loads(blocks[0])
        self.assertEqual(data["@type"], "ProfessionalService")
        self.assertEqual(data["name"], site_data.SITE["name_full"])
        self.assertEqual(data["telephone"], "+48608751340")
        self.assertEqual(data["taxID"], "8652588236")
        self.assertEqual(data["address"]["postalCode"], "37-415")
        self.assertEqual(data["url"], site_data.SITE["domain"])

    def test_kontakt_map_loads_on_click(self):
        # spec §7: mapa pokazuje okolicę, nie pinezkę domu, i ładuje się dopiero po kliknięciu
        area = self.section("kontakt.html", "obszar")
        self.assertNotIn("<iframe", area)
        btn = re.search(r'<button[^>]*\sdata-map="(https://www\.openstreetmap\.org/export/embed\.html\?[^"]+)"', area)
        self.assertIsNotNone(btn, "brak przycisku mapy ładowanej po kliknięciu")
        self.assertNotIn("marker", btn.group(1))


class PublishTests(unittest.TestCase):
    """Pliki do publikacji: strona 404, mapa witryny, .nojekyll, README (plan Task 11)."""

    def test_404_page(self):
        html = built_site()["404.html"]
        h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S)
        self.assertEqual(len(h1), 1)
        self.assertIn("Hau! Tej strony nie ma", re.sub(r"<[^>]+>", "", h1[0]).replace("&nbsp;", " "))
        self.assertIn('data-mascot="zdziwiony"', html)
        self.assertIn('<meta name="robots" content="noindex">', html)  # także po starcie strony
        self.assertIn('href="index.html"', html)
        self.assertIn('href="kontakt.html"', html)

    def test_404_self_contained(self):
        # GitHub Pages pokazuje 404.html pod dowolnym błędnym adresem, także w podkatalogu:
        # CSS jest w pliku, a <base> ustawia skrypt, zanim przeglądarka trafi na pierwszy adres względny
        html = built_site()["404.html"]
        self.assertIsNone(re.search(r'<link[^>]*rel="stylesheet"[^>]*href="(?!https://)', html), "zewnętrzny CSS")
        self.assertRegex(html, r"<style>[\s\S]*\.mascot\b[\s\S]*</style>")
        self.assertRegex(html, r"<style>[\s\S]*--ink:\s*#0F0E0D[\s\S]*</style>")
        base = html.find("createElement('base')")
        self.assertGreater(base, 0, "brak skryptu z <base>")
        first_rel = re.search(r'(?:href|src)="(?!https?:|#|mailto:|tel:)', html)
        self.assertGreater(first_rel.start(), base)

    def test_sitemap_lists_every_page(self):
        # parsuje wyłącznie plik zapisany przed chwilą przez build.py (nie dane z zewnątrz),
        # więc wystarcza parser z biblioteki standardowej (projekt bez pakietów)
        import xml.etree.ElementTree as ET
        with tempfile.TemporaryDirectory() as tmp:
            build.build(ROOT, Path(tmp))
            tree = ET.parse(Path(tmp) / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [e.text for e in tree.getroot().findall("s:url/s:loc", ns)]
        domain = "https://agencjareklamyihandlu.pl/"
        expected = [domain + ("" if p["file"] == "index.html" else p["file"]) for p in site_data.PAGES]
        self.assertEqual(locs, expected)

    def test_nojekyll_present(self):
        self.assertTrue((ROOT / ".nojekyll").is_file())

    def readme_section(self, title):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        m = re.search(r"(?m)^## [^\n]*%s[^\n]*\n(.*?)(?=^## |\Z)" % re.escape(title), text, re.S)
        self.assertIsNotNone(m, f"README: brak sekcji „{title}”")
        return m.group(1)

    def test_readme_sections(self):
        for title in ("Podmiana zdjęć", "Filmy z drona", "Dane i e-mail", "Start na domenie"):
            self.assertTrue(self.readme_section(title).strip(), title)

    def test_readme_launch_list(self):
        launch = self.readme_section("Start na domenie").lower()
        for item in ("noindex", "e-mail", "apple", "dron", "wizerun"):
            self.assertIn(item, launch)


class SiteRulesTests(unittest.TestCase):
    """Zasady ze spec §7 sprawdzane na wszystkich zbudowanych stronach."""

    def test_no_client_claims(self):
        # filmy z YouTube to realizacje, nie lista klientów: nie wiemy, kto zamawiał (spec §7);
        # „kręcimy dla firm” nad listą filmów sugerowało zleceniodawców
        for name, html in built_site().items():
            low = html.lower()
            found = [p for p in ("zaufali nam", "nasi klienci", "naszych klientów", "kręcimy dla firm") if p in low]
            self.assertEqual(found, [], name)

    def test_no_unbacked_claims(self):
        # zdania o firmie, których nie potwierdza spec ani materiały właścicieli (recenzja końcowa):
        # „Tę stronę też zrobiliśmy sami” — Paweł może je dopisać, jeśli tak to widzi
        for name, html in built_site().items():
            self.assertNotIn("zrobiliśmy sami", html.lower(), name)

    def test_faces_only_on_sluby(self):
        # rozpoznawalne twarze tylko na „Ślubach” (spec §7)
        names = "|".join(map(re.escape, sorted(site_data.FACE_PHOTOS)))
        faces = re.compile(r"photos/(?:slub-[\w-]+|%s)(?=-800\.jpg|\.jpg)" % names)
        for name, html in built_site().items():
            if name != "sluby.html":
                self.assertEqual(faces.findall(html), [], name)

    def test_portfolio_without_faces(self):
        for p in site_data.PORTFOLIO:
            self.assertNotIn(p["img"].split("/")[-1], site_data.FACE_PHOTOS, p["img"])
            self.assertFalse(p["img"].startswith("photos/slub-"), p["img"])


def jpeg_size(path):
    """(szer, wys) z nagłówka JPEG (znacznik SOF)."""
    data = Path(path).read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            h = int.from_bytes(data[i + 5:i + 7], "big")
            w = int.from_bytes(data[i + 7:i + 9], "big")
            return w, h
        i += 2 + length
    raise ValueError("brak SOF")


class AssetTests(unittest.TestCase):
    def test_manifest_complete(self):
        man = json.loads((ROOT / "assets" / "img" / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(man, "pusty manifest")
        refs = {p["img"] for p in site_data.PORTFOLIO} | {w["img"] for w in site_data.WEBSITES}
        refs |= {g["img"] for photos in getattr(site_data, "GALLERIES", {}).values() for g in photos}
        for src in [*(ROOT / "src" / "strony").glob("*.html"), *(ROOT / "src" / "partials").glob("*.html")]:
            refs |= set(re.findall(r'\{\{img\s+name="([^"]+)"', src.read_text(encoding="utf-8")))
        self.assertFalse(refs - set(man), f"brak w manifeście: {sorted(refs - set(man))}")
        for name, (w, h) in man.items():
            big = ROOT / "assets" / "img" / f"{name}.jpg"
            small = ROOT / "assets" / "img" / f"{name}-800.jpg"
            self.assertTrue(big.exists() and small.exists(), name)
            self.assertEqual(jpeg_size(big), (w, h), name)
            self.assertLessEqual(max(w, h), 1920, name)
            self.assertLessEqual(max(jpeg_size(small)), 800, name)

    def test_brand_assets_exist(self):
        for rel in ("assets/img/logo/arih-mark.svg", "assets/img/favicon.svg",
                    "assets/img/og-image.jpg", "assets/video/README.txt"):
            self.assertTrue((ROOT / rel).exists(), rel)
        svg = (ROOT / "assets" / "img" / "logo" / "arih-mark.svg").read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 120 120"', svg)
        self.assertIn('stroke="currentColor"', svg)
        self.assertEqual(jpeg_size(ROOT / "assets" / "img" / "og-image.jpg"), (1200, 630))
        for badge in site_data.BADGES:
            self.assertTrue((ROOT / "assets" / "img" / badge["file"]).exists(), badge["file"])

    def test_badges_shortcode(self):
        out = build.render('{{badges set="nagrody"}}', PAGE)
        self.assertIn('class="badge-row', out)
        self.assertIn("Orły Fotografii 2025", out)
        self.assertNotIn("ISPWP", out)


CSS_CLASSES = [
    ".container", ".section", ".section--dark", ".section--paper", ".section--white", ".eyebrow",
    ".rec-dot", ".lead", ".it", ".btn", ".btn--rec", ".btn--ghost", ".btn--light", ".grid-2", ".grid-3",
    ".grid-4", ".card", ".service-card", ".frame", ".ph", ".yt", ".yt--tall", ".reel-strip", ".marquee",
    ".badge-row", ".browser", ".gear", ".steps", ".faq", ".cta-band", ".form", ".lightbox", ".filters",
    ".portfolio-grid", ".mascot", ".speech", ".toc", ".callout", ".hero", ".page-hero", ".reveal",
    ".site-header", ".nav", ".mobile-menu", ".site-footer",
]
COLORS = {"--ink": "#0F0E0D", "--ink-2": "#1A1918", "--paper": "#F4F1EC", "--paper-2": "#EAE5DD",
          "--rec": "#FF4D2E", "--rec-deep": "#C2341A", "--rec-soft": "#FF8A70", "--gold": "#C9A46A"}


class CssTests(unittest.TestCase):
    def css(self):
        return (ROOT / "assets" / "css" / "style.css").read_text(encoding="utf-8")

    def test_css_contract(self):
        css = self.css()
        for cls in CSS_CLASSES:
            self.assertRegex(css, re.escape(cls) + r"(?![\w-])", cls)
        for var, value in COLORS.items():
            self.assertRegex(css, r"(?i)" + re.escape(var) + r"\s*:\s*" + re.escape(value), var)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)

    def test_html_classes_styled(self):
        """Każda klasa użyta w gotowych stronach ma regułę w style.css albo we własnym <style> strony
        (404.html jest samodzielna); łapie literówki."""
        missing = set()
        for page in ROOT.glob("*.html"):
            html = page.read_text(encoding="utf-8")
            css = self.css() + "".join(re.findall(r"<style>(.*?)</style>", html, re.S))
            used = {c for value in re.findall(r'class="([^"]+)"', html) for c in value.split()}
            missing |= {c for c in used if not c.startswith(("page-", "is-"))
                        and not re.search(r"\." + re.escape(c) + r"(?![\w-])", css)}
        self.assertEqual(sorted(missing), [])


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def page(self, body, name="a.html", lang="pl"):
        html = (
            f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>T</title>'
            '<meta name="description" content="Opis">'
            '<meta name="robots" content="noindex, nofollow"></head>'
            f"<body>{body}</body></html>"
        )
        p = self.root / name
        p.write_text(html, encoding="utf-8")
        return p

    def problems(self, body, **kw):
        return check_site.check_page(self.page(body, **kw), self.root)

    def test_clean_page_passes(self):
        self.assertEqual(self.problems('<h1 id="x">Tytuł</h1><a href="#x">x</a>'), [])

    def test_missing_lang_reported(self):
        self.assertTrue(any("lang" in p for p in self.problems("<h1>T</h1>", lang="en")))

    def test_missing_img_reported(self):
        probs = self.problems('<h1>T</h1><img src="assets/brak.jpg" alt="">')
        self.assertTrue(any("assets/brak.jpg" in p for p in probs))

    def test_missing_srcset_file_reported(self):
        (self.root / "a-800.jpg").write_bytes(b"x")
        probs = self.problems(
            '<h1>T</h1><img src="a-800.jpg" srcset="a-800.jpg 800w, a.jpg 1920w" alt="">'
        )
        self.assertTrue(any("a.jpg" in p for p in probs))

    def test_root_relative_reported(self):
        self.page("<h1>K</h1>", name="kontakt.html")
        probs = self.problems('<h1>T</h1><a href="/kontakt.html">K</a>')
        self.assertTrue(any("/kontakt.html" in p for p in probs))

    def test_missing_alt_reported(self):
        (self.root / "x.jpg").write_bytes(b"x")
        self.assertTrue(any("alt" in p for p in self.problems('<h1>T</h1><img src="x.jpg">')))

    def test_two_h1_reported(self):
        self.assertTrue(any("h1" in p for p in self.problems("<h1>A</h1><h1>B</h1>")))

    def test_bad_anchor_reported(self):
        self.page("<h1>K</h1>", name="kontakt.html")
        probs = self.problems('<h1>T</h1><a href="kontakt.html#brak">K</a>')
        self.assertTrue(any("#brak" in p for p in probs))

    def test_good_anchor_passes(self):
        self.page('<h1 id="formularz">K</h1>', name="kontakt.html")
        self.assertEqual(self.problems('<h1>T</h1><a href="kontakt.html#formularz">K</a>'), [])

    def test_bad_yt_id_reported(self):
        probs = self.problems('<h1>T</h1><button type="button" class="yt" data-yt="abc">x</button>')
        self.assertTrue(any("abc" in p for p in probs))

    def test_foreign_resource_reported(self):
        probs = self.problems('<h1>T</h1><script src="https://www.googletagmanager.com/gtag/js"></script>')
        self.assertTrue(any("googletagmanager" in p for p in probs))

    def test_allowed_resource_passes(self):
        probs = self.problems(
            '<h1>T</h1><img src="https://i.ytimg.com/vi/zwTnBG8vDq8/hqdefault.jpg" alt="">'
        )
        self.assertEqual(probs, [])

    def test_external_link_is_fine(self):
        self.assertEqual(self.problems('<h1>T</h1><a href="https://www.pawelstec.eu/">x</a>'), [])

    def test_leftover_braces_reported(self):
        self.assertTrue(any("{{" in p for p in self.problems("<h1>T</h1><p>{{site.phone}}</p>")))

    def test_main_counts_problems(self):
        self.page("<h1>A</h1><h1>B</h1>")
        self.assertEqual(check_site.main(self.root), 1)


if __name__ == "__main__":
    unittest.main()
