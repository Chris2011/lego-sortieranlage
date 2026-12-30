"""Test der Regelseite ohne Hardware: python test_server.py"""
import copy, http.client, json, pathlib, shutil, tempfile, threading
import server, sortieren
from regeln import Regeln

echt = json.loads(server.REGELN.read_text(encoding="utf8"))
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); shutil.copy(server.REGELN, d); server.REGELN = sortieren.REGELN = d / "regeln.json"; server.WEB = d / "web"; server.WEB.mkdir(); (server.WEB / "index.html").write_text("Seite"); (d / "geheim.txt").write_text("geheim")
    server.Seite.log_message = lambda *a: None; h = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Seite); threading.Thread(target=h.serve_forever, daemon=True).start()
    def ruf(art, pfad, body=None, typ="application/json"):
        c = http.client.HTTPConnection("127.0.0.1", h.server_port, timeout=5); c.request(art, pfad, body, {"Content-Type": typ} if body is not None else {}); a = c.getresponse(); r = a.status, a.read().decode(); c.close(); return r
    assert json.loads(ruf("GET", "/api/regeln")[1]) == echt
    assert ruf("GET", "/farbe") == (200, "Seite") and "geheim" not in ruf("GET", "/../geheim.txt")[1] + ruf("GET", "/%2e%2e/geheim.txt")[1]
    meldung = []; s = sortieren.Sortierer(None, None, Regeln(echt), 0, None, echt, melde=meldung.append); s.regeln.gelernt[False]["rund"] = 1
    neu = {**copy.deepcopy(echt), "vorschub_mm": 90}; assert ruf("PUT", "/api/regeln", json.dumps(neu))[0] == 200 and json.loads(ruf("GET", "/api/regeln")[1]) == neu
    s.nachladen(); assert s.schritt == 90 and s.regeln.gelernt[False] == {"rund": 1} and meldung == ["Neue Regeln übernommen"]
    def mit(**k): x = copy.deepcopy(echt); x["groesse"][0].update(k); return x
    for x in (mit(kiste=7), mit(kiste=True), mit(kiste="1"), mit(form="eckig"), mit(laenge=[5, 2]), mit(laenge=[1]), mit(farbe=[]), mit(farbe=[[]]), mit(name=" "), mit(extra=1), {**echt, "modus": "x"}, {**echt, "vorschub_mm": 500}, {**echt, "farbe": None}, [], None):
        code, text = ruf("PUT", "/api/regeln", json.dumps(x)); assert code == 400 and json.loads(text)["fehler"], (x, code)
    assert ruf("PUT", "/api/regeln", "{kaputt")[0] == 400 and ruf("PUT", "/api/regeln", json.dumps(neu), "text/plain")[0] == 415 and ruf("PUT", "/api/regeln", "x" * 100_001)[0] == 413
    assert json.loads(server.REGELN.read_text(encoding="utf8")) == neu and not list(d.glob("*.tmp"))
    sortieren.REGELN.write_text("{halb"); s.stand = 0; assert ruf("GET", "/api/regeln")[0] == 500; s.nachladen(); assert s.schritt == 90 and "nicht übernommen" in meldung[-1]
    h.shutdown(); h.server_close()
print("Regelseite: alle Tests bestanden.")
