# User Stories — Ordonnance+

> One story = one shippable slice, written to be executed by an agent.
> Id format: `s<number>-<short-slug>`

---

## Story s01-transcription-fidele — Transcription Multimodale "Ne Rien Déduire"
**As a** pharmacien d'officine  
**I want** soumettre la photo d'une ordonnance manuscrite pour en extraire fidèlement les lignes écrites  
**so that** je gagne du temps de saisie sans risquer qu'une posologie fictive soit inventée par l'IA.

### Complexity
2

### Acceptance criteria
- [x] L'image est analysée par vision multimodale (Gemini Vision ou fallback étalon).
- [x] La posologie est recopiée mot pour mot.
- [x] Si la posologie est coupée ou absente, le champ contient explicitement *"À confirmer auprès du pharmacien"*.
- [x] L'analyse renvoie un indice de confiance : `haute` ou `douteux`.

### Dependencies
Aucune.

### Agentic notes
Fichiers : `gemini_service.py`, `app.py`.

---

## Story s02-catalogue-prix-ci — Rapprochement Prix Officiel Côte d'Ivoire
**As a** pharmacien et patient  
**I want** voir automatiquement le prix officiel réglementé en FCFA pour chaque médicament  
**so that** le montant estimé du panier soit clair et transparent dès le comptoir.

### Complexity
2

### Acceptance criteria
- [x] Base SQLite indexant 3 852 médicaments issus de `pharmacies-de-garde.ci`.
- [x] Script de mise à jour hebdomadaire (`scraper_prix.py`).
- [x] Correspondance automatique instantanée (fuzzy matching) entre nom manuscrit et dénomination officielle.
- [x] Calcul du total indicatif en FCFA en temps réel.

### Dependencies
s01-transcription-fidele.

### Agentic notes
Fichiers : `scraper_prix.py`, `data/medicaments.db`, `gemini_service.py`.

---

## Story s03-garde-fou-pharmacien — Validation Bloquante & Sécurité Médicale
**As a** pharmacien responsable  
**I want** que toute incertitude (dosage raturé, ambiguïté) bloque la certification finale  
**so that** aucune ordonnance mal interprétée ne soit délivrée par inadvertance.

### Complexity
3

### Acceptance criteria
- [x] Si une ligne est marquée `douteux`, un bandeau d'alerte spécifique s'affiche.
- [x] Le bouton "Valider & Générer la Fiche" est désactivé avec un cadenas.
- [x] Le pharmacien peut modifier le dosage ou la posologie en 1 clic.
- [x] La confirmation explicite de la ligne par le pharmacien débloque la validation.

### Dependencies
s01-transcription-fidele.

### Agentic notes
Fichiers : `app.py` (`POST /api/validate-prescription`), `static/index.html`.

---

## Story s04-fiche-patient-impression — Fiche de Dispensation & Dictée Vocale
**As a** patient et pharmacien  
**I want** imprimer une fiche récapitulative claire avec Visa officiel, conseils et pharmacies de garde  
**so that** le patient reparte avec un document lisible et sécurisé pour son traitement.

### Complexity
2

### Acceptance criteria
- [x] Modal responsive et vue d'impression propre (CSS print ready).
- [x] Visa officiel unique généré (`VISA-PHARM-CI-2026-XXXX`).
- [x] Mention des pharmacies de garde d'Abidjan à proximité.
- [x] Dictée vocale opérationnelle pour dicter les conseils du pharmacien via le micro.

### Dependencies
s03-garde-fou-pharmacien.

### Agentic notes
Fichiers : `static/index.html`.

---

## Story s05-carte-des-gardes : la carte des pharmacies de garde

En tant qu'habitant, je veux voir sur une carte la pharmacie de garde la plus proche, pour l'appeler ou m'y rendre vite.

### Acceptance criteria
- [x] Carte, recherche et « Voir la plus proche » sur l'accueil.
- [x] Une page par ville, commune et quartier, plus une page Abidjan.
- [x] La liste reste utilisable sans carte. Aucune garde finie affichée.

---

## Story s06-nouveaux-quartiers : douze quartiers d'Abidjan de plus

En tant qu'habitant, je veux une page pour mon quartier, pour voir la pharmacie de garde la plus proche sans chercher dans toute la commune.

### Complexity
1

### Acceptance criteria
- [x] Une page pour Riviera 2, 3, 4, Riviera Anono, Cocody Centre, Angré Château, Abobo N'Dotré, Abobo Akeikoi, Abobo Belleville, Abobo Doumé, Yopougon Sideci et Port-Bouët Centre.
- [x] Chaque page est dans la recherche, la liste des villes, sa commune et le plan du site.
- [x] Un quartier numéroté ne capte pas les adresses qui contiennent seulement ce chiffre.

---

## Story s07-fiches-pharmacies : une fiche pour les pharmacies les plus cherchées

En tant qu'habitant qui cherche une pharmacie par son nom, je veux son téléphone, son adresse et savoir si elle est de garde, pour l'appeler ou aller à une autre.

### Complexity
3

### Acceptance criteria
- [x] Neuf fiches à `/pharmacie/<nom>` : Lagunes, Ephrata, Longchamp, Lycée Technique, Synacassci, Azur Dokui, Commerce Plateau, Roxanne, Bonheur.
- [x] Chaque téléphone a une source écrite sur la fiche. Sans numéro sûr, la fiche le dit.
- [x] « De garde » s'affiche seulement si la liste de la semaine contient cette pharmacie.
- [x] Les fiches sont dans la recherche, la liste des lieux et le plan du site.

---

## Story s08-mesure-audience : compter les visites sans cookie

En tant que propriétaire du site, je veux voir combien de personnes viennent et sur quelles pages, pour suivre la croissance du site.

### Complexity
1

### Acceptance criteria
- [x] Chaque page charge Cloudflare Web Analytics, après le reste.
- [x] Aucun cookie, aucune position envoyée. La page des sources le dit.
