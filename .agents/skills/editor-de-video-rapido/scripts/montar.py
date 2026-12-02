"""Monta o vídeo final no formato Reels: animações + legendas, tudo dentro da área segura.

Uso: {python} montar.py video_cortado.mp4 --pasta PASTA [--sem-legenda]  ->  video_final.mp4 na PASTA

Área segura do Reels (1080x1920): livre 270 px em cima (cerca de 14%), 672 px embaixo (cerca de 35%)
e 65 px dos lados (6%). As animações ficam na faixa de baixo da área segura, logo acima das legendas."""
import json
import os
import subprocess

from comum import preparar

args = preparar(arquivo=True, uso="montar.py video_cortado.mp4 --pasta PASTA [--sem-legenda]")
video = args[0]
r = json.load(open("animacoes/roteiro.json", encoding="utf-8")) if os.path.exists("animacoes/roteiro.json") else {"itens": []}
leg = os.path.exists("legendas.ass") and "--sem-legenda" not in args
if leg:
    filtros = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if " ass " not in filtros:
        print("AVISO: este ffmpeg não queima legendas (falta libass). O vídeo sai sem legenda; use legenda.srt no Instagram.")
        leg = False
CX, BASE, MAXW, MAXH = 540, 1095, 900, 560   # centro, linha de baixo das animações, tamanho máximo
cmd = ["ffmpeg", "-y", "-v", "error", "-stats", "-i", video]
for it in r["itens"]:
    cmd += ["-loop", "1", "-t", f"{it['fim']:.3f}", "-i", it["img"]]
f, base = [], "[0:v]"
for i, it in enumerate(r["itens"], 1):
    a, b = it["ini"], it["fim"]
    fx = f"format=rgba,scale=w='min(iw,{MAXW})':h='min(ih,{MAXH})':force_original_aspect_ratio=decrease"
    fx += f",fade=t=in:st={a:.3f}:d={0.25 if it['entra'] else 0.15}:alpha=1"
    if it["sai"]:
        fx += f",fade=t=out:st={max(a, b - 0.25):.3f}:d=0.25:alpha=1"
    f.append(f"[{i}:v]{fx}[o{i}]")
    sobe = f"+40*max(0\\,1-(t-{a:.3f})/0.3)" if it["entra"] else ""
    f.append(f"{base}[o{i}]overlay=x={CX}-w/2:y={BASE}-h{sobe}:eval=frame:enable='between(t,{a:.3f},{b:.3f})'[b{i}]")
    base = f"[b{i}]"
if leg:
    # caminho relativo de propósito: o script já está dentro da pasta de trabalho
    # (caminho absoluto do Windows, com "C:", quebra a sintaxe do filtro)
    f.append(f"{base}ass=legendas.ass[fim]")
    base = "[fim]"
if not f:
    f.append("[0:v]null[fim]")
    base = "[fim]"
open("filtro_montagem.txt", "w", encoding="utf-8").write(";\n".join(f))
cmd += ["-filter_complex_script", "filtro_montagem.txt", "-map", base, "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-movflags", "+faststart", "video_final.mp4"]
i = cmd.index("-filter_complex_script")
cmd_novo = cmd[:i] + ["-/filter_complex"] + cmd[i + 1:]
if subprocess.run(cmd_novo, stderr=subprocess.DEVNULL).returncode != 0:  # ffmpeg antigo
    subprocess.run(cmd, check=True)
print("ok: video_final.mp4 (1080x1920, formato Reels)")
