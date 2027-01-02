# Recherche — s07-fiches-pharmacies

- **Noms cherchés** (données déjà payées, recherches par mois) : Lagunes 990, Ephrata 590, Lycée Technique 480, Longchamp 480, Synacassi 480, Commerce Plateau 390, Azur Dokui 390, Roxane 210, Bonheur 60. Écarté : « pharmacie de la gare » (110), plusieurs pharmacies portent ce nom.
- **Téléphones** : 23 listes AMAT-CI d'août à décembre 2026, encore publiées, dont 19 lues par l'outil et 4 lues à la main après la relecture. Huit fiches sur neuf y sont, avec le même premier numéro à chaque passage.
- **Lycée Technique** : dans les listes des 22 août et 24 octobre (27 22 44 60 77). L'ambassade d'Allemagne donne un autre fixe (27 22 44 70 13, mai 2025) : non publié, source moins récente.
- **Azur** : deux annuaires, deux numéros différents. Aucun n'est publié.
- **Positions** : OpenStreetMap, recoupées avec les repères voisins (externat et Ibis à 0,15 km de Longchamp, cité Synacassci 2 à 0,13 km, arrêt Azur à 0,01 km, cité SIR à 0,9 km d'Ephrata). Commerce Plateau : position ancienne (2020), rue non retrouvée sur la carte, seule pharmacie de ce nom au Plateau.
- **Homonyme** : une « Pharmacie des Lagunes » est listée à Port-Bouët le 5 décembre, avec d'autres numéros. Elle ne doit pas rendre celle de Marcory « de garde ».
- **Code** : le Worker ne connaît que `/pharmacie-de-garde/…` (`cloudflare/worker.js:34`) ; la recherche lit les liens de `[data-lieux]` (`static/site.js:10`) ; `outils/construire.py:9` liste les pages.

Complexité : 3. Pas de migration, pas de dépendance, pas de droits. Nouvelle page dérivée de `vues/lieu.html`, donc sans maquette.
