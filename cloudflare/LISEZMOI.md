# Mise en ligne (Cloudflare)

Chaque samedi, depuis la racine du projet :

1. `python outils/maj_garde.py` : télécharge les nouvelles gardes (demande `outils/requirements.txt`).
2. `.venv/bin/python -m outils.construire` : prépare les pages.
3. `cd cloudflare && npx wrangler deploy` : publie.

Sans mise à jour, le site affiche « liste pas encore arrivée » : il ne montre jamais une garde finie.
Domaine : l'ajouter au Worker, puis changer `SITE_URL` dans `wrangler.jsonc` et dans `app.py`, et l'adresse dans `vercel.json`.
