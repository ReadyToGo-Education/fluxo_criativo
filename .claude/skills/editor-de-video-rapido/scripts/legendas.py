"""Cria as legendas do vídeo cortado, no estilo Reels (poucas palavras por vez, palavra falada em destaque).

Uso: {python} legendas.py --pasta PASTA

Lê, dentro da PASTA, transcricao_cortada.json e correcoes.json (opcional), que o Claude escreve
depois de revisar o texto:
  {"trocar": [{"de": 15, "ate": 16, "texto": "Hotmart"}, ...]}
  "de" e "ate" são os números das palavras em palavras_cortadas.txt (o trecho inteiro vira o novo texto).
Gera na PASTA legendas.ass (para queimar no vídeo), legenda.srt (para subir no Instagram, se quiser)
e legendas_final.txt (para revisar se tudo faz sentido).
Light Copy: a legenda sai sem ponto de exclamação e sem travessão.
Área segura do Reels: a base da legenda fica a 690 px do fundo (acima dos 672 px que a interface cobre)."""
import json
import os
import re

from comum import preparar

preparar(uso="legendas.py --pasta PASTA")
t = json.load(open("transcricao_cortada.json", encoding="utf-8"))
ws = [dict(w) for w in t["palavras"]]
if os.path.exists("correcoes.json"):
    trocas = sorted(json.load(open("correcoes.json", encoding="utf-8")).get("trocar", []), key=lambda x: -x["de"])
    for tr in trocas:
        a, b = tr["de"], tr.get("ate", tr["de"])
        novas = tr["texto"].split()
        ini, fim = ws[a]["ini"], ws[b]["fim"]
        passo = (fim - ini) / max(1, len(novas))
        ws[a:b + 1] = [{"w": p, "ini": round(ini + i * passo, 2), "fim": round(ini + (i + 1) * passo, 2)} for i, p in enumerate(novas)] if novas else []
est = json.load(open("estilo.json", encoding="utf-8")) if os.path.exists("estilo.json") else {}


def ass_cor(h):
    h = h.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&"


dest = ass_cor(est.get("destaque_legenda", "#FFD400"))
fonte = est.get("fonte_legenda", "Arial Black")


def light(p):
    """Tira exclamação e travessão (regra Light Copy do projeto)."""
    return p.replace("!", "").replace("—", "").replace("–", "")


def limpa(p):
    return re.sub(r"[.,;:]+$", "", light(p))


# tira palavras que ficaram vazias (um travessão solto, por exemplo)
ws = [w for w in ws if limpa(w["w"]).strip()]
# blocos de até 4 palavras / 20 letras, quebrando em pausas e pontuação
blocos, atual = [], []
for i, w in enumerate(ws):
    if atual:
        txt = " ".join(limpa(x["w"]) for x in atual + [w])
        pausa = w["ini"] - atual[-1]["fim"] > 0.35
        fim_frase = atual[-1]["w"].endswith((".", "?", "!", ","))
        if pausa or fim_frase or len(atual) >= 4 or len(txt) > 20:
            blocos.append(atual)
            atual = []
    atual.append(w)
if atual:
    blocos.append(atual)


def ts(x):
    h = int(x // 3600)
    m = int(x % 3600 // 60)
    s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def srt(x):
    h = int(x // 3600)
    m = int(x % 3600 // 60)
    s = int(x % 60)
    ms = int(round((x - int(x)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{min(ms, 999):03d}"


cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,{fonte},72,&H00FFFFFF&,&H00FFFFFF&,&H00101010&,&H80000000&,-1,0,0,0,100,100,0,0,1,6,2,2,90,90,690,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev, srt_l, final = [], [], []
for k, bl in enumerate(blocos):
    fim_bloco = bl[-1]["fim"] + 0.15
    if k + 1 < len(blocos):
        fim_bloco = min(fim_bloco, blocos[k + 1][0]["ini"])
    palavras = [limpa(w["w"]).replace("{", "").replace("}", "") for w in bl]
    for j, w in enumerate(bl):
        a = w["ini"] if j else bl[0]["ini"]
        b = bl[j + 1]["ini"] if j + 1 < len(bl) else fim_bloco
        if b <= a:
            continue
        txt = " ".join(("{\\c" + dest + "}" + p + "{\\c&H00FFFFFF&}") if i == j else p for i, p in enumerate(palavras))
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Leg,,0,0,0,,{txt}")
    srt_l.append(f"{k + 1}\n{srt(bl[0]['ini'])} --> {srt(fim_bloco)}\n{' '.join(palavras)}\n")
    final.append(f"{bl[0]['ini']:6.2f}  {' '.join(palavras)}")
open("legendas.ass", "w", encoding="utf-8").write(cab + "\n".join(ev) + "\n")
open("legenda.srt", "w", encoding="utf-8").write("\n".join(srt_l))
open("legendas_final.txt", "w", encoding="utf-8").write("\n".join(final) + "\n")
print(f"ok: {len(blocos)} legendas  (revise legendas_final.txt)")
