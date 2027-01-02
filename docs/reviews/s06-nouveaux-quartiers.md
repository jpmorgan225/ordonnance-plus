# Review — s06-nouveaux-quartiers

Relecture en contexte neuf du 2027-01-02 sur le commit a6e9555, avant les corrections ci-dessous. Aucun défaut critique.
Positions et communes comparées à OpenStreetMap et Nominatim. Les corrections ont été vérifiées par leur auteur, sans seconde relecture.

| Gravité | Constat | Suite |
| --- | --- | --- |
| major | « PK18 », « Zone 4C », « Riviera2 », « Riviera III » non reconnus dans les repères (`outils/lieux.py`) | corrigé, testé |
| major | L'usage de `cite()` dans la page n'était couvert par aucun test | corrigé : `test_garde_sans_position`, rouge si l'appel est neutralisé |
| minor | Position des centres non protégée par les tests | corrigé pour huit quartiers : `test_centres` |
| minor | Deux « Belleville » à Abobo sur OpenStreetMap | choix noté dans le plan, à confirmer par une personne d'Abobo |
| minor | « Axe N'Dotré » compte comme N'Dotré | laissé : le repère complet est affiché |
| minor | 7 résultats de recherche au plus, 9 lieux à Abobo | corrigé : 10 |

Ajouté par l'auteur après la relecture : rayon de 1,5 km pour les douze nouveaux quartiers (`test_rayon`).

Non vérifié : vrais téléphones, positions sur place.

Max severity: major
Ship allowed: yes
