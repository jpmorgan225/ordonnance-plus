"""Pharmacies de garde en Côte d'Ivoire. FastAPI + Jinja, rendu côté serveur."""
import datetime as dt, json, os
from collections import defaultdict
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape
from outils.lieux import LIEUX, QUARTIERS, cite, cle, km

load_dotenv()
ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.getenv("SITE_URL", "https://pharmacie-de-garde.jpkamara.workers.dev").rstrip("/")
charge = lambda f: json.load(open(os.path.join(ICI, "data", f), encoding="utf-8"))
GARDE, CARTE = charge("garde.json"), charge("pharmacies.json")
# Fiches des pharmacies les plus cherchées. Téléphone et repère : source notée dans chaque fiche. Position : OpenStreetMap.
FICHES = {f["slug"]: f for f in charge("fiches.json")}
UNPPCI = "https://www.unppci.org/"
# Mesure des visites : Cloudflare Web Analytics, sans cookie. Ce jeton est public (il est dans chaque page). Vide : aucune mesure.
MESURE = os.getenv("MESURE", "2a2ca1d7d55e4fe9aa29a62a0cb428c6")
app = FastAPI(title="Ordonnance+", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=os.path.join(ICI, "static")), name="static")
vues = Environment(loader=FileSystemLoader(os.path.join(ICI, "vues")), autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)
JOURS = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
COURTS = "janv. févr. mars avril mai juin juil. août sept. oct. nov. déc.".split()
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()

def jour(iso, semaine=True, an=False):
    d = dt.date.fromisoformat(iso)
    return (JOURS[d.weekday()] + " " if semaine else "") + ("1er" if d.day == 1 else str(d.day)) + " " + MOIS[d.month - 1] + (f" {d.year}" if an else "")
def tel(t): return " ".join(t[i:i + 2] for i in range(0, 10, 2))
def titre(nom, s):
    """62 signes au plus : au-delà, Google coupe."""
    t = f"Pharmacie de garde {nom} aujourd'hui"
    if s:
        a, b = (dt.date.fromisoformat(s[k]) for k in ("debut", "fin")); c = lambda d: ("1er" if d.day == 1 else str(d.day)) + " " + COURTS[d.month - 1]
        plus = f"{t}, {c(a)} au {c(b)}"
        if len(plus) <= 62: return plus
    return t
def resume(noms, debut, fin=" Téléphone et itinéraire."):
    """160 signes au plus : autant de noms de pharmacies que possible."""
    d = debut + "."
    for i in range(1, len(noms) + 1):
        e = f"{debut} : {', '.join(noms[:i])}."
        if len(e + fin) > 160: break
        d = e
    return d + fin
def place(f): return f.get("ou") or LIEUX[f["lieu"]][:2]
def titre_fiche(f):
    t = f"{f['nom']}, {place(f)[0]} : "
    return next(t + x for x in (("téléphone et itinéraire", "numéro et itinéraire", "téléphone") if f["tel"] else ("adresse et itinéraire", "itinéraire")) if len(t + x) <= 62)
def resume_fiche(f):
    d = f"{f['nom']} {place(f)[1]}" + (f" : {tel(f['tel'][0])}. " if f["tel"] else ". ")
    return next(x for x in (d + f["repere"] + ". Itinéraire et pharmacies de garde à côté.", d + f["repere"] + ".", d + "Itinéraire et pharmacies de garde à côté.") if len(x) <= 160)
vues.filters.update(jour=jour, tel=tel)
vues.globals.update(titre=titre, resume=resume, titre_fiche=titre_fiche, resume_fiche=resume_fiche, place=place)
VERSION = str(int(max(os.path.getmtime(os.path.join(ICI, "static", f)) for f in ("site.css", "site.js"))))
vues.globals.update(SITE=SITE, V=VERSION, MESURE=MESURE, UNPPCI=UNPPCI, LIEUX=LIEUX, QUARTIERS=QUARTIERS, FICHES=FICHES)

def voir(chemin): return app.api_route(chemin, methods=["GET", "HEAD"])

def maintenant():
    """Heure d'Abidjan (UTC). DATE_TEST sert seulement aux essais."""
    t = os.getenv("DATE_TEST")
    return dt.datetime.fromisoformat(t) if t else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)

def semaine():
    """Semaine de garde en cours, ou None : on n'affiche jamais une liste périmée. La garde tourne le samedi à 8 h."""
    j = (maintenant() - dt.timedelta(hours=8)).date().isoformat()
    return next((s for s in GARDE["semaines"] if s["debut"] <= j <= s["fin"]), None)

def duree(n):
    """Durée de cache en secondes, sans jamais dépasser le changement de garde (samedi 8 h)."""
    t = maintenant() - dt.timedelta(hours=8)
    reste = dt.datetime.combine(t.date() + dt.timedelta(days=(5 - t.weekday() - 1) % 7 + 1), dt.time()) - t
    return max(1, min(n, int(reste.total_seconds())))

def de_garde(): return (semaine() or {}).get("pharmacies", [])
def proches(liste, lat, lon, n):
    r = [dict(p, km=round(km(lat, lon, p["lat"], p["lon"]), 1)) for p in liste if p["lat"] is not None]
    return sorted(r, key=lambda p: p["km"])[:n]

