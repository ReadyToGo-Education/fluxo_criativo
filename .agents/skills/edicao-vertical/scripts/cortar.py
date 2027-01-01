"""Prepara os cortes do vídeo no estilo animado, a partir dos que o /video-editar já fez.

Uso: python cortar.py pasta [--remover "12-30,88-95"] [--pausa 0.3] [--zoom 1.15] [--foco 0.5,0.35]
Lê pasta/palavras.json e pasta/automatico.json (do aproveitar.py); grava pasta/segmentos.json e pasta/fala.txt.
Sem opções, os cortes são exatamente os do vídeo já editado.
--remover: faixas de números de palavras (transcricao.txt) que saem além do que já saiu.
--pausa: tira também as pausas acima desse tempo, em segundos, que o ritmo escolhido tinha deixado.
Cada corte vira troca de enquadramento (aberto e fechado), para o corte não parecer pulo.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar, Linha, FPS
from aproveitar import fora_dos

ap = argparse.ArgumentParser()
ap.add_argument('pasta'); ap.add_argument('--remover', default=''); ap.add_argument('--pausa', type=float, default=0)
ap.add_argument('--zoom', type=float, default=1.15); ap.add_argument('--antes', type=float, default=0.08)
ap.add_argument('--depois', type=float, default=0.12)
ap.add_argument('--foco', default='0.5,0.35', help='onde fica o rosto na gravação, de 0 a 1 (x,y): 0.5,0.35 = no meio; 0.9,0.35 = no canto direito')
a = ap.parse_args()

pal = ler(os.path.join(a.pasta, 'palavras.json'))
auto = os.path.join(a.pasta, 'automatico.json')
if not os.path.exists(auto): sys.exit('Falta o automatico.json: rode aproveitar.py antes.')
ficam = [tuple(x) for x in ler(auto)['manter']]


def tira(ini, fim):
    """Tira um pedaço (em segundos da gravação) dos trechos que ficam."""
    global ficam
    if fim > ini: ficam = [(x, y) for p, q in ficam for x, y in ((p, min(q, ini)), (max(p, fim), q)) if y > x]


ultima = len(pal) - 1
for faixa in filter(None, a.remover.replace(' ', '').split(',')):
    i, _, j = faixa.partition('-')
    i, j = int(i), min(int(j or i), ultima)
    # fica um respiro curto antes e depois, sem invadir a palavra vizinha
    tira(min(pal[i]['s'], pal[i - 1]['e'] + a.depois) if i else 0, max(pal[j]['e'], pal[j + 1]['s'] - a.antes) if j < ultima else 1e9)
if a.pausa:
    for x, y in zip(pal, pal[1:]):
        if y['s'] - x['e'] > a.pausa: tira(x['e'] + a.depois, y['s'] - a.antes)

seg, saida, zoom, ultima_troca, quadros = [], 0.0, 1.0, -99.0, 0
for ini, fim in ficam:
    # cada trecho tem um número inteiro de quadros: sem isso, cada corte atrasa um pouco e, no fim de um vídeo longo,
    # a legenda e os gráficos ficam segundos fora da fala
    n = int((fim - ini) * FPS + 1e-6)
    if n < 3: continue
    fim = ini + n / FPS
    # troca o enquadramento no corte, mas não troca de novo em menos de 2 s (evita piscar)
    if seg and saida - ultima_troca >= 2.0:
        zoom = 1.0 if zoom != 1.0 else a.zoom
        ultima_troca = saida
    dentro = [p['i'] for p in pal if ini <= (p['s'] + p['e']) / 2 <= fim + 1 / FPS]
    prox = next((p['i'] for p in pal if p['s'] >= ini), len(pal))
    seg.append({'ini': round(ini, 4), 'fim': round(fim, 4), 'saida': round(saida, 4), 'zoom': zoom,
                'de': dentro[0] if dentro else prox, 'ate': dentro[-1] if dentro else prox - 1})       # trecho sem fala: nenhuma palavra
    quadros += n
    saida = quadros / FPS
if not seg: sys.exit('Os cortes tiraram o vídeo inteiro. Confira as faixas de --remover.')
fora = fora_dos(pal, [(s['ini'], s['fim'] + 1 / FPS) for s in seg])
fica = [p for p in pal if p['i'] not in fora]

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
