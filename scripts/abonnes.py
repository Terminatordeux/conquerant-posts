#!/usr/bin/env python3
"""Relève le nombre d'abonnés de @conquerant.mindset et l'ajoute à resultats/abonnes.csv."""
import csv, datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

IG_USER_ID = "17841477622054718"
t = os.environ["IG_TOKEN"].strip()
base = "https://graph.instagram.com/v21.0" if t.startswith("IG") else "https://graph.facebook.com/v21.0"
u = f"{base}/{IG_USER_ID}?" + urllib.parse.urlencode(
    {"fields": "username,followers_count,follows_count,media_count", "access_token": t})
try:
    with urllib.request.urlopen(u, timeout=30) as r:
        d = json.load(r)
except urllib.error.HTTPError as e:
    sys.exit(f"Erreur API {e.code} : {e.read().decode()[:300]}")
racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
chemin = os.path.join(racine, "resultats", "abonnes.csv")
os.makedirs(os.path.dirname(chemin), exist_ok=True)
neuf = not os.path.exists(chemin)
maintenant = dt.datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d %H:%M")
with open(chemin, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if neuf:
        w.writerow(["date_paris", "abonnes", "abonnements", "publications"])
    w.writerow([maintenant, d.get("followers_count"), d.get("follows_count"), d.get("media_count")])
print(maintenant, d)
