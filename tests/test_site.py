"""Lancer : .venv/bin/python -m unittest discover -s tests"""
import html, os, re, sys, unittest
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DATE_TEST"] = "2026-12-31T22:14"
from fastapi.testclient import TestClient
import app as A
c = TestClient(A.app)
SITE_PAGES = ["/", "/sources"] + [A.lien(x) for x in ["abidjan", *A.LIEUX, *A.QUARTIERS]]

class Garde(unittest.TestCase):
    def a(self, quand): return patch.dict(os.environ, {"DATE_TEST": quand})
    def test_liste_en_cours(self): self.assertEqual(A.semaine()["fin"], "2027-01-01")
    def test_jamais_de_liste_perimee(self):
        with self.a("2027-02-10T12:00"):
            self.assertIsNone(A.semaine())
            for u in SITE_PAGES[:1] + SITE_PAGES[2:]:
                h = c.get(u).text
                self.assertIn("pas encore arrivée", h, u); self.assertNotIn("ph-garde", h, u)
            self.assertEqual(c.get("/donnees.json").json()["garde"], [])
    def test_releve_du_samedi_matin(self):
        with self.a("2026-12-26T07:59"): self.assertEqual(A.semaine()["fin"], "2026-12-25")
        with self.a("2026-12-26T08:00"): self.assertEqual(A.semaine()["debut"], "2026-12-26")
    def test_cache_borne(self):
        with self.a("2026-12-26T07:59"):
            for u in ("/", "/donnees.json"):
                for n in re.findall(r"age=(\d+)", c.get(u).headers["cache-control"]): self.assertLessEqual(int(n), 60)
        with self.a("2026-12-26T08:00"): self.assertEqual(A.duree(10**7), 7 * 86400)
        with self.a("2026-12-26T07:59:50"): self.assertEqual(A.duree(300), 10)
    def test_donnees_saines(self):
        for s in A.GARDE["semaines"]:
            for p in s["pharmacies"]:
                self.assertIn(p["lieu"], A.LIEUX)
                for t in p["tel"]: self.assertRegex(t, r"^(01|05|07|21|25|27)\d{8}$")
                if p["lat"]: self.assertTrue(4 < p["lat"] < 11 and -9 < p["lon"] < -2, p)

class Pages(unittest.TestCase):
    def test_toutes_les_pages(self):
        titres = set()
        for u in SITE_PAGES:
            r = c.get(u); self.assertEqual(r.status_code, 200, u); self.assertEqual(c.head(u).status_code, 200)
            t = re.search("<title>(.*?)</title>", r.text).group(1); self.assertNotIn(t, titres); titres.add(t); d = re.search('description" content="(.*?)"', r.text).group(1); self.assertLessEqual(len(html.unescape(t)), 62, t); self.assertLessEqual(len(html.unescape(d)), 160, d)
            self.assertEqual(r.text.count("<h1"), 1, u); self.assertIn(f'rel="canonical" href="{A.SITE}{u}"', r.text)
    def test_liens_internes(self):
        vus = set()
        for u in SITE_PAGES: vus |= set(re.findall(r'href="(/[^"]*)"', c.get(u).text))
        for u in vus: self.assertEqual(c.get(u).status_code, 200, u)
    def test_aucune_page_vide(self):
        for u in SITE_PAGES[2:]: self.assertIn('ph-garde', c.get(u).text, u)
    def test_plan_et_absente(self):
        self.assertEqual(c.get("/sitemap.xml").text.count("<url>"), len(SITE_PAGES)); self.assertEqual(c.get("/rien").status_code, 404); self.assertEqual(c.get("/pharmacie-de-garde/rien").status_code, 404)
    def test_plus_d_ia(self):
        for u in ("/ordonnance", "/api/lire", "/api/key/save", "/api/medicaments"): self.assertEqual(c.post(u).status_code, 404)

if __name__ == "__main__": unittest.main()
