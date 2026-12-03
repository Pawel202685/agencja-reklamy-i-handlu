"""Lokalny podgląd strony bez pamięci podręcznej przeglądarki.

Uruchom z katalogu strony:  python3 tools/serve.py   (albo: python3 tools/serve.py 8080)
i otwórz http://localhost:8080/ — każda zmiana pliku jest widoczna po odświeżeniu.
"""
import functools
import http.server
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    handler = functools.partial(NoCacheHandler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Podgląd: http://localhost:{port}/  (Ctrl+C kończy)")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
