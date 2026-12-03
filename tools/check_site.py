#!/usr/bin/env python3
"""Sprawdza gotowe strony *.html w katalogu głównym.

Użycie:  python3 tools/check_site.py      → wypisuje problemy i podsumowanie „N problemów”

Sprawdza: lang="pl", tytuł, opis, znacznik noindex (wersja robocza), jedno <h1>, alt przy
obrazkach, istnienie plików i kotwic, brak ścieżek od korzenia („/…”), poprawne
identyfikatory YouTube, zasoby zewnętrzne tylko z dozwolonych domen, brak „{{” po szablonie.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import site_data as D  # noqa: E402

ALLOWED_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com", "i.ytimg.com"}
YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
RESOURCE_RELS = {"stylesheet", "icon", "preload", "modulepreload", "preconnect", "apple-touch-icon", "manifest"}
RESOURCE_TAGS = {"img", "script", "iframe", "source", "video", "audio", "embed", "track", "input"}
SKIP_SCHEMES = ("mailto:", "tel:", "sms:", "data:", "javascript:")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.titles = []
        self._in_title = False
        self.description = None
        self.robots = None
        self.h1 = 0
        self.ids = set()
        self.refs = []  # (rodzaj, adres): "link" albo "resource"
        self.missing_alt = []
        self.yt = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
            self.titles.append("")
        elif tag == "meta":
            name = (a.get("name") or "").lower()
            if name == "description":
                self.description = a.get("content") or ""
            elif name == "robots":
                self.robots = a.get("content") or ""
        elif tag == "h1":
            self.h1 += 1
        if tag == "img" and "alt" not in a:
            self.missing_alt.append(a.get("src") or "?")
        for key in ("data-yt", "data-yt-modal"):
            if key in a:
                self.yt.append(a[key] or "")
        if tag == "a" and a.get("href") is not None:
            self.refs.append(("link", a["href"]))
        if tag == "link" and a.get("href"):
            if set((a.get("rel") or "").lower().split()) & RESOURCE_RELS:
                self.refs.append(("resource", a["href"]))
        if tag in RESOURCE_TAGS:
            for key in ("src", "poster"):
                if a.get(key):
                    self.refs.append(("resource", a[key]))
            if a.get("srcset"):
                for part in a["srcset"].split(","):
                    bits = part.split()
                    if bits:
                        self.refs.append(("resource", bits[0]))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.titles[-1] += data


_cache = {}


def parse(path):
    path = Path(path).resolve()
    st = path.stat()
    key = (path, st.st_mtime_ns, st.st_size)
    if key not in _cache:
        text = path.read_text(encoding="utf-8")
        parser = PageParser()
        parser.feed(text)
        parser.raw = text
        _cache[key] = parser
    return _cache[key]


def check_ref(page_path, parsed, kind, url):
    url = url.strip()
    if not url or url.lower().startswith(SKIP_SCHEMES):
        return []
    if url.startswith("//") or SCHEME.match(url):
        if kind == "resource":
            host = urlsplit("https:" + url if url.startswith("//") else url).hostname or ""
            if host not in ALLOWED_HOSTS:
                return [f"zewnętrzny zasób spoza listy dozwolonych: {url}"]
        return []
    if url.startswith("/"):
        return [f"ścieżka od korzenia (nie zadziała w podkatalogu GitHub Pages): {url}"]
    parts = urlsplit(url)
    rel = unquote(parts.path)
    frag = unquote(parts.fragment)
    if not rel:
        if frag and frag not in parsed.ids:
            return [f"brak kotwicy na stronie: #{frag}"]
        return []
    target = page_path.parent / rel
    if target.is_dir():
        target = target / "index.html"
    if not target.exists():
        return [f"brak pliku: {rel}"]
    if frag and target.suffix == ".html" and frag not in parse(target).ids:
        return [f"brak kotwicy: {rel}#{frag}"]
    return []


def check_page(path, root=ROOT):
    path = Path(path)
    p = parse(path)
    problems = []
    if p.lang != "pl":
        problems.append(f'lang="{p.lang}" (powinno być "pl")')
    if len(p.titles) != 1 or not p.titles[0].strip():
        problems.append("brak <title> albo więcej niż jeden")
    if not p.description:
        problems.append("brak meta description")
    if D.DRAFT and not (p.robots and "noindex" in p.robots):
        problems.append("wersja robocza bez <meta name=\"robots\" content=\"noindex, nofollow\">")
    if p.h1 != 1:
        problems.append(f"liczba h1: {p.h1} (powinno być 1)")
    problems += [f"obrazek bez alt: {src}" for src in p.missing_alt]
    problems += [f"zły identyfikator YouTube: {v}" for v in p.yt if not YT_ID.match(v)]
    if "{{" in p.raw:
        problems.append("pozostałość szablonu: {{ … }}")
    for kind, url in p.refs:
        problems += check_ref(path, p, kind, url)
    return problems


def plural(n):
    if n == 1:
        return "problem"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "problemy"
    return "problemów"


def main(root=ROOT):
    root = Path(root)
    total = 0
    for page in sorted(root.glob("*.html")):
        for problem in check_page(page, root):
            print(f"{page.name}: {problem}")
            total += 1
    print(f"{total} {plural(total)}")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main(ROOT))
