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
    # Créneaux (heure de Paris) : avant 10 h -> matin-NN ; 10 h-15 h -> midi-NN ; 15 h-19 h -> post-NN ; après -> soir-NN
    h = maintenant.hour
    creneau = os.environ.get("CRENEAU") or ("matin" if h < 10 else "midi" if h < 15 else "post" if h < 19 else "soir")
    nom = os.environ.get("POST_DIR") or f"{creneau}-{num:02d}"
    dossier = os.path.join(RACINE, "posts", nom)
    marqueur = os.path.join(dossier, "publie.txt")
    if not os.path.isdir(dossier):
        sys.exit(f"Pas de dossier {dossier} : rien à publier aujourd'hui.")
    if os.path.exists(marqueur):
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
    try:
        c = appel("POST", f"{uid}/media", media_type="STORIES", image_url=base + "story.jpg")
        attendre(c["id"])
        st = appel("POST", f"{uid}/media_publish", creation_id=c["id"])
        with open(marqueur, "a", encoding="utf-8") as f:
            f.write(f"story {st['id']}\n")
        print(f"Story publiée : {st['id']}")
    except SystemExit as e:
        print(f"::warning::Story non publiée : {e}")


if __name__ == "__main__":
    main()
