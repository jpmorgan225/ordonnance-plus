---
track: full
validated: yes
story: s07-fiches-pharmacies
---

# Plan — s07-fiches-pharmacies

Branch: `feature/s07-fiches-pharmacies`. Validé par la personne propriétaire du projet le 2027-01-02 (« oui, construis les pages des pharmacies et mets en ligne »). Recherche : `docs/research/s07-fiches-pharmacies.md`.

## Tasks
1. [x] `data/fiches.json` : nom, commune, repère, téléphones, source, position.
2. [x] Page `/pharmacie/<nom>` : état de garde, appel, itinéraire, source, gardes à côté, autres pharmacies.
3. [x] Rattachement à la liste de la semaine : même téléphone, ou même nom dans la même commune.
4. [x] Recherche par nom et par autre écriture, liste des lieux, plan du site, page des sources.
5. [x] Construction et Worker.
6. [x] Relecture, mise en ligne Cloudflare.

## Run interdicts
- Aucun numéro sans source, aucun horaire, aucun avis.
- Rien repris de pharmacies-de-garde.ci. `data/garde.json` et `data/pharmacies.json` inchangés.
- Aucune publicité, aucune mesure d'audience. Aucune couleur ni composant nouveau.

## The point everything turns on
Une pharmacie annoncée « de garde » à tort. À comparer : les 19 listes AMAT-CI et l'homonyme de Port-Bouët.

## Test strategy
Données (format, source, position près d'OpenStreetMap), état de garde avec homonyme et sans liste, fiche sans numéro, adresses du Worker. Apparence vérifiée dans Chrome à 320, 390 et 1280 px.
