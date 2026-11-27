# conquerant-posts

Publication automatique des carrousels de @conquerant.mindset via l'API Instagram.

- `posts/post-NN/` : slides PNG ou JPEG (`*slide1.png` …, converties en JPEG automatiquement) + `legende-et-hashtags.md` (section « ## Légende »).
- Le post NN part le jour J = 27/11/2026 + (NN − 1), à 18 h 15 heure de Paris (workflow `publier.yml`).
- `publie.txt` dans un dossier = déjà publié (le script ne republie pas).
- Secret requis : `IG_TOKEN` (Settings → Secrets and variables → Actions). Jamais dans le code.
- Lancer à la main : onglet Actions → « Publier le post du jour » → Run workflow (numéro de post, dry_run = 1 pour tester).
- Token : utilisateur système Meta (app « Conquerant Publication », portefeuille Vincent 99), sans date d'expiration, API graph.facebook.com.
