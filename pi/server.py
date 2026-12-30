"""Regelseite im Heimnetz: python3 server.py  ->  http://<Name des Pi>:8080
Liefert die gebaute Seite aus pi/web und liest oder schreibt regeln.json. sortieren.py übernimmt Änderungen vor der nächsten Runde.
shortcut: ohne Anmeldung, jeder im Heimnetz kann Regeln ändern; vor einer Freigabe ins Internet Anmeldung und HTTPS ergänzen."""
import json, os, pathlib, sys, tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from regeln import pruefe

ORT = pathlib.Path(__file__).parent; REGELN = ORT / "regeln.json"; WEB = ORT / "web"

def speichern(daten):
    pruefe(daten); fd, neu = tempfile.mkstemp(dir=REGELN.parent, suffix=".tmp")     # erst daneben schreiben, dann tauschen: nie eine halbe Datei
    try:
        with os.fdopen(fd, "w", encoding="utf8") as f: json.dump(daten, f, ensure_ascii=False, indent=2)
        os.chmod(neu, 0o644); os.replace(neu, REGELN)
    except BaseException: pathlib.Path(neu).unlink(missing_ok=True); raise

class Seite(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".webmanifest": "application/manifest+json"}
    timeout = 15
    def __init__(self, *a, **k): super().__init__(*a, directory=str(WEB), **k)
    def antwort(self, code, daten):
        b = json.dumps(daten, ensure_ascii=False).encode(); self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def end_headers(self): self.send_header("Cache-Control", "no-cache"); super().end_headers()     # nach einem Update nie die alte Seite
    def do_GET(self):
        if self.path == "/api/regeln":
            try: daten = json.loads(REGELN.read_text(encoding="utf8")); pruefe(daten)
            except (OSError, ValueError) as f: return self.antwort(500, {"fehler": f"regeln.json ist nicht lesbar: {f}"})
            return self.antwort(200, daten)
        if self.path.startswith("/api/"): return self.antwort(404, {"fehler": "Unbekannt"})
        if not pathlib.Path(self.translate_path(self.path)).is_file(): self.path = "/index.html"     # Unterseiten macht die App selbst
        super().do_GET()
    def do_PUT(self):
        if self.path != "/api/regeln": return self.antwort(404, {"fehler": "Unbekannt"})
        # Nur JSON: Fremde Webseiten scheitern damit an der Vorabfrage des Browsers
        if self.headers.get_content_type() != "application/json": return self.antwort(415, {"fehler": "Nur application/json"})
        laenge = self.headers.get("Content-Length", "")
        if not laenge.isdigit() or int(laenge) > 100_000: self.close_connection = True; return self.antwort(413, {"fehler": "Länge fehlt oder ist zu groß"})
        try: daten = json.loads(self.rfile.read(int(laenge))); speichern(daten)
        except (ValueError, RecursionError) as f: return self.antwort(400, {"fehler": str(f)})
        except OSError as f: return self.antwort(500, {"fehler": f"Speichern fehlgeschlagen: {f}"})
        self.antwort(200, daten)

if __name__ == "__main__":
    port = int(sys.argv[1]) if sys.argv[1:] else 8080; print(f"Regelseite: http://localhost:{port}"); ThreadingHTTPServer(("", port), Seite).serve_forever()