def page(gabarit, statut=200, cache=300, **k):
    s = semaine()
    h = vues.get_template(gabarit).render(s=s, nb=len(de_garde()), maj=GARDE["maj"], **k)
    return HTMLResponse(h, statut, {"Cache-Control": f"public, max-age={duree(60)}, s-maxage={duree(cache)}", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin"})

def lien(slug): return f"/pharmacie-de-garde/{slug}"
def fiche(slug): return f"/pharmacie/{slug}"
def communes():
    n = compte()
    return [{"s": x, "n": v[0], "c": n[x], "x": v[3], "y": v[2]} for x, v in LIEUX.items() if v[5] and n[x]]

def compte():
    c = defaultdict(int)
    for p in de_garde(): c[p["lieu"]] += 1
    return c

@voir("/")
async def accueil():
    return page("accueil.html", chemin="/", garde=de_garde(), compte=compte(), communes=communes())

def point(p, i): return {"i": i, "n": p["nom"], "x": p["lon"], "y": p["lat"]}

@voir("/pharmacie-de-garde/abidjan")
async def abidjan():
    ici = [p for p in de_garde() if LIEUX[p["lieu"]][5]]
    return page("abidjan.html", chemin=lien("abidjan"), ici=ici, compte=compte(), communes=communes())

@voir("/pharmacie-de-garde/{slug}")
async def lieu(slug: str):
    if slug in LIEUX:
        nom, a, lat, lon = LIEUX[slug][:4]; commune, abidjan = slug, LIEUX[slug][5]
        ici = [p for p in de_garde() if p["lieu"] == slug]
        autres = [p for p in CARTE if p["lieu"] == slug]
        parent = None
    elif slug in QUARTIERS:
        nom, a, commune, lat, lon, *r = QUARTIERS[slug]; rayon = r[0] if r else 2.5; abidjan = True; parent = commune
        ici = [p for p in proches(de_garde(), lat, lon, 30) if p["km"] <= rayon]
        # Même commune mais position inconnue : on les garde, sans inventer de distance.
        ici += [p for p in de_garde() if p["lieu"] == commune and p["lat"] is None and cite(nom, commune, p["repere"])]
        autres = [p for p in proches(CARTE, lat, lon, 40) if p["km"] <= min(2, rayon)]
    else: return page("404.html", 404, chemin="/404")
    vus = {(cle(p["nom"]), p["lieu"]) for p in ici}
    pres = [p for p in proches(de_garde(), lat, lon, 12) if (cle(p["nom"]), p["lieu"]) not in vus and p["km"] < 25][:5]
    # Ville sans garde connue : on montre les moins loin, avec leur distance, plutôt qu'une page vide.
    loin = not ici and not pres
    if loin: pres = [p for p in proches(de_garde(), lat, lon, 3) if p["km"] < 150]
    noms = {cle(p["nom"]) for p in ici}
    autres = [p for p in autres if cle(p["nom"]) not in noms]
    quartiers = [q for q, v in QUARTIERS.items() if v[2] == commune and q != slug]
    return page("lieu.html", chemin=lien(slug), slug=slug, nom=nom, a=a, ici=ici, pres=pres, autres=autres[:60], total=len(autres), parent=parent, quartiers=quartiers, abidjan=abidjan, loin=loin,
                centre=[lon, lat], points=[point(p, i) for i, p in enumerate(ici + pres) if p["lat"]])

def garde_de(f):
    """La fiche dans la liste de la semaine : même téléphone, ou même nom dans la même commune."""
    noms = {cle(n) for n in (f["nom"], f.get("aussi")) if n}
    return [p for p in de_garde() if set(p["tel"]) & set(f["tel"]) or (p["lieu"] == f["lieu"] and cle(p["nom"]) in noms)]

@voir("/pharmacie/{slug}")
async def pharmacie(slug: str):
    f = FICHES.get(slug)
    if not f: return page("404.html", 404, chemin="/404")
    elle = garde_de(f); garde = [p for p in de_garde() if p not in elle]
    pres = [p for p in proches(garde, f["lat"], f["lon"], 5) if p["km"] < 25]
    noms = {cle(p["nom"]) for p in garde} | {cle(f["nom"]), cle(f.get("aussi") or f["nom"])}
    autres = [p for p in proches(CARTE, f["lat"], f["lon"], 20) if p["km"] <= 2 and cle(p["nom"]) not in noms][:8]
    return page("pharmacie.html", chemin=fiche(slug), f=f, a=place(f)[1], garde=bool(elle), pres=pres, autres=autres)

@voir("/pharmacie")
@voir("/pharmacie-de-garde")
async def tous(): return RedirectResponse("/", 301)

@voir("/sources")
async def sources():
    return page("sources.html", chemin="/sources")

@voir("/donnees.json")
async def donnees():
    """Tout tient dans le téléphone : la position du visiteur n'est jamais envoyée au serveur."""
    s = semaine()
    return JSONResponse({"fin": s and s["fin"], "garde": de_garde(), "autres": CARTE}, headers={"Cache-Control": f"public, max-age={duree(60)}, s-maxage={duree(300)}"})

@voir("/robots.txt")
async def robots(): return PlainTextResponse(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

@voir("/sitemap.xml")
async def plan():
    u = [("/", GARDE["maj"])] + [(lien(x), GARDE["maj"]) for x in ["abidjan", *LIEUX, *QUARTIERS]] + [(fiche(x), GARDE["maj"]) for x in FICHES] + [("/sources", None)]
    x = "".join(f"<url><loc>{SITE}{p}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for p, d in u)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{x}</urlset>', media_type="application/xml")

@voir("/manifest.webmanifest")
async def manifeste(): return FileResponse(os.path.join(ICI, "static", "manifest.webmanifest"), media_type="application/manifest+json")
@voir("/favicon.ico")
async def favicon(): return FileResponse(os.path.join(ICI, "static", "icone.svg"), media_type="image/svg+xml")
@voir("/slides")
async def slides(): return FileResponse(os.path.join(ICI, "static", "slides.html"))

@app.exception_handler(404)
async def absente(r, e): return page("404.html", 404, chemin="/404")
