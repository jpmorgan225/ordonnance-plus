"""Prépare le site pour Cloudflare : toutes les pages, une fois par semaine de garde connue, plus une version « liste pas encore arrivée ».
Lancer : .venv/bin/python -m outils.construire"""
import datetime as dt, os, shutil, sys
from fastapi.testclient import TestClient
import app as A

SORTIE = os.path.join(A.ICI, "cloudflare", "dist")
PAGES = {"/": "accueil.html", "/sources": "sources.html", "/introuvable": "404.html", "/donnees.json": "donnees.json", "/sitemap.xml": "sitemap.xml",
         **{A.lien(x): f"pharmacie-de-garde/{x}.html" for x in ["abidjan", *A.LIEUX, *A.QUARTIERS]}, **{A.fiche(x): f"pharmacie/{x}.html" for x in A.FICHES}}

def construire(aujourdhui=None):
    auj = (aujourdhui or dt.date.today()).isoformat()
    shutil.rmtree(SORTIE, ignore_errors=True)
    shutil.copytree(os.path.join(A.ICI, "static"), os.path.join(SORTIE, "static"), ignore=shutil.ignore_patterns("samples", "slides.html", ".DS_Store"))
    shutil.copy(os.path.join(A.ICI, "static", "slides.html"), SORTIE)
    open(os.path.join(SORTIE, "_headers"), "w").write("/static/*\n  Cache-Control: public, max-age=604800\n  X-Content-Type-Options: nosniff\n")
    semaines = [s for s in A.GARDE["semaines"] if s["fin"] >= auj]
    c = TestClient(A.app)
    for cle, jour in [("attente", "2000-01-01")] + [(s["debut"], s["debut"]) for s in semaines]:
        os.environ["DATE_TEST"] = jour + "T12:00"
        for u, f in PAGES.items():
            r = c.get(u)
            if r.status_code != (404 if f == "404.html" else 200): sys.exit(f"{u} : {r.status_code}")
            p = os.path.join(SORTIE, "semaines", cle, f); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(r.content)
    os.environ.pop("DATE_TEST")
    return [s["debut"] for s in semaines]

if __name__ == "__main__": print("Semaines prêtes :", construire() or "aucune, le site dira que la liste n'est pas arrivée")
