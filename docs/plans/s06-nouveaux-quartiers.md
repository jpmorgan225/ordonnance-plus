---
track: flow
validated: yes
story: s06-nouveaux-quartiers
---

# Plan — s06-nouveaux-quartiers

Branch: `feature/s06-nouveaux-quartiers`. Validé par la personne propriétaire du projet le 2027-01-02 (« oui, construis les nouveaux quartiers et mets en ligne »).

## Verified facts
- Un quartier est une entrée de `QUARTIERS` (`outils/lieux.py:48`) ; page, fil, recherche, plan du site et construction la lisent tous (`app.py:105`, `app.py:141`, `vues/morceaux.html:21`, `outils/construire.py:9`, `tests/test_site.py:9`).
- Une garde sans position est rattachée par le dernier mot du nom (`app.py:109`) : « Riviera 2 » chercherait « 2 », « Zone 4 » cherche déjà « 4 ». À corriger avant d'ajouter des quartiers numérotés.
- La recherche coupe les mots sur l'espace et le tiret seulement (`static/site.js:13`) : « n'dotre », « ndotre » et « riviera2 » ne trouveraient rien.
- Positions et communes relevées sur OpenStreetMap le 2027-01-02. Abobo Doumé est dans la commune d'Attécoubé. N'Dotré est à la limite d'Abobo et d'Anyama : rattaché à Abobo, comme dans les recherches.
- Sur les trois semaines connues, aucune page nouvelle n'a les mêmes distances qu'une autre ; l'écart minimal entre deux centres est de 0,9 km.
- OpenStreetMap a deux « Belleville » à Abobo : retenue celle du marché et de la « Nouvelle Pharmacie Abobo Belleville ».
- À 2,5 km, Riviera 2 annonçait une pharmacie des II Plateaux : rayon de 1,5 km pour les douze nouveaux.

## Escalation check
Migration, droits, contrat d'API, dépendance : non. Nouvel écran : non, même gabarit `vues/lieu.html`.

## Tasks
1. [x] `cite()` dans `outils/lieux.py`, utilisée par `app.py` : nom entier du quartier, sans la commune ; « Centre » ne se cherche jamais.
2. [x] Douze entrées dans `QUARTIERS`.
3. [x] Recherche insensible aux apostrophes, espaces et tirets.
4. [x] Tests, relecture, mise en ligne Cloudflare.

## Run interdicts
- Aucune pharmacie inventée, aucun changement de `data/`.
- Aucune publicité, aucune mesure d'audience, aucun changement de dessin.
- Jamais de liste finie ni de pharmacie ordinaire présentée comme de garde.

## The point everything turns on
Les positions des centres : à comparer à OpenStreetMap.

## Test strategy
Tests de `cite()`, de son usage dans la page, du rayon, des communes et des centres ; les tests de pages existants couvrent les douze adresses. Recherche vérifiée dans un vrai navigateur.
