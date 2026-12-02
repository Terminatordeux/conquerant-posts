#!/usr/bin/env python3
"""Lecture seule : récupère les stats du compte et de chaque post via l'API, écrit analyse/stats.json."""
import datetime as dt, json, os, urllib.error, urllib.parse, urllib.request

UID = "17841477622054718"
T = os.environ["IG_TOKEN"].strip()
B = "https://graph.instagram.com/v21.0" if T.startswith("IG") else "https://graph.facebook.com/v21.0"

def get(chemin, **p):
    p["access_token"] = T
    try:
        with urllib.request.urlopen(f"{B}/{chemin}?" + urllib.parse.urlencode(p), timeout=40) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"erreur": e.read().decode()[:300]}

out = {"compte": get(UID, fields="username,followers_count,follows_count,media_count")}
now = int(dt.datetime.now(dt.timezone.utc).timestamp())
deb = now - 29 * 86400
out["compte_insights"] = {}
for m in ["reach", "views", "accounts_engaged", "total_interactions", "profile_views", "follows_and_unfollows",
          "likes", "comments", "shares", "saves", "website_clicks", "profile_links_taps"]:
    out["compte_insights"][m] = get(f"{UID}/insights", metric=m, period="day", metric_type="total_value", since=deb, until=now)
out["follower_count_jour"] = get(f"{UID}/insights", metric="follower_count", period="day", since=now - 29 * 86400, until=now)
out["reach_jour"] = get(f"{UID}/insights", metric="reach", period="day", since=deb, until=now)
for bd in ["follow_type", "media_product_type"]:
    out[f"reach_par_{bd}"] = get(f"{UID}/insights", metric="reach", period="day", metric_type="total_value", breakdown=bd, since=deb, until=now)
out["demographie"] = get(f"{UID}/insights", metric="follower_demographics", period="lifetime", metric_type="total_value", breakdown="country,age,gender", timeframe="this_month")

medias, url = [], f"{UID}/media"
r = get(url, fields="id,caption,timestamp,media_type,media_product_type,like_count,comments_count,permalink", limit=100)
medias += r.get("data", [])
if "erreur" in r: out["media_erreur"] = r
for m in medias:
    ins = {}
    for k in ["reach", "views", "saved", "shares", "likes", "comments", "total_interactions", "follows", "profile_visits", "profile_activity"]:
        x = get(f"{m['id']}/insights", metric=k)
        ins[k] = x["data"][0].get("values", [{}])[0].get("value", x["data"][0].get("total_value")) if x.get("data") else None
    m["insights"] = ins
    m["caption"] = (m.get("caption") or "")[:90]
out["medias"] = medias
os.makedirs("analyse", exist_ok=True)
json.dump(out, open("analyse/stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", out["compte"], len(medias), "médias")
