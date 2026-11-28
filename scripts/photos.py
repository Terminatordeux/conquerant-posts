#!/usr/bin/env python3
"""Télécharge des photos candidates libres de droits (CC0 ou domaine public) depuis Openverse.

Lit medias/recherches.txt : une ligne par recherche, au format « nom-court | mots-clés en anglais [| sources Openverse, ex. stocksnap] ».
Pour chaque nom sans dossier medias/candidats/<nom>/, télécharge jusqu'à 6 photos (verticales de préférence)
et écrit credits.json (source, auteur, licence). Aucune attribution n'est exigée pour CC0 / PDM,
mais on garde la trace.
"""
import json, os, shutil, sys, time, urllib.parse, urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "conquerant-posts/1.0 (github actions)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def chercher(q, ratio, source=None):
    p = {"q": q, "license": "cc0,pdm", "page_size": "20", "mature": "false", "extension": "jpg"}
    if ratio:
        p["aspect_ratio"] = ratio
    if source:
        p["source"] = source
    return json.loads(get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(p)))["results"]


def main():
    lignes = open(os.path.join(RACINE, "medias", "recherches.txt"), encoding="utf-8").read().splitlines()
    for l in lignes:
        if "|" not in l or l.strip().startswith("#"):
            continue
        champs = [x.strip() for x in l.split("|")]
        nom, q = champs[0], champs[1]
        source = champs[2] if len(champs) > 2 else None
        dossier = os.path.join(RACINE, "medias", "candidats", nom)
        if os.path.isdir(dossier):
            continue
        time.sleep(3)  # Openverse limite le nombre de requêtes
        try:
            res = [r for r in chercher(q, "tall", source) if (r.get("width") or 0) >= 900]
            if len(res) < 6:
                time.sleep(3)
                res += [r for r in chercher(q, None, source) if (r.get("height") or 0) >= 1000 and r not in res]
        except Exception as e:
            print(f"{nom} : recherche impossible ({e}), on réessaiera au prochain lancement")
            continue
        os.makedirs(dossier)
        credits, n = [], 0
        for r in res:
            if n >= 6:
                break
            try:
                data = get(r["url"])
            except Exception as e:
                print("échec", r["url"], e)
                continue
            if len(data) < 50_000:
                continue
            n += 1
            open(os.path.join(dossier, f"{n}.jpg"), "wb").write(data)
            credits.append({"fichier": f"{n}.jpg", "titre": r.get("title"), "auteur": r.get("creator"),
                            "licence": r.get("license"), "source": r.get("foreign_landing_url")})
        json.dump(credits, open(os.path.join(dossier, "credits.json"), "w"), ensure_ascii=False, indent=1)
        print(f"{nom} : {n} photos")


if __name__ == "__main__":
    main()
