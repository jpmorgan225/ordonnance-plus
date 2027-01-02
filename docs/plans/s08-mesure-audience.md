---
track: flow
validated: yes
story: s08-mesure-audience
---

# Plan — s08-mesure-audience

Branch: `feature/s08-mesure-audience`. Validé par la personne propriétaire du projet le 2027-01-02 (« ajoute la mesure d'audience et mets en ligne »), sur la proposition « mesure d'audience sans cookies ».

## Verified facts
- Toutes les pages héritent de `vues/base.html`, qui finit par `site.js` en `defer`. La carte attend « load » : la mesure doit donc venir après.
- Cloudflare Web Analytics : script `https://static.cloudflareinsights.com/beacon.min.js`, envoi vers `https://cloudflareinsights.com/cdn-cgi/rum`. Le nom du site doit correspondre à celui du tableau de bord (documentation Cloudflare, lue le 2027-01-02).
- Le jeton est public par nature. Le site n'a pas de règle CSP.
- Au changement de domaine, ajouter le nouveau nom dans Cloudflare et changer le jeton dans `app.py`.

## Escalation check
Migration, nouvel écran, droits, contrat d'API : non. Dépendance installée : non, un script distant.

## Tasks
1. [x] Jeton `MESURE` dans `app.py`, script dans `vues/base.html`.
2. [x] Paragraphe dans la page des sources.
3. [x] Test, relecture.
4. [x] Jeton réel, mise en ligne, première visite vue par Cloudflare.

## Run interdicts
- Aucun cookie, aucune publicité, aucun autre script distant.
- La position du visiteur ne part jamais.

## Test strategy
Un test : un seul script par page avec le jeton, rien quand il est vide. Dans Chrome : aucun cookie, contenu de l'envoi contrôlé.
