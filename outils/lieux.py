"""Communes, villes et rapprochement des noms. Partagé par les outils et le site."""
import math, re, unicodedata

# slug: (nom affiché, article « à … », lat, lon, rayon km, est une commune d'Abidjan)
LIEUX = {
    "abobo": ("Abobo", "à Abobo", 5.4247, -4.0206, 0, True),
    "adjame": ("Adjamé", "à Adjamé", 5.3650, -4.0236, 0, True),
    "anyama": ("Anyama", "à Anyama", 5.4946, -4.0518, 0, True),
    "attecoube": ("Attécoubé", "à Attécoubé", 5.3363, -4.0414, 0, True),
    "bingerville": ("Bingerville", "à Bingerville", 5.3558, -3.8854, 0, True),
    "cocody": ("Cocody", "à Cocody", 5.3599, -3.9674, 0, True),
    "koumassi": ("Koumassi", "à Koumassi", 5.2970, -3.9470, 0, True),
    "marcory": ("Marcory", "à Marcory", 5.3027, -3.9829, 0, True),
    "plateau": ("Plateau", "au Plateau", 5.3233, -4.0236, 0, True),
    "port-bouet": ("Port-Bouët", "à Port-Bouët", 5.2560, -3.9640, 0, True),
    "treichville": ("Treichville", "à Treichville", 5.2930, -4.0130, 0, True),
    "yopougon": ("Yopougon", "à Yopougon", 5.3364, -4.0890, 0, True),
    "abengourou": ("Abengourou", "à Abengourou", 6.7297, -3.4964, 9, False),
    "aboisso": ("Aboisso", "à Aboisso", 5.4680, -3.2071, 8, False),
    "adzope": ("Adzopé", "à Adzopé", 6.1069, -3.8619, 8, False),
    "agboville": ("Agboville", "à Agboville", 5.9280, -4.2132, 8, False),
    "alepe": ("Alépé", "à Alépé", 5.4956, -3.6634, 8, False),
    "bouake": ("Bouaké", "à Bouaké", 7.6906, -5.0301, 14, False),
    "daloa": ("Daloa", "à Daloa", 6.8774, -6.4502, 10, False),
    "gagnoa": ("Gagnoa", "à Gagnoa", 6.1319, -5.9506, 9, False),
    "grand-bassam": ("Grand-Bassam", "à Grand-Bassam", 5.2118, -3.7388, 8, False),
    "katiola": ("Katiola", "à Katiola", 8.1373, -5.1009, 8, False),
    "korhogo": ("Korhogo", "à Korhogo", 9.4580, -5.6296, 10, False),
    "man": ("Man", "à Man", 7.4125, -7.5538, 9, False),
    "odienne": ("Odienné", "à Odienné", 9.5050, -7.5643, 8, False),
    "san-pedro": ("San-Pédro", "à San-Pédro", 4.7485, -6.6363, 12, False),
    "sinfra": ("Sinfra", "à Sinfra", 6.6210, -5.9114, 8, False),
    "soubre": ("Soubré", "à Soubré", 5.7856, -6.6083, 9, False),
    "agnibilekro": ("Agnibilékro", "à Agnibilékro", 7.1311, -3.2041, 8, False),
    "bonoua": ("Bonoua", "à Bonoua", 5.2725, -3.5960, 6, False),
    "bouafle": ("Bouaflé", "à Bouaflé", 6.9904, -5.7442, 8, False),
    "dabou": ("Dabou", "à Dabou", 5.3256, -4.3768, 8, False),
    "divo": ("Divo", "à Divo", 5.8374, -5.3572, 8, False),
    "duekoue": ("Duékoué", "à Duékoué", 6.7420, -7.3492, 8, False),
    "guiglo": ("Guiglo", "à Guiglo", 6.5437, -7.4935, 8, False),
    "hire": ("Hiré", "à Hiré", 6.1900, -5.2900, 8, False),
    "issia": ("Issia", "à Issia", 6.4922, -6.5856, 8, False),
    "tiassale": ("Tiassalé", "à Tiassalé", 5.8983, -4.8232, 8, False),
    "yamoussoukro": ("Yamoussoukro", "à Yamoussoukro", 6.8276, -5.2893, 12, False),
}

