"""Convertit les slides PNG des dossiers posts/ en JPEG (l'API Instagram n'accepte que le JPEG)."""
import glob
import os
from PIL import Image

for p in glob.glob("posts/*/*slide*.png"):
    Image.open(p).convert("RGB").save(p[:-4] + ".jpg", "JPEG", quality=95)
    os.remove(p)
    print("converti :", p)
