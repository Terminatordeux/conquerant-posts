#!/usr/bin/env python3
"""Publie le carrousel du jour sur Instagram (API Instagram avec connexion Instagram).

Variables d'environnement :
  IG_TOKEN           token longue durée (secret GitHub, jamais en clair)
  GITHUB_REPOSITORY  owner/repo, fourni par GitHub Actions (sert aux URL publiques des images)
  BRANCHE            branche qui héberge les images (défaut : main)
  POST_NUM           numéro de post à forcer (optionnel)
  DRY_RUN            "1" pour tout vérifier sans publier
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

IG_USER_ID = "17841477622054718"  # @conquerant.mindset


def base_api():
    # Token Instagram (IGAA…) -> graph.instagram.com ; token Facebook/utilisateur système (EAA…) -> graph.facebook.com
    if os.environ["IG_TOKEN"].strip().startswith("IG"):
        return "https://graph.instagram.com/v21.0"
    return "https://graph.facebook.com/v21.0"
DEBUT = dt.date(2026, 11, 27)  # post-01
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def appel(methode, chemin, **params):
    params["access_token"] = os.environ["IG_TOKEN"].strip()
    data = urllib.parse.urlencode(params).encode()
    url = f"{base_api()}/{chemin}"
    if methode == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corps = e.read().decode(errors="replace")
        sys.exit(f"Erreur API {e.code} sur {chemin} : {corps}")


def legende(dossier):
    texte = open(os.path.join(dossier, "legende-et-hashtags.md"), encoding="utf-8").read()
    m = re.search(r"^## L[ée]gende[^\n]*\n(.*?)(?=^## |\Z)", texte, re.S | re.M)
    if not m:
        sys.exit("Section « ## Légende » introuvable dans legende-et-hashtags.md")
    return m.group(1).strip()


def slides(dossier):
    noms = [f for f in os.listdir(dossier) if re.search(r"slide-?\d+\.(png|jpe?g)$", f, re.I)]
    noms.sort(key=lambda f: int(re.search(r"slide-?(\d+)", f, re.I).group(1)))
    return noms


def attendre(conteneur):
    for _ in range(30):
        etat = appel("GET", conteneur, fields="status_code").get("status_code")
        if etat == "FINISHED":
            return
        if etat in ("ERROR", "EXPIRED"):
            sys.exit(f"Conteneur {conteneur} en état {etat}")
        time.sleep(5)
    sys.exit(f"Conteneur {conteneur} pas prêt après 150 s")


def main():
    maintenant = dt.datetime.now(ZoneInfo("Europe/Paris"))
    num = int(os.environ.get("POST_NUM") or (maintenant.date() - DEBUT).days + 1)
    # Créneaux (heure de Paris) : matin-NN 6 h 50-9 h 30, midi-NN 11 h 20-14 h, post-NN 18 h 05-19 h 45, soir-NN 19 h 50-22 h 30
    creneau = os.environ.get("CRENEAU")
    if not creneau and not os.environ.get("POST_DIR"):
        # Déclenchement automatique : on ne publie que dans la fenêtre du créneau.
        # GitHub retarde parfois les crons de plusieurs heures ; hors fenêtre, on ne fait rien.
        minutes = maintenant.hour * 60 + maintenant.minute
        fenetres = [("matin", 6 * 60 + 50, 9 * 60 + 30), ("midi", 11 * 60 + 20, 14 * 60),
                    ("post", 18 * 60 + 5, 19 * 60 + 45), ("soir", 19 * 60 + 50, 22 * 60 + 30)]
        creneau = next((c for c, debut, fin in fenetres if debut <= minutes <= fin), None)
        if not creneau:
            print(f"{maintenant:%H:%M} (Paris) : hors de tout créneau de publication, rien à faire.")
            return
    nom = os.environ.get("POST_DIR") or f"{creneau}-{num:02d}"
    dossier = os.path.join(RACINE, "posts", nom)
    marqueur = os.path.join(dossier, "publie.txt")
    if not os.path.isdir(dossier):
        sys.exit(f"Pas de dossier {dossier} : rien à publier aujourd'hui.")
    if os.path.exists(marqueur):
        # STORY=seule : republier uniquement la story d'un post déjà en ligne dont la story a échoué.
        if os.environ.get("STORY") == "seule" and "story " not in open(marqueur, encoding="utf-8").read():
            base = (f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/"
                    f"{os.environ.get('BRANCHE', 'main')}/posts/{nom}/")
            publier_story(IG_USER_ID, dossier, base, marqueur)
            return
        print(f"{nom} déjà publié, je ne fais rien.")
        return

    images = slides(dossier)
    if not 2 <= len(images) <= 10:
        sys.exit(f"Un carrousel demande 2 à 10 images, trouvé {len(images)}")
    texte = legende(dossier)
    base = (f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/"
            f"{os.environ.get('BRANCHE', 'main')}/posts/{nom}/")
    print(f"{nom} : {len(images)} images, légende de {len(texte)} caractères")

    if os.environ.get("DRY_RUN") == "1":
        moi = appel("GET", IG_USER_ID, fields="username")
        print(f"API : {base_api()} ; compte : @{moi.get('username')}")
        for i in images:
            print("  ", base + i)
        print("DRY_RUN : rien n'est publié.")
        return

    moi = appel("GET", IG_USER_ID, fields="username")
    uid = IG_USER_ID
    enfants = []
    for img in images:
        c = appel("POST", f"{uid}/media", image_url=base + urllib.parse.quote(img), is_carousel_item="true")
        attendre(c["id"])
        enfants.append(c["id"])
    carrousel = appel("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(enfants), caption=texte)
    attendre(carrousel["id"])
    pub = appel("POST", f"{uid}/media_publish", creation_id=carrousel["id"])
    lien = appel("GET", pub["id"], fields="permalink").get("permalink", "")
    with open(marqueur, "w", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now(ZoneInfo('Europe/Paris')).isoformat()} {pub['id']} {lien}\n")
    print(f"Publié sur @{moi.get('username')} : {lien}")
    publier_story(uid, dossier, base, marqueur)


def publier_story(uid, dossier, base, marqueur):
    """Publie story.jpg (1080x1920) en story. Un échec ici ne remet pas en cause le post déjà publié."""
    if os.environ.get("STORY", "1") == "0":
        return
    if not os.path.exists(os.path.join(dossier, "story.jpg")):
        print("::warning::Pas de story.jpg, story non publiée.")
        return
    # Meta répond parfois « contenu introuvable » juste après un conteneur prêt : jusqu'à 3 essais.
    for essai in range(1, 4):
        try:
            c = appel("POST", f"{uid}/media", media_type="STORIES", image_url=base + "story.jpg")
            attendre(c["id"])
            time.sleep(5)
            st = appel("POST", f"{uid}/media_publish", creation_id=c["id"])
            with open(marqueur, "a", encoding="utf-8") as f:
                f.write(f"story {st['id']}\n")
            print(f"Story publiée : {st['id']}")
            return
        except SystemExit as e:
            print(f"::warning::Story non publiée (essai {essai}/3) : {e}")
            time.sleep(20)


if __name__ == "__main__":
    main()
