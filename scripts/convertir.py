"""Prépare les images des dossiers posts/ pour l'API Instagram (qui n'accepte que le JPEG).

- slides *slideK.png -> .jpg
- story.png -> story.jpg ; si aucune story n'est fournie, story.jpg est fabriquée à partir de la slide 1
  (centrée sur fond noir 1080x1920).
"""
import glob
import os
import re
from PIL import Image

for p in glob.glob("posts/*/*slide*.png") + glob.glob("posts/*/story.png"):
    Image.open(p).convert("RGB").save(p[:-4] + ".jpg", "JPEG", quality=95)
    os.remove(p)
    print("converti :", p)

for dossier in sorted(glob.glob("posts/*/")):
    story = os.path.join(dossier, "story.jpg")
    if os.path.exists(story) or os.path.exists(os.path.join(dossier, "publie.txt")):
        continue
    slides = [f for f in os.listdir(dossier) if re.search(r"slide-?1\.jpe?g$", f, re.I)]
    if not slides:
        continue
    img = Image.open(os.path.join(dossier, slides[0])).convert("RGB")
    img.thumbnail((1080, 1920))
    fond = Image.new("RGB", (1080, 1920), (11, 11, 11))
    fond.paste(img, ((1080 - img.width) // 2, (1920 - img.height) // 2))
    fond.save(story, "JPEG", quality=95)
    print("story fabriquée :", story)
