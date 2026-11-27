"""Fabrique reel.mp4 pour le post à publier si le format Reel est demandé.

FORMAT = reel | carrousel | auto (vide = auto). En auto, Reel si le fichier REELS_ACTIFS existe à la racine.
"""
import datetime as dt
import os
import subprocess
import sys
from zoneinfo import ZoneInfo

DEBUT = dt.date(2026, 11, 27)
racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
num = int(os.environ.get("POST_NUM") or (dt.datetime.now(ZoneInfo("Europe/Paris")).date() - DEBUT).days + 1)
nom = os.environ.get("POST_DIR") or f"post-{num:02d}"
dossier = os.path.join(racine, "posts", nom)
fmt = (os.environ.get("FORMAT") or "auto").lower()
veut_reel = fmt == "reel" or (fmt == "auto" and os.path.exists(os.path.join(racine, "REELS_ACTIFS")))

if not os.path.isdir(dossier) or os.path.exists(os.path.join(dossier, "publie.txt")):
    sys.exit(0)
if veut_reel and not os.path.exists(os.path.join(dossier, "reel.mp4")):
    subprocess.run([sys.executable, os.path.join(racine, "scripts", "faire_reel.py"), dossier], check=True)
elif fmt == "carrousel" and os.path.exists(os.path.join(dossier, "reel.mp4")):
    os.remove(os.path.join(dossier, "reel.mp4"))
