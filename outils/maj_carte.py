"""Positions des pharmacies depuis OpenStreetMap (© contributeurs, licence ODbL).
Usage : python outils/maj_carte.py [pharmacies.json communes.json]   (fichiers Overpass déjà téléchargés)
"""
import json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from lieux import LIEUX, cle, km, slug

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAYS = 'area["ISO3166-1"="CI"][admin_level=2]->.a;'
Q_PHARMA = f'[out:json][timeout:60];{PAYS}nwr["amenity"="pharmacy"](area.a);out center tags;'
Q_COMMUNES = f'[out:json][timeout:60];{PAYS}rel["boundary"="administrative"]["admin_level"~"7|8"]["name"~"^(Abobo|Adjamé|Anyama|Attécoubé|Bingerville|Cocody|Koumassi|Marcory|Le Plateau|Port-Bouët|Treichville|Yopougon)$"](area.a);out geom;'

def overpass(q):
    r = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "pharmacies-ci/1.0"})
    return json.load(urllib.request.urlopen(r, timeout=90))

def dans(lat, lon, segments):
    """Point dans la commune : on compte les bords croisés, sans avoir à recoller les tronçons."""
    n = 0
    for g in segments:
        for a, b in zip(g, g[1:]):
            if (a["lat"] > lat) != (b["lat"] > lat) and lon < (b["lon"] - a["lon"]) * (lat - a["lat"]) / (b["lat"] - a["lat"]) + a["lon"]:
                n += 1
    return n % 2 == 1

def main():
    ph, co = ([json.load(open(f)) for f in sys.argv[1:3]] if len(sys.argv) > 2 else [overpass(Q_PHARMA), overpass(Q_COMMUNES)])
    bords = {}
    for r in co["elements"]:
        s = slug(r["tags"].get("name", "")).removeprefix("le-")
        if s in LIEUX and len(r["members"]) > len(bords.get(s, [])):
            bords[s] = [m["geometry"] for m in r["members"] if m["type"] == "way" and m.get("geometry") and m.get("role") != "inner"]
    vus, sortie = [], []
    for e in ph["elements"]:
        t = e["tags"]; nom = (t.get("name") or t.get("name:fr") or "").strip()
        lat = e.get("lat") or e.get("center", {}).get("lat"); lon = e.get("lon") or e.get("center", {}).get("lon")
        if not nom or lat is None or not cle(nom) or "vétérin" in nom.lower(): continue
        if any(cle(nom) == k and km(lat, lon, a, b) < .3 for k, a, b in vus): continue
        vus.append((cle(nom), lat, lon))
        lieu = next((s for s, g in bords.items() if dans(lat, lon, g)), None)
        if not lieu:
            d, s = min((km(lat, lon, v[2], v[3]), s) for s, v in LIEUX.items() if v[4])
            lieu = s if d <= LIEUX[s][4] else None
        sortie.append({"nom": nom if nom.lower().startswith(("pharm", "grande", "nouvelle")) else "Pharmacie " + nom, "lieu": lieu, "lat": round(lat, 5), "lon": round(lon, 5)})
    sortie.sort(key=lambda x: (x["lieu"] or "~", x["nom"]))
    json.dump(sortie, open(os.path.join(RACINE, "data", "pharmacies.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    print(len(sortie), "pharmacies ;", Counter(x["lieu"] for x in sortie).most_common())

if __name__ == "__main__": main()
