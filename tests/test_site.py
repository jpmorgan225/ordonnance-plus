"""Lancer : .venv/bin/python -m unittest discover -s tests"""
import html, os, re, sys, unittest
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DATE_TEST"] = "2026-12-31T22:14"
from fastapi.testclient import TestClient
import app as A
c = TestClient(A.app)
SITE_PAGES = ["/", "/sources"] + [A.lien(x) for x in ["abidjan", *A.LIEUX, *A.QUARTIERS]] + [A.fiche(x) for x in A.FICHES]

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

class Quartiers(unittest.TestCase):
    def test_reperes(self):
        oui = [("Riviera 2", "cocody", "Riviera 2, face à la gare"), ("Abobo N'Dotré", "abobo", "Carrefour sur L’Axe N’Dotre"), ("Riviera Anono", "cocody", "Marché d'Anono"),
               ("Abobo PK 18", "abobo", "PK 18, route d'Anyama"), ("Zone 4", "marcory", "Zone 4, rue du Canal"), ("Abatta", "cocody", "Route D’Abatta"),
               ("Abobo PK 18", "abobo", "Abobo PK18, face station Shell"), ("Zone 4", "marcory", "Zone 4C"), ("Riviera 2", "cocody", "Riviera2"), ("Riviera 3", "cocody", "Riviera III"), ("Abobo N'Dotré", "abobo", "Ndotré"), ("Deux-Plateaux", "cocody", "II Plateaux 7e Tranche")]
        non = [("Riviera 2", "cocody", "Riviera Palmeraie, 2 rue Ministre"), ("Riviera 3", "cocody", "Riviera 30"), ("Zone 4", "marcory", "à 4 minutes du marché"), ("Abobo PK 18", "abobo", "bus 18"),
               ("Cocody Centre", "cocody", "près du centre commercial"), ("Port-Bouët Centre", "port-bouet", "Port-Bouet, centre de santé"), ("Angré Château", "cocody", "derrière le château d'eau")]
        for x in oui: self.assertTrue(A.cite(*x), x)
        for x in non: self.assertFalse(A.cite(*x), x)
    def test_communes(self):
        for q, (nom, a, commune, lat, lon, *_) in A.QUARTIERS.items():
            self.assertNotIn(q, A.LIEUX); self.assertTrue(A.LIEUX[commune][5], q); self.assertTrue(a.endswith(nom), q)
            self.assertLess(A.km(lat, lon, *A.LIEUX[commune][2:4]), 9, q)

    def test_centres(self):
        """Chaque centre est près d'une pharmacie d'OpenStreetMap qui porte le nom du quartier."""
        for q, nom in {"riviera-2": "Pharmacie de la Riviera 2", "riviera-3": "Pharmacie Riviera III", "abobo-ndotre": "Pharmacie N’Dotré", "abobo-akeikoi": "Pharmacie Route Akeikoi", "abobo-belleville": "Nouvelle Pharmacie Abobo Belleville",
                       "angre-chateau": "Pharmacie du château Angré", "yopougon-sideci": "Pharmacie Sideci extension", "cocody-centre": "Pharmacie Saint-Jean de Cocody"}.items():
            d = [A.km(*A.QUARTIERS[q][3:5], p["lat"], p["lon"]) for p in A.CARTE if A.cle(p["nom"]) == A.cle(nom)]
            self.assertTrue(d, nom); self.assertLess(min(d), 1, q)
    def test_garde_sans_position(self):
        """Une garde sans position va dans le quartier que son repère nomme, et dans aucun autre."""
        p = {"nom": "Pharmacie Essai", "lieu": "abobo", "repere": "Abobo PK18, face station Shell", "tel": ["2720000000"], "lat": None, "lon": None}
        with patch.object(A, "de_garde", lambda: [p]):
            vus = [q for q in A.QUARTIERS if "Pharmacie Essai" in c.get(A.lien(q)).text]
        self.assertEqual(vus, ["abobo-pk18"])
    def test_rayon(self):
        """Une pharmacie à 2 km n'est pas « à la Riviera 2 »."""
        lat, lon = A.QUARTIERS["riviera-2"][3:5]
        p = {"nom": "Pharmacie Essai", "lieu": "cocody", "repere": "", "tel": ["2720000000"], "lat": lat + 2 / 111, "lon": lon}
        with patch.object(A, "de_garde", lambda: [p]): h = c.get(A.lien("riviera-2")).text
        self.assertIn("Aucune pharmacie à la Riviera 2", h); self.assertIn("Pharmacie Essai", h)

