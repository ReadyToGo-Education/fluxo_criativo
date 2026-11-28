"""Tira as cores principais da imagem de referência.

Uso: {python} paleta.py referencia.png --pasta PASTA
Mostra as cores e cria estilo.json dentro da PASTA (depois o Claude confere olhando a imagem)."""
import colorsys
import json

from comum import preparar

args = preparar(arquivo=True, uso="paleta.py referencia.png --pasta PASTA")
from PIL import Image

im = Image.open(args[0]).convert("RGB")
im.thumbnail((300, 300))
q = im.quantize(colors=12, method=Image.Quantize.MEDIANCUT)
pal = q.getpalette()
tot = im.width * im.height
cores = []
for c, i in sorted(q.getcolors(), reverse=True):
    r, g, b = pal[i * 3:i * 3 + 3]
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    cores.append({"hex": "#%02X%02X%02X" % (r, g, b), "uso": c / tot, "sat": s, "luz": (r * 299 + g * 587 + b * 114) / 255000})
for c in cores:
    print(c["hex"], f"uso {c['uso']:.0%}", f"sat {c['sat']:.2f}", f"luz {c['luz']:.2f}")
claras = [c for c in cores if c["luz"] > 0.8]
escuras = sorted([c for c in cores if c["luz"] < 0.35], key=lambda c: -c["uso"])
vivas = sorted([c for c in cores if c["sat"] > 0.35 and 0.2 < c["luz"] < 0.85 and c["uso"] > 0.003], key=lambda c: -(c["sat"] * (c["uso"] ** 0.3)))
est = {"fundo": (claras[0]["hex"] if claras else "#FFFFFF"),
       "texto": (escuras[0]["hex"] if escuras else "#111827"),
       "destaque": (vivas[0]["hex"] if vivas else "#2563EB"),
       "destaque2": (vivas[1]["hex"] if len(vivas) > 1 else (vivas[0]["hex"] if vivas else "#F59E0B")),
       "fonte": "Montserrat", "raio": 28}
json.dump(est, open("estilo.json", "w", encoding="utf-8"), indent=1)
print("estilo.json:", est)
