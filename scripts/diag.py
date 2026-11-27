import json, os, urllib.request, urllib.parse, urllib.error
t = os.environ["IG_TOKEN"].strip()
print("longueur token", len(t), "préfixe", t[:3])
def get(host, path, **p):
    p["access_token"] = t
    u = f"https://{host}/v21.0/{path}?" + urllib.parse.urlencode(p)
    try:
        with urllib.request.urlopen(u, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
for host, path, f in [
    ("graph.instagram.com", "me", "user_id,username,account_type"),
    ("graph.facebook.com", "me", "id,name"),
    ("graph.facebook.com", "me/accounts", "name,instagram_business_account"),
    ("graph.facebook.com", "17841477622054718", "username"),
    ("graph.instagram.com", "17841477622054718", "username"),
]:
    print(host, path, get(host, path, fields=f))
