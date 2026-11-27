"""Fabrique reel.mp4 (1080x1920, musique intégrée) à partir des slides d'un dossier de post.

Usage : python scripts/faire_reel.py posts/post-02 [secondes_par_slide]
Musique : posts/post-NN/musique.mp3 si présent, sinon une piste de musique/ choisie selon le dossier.
"""
import glob
import os
import re
import subprocess
import sys
import zlib

dossier = sys.argv[1]
duree = float(sys.argv[2]) if len(sys.argv) > 2 else 3.5
racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

slides = [f for f in os.listdir(dossier) if re.search(r"slide-?\d+\.(png|jpe?g)$", f, re.I)]
slides.sort(key=lambda f: int(re.search(r"slide-?(\d+)", f, re.I).group(1)))
if not slides:
    sys.exit(f"Aucune slide dans {dossier}")

musique = os.path.join(dossier, "musique.mp3")
if not os.path.exists(musique):
    pistes = sorted(glob.glob(os.path.join(racine, "musique", "*.mp3")))
    musique = pistes[zlib.crc32(os.path.basename(dossier).encode()) % len(pistes)]

total = duree * len(slides)
cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for s in slides:
    cmd += ["-loop", "1", "-t", str(duree), "-framerate", "30", "-i", os.path.join(dossier, s)]
cmd += ["-stream_loop", "-1", "-i", musique]
filtres = []
for i in range(len(slides)):
    # slide 1080x1350 centrée sur fond noir 1080x1920, léger zoom progressif pour donner du mouvement
    filtres.append(
        f"[{i}:v]scale=1080:1350:force_original_aspect_ratio=decrease,"
        f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x0B0B0B,setsar=1,"
        f"scale=w='1080*(1+0.03*t/{duree})':h=-2:eval=frame,crop=1080:1920,fps=30,"
        f"fade=t=in:st=0:d=0.25,fade=t=out:st={duree-0.25}:d=0.25[v{i}]"
    )
filtres.append("".join(f"[v{i}]" for i in range(len(slides))) + f"concat=n={len(slides)}:v=1:a=0,format=yuv420p[v]")
filtres.append(f"[{len(slides)}:a]atrim=0:{total},afade=t=in:d=1,afade=t=out:st={total-1.5}:d=1.5[a]")
cmd += ["-filter_complex", ";".join(filtres), "-map", "[v]", "-map", f"{len(slides)}:a" if False else "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-r", "30",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart",
        "-t", str(total), os.path.join(dossier, "reel.mp4")]
subprocess.run(cmd, check=True)
print(f"reel.mp4 : {len(slides)} slides, {total:.1f} s, musique {os.path.basename(musique)}")