class Fiches(unittest.TestCase):
    def test_donnees(self):
        for x, f in A.FICHES.items():
            self.assertIn(f["lieu"], A.LIEUX); self.assertNotIn(x, {*A.LIEUX, *A.QUARTIERS}); self.assertEqual(bool(f["tel"]), bool(f["source"]), x)
            for t in f["tel"]: self.assertRegex(t, r"^(01|05|07|21|25|27)\d{8}$")
            noms = {A.cle(n) for n in (f["nom"], f.get("aussi")) if n}
            self.assertTrue([p for p in A.CARTE if A.cle(p["nom"]) in noms and A.km(f["lat"], f["lon"], p["lat"], p["lon"]) < .05], x)
    def test_de_garde(self):
        """« De garde » seulement si la liste de la semaine contient cette pharmacie, et pas une autre du même nom."""
        f = A.FICHES["lagunes-marcory"]; u = A.fiche(f["slug"])
        p = lambda **k: {"nom": "Pharmacie Autre", "lieu": "marcory", "repere": "", "tel": ["2720000000"], "lat": None, "lon": None, **k}
        for q, attendu in [(p(), 0), (p(nom="Pharmacie des Lagunes"), 1), (p(nom="Phcie Lagunes", lieu="koumassi", tel=["0100000000", f["tel"][0]]), 1), (p(nom="Pharmacie des Lagunes", lieu="port-bouet"), 0)]:
            with patch.object(A, "de_garde", lambda: [q]): h = c.get(u).text
            self.assertEqual("De garde jusqu'au" in h, bool(attendu), q); self.assertEqual("Pas dans notre liste de garde" in h, not attendu, q)
        with patch.dict(os.environ, {"DATE_TEST": "2027-02-10T12:00"}):
            for x in A.FICHES: self.assertNotIn("De garde jusqu'au", c.get(A.fiche(x)).text, x)
        x = A.FICHES["roxanne-yopougon"]; q = p(nom="Pharmacie Roxane", lieu="yopougon", lat=x["lat"], lon=x["lon"])
        with patch.object(A, "de_garde", lambda: [q]): h = c.get(A.fiche(x["slug"])).text
        self.assertIn("De garde jusqu'au", h); self.assertNotIn("De garde à côté", h)
    def test_sans_numero(self):
        h = c.get(A.fiche("azur-dokui")).text.split('class="duo"')[1].split("</div>")[0]
        self.assertNotIn("tel:", h); self.assertIn("Itinéraire", h)

class Mesure(unittest.TestCase):
    def test_visites(self):
        """Un seul script de mesure par page, avec le jeton, sans retarder la page, et rien quand le jeton est vide."""
        with patch.dict(A.vues.globals, {"MESURE": "essai"}):
            for u in ("/", "/sources", A.lien("abobo"), A.fiche("azur-dokui")):
                h = c.get(u).text; self.assertEqual(h.count("cloudflareinsights.com/beacon"), 1, u); self.assertIn('"token": "essai"', h); self.assertNotIn('src="https://static.cloudflareinsights', h)
        with patch.dict(A.vues.globals, {"MESURE": ""}): self.assertNotIn("cloudflareinsights", c.get("/").text)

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
        self.assertEqual(c.get("/sitemap.xml").text.count("<url>"), len(SITE_PAGES)); self.assertEqual(c.get("/rien").status_code, 404); self.assertEqual(c.get("/pharmacie-de-garde/rien").status_code, 404); self.assertEqual(c.get("/pharmacie/rien").status_code, 404)
    def test_plus_d_ia(self):
        for u in ("/ordonnance", "/api/lire", "/api/key/save", "/api/medicaments"): self.assertEqual(c.post(u).status_code, 404)

if __name__ == "__main__": unittest.main()
