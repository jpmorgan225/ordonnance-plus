# Review — s08-mesure-audience

Relecture en contexte neuf du 2027-01-02 sur le commit c318dad, avant les corrections ci-dessous. Aucun cookie, position absente des envois.
Les corrections ont été vérifiées par leur auteur, sans seconde relecture.

| Gravité | Constat | Suite |
| --- | --- | --- |
| major | La carte attendait le script de Cloudflare : pas de carte s'il est lent ou muet | corrigé : script ajouté après « load ». Carte demandée à 0,15 s dans les quatre cas (normal, lent, muet, bloqué) |
| minor | La page des sources ne citait pas les mesures techniques | corrigé |
| minor | Le lien `#contenu` comptait une deuxième page vue | corrigé : `spa: false`, une seule page vue |

Non vérifié : Safari, Firefox, vrai téléphone.

Max severity: major
Ship allowed: yes
