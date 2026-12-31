"""Met à jour data/garde.json depuis les listes hebdomadaires de l'AMAT-CI (mutuelle du Trésor, site de l'État).
Usage : python outils/maj_garde.py            télécharge les semaines en cours et à venir
        python outils/maj_garde.py liste.pdf  lit un PDF déjà téléchargé
Une semaine illisible ou trop courte est refusée : mieux vaut aucune liste qu'une liste fausse.
"""
import datetime as dt, io, json, os, re, sys, urllib.request
import pdfplumber
sys.path.insert(0, os.path.dirname(__file__))
from lieux import LIEUX, cle, km, sans_accent, slug

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "data", "garde.json")
PAGE = "https://amatci.tresor.gouv.ci/index.php/pharmacie-de-garde/"
MOIS = {m: i for i, m in enumerate("janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre".split(), 1)}
PETITS = set("a au aux d de des du en entre et l la le les sur non loin face pres derriere apres avant cote dans par rue route carrefour ancienne ancien nouveau nouvelle nouveaux arret bus station quartier cite marche ecole centre commissariat arrondissement avenue boulevard immeuble dernier depot rez chaussee metres supermarche super gauche droite situe hotel angle prolongement college enseignement general technique commercial hospitalier universitaire terminus gare taxi voie goudronnee maternelle magasin zone eglise stade mission extension jardin botanique".split())

ACCENTS = dict(x.split(":") for x in "eglise:église marche:marché supermarche:supermarché pres:près apres:après derriere:derrière metres:mètres arret:arrêt cite:cité depot:dépôt college:collège ecole:école hotel:hôtel goudronnee:goudronnée chaussee:chaussée progres:progrès frontieres:frontières misericorde:miséricorde esperance:espérance ocean:océan laureats:lauréats residentiel:résidentiel situe:situé cimetiere:cimetière cites:cités fougeres:fougères adjame:adjamé angre:angré abrogoua:abrogoua adzope:adzopé alepe:alépé raphael:raphaël lumiere:lumière societes:sociétés a:à cafeiers:caféiers hotelier:hôtelier".split())

def lisible(t):
    """« FACE EGLISE SAINT KIZITO » devient « Face eglise Saint Kizito »."""
    t = re.sub(r"\s+", " ", t.replace("''", '"')).strip(" /.")
    def mot(m):
        w = m.group(0)
        if len(w) <= 4 and not re.search(r"[AEIOUYÉÈ]", w): return w
        if w in {"CNPS", "CCDO", "BCEAO", "CDCI", "CHU", "CEG", "GFCI", "SPIAC", "ATCI", "RDC", "II", "III", "I", "CI", "TP"}: return w
        b = w.lower(); a = ACCENTS.get(b, b)
        return a if sans_accent(b) in PETITS else a.capitalize()
    t = re.sub(r"[A-Za-zÀ-ÿ]+", mot, t)
    t = re.sub(r"\b([DL])'(?=\w)", lambda m: m.group(1).lower() + "'", t)
    t = re.sub(r"\bà côte\b|\bà cote\b", "à côté", t).replace("cote d'Ivoire", "Côte d'Ivoire")
    t = re.sub(r"(\d)(?:ème|Ème|eme|Eme)", r"\1e", t)
    t = re.sub(r"\s*/\s*", ", ", t)
    return t[:1].upper() + t[1:]

def periode(texte):
    n = sans_accent(texte).lower()
    m = re.search(r"periode\s*:\s*samedi (\d+)(?: ([a-z]+))?(?: (\d{4}))? au vendredi (\d+) ([a-z]+) (\d{4})", n)
    if not m: raise ValueError("période introuvable")
    j1, m1, a1, j2, m2, a2 = m.groups()
    fin = dt.date(int(a2), MOIS[m2], int(j2)); debut = fin - dt.timedelta(days=6)
    if debut.day != int(j1) or (m1 and MOIS[m1] != debut.month): raise ValueError("période incohérente")
    return debut, fin

def lire(source, url):
    carte = json.load(open(os.path.join(RACINE, "data", "pharmacies.json")))
    with pdfplumber.open(source) as pdf:
        debut, fin = periode(pdf.pages[0].extract_text())
        lignes = [[re.sub(r"\s+", " ", re.sub(r"Page \d+ de \d+", "", c or "")).strip() for c in r] for p in pdf.pages for t in p.extract_tables() for r in t]
    liste = []
    for r in lignes:
        if len(r) != 5 or r[0] == "Secteur": continue
        lieu = slug(r[0])
        if lieu not in LIEUX: print("  lieu inconnu, ignoré :", r[0], r[1]); continue
        tels = [re.sub(r"\D", "", x) for x in r[3].split("/")]
        tels = [t for t in tels if len(t) == 10 and t[:2] in ("01", "05", "07", "21", "25", "27")]
        if not tels: print("  sans téléphone valide :", r[1])
        # Position : même nom, dans la même commune, sans doublon possible.
        k = set(cle(r[1])); lat0, lon0 = LIEUX[lieu][2:4]
        pareils = [c for c in carte if set(cle(c["nom"])) == k and (c["lieu"] == lieu or (c["lieu"] is None and km(lat0, lon0, c["lat"], c["lon"]) < 10))]
        pos = pareils[0] if len(pareils) == 1 else None
        nom = lisible(re.sub(r"\s+SARLU?( U)?$", "", re.sub(r"\s*\((GRANDE|NOUVELLE)\)", "", r[1])))
        nom = re.sub(r"(?<!')\b(\w+)\b", lambda m: m.group(0) if m.group(0).lower() in {"de", "du", "des", "la", "le", "les", "l", "d", "en", "au"} else m.group(0)[:1].upper() + m.group(0)[1:], nom)
        liste.append({"nom": nom, "lieu": lieu, "tel": tels, "repere": lisible(r[4]), "lat": pos and pos["lat"], "lon": pos and pos["lon"]})
    if len(liste) < 25: raise ValueError(f"seulement {len(liste)} pharmacies lues")
    return {"debut": debut.isoformat(), "fin": fin.isoformat(), "source": "AMAT-CI", "url": url, "pharmacies": liste}

def main():
    semaines = {s["debut"]: s for s in (json.load(open(SORTIE))["semaines"] if os.path.exists(SORTIE) else [])}
    if len(sys.argv) > 1: sources = [(f, PAGE) for f in sys.argv[1:]]
    else:
        def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "pharmacies-ci/1.0"}), timeout=60).read()
        liens = sorted(set(re.findall(r'https?://[^"\s]+?\.pdf', get(PAGE).decode("utf-8", "ignore"))))
        sources = [(io.BytesIO(get(u)), u) for u in liens if "Samedi" in u]
    ok = 0
    for s, u in sources:
        try:
            x = lire(s, u)
        except Exception as e: print("REFUSÉ", u, ":", e); continue
        semaines[x["debut"]] = x; ok += 1
        print(x["debut"], "→", x["fin"], ":", len(x["pharmacies"]), "de garde,", sum(p["lat"] is not None for p in x["pharmacies"]), "positionnées")
    limite = (dt.date.today() - dt.timedelta(days=14)).isoformat()
    gardees = [semaines[k] for k in sorted(semaines) if semaines[k]["fin"] >= limite]
    if ok: json.dump({"maj": dt.date.today().isoformat(), "semaines": gardees}, open(SORTIE, "w"), ensure_ascii=False, indent=1)
    return 0 if ok else 1

if __name__ == "__main__": sys.exit(main())
