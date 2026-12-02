"""Tira quadros do vídeo final com a área segura do Reels desenhada, para conferir.

Uso: {python} quadros.py video_final.mp4 --pasta PASTA 12.5 30 41.2  ->  conferencia_12.5.png ... na PASTA

Vermelho = área que a interface do Instagram cobre (270 px em cima, 672 px embaixo, 65 px de cada lado).
Nada importante pode ficar ali."""
import subprocess

from comum import preparar

args = preparar(arquivo=True, uso="quadros.py video_final.mp4 --pasta PASTA 12.5 30 41.2")
v = args[0]
caixa = "drawbox=x=0:y=0:w=1080:h=270:color=red@0.35:t=fill,drawbox=x=0:y=1248:w=1080:h=672:color=red@0.35:t=fill,drawbox=x=0:y=0:w=65:h=1920:color=red@0.35:t=fill,drawbox=x=1015:y=0:w=65:h=1920:color=red@0.35:t=fill"
for s in args[1:]:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", s, "-i", v, "-frames:v", "1", "-vf", caixa + ",scale=540:960", f"conferencia_{s}.png"], check=True)
    print("ok", f"conferencia_{s}.png")