# Quartiers d'Abidjan très recherchés : slug: (nom, « à … », commune, lat, lon, rayon km si ce n'est pas 2,5)
QUARTIERS = {
    "angre": ("Angré", "à Angré", "cocody", 5.4040, -3.9888),
    "riviera": ("Riviera", "à la Riviera", "cocody", 5.3560, -3.9600),
    "faya": ("Faya", "à Faya", "cocody", 5.3700, -3.9310),
    "palmeraie": ("Palmeraie", "à la Palmeraie", "cocody", 5.3698, -3.9561),
    "deux-plateaux": ("Deux-Plateaux", "aux Deux-Plateaux", "cocody", 5.3697, -3.9920),
    "abatta": ("Abatta", "à Abatta", "cocody", 5.3449, -3.9160),
    "bonoumin": ("Bonoumin", "à Bonoumin", "cocody", 5.3647, -3.9726),
    "yopougon-maroc": ("Yopougon Maroc", "à Yopougon Maroc", "yopougon", 5.3394, -4.0992),
    "toits-rouges": ("Toits-Rouges", "à Toits-Rouges", "yopougon", 5.3313, -4.0550),
    "andokoi": ("Andokoi", "à Andokoi", "yopougon", 5.3661, -4.0682),
    "ananeraie": ("Ananeraie", "à Ananeraie", "yopougon", 5.3521, -4.1015),
    "niangon": ("Niangon", "à Niangon", "yopougon", 5.3236, -4.0982),
    "siporex": ("Siporex", "à Siporex", "yopougon", 5.3542, -4.0746),
    "abobo-avocatier": ("Abobo Avocatier", "à Abobo Avocatier", "abobo", 5.4439, -4.0298),
    "abobo-pk18": ("Abobo PK 18", "à Abobo PK 18", "abobo", 5.4504, -4.0652),
    "abobo-samake": ("Abobo Samaké", "à Abobo Samaké", "abobo", 5.4164, -4.0067),
    "abobo-sogefiha": ("Abobo Sogefiha", "à Abobo Sogefiha", "abobo", 5.4340, -4.0125),
    "dokui": ("Dokui", "au Dokui", "abobo", 5.4052, -4.0066),
    "zone-4": ("Zone 4", "en Zone 4", "marcory", 5.2900, -3.9800),
    "vridi": ("Vridi", "à Vridi", "port-bouet", 5.2649, -4.0023),
    "gonzagueville": ("Gonzagueville", "à Gonzagueville", "port-bouet", 5.2480, -3.8959),
    "remblais": ("Remblais", "à Remblais", "koumassi", 5.3004, -3.9644),
    "williamsville": ("Williamsville", "à Williamsville", "adjame", 5.3687, -4.0238),
    # Ajoutés le 2 janvier 2027, positions relevées sur OpenStreetMap. Petits quartiers : 1,5 km, pour ne pas dire « à la Riviera 2 » d'une pharmacie des II Plateaux.
    "riviera-2": ("Riviera 2", "à la Riviera 2", "cocody", 5.3535, -3.9775, 1.5),
    "riviera-3": ("Riviera 3", "à la Riviera 3", "cocody", 5.3495, -3.9548, 1.5),
    "riviera-4": ("Riviera 4", "à la Riviera 4", "cocody", 5.3344, -3.9552, 1.5),
    "riviera-anono": ("Riviera Anono", "à la Riviera Anono", "cocody", 5.3440, -3.9735, 1.5),
    "cocody-centre": ("Cocody Centre", "à Cocody Centre", "cocody", 5.3373, -4.0025, 1.5),
    "angre-chateau": ("Angré Château", "à Angré Château", "cocody", 5.4128, -3.9809, 1.5),
    "abobo-ndotre": ("Abobo N'Dotré", "à Abobo N'Dotré", "abobo", 5.4434, -4.0697, 1.5),
    "abobo-akeikoi": ("Abobo Akeikoi", "à Abobo Akeikoi", "abobo", 5.4484, -4.0061, 1.5),
    "abobo-belleville": ("Abobo Belleville", "à Abobo Belleville", "abobo", 5.4320, -3.9946, 1.5),
    "abobo-doume": ("Abobo Doumé", "à Abobo Doumé", "attecoube", 5.3091, -4.0401, 1.5),
    "yopougon-sideci": ("Yopougon Sideci", "à Yopougon Sideci", "yopougon", 5.3263, -4.0819, 1.5),
    "port-bouet-centre": ("Port-Bouët Centre", "à Port-Bouët Centre", "port-bouet", 5.2574, -3.9640, 1.5),
}

def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", sans_accent(s).lower()).strip("-")

def mots(s):
    """« PK18 », « Zone 4C », « Riviera III » et « N’Dotré » s'écrivent de plusieurs façons : on les ramène à une seule."""
    s = re.sub(r"\bn\W+(?=[a-z])", "n", sans_accent(s).lower())
    return " " + " ".join({"ii": "2", "deux": "2", "iii": "3", "iv": "4"}.get(m, m) for m in re.findall(r"[a-z]+|\d+", s)) + " "

def cite(nom, commune, repere):
    """Le repère nomme-t-il ce quartier ? Nom entier sans la commune : « 2 » seul ne veut pas dire Riviera 2. « Centre » est trop vague."""
    q = " " + mots(nom).removeprefix(mots(LIEUX[commune][0])).lstrip()
    q = re.sub(r"^ riviera (?=[a-z])", " ", q)
    return q != " centre " and q in mots(repere)

def km(a, b, c, d):
    r = math.radians
    h = math.sin(r(c - a) / 2) ** 2 + math.cos(r(a)) * math.cos(r(c)) * math.sin(r(d - b) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

VIDES = {"pharmacie", "phcie", "grande", "nouvelle", "nvlle", "gde", "de", "du", "des", "la", "le", "les", "l", "d", "et", "sarl", "sarlu", "u", "ex", "the"}

def cle(nom):
    """Mots qui identifient une pharmacie, dans un ordre stable."""
    n = sans_accent(re.sub(r"\(.*?\)", " ", nom)).lower()
    n = re.sub(r"\bste\b", "sainte", re.sub(r"\bst\b", "saint", n))
    n = re.sub(r"(\d+)\s*(eme|e|er)\b", r"\1", n)
    return tuple(m for m in re.findall(r"[a-z0-9]+", n) if m not in VIDES)
