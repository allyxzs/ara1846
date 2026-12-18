import json
import os
import re
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from tram_guide.core import analyze, chart_svg, demo_report
from tram_guide.web import PAGE, make_server

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestCore(unittest.TestCase):
    def test_demo_ranked(self):
        r = demo_report()
        self.assertEqual(len(r["items"]), 5)
        self.assertEqual(r["best"], r["items"][0]["name"])
        scores = [i["score"] for i in r["items"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertTrue(all(0 <= s <= 100 for s in scores))

    def test_wait_math(self):
        # headway 12 -> average wait 6; ride 30 -> 36 min door-to-door
        r = analyze({"lines": [{"name": "T", "from": "A", "to": "B", "stops": 10,
                                "headwayMin": 12, "rideMin": 30, "fare": 2,
                                "heritage": False, "first": "06:00", "last": "23:00"}]})
        self.assertIn("36 min door-to-door", r["items"][0]["main"])
        self.assertIn("wait 6 min", r["items"][0]["main"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            analyze({"lines": []})
        with self.assertRaises(ValueError):
            analyze({"lines": [{"name": "T", "stops": 0, "headwayMin": 5, "rideMin": 5, "fare": 1}]})

    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(), chart_svg())
        self.assertIn("#fb923c", chart_svg())


class TestI18n(unittest.TestCase):
    def test_page_selector_and_storage(self):
        for s in ('data-lang="en"', 'data-lang="pt"', 'data-lang="es"', "localStorage", "ara1846-lang"):
            self.assertIn(s, PAGE)

    def test_dictionary_keys_equal(self):
        m = re.search(r"const I18N=(\{.*?\});", PAGE)
        self.assertIsNotNone(m)
        d = json.loads(m.group(1))
        self.assertGreaterEqual(len(d["en"]), 12)
        for lg in ("pt", "es"):
            self.assertEqual(sorted(d[lg]), sorted(d["en"]))
            self.assertTrue(all(d[lg][k] for k in d["en"]))

    def test_readmes_linked(self):
        for f in ("README.md", "README.pt-BR.md", "README.es.md"):
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                raw = fh.read()
            for link in ("README.md", "README.pt-BR.md", "README.es.md",
                          "assets/demo.gif", "assets/print.png", "assets/grafico.svg"):
                self.assertIn(link, raw, f"{f} missing {link}")


class TestServer(unittest.TestCase):
    def test_health_demo_post(self):
        server = make_server(0)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as r:
                h = json.load(r)
            self.assertEqual(h, {"ok": True, "agente": "ara1846", "porta": 18460})
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/demo") as r:
                self.assertEqual(len(json.load(r)["items"]), 5)
            body = json.dumps({"lines": [{"name": "T", "from": "A", "to": "B", "stops": 5,
                                           "headwayMin": 10, "rideMin": 15, "fare": 1.5,
                                           "heritage": True, "first": "07:00", "last": "22:00"}]}).encode()
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/guide", data=body,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(r.status, 200)
        finally:
            server.shutdown()


if __name__ == "__main__":
    unittest.main()
