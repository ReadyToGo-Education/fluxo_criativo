"""Decide o que fica do vídeo gravado: corta respiros, pausas e os trechos errados.

Uso: python cortar.py pasta [--remover "12-30,88-95"] [--pausa 0.30] [--zoom 1.15] [--foco 0.5,0.35]
Lê pasta/palavras.json e grava pasta/segmentos.json.
--remover: faixas de índices de palavras que saem (tomada repetida, erro, frase abandonada).
Cada corte vira troca de enquadramento (aberto e fechado), para o corte não parecer pulo.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar, Linha, FPS

ap = argparse.ArgumentParser()
ap.add_argument('pasta'); ap.add_argument('--remover', default=''); ap.add_argument('--pausa', type=float, default=0.30)
ap.add_argument('--zoom', type=float, default=1.15); ap.add_argument('--antes', type=float, default=0.08)
ap.add_argument('--depois', type=float, default=0.12)
ap.add_argument('--foco', default='0.5,0.35', help='onde fica o rosto, de 0 a 1 (x,y): 1,0.35 = rosto à direita, como em gravação de tela com câmera no canto')
a = ap.parse_args()

pal = ler(os.path.join(a.pasta, 'palavras.json'))
fora = set()
for faixa in filter(None, a.remover.replace(' ', '').split(',')):
    i, _, j = faixa.partition('-')
    fora.update(range(int(i), int(j or i) + 1))

fica = [p for p in pal if p['i'] not in fora]
grupos = []
for p in fica:
    ultimo = grupos[-1][-1] if grupos else None
    # novo trecho quando há pausa ou quando há palavras removidas no meio
    if ultimo and p['s'] - ultimo['e'] <= a.pausa and p['i'] == ultimo['i'] + 1:
        grupos[-1].append(p)
    else:
        grupos.append([p])

seg, saida, zoom, ultima_troca, quadros = [], 0.0, 1.0, -99.0, 0
for k, g in enumerate(grupos):
    ini = max(0.0, g[0]['s'] - a.antes)
    fim = g[-1]['e'] + a.depois
    # a margem nunca invade a palavra vizinha na gravação, mesmo quando ela foi removida
    i0, i1 = g[0]['i'], g[-1]['i']
    if i0 > 0:
        ini = max(ini, pal[i0 - 1]['e'] + 0.02)
    if i1 + 1 < len(pal):
        fim = min(fim, pal[i1 + 1]['s'] - 0.02)
    fim = max(fim, g[-1]['e'])
    if seg and ini < seg[-1]['fim']:
        ini = seg[-1]['fim']
    if k + 1 < len(grupos):
        fim = min(fim, grupos[k + 1][0]['s'] - 0.02)
    # cada trecho tem um número inteiro de quadros: sem isso, cada corte atrasa um pouco e, no fim de um vídeo longo,
    # a legenda e os gráficos ficam segundos fora da fala
    n = int((fim - ini) * FPS + 1e-6)
    if ini + n / FPS < g[-1]['e']:
        n += 1
    if n < 2:
        continue
    fim = ini + n / FPS
    # troca o enquadramento no corte, mas não troca de novo em menos de 2 s (evita piscar)
    if seg and saida - ultima_troca >= 2.0:
        zoom = 1.0 if zoom != 1.0 else a.zoom
        ultima_troca = saida
    seg.append({'ini': round(ini, 4), 'fim': round(fim, 4), 'saida': round(saida, 4), 'zoom': zoom,
                'de': g[0]['i'], 'ate': g[-1]['i']})
    quadros += n
    saida = quadros / FPS

fx, fy = (float(v) for v in a.foco.split(','))
gravar(os.path.join(a.pasta, 'segmentos.json'), {'segmentos': seg, 'removidas': sorted(fora), 'foco': [fx, fy]})
# a fala como fica no vídeo cortado, com o tempo de cada pedaço: é por aqui que se escolhe a palavra de entrada e se vê quanto cada cena dura
linha, at, linhas = Linha({'segmentos': seg}, pal), [], []
for p in fica + [None]:
    if at and (p is None or at[-1]['w'][-1:] in tuple('.!?') or len(at) >= 8 or (at[-1]['w'][-1:] == ',' and len(at) >= 4)):
        t0, t1 = linha.saida(at[0]['s']), linha.saida(at[-1]['e'])
        linhas.append(f"[{at[0]['i']}-{at[-1]['i']}] {int(t0 // 60)}:{t0 % 60:04.1f}  {t1 - t0:4.1f} s  " + ' '.join(x['w'] for x in at)); at = []
    if p and p['w']: at.append(p)
with open(os.path.join(a.pasta, 'fala.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(linhas) + '\n')
orig = pal[-1]['e'] - pal[0]['s'] if pal else 0
print(f'{len(seg)} trechos. Fala gravada {orig:.0f} s, depois do corte {saida:.0f} s '
      f'({(1 - saida / orig) * 100 if orig else 0:.0f}% a menos). {len(fora)} palavras removidas.')
