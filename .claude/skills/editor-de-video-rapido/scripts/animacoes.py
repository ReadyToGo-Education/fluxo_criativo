"""Cria as imagens das animações a partir do plano.json e do estilo.json.

Uso: {python} animacoes.py video_cortado.mp4 --pasta PASTA

plano.json (dentro da PASTA) = {"animacoes": [ ... ]}, cada item:
  {"tipo":"lista","ini":12.3,"fim":17.0,"titulo":"3 coisas","itens":[{"icone":"caixa","texto":"Produto","ini":12.8}, ...]}
  {"tipo":"numero","ini":30.1,"fim":33.5,"numero":"R$ 10.000,00","texto":"por mês"}
  {"tipo":"destaque","ini":40.0,"fim":43.0,"icone":"ideia","texto":"Frase curta"}
Gera a pasta animacoes/ (dentro da PASTA) com PNGs transparentes e animacoes/roteiro.json para o montar.py.
Light Copy: os textos dos cartões saem sem ponto de exclamação e sem travessão."""
import html
import json
import os
import subprocess

from comum import preparar
from icones import ICONES

args = preparar(arquivo=True, uso="animacoes.py video_cortado.mp4 --pasta PASTA")
from playwright.sync_api import sync_playwright

video = args[0]
W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", video], capture_output=True, text=True).stdout.strip().split("x"))
vertical = H > W
est = json.load(open("estilo.json", encoding="utf-8")) if os.path.exists("estilo.json") else {}
F, T, D, D2 = est.get("fundo", "#FFFFFF"), est.get("texto", "#111827"), est.get("destaque", "#2563EB"), est.get("destaque2", "#F59E0B")
fonte, raio = est.get("fonte", "Montserrat"), est.get("raio", 28)
plano = json.load(open("plano.json", encoding="utf-8"))["animacoes"]
os.makedirs("animacoes", exist_ok=True)
u = W / 1080 * 1.35  # escala (vídeo no formato Reels, 1080 de largura)


def light(txt):
    """Tira exclamação e travessão e escapa o HTML (regra Light Copy do projeto)."""
    t = str(txt).replace("!", "").replace(" — ", ", ").replace(" – ", ", ").replace("—", ",").replace("–", ",")
    return html.escape(" ".join(t.split()))


def ic(nome, cor, tam):
    p = ICONES.get(nome, ICONES["estrela"])
    return f'<svg width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'


def bola(nome, tam, cor=D):
    return f'<div style="width:{tam}px;height:{tam}px;border-radius:50%;background:linear-gradient(145deg,{cor},{cor}CC);display:flex;align-items:center;justify-content:center;box-shadow:0 {6*u:.0f}px {18*u:.0f}px rgba(0,0,0,.18);flex:none">{ic(nome, "#FFFFFF", tam * 0.5)}</div>'


def card(miolo):
    return (f'<div id="c" style="display:inline-flex;flex-direction:column;gap:{18*u:.0f}px;background:{F};color:{T};border-radius:{raio*u:.0f}px;'
            f'padding:{30*u:.0f}px {38*u:.0f}px;box-shadow:0 {14*u:.0f}px {40*u:.0f}px rgba(0,0,0,.25);font-family:\'{fonte}\',Arial,sans-serif;max-width:{W*0.80:.0f}px">{miolo}</div>')


def pagina(conteudo):
    return (f'<html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family={fonte.replace(" ", "+")}:wght@500;700;800&display=swap" rel="stylesheet">'
            f'<style>body{{margin:0;background:transparent}}</style></head><body><div style="width:{W}px;padding:{40*u:.0f}px;box-sizing:border-box;display:flex;justify-content:center">{conteudo}</div></body></html>')


roteiro = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": W, "height": H})

    def foto(htm, nome):
        pg.set_content(pagina(htm), wait_until="networkidle")
        el = pg.query_selector("#c")
        bx = el.bounding_box()
        pad = 40 * u
        pg.screenshot(path=nome, omit_background=True, clip={"x": max(0, bx["x"] - pad), "y": max(0, bx["y"] - pad), "width": min(W, bx["width"] + 2 * pad), "height": bx["height"] + 2 * pad})

    for k, a in enumerate(plano):
        tit = f'<div style="font-size:{34*u:.0f}px;font-weight:800;color:{D}">{light(a["titulo"])}</div>' if a.get("titulo") else ""
        if a["tipo"] == "lista":
            itens = a["itens"]
            for j in range(len(itens)):
                linhas = "".join(f'<div style="display:flex;align-items:center;gap:{18*u:.0f}px;opacity:{1 if i <= j else 0}">{bola(it.get("icone", "check"), 72*u, D if i % 2 == 0 else D2)}'
                                 f'<div style="font-size:{36*u:.0f}px;font-weight:700">{light(it["texto"])}</div></div>' for i, it in enumerate(itens))
                nome = f"animacoes/{k:02d}_{j}.png"
                foto(card(tit + linhas), nome)
                ini = itens[j].get("ini", a["ini"] + j * 0.6) if j else a["ini"]
                fim = (itens[j + 1].get("ini", a["ini"] + (j + 1) * 0.6) + 0.2) if j + 1 < len(itens) else a["fim"]
                roteiro.append({"img": nome, "ini": ini, "fim": fim, "entra": j == 0, "sai": j + 1 == len(itens)})
        elif a["tipo"] == "numero":
            m = f'<div style="font-size:{86*u:.0f}px;font-weight:800;color:{D};line-height:1;white-space:nowrap">{light(a["numero"])}</div>'
            if a.get("texto"):
                m += f'<div style="font-size:{34*u:.0f}px;font-weight:700">{light(a["texto"])}</div>'
            nome = f"animacoes/{k:02d}.png"
            foto(card(tit + m), nome)
            roteiro.append({"img": nome, "ini": a["ini"], "fim": a["fim"], "entra": True, "sai": True})
        else:
            m = f'<div style="display:flex;align-items:center;gap:{22*u:.0f}px">{bola(a.get("icone", "ideia"), 88*u)}<div style="font-size:{40*u:.0f}px;font-weight:800;max-width:{W*0.6:.0f}px">{light(a["texto"])}</div></div>'
            nome = f"animacoes/{k:02d}.png"
            foto(card(tit + m), nome)
            roteiro.append({"img": nome, "ini": a["ini"], "fim": a["fim"], "entra": True, "sai": True})
        print("ok", k + 1, a["tipo"], flush=True)
    b.close()
json.dump({"W": W, "H": H, "vertical": vertical, "itens": roteiro}, open("animacoes/roteiro.json", "w", encoding="utf-8"), indent=1)
print("ok: animacoes/roteiro.json")
