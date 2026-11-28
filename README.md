# conquerant-posts

Publication automatique des carrousels de @conquerant.mindset via l'API Instagram.

- `posts/post-NN/` : slides PNG ou JPEG (`*slide1.png` …, converties en JPEG automatiquement) + `legende-et-hashtags.md` (section « ## Légende »).
- Le post NN part le jour J = 27/11/2026 + (NN − 1), à 18 h 15 heure de Paris (workflow `publier.yml`).
- `publie.txt` dans un dossier = déjà publié (le script ne republie pas).
- Secret requis : `IG_TOKEN` (Settings → Secrets and variables → Actions). Jamais dans le code.
- Lancer à la main : onglet Actions → « Publier le post du jour » → Run workflow (numéro de post, dry_run = 1 pour tester).
- Token : utilisateur système Meta (app « Conquerant Publication », portefeuille Vincent 99), sans date d'expiration, API graph.facebook.com.

## Préparer les posts suivants

- Le contenu de chaque post est dans `contenu/post-NN.json` (date, format, angle, mot-clé, slides, légende, hashtags).
- `NODE_PATH=$(npm root -g) node outils/generer.js NN` génère `posts/post-NN/` : les slides PNG 1080 x 1350 au template de la page et `legende-et-hashtags.md`.
- Types de slides : `accroche`, `point` (n, titre, texte), `recit`, `citation`, `resume` (html, texte), `cta` (texte selon le mot-clé GO, IA ou DÉCLIC).
- Photo de fond : `"photo": "nom-court/N"` dans une slide (`medias/candidats/nom-court/N.jpg`, assombrie). Pour de nouvelles photos : ajoute une ligne `nom-court | mots-clés en anglais` à `medias/recherches.txt` et pousse ; le workflow `photos.yml` télécharge 6 candidates CC0 ou domaine public depuis Openverse (avec `credits.json`) et les commite.
- Le générateur refuse une slide dont le texte déborde : raccourcis le texte.
- Une tâche planifiée Claude prépare chaque jour les posts pour garder 4 jours d'avance.

## Posts du matin et stories

`node outils/generer.js matin-02` crée `posts/matin-02/` (publié à 7 h). Chaque génération écrit aussi `story.png` (1080x1920), publié en story avec le post.
