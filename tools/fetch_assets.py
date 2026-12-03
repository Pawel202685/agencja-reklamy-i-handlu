#!/usr/bin/env python3
"""Pobiera i przygotowuje zdjęcia do assets/img/ (wymaga macOS: polecenie sips).

Uruchom:  python3 tools/fetch_assets.py

Źródła: pawelstec.eu (zgoda Pawła) i obecna strona agencji. Każde zdjęcie trafia w dwóch
rozmiarach: <nazwa>.jpg (najdłuższy bok ≤ 1920 px, jakość 78) i <nazwa>-800.jpg, bez
metadanych (EXIF/GPS). Wymiary dużej wersji zapisujemy w assets/img/manifest.json.

Chcesz podmienić zdjęcie na własne? Wgraj plik JPG pod tą samą nazwą (oba rozmiary)
albo dopisz pozycję do PHOTOS z adresem lub ścieżką lokalną i uruchom skrypt ponownie.

Wycinki (CROPS) powstają z gotowych dużych wersji; same wycinki, bez pobierania:
python3 tools/fetch_assets.py --wycinki
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
PS = "https://www.pawelstec.eu/wp-content/uploads/"
AG = "https://www.agencjareklamyihandlu.pl/wp-content/uploads/2025/01/"
DRON = PS + "2020/01/ślubne_dron_fotograf_ślub_{:04d}.jpg"

# (adres albo ścieżka, nazwa w assets/img/ bez rozszerzenia)
PHOTOS = [
    # bez rozpoznawalnych twarzy — strona główna i podstrony dla firm
    (AG + "DJI_0036-Poprawione-Szum_1-scaled.jpg", "photos/sandomierz-z-drona"),
    (AG + "DJI_0006-Poprawione-Szum-topaz-upscale-2x_1-1024x1024.jpg", "photos/sandomierz-z-drona-kwadrat"),
    (PS + "oferta/film-i-fotografia-dla-firm-produkcja.webp", "photos/plan-zdjeciowy"),
    (PS + "oferta/wesele-sala-zyrandol.webp", "photos/wnetrze-sala-zyrandol"),
    (PS + "oferta/wesele-sala-czarno-biale.webp", "photos/wnetrze-schody"),
    (PS + "oferta/kamera-360-gopro-max.webp", "photos/kamera-360"),
    (PS + "oferta/telefon-zyczen-na-weselu.webp", "photos/detal-telefon"),
    (PS + "oferta/detale-slubne-bukiet.webp", "photos/detal-bukiet"),
    (PS + "oferta/tort-weselny-zimne-ognie.webp", "photos/detal-tort"),
    (PS + "oferta/studniowka-fotografia-i-film-bal.webp", "photos/studniowka"),
    (PS + "oferta/efekty-dym-noc.webp", "photos/efekty-dym"),
    (PS + "oferta/zdjecia-nocne-zimne-ognie.webp", "photos/noc-zimne-ognie"),
    (PS + "oferta/dron-pomost-jezioro.webp", "photos/dron-pomost"),
    (PS + "oferta/dron-jezioro-pomost-para.webp", "photos/dron-jezioro"),
    (PS + "oferta/dron-para-mloda-z-gory.webp", "photos/dron-z-gory"),
    (PS + "oferta/dron-serce-z-samochodow-900.webp", "photos/dron-serce-z-samochodow"),
    (PS + "2021/03/serce-z-drona.jpg", "photos/dron-serce"),
] + [(DRON.format(n), f"photos/dron-{n:02d}") for n in range(1, 13)] + [
    # portrety par — tylko podstrona „Śluby”
    (PS + "oferta/hero-fotograf-slubny-panna-mloda-welon.webp", "photos/slub-welon"),
    (PS + "oferta/ceremonia-slubna-pocalunek.webp", "photos/slub-ceremonia"),
    (PS + "oferta/portret-pary-mlodej.webp", "photos/slub-portret-pary"),
    (PS + "oferta/sesja-slubna-plener-zachod-slonca.webp", "photos/slub-zachod-slonca"),
    (PS + "oferta/sesja-slubna-w-gorach.webp", "photos/slub-gory"),
    (PS + "oferta/sesja-slubna-welon-ruiny.webp", "photos/slub-ruiny"),
    (PS + "oferta/sesja-slubna-wiatrak.webp", "photos/slub-wiatrak"),
    (PS + "oferta/sesja-slubna-nad-jeziorem-lodka.webp", "photos/slub-lodka"),
    (PS + "oferta/sesja-slubna-za-granica-londyn.webp", "photos/slub-londyn"),
    (PS + "oferta/zdjecia-nocne-para-mloda.webp", "photos/slub-noc"),
    (PS + "oferta/mini-sesja-w-dniu-slubu-szklarnia.webp", "photos/slub-szklarnia"),
    (PS + "oferta/film-slubny-kadr-para-mloda-okno.webp", "photos/slub-kadr-okno"),
    (PS + "oferta/pierwszy-taniec-900.webp", "photos/slub-pierwszy-taniec"),
    (PS + "oferta/zyczenia-wyjscie-z-kosciola-konfetti.webp", "photos/slub-konfetti"),
    (PS + "oferta/wesele-zabawa-parkiet.webp", "photos/slub-parkiet"),
    (PS + "oferta/sesja-slubna-szklarnia-mgla-900.webp", "photos/slub-mgla"),
    # zrzuty stron WWW z obecnej strony agencji
    (AG + "web1.jpg", "web/dj-wesele-z-klasa"),
    (AG + "w3.jpg", "web/djmm"),
    (AG + "web2.jpg", "web/pawelstec"),
]

BADGES = [
    "orly-fotografii-gold-medal-2025.png", "orly-fotografii-laureate-medal-2026.png",
    "wesele-z-klasa-certyfikat-2025.svg", "wesele-z-klasa-certyfikat-2026.svg",
    "mywed-awards.png", "mywed.png", "ispwp.png", "weva.png", "wevsy.svg",
    "junebug-weddings.png", "lookslikefilm.png", "zankyou.png",
]

OG_SOURCE = "photos/sandomierz-z-drona"  # kadr 1200×630 do podglądu przy udostępnianiu

# Wycinki bez ludzi ze zdjęć, na których goście są rozpoznawalni (całe zdjęcie zostaje tylko na „Ślubach”):
# (zdjęcie źródłowe, nazwa wycinka, od lewej, od góry, szerokość, wysokość) w pikselach dużej wersji.
CROPS = [
    # sala balowa: żyrandol, galerie i łuk; bez gości na parkiecie i bez osoby na lewej galerii
    ("photos/wnetrze-sala-zyrandol", "photos/wnetrze-sala-galerie", 650, 1, 1150, 840),
]


def fetch(src, dest):
    if not src.startswith("http"):
        shutil.copyfile(src, dest)
        return
    url = urllib.parse.quote(src, safe=":/%")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site asset fetch)"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as out:
        shutil.copyfileobj(resp, out)


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return (int(re.search(r"pixelWidth: (\d+)", out).group(1)),
            int(re.search(r"pixelHeight: (\d+)", out).group(1)))


def sips(*args):
    subprocess.run(["sips", *map(str, args)], capture_output=True, check=True)


def to_jpeg(src, dest, longest, quality):
    args = ["-s", "format", "jpeg", "-s", "formatOptions", quality]
    if max(dims(src)) > longest:
        args += ["-Z", longest]
    sips(*args, src, "--out", dest)
    strip_metadata(dest)


def strip_metadata(path):
    """Usuwa z JPEG segmenty APP1 (EXIF/XMP, w tym GPS), APP13 (IPTC) i komentarze."""
    data = Path(path).read_bytes()
    out = bytearray(data[:2])
    i = 2
    while i < len(data):
        marker = data[i + 1]
        if marker == 0xDA:  # początek danych obrazu — reszta bez zmian
            out += data[i:]
            break
        length = int.from_bytes(data[i + 2:i + 4], "big")
        if marker not in (0xE1, 0xED, 0xFE):
            out += data[i:i + 2 + length]
        i += 2 + length
    Path(path).write_bytes(bytes(out))


def make_crops(manifest, tmp):
    for source, name, left, top, width, height in CROPS:
        cut = Path(tmp) / "wycinek.jpg"
        # sips kadruje ze środka, gdy przesunięcie wynosi 0 — dlatego wycinki od góry zaczynają się od 1 px
        sips("-c", height, width, "--cropOffset", max(top, 1), max(left, 1), IMG / f"{source}.jpg", "--out", cut)
        to_jpeg(cut, IMG / f"{name}.jpg", 1920, 78)
        to_jpeg(cut, IMG / f"{name}-800.jpg", 800, 74)
        manifest[name] = list(dims(IMG / f"{name}.jpg"))
        print(f"ok {name} {manifest[name]} (wycinek z {source})")


def save_manifest(manifest):
    path = IMG / "manifest.json"
    path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"manifest: {len(manifest)} zdjęć")


def crops_only():
    manifest = json.loads((IMG / "manifest.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        make_crops(manifest, tmp)
    save_manifest(manifest)


def main():
    manifest_path = IMG / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, (src, name) in enumerate(PHOTOS):
            raw = tmp / f"{i}{Path(urllib.parse.urlsplit(src).path).suffix or '.jpg'}"
            try:
                fetch(src, raw)
            except Exception as exc:  # brak pliku po stronie serwera — pomijamy, zgłaszamy
                print(f"POMINIĘTO {name}: {exc}")
                continue
            big = IMG / f"{name}.jpg"
            big.parent.mkdir(parents=True, exist_ok=True)
            to_jpeg(raw, big, 1920, 78)
            to_jpeg(raw, IMG / f"{name}-800.jpg", 800, 74)
            manifest[name] = list(dims(big))
            print(f"ok {name} {manifest[name]}")
        make_crops(manifest, tmp)
        badges = IMG / "badges"
        badges.mkdir(parents=True, exist_ok=True)
        for file in BADGES:
            fetch(PS + "oferta/logo/" + file, badges / file)
        print(f"ok odznaki: {len(BADGES)}")
        # podgląd do udostępniania 1200×630
        og_tmp = tmp / "og.jpg"
        w, h = manifest[OG_SOURCE]
        if w / h > 1200 / 630:
            sips("--resampleHeight", 630, IMG / f"{OG_SOURCE}.jpg", "--out", og_tmp)
        else:
            sips("--resampleWidth", 1200, IMG / f"{OG_SOURCE}.jpg", "--out", og_tmp)
        sips("-c", 630, 1200, "-s", "formatOptions", 80, og_tmp, "--out", IMG / "og-image.jpg")
        strip_metadata(IMG / "og-image.jpg")
    save_manifest(manifest)


if __name__ == "__main__":
    crops_only() if "--wycinki" in sys.argv[1:] else main()
