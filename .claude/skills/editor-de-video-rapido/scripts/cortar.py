"""Corta o vídeo.

Uso: {python} cortar.py VIDEO --pasta PASTA [--silencio 0.5]

Lê, dentro da PASTA, transcricao.json e cortes.json (opcional): {"remover": [[inicio, fim], ...]}
em segundos, com os erros que o Claude escolheu.
Também tira automaticamente os silêncios maiores que --silencio entre palavras (deixa uma folga natural).
Gera na PASTA video_cortado.mp4 já no formato Reels (1080x1920, 9:16, 30 fps, som nivelado)
e transcricao_cortada.json / transcricao_cortada.txt / palavras_cortadas.txt
(tempos já ajustados ao vídeo cortado)."""
import json
import os
import subprocess
import sys

from comum import preparar

args = preparar(arquivo=True, uso="cortar.py VIDEO --pasta PASTA [--silencio 0.5]")
video = args[0]
sil = float(args[args.index("--silencio") + 1]) if "--silencio" in args else 0.5
FOLGA = 0.12
t = json.load(open("transcricao.json", encoding="utf-8"))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip())
rem = json.load(open("cortes.json", encoding="utf-8")).get("remover", []) if os.path.exists("cortes.json") else []


def removida(w):
    meio = (w["ini"] + w["fim"]) / 2
    return any(a <= meio <= b for a, b in rem)


ws = [w for w in t["palavras"] if not removida(w)]
if not ws:
    sys.exit("nenhuma palavra sobrou: confira o cortes.json")
# blocos contínuos de fala
blocos = []
ini, fim = max(0, ws[0]["ini"] - FOLGA), ws[0]["fim"]
for a, b in zip(ws, ws[1:]):
    pulou = any(a["fim"] <= x <= b["ini"] or a["fim"] <= y <= b["ini"] for x, y in rem)
    if b["ini"] - a["fim"] > sil or pulou:
        blocos.append([ini, min(fim + FOLGA, dur)])
        ini = max(0, b["ini"] - FOLGA)
    fim = b["fim"]
blocos.append([ini, min(fim + FOLGA, dur)])
# junta blocos que se encostam
juntos = [blocos[0]]
for a, b in blocos[1:]:
    if a <= juntos[-1][1]:
        juntos[-1][1] = max(juntos[-1][1], b)
    else:
        juntos.append([a, b])
blocos = juntos
linhas, n = [], len(blocos)
for i, (a, b) in enumerate(blocos):
    linhas.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.02):.3f}:d=0.02[a{i}];")
linhas.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac];")
# formato Reels: preenche 1080x1920 cortando o excesso pelo centro, 30 fps, som nivelado para redes sociais
linhas.append("[vc]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[v];[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
open("filtro_corte.txt", "w", encoding="utf-8").write("\n".join(linhas))
cmd = ["ffmpeg", "-y", "-v", "error", "-stats", "-i", video, "-filter_complex_script", "filtro_corte.txt", "-map", "[v]", "-map", "[a]",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "video_cortado.mp4"]
i = cmd.index("-filter_complex_script")
cmd_novo = cmd[:i] + ["-/filter_complex"] + cmd[i + 1:]
if subprocess.run(cmd_novo, stderr=subprocess.DEVNULL).returncode != 0:  # ffmpeg antigo
    subprocess.run(cmd, check=True)


# novos tempos
def novo(x):
    acc = 0
    for a, b in blocos:
        if x < a:
            return acc
        if x <= b:
            return acc + x - a
        acc += b - a
    return acc


nws = [{"w": w["w"], "ini": round(novo(w["ini"]), 2), "fim": round(novo(w["fim"]), 2)} for w in ws]
total = sum(b - a for a, b in blocos)
json.dump({"palavras": nws, "duracao": round(total, 2)}, open("transcricao_cortada.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open("palavras_cortadas.txt", "w", encoding="utf-8") as f:
    for i, w in enumerate(nws):
        f.write(f"{i}\t{w['ini']:.2f}\t{w['w']}\n")
with open("transcricao_cortada.txt", "w", encoding="utf-8") as f:
    linha, ini0 = [], None
    for w in nws:
        if ini0 is None:
            ini0 = w["ini"]
        linha.append(w["w"])
        if w["w"].endswith((".", "?", "!")) or len(linha) > 14:
            f.write(f"{ini0:.2f}-{w['fim']:.2f}  {' '.join(linha)}\n")
            linha, ini0 = [], None
    if linha:
        f.write(f"{ini0:.2f}-{nws[-1]['fim']:.2f}  {' '.join(linha)}\n")
print(f"ok: video_cortado.mp4  ({dur:.1f}s -> {total:.1f}s, {n} trechos)")
