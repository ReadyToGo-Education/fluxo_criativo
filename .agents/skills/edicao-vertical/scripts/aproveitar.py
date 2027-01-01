"""Traz para o estilo animado o que o /video-editar já fez: a transcrição e os cortes. Nada é transcrito de novo.

Uso: python aproveitar.py TEMP_AUTO --saida pasta
TEMP_AUTO é a pasta temp_auto_{nome} do scripts/video-edicao-automatica.py (subcomando preparar).
Gera na pasta:
  palavras.json     [{"i": 0, "w": "Se", "s": 0.12, "e": 0.30}, ...]
  transcricao.txt   as palavras numeradas; as que saíram nos cortes vêm marcadas com "sai"
  automatico.json   o vídeo original e os trechos que ficam (o cortar.py usa)
  video.json        o formato de saída, sempre em pé
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar, tem_imagem


def junta(palavras):
    """Do formato do transcritor para o desta skill. "75" "%" e "R$" "397" são uma palavra só na tela."""
    pal = []
    for p in palavras:
        t, ant = p['texto'].strip(), pal[-1]['w'] if pal else ''
        if ant and t and (t[0] == '%' or t[0] == '$' and ant in ('R', 'US') or ant in ('R$', 'US$')):
            pal[-1].update(w=ant + ('' if t[0] in '%$' else ' ') + t, e=round(p['fim'], 3))
        elif t:
            pal.append({'i': len(pal), 'w': t, 's': round(p['ini'], 3), 'e': round(p['fim'], 3)})
    return pal


def escreve(pasta, pal, fora=()):
    """transcricao.txt: uma linha a cada pausa maior, com os números das palavras."""
    linhas, atual = [], []
    for k, p in enumerate(pal):
        if atual and (p['s'] - pal[k - 1]['e'] > .6 or len(atual) >= 14 or (p['i'] in fora) != (atual[-1]['i'] in fora)):
            linhas.append(atual); atual = []
        atual.append(p)
    if atual: linhas.append(atual)
    with open(os.path.join(pasta, 'transcricao.txt'), 'w', encoding='utf-8') as f:
        for l in linhas:
            f.write(f"[{l[0]['i']}-{l[-1]['i']}] {int(l[0]['s'] // 60)}:{l[0]['s'] % 60:05.2f}  {'(sai) ' if l[0]['i'] in fora else ''}" + ' '.join(p['w'] for p in l if p['w']) + '\n')


def fora_dos(pal, trechos):
    """As palavras que os cortes tiraram: as que têm o meio fora de todos os trechos que ficam."""
    return {p['i'] for p in pal if not any(a <= (p['s'] + p['e']) / 2 <= b for a, b in trechos)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('auto'); ap.add_argument('--saida', required=True)
    a = ap.parse_args()
    arqs = [os.path.join(a.auto, n) for n in ('plano.json', 'palavras.json')]
    if not all(map(os.path.exists, arqs)):
        sys.exit('Não achei a análise do vídeo nessa pasta. Rode antes: python scripts/video-edicao-automatica.py preparar --video VIDEO --pasta PASTA --legenda --erros --silencios')
    plano, pal = ler(arqs[0]), junta(ler(arqs[1])['palavras'])
    if not pal:
        sys.exit('Nenhuma fala foi reconhecida nesse vídeo (microfone mudo, ou só música). O estilo animado acompanha a fala: confira o som e mande outro arquivo.')
    os.makedirs(a.saida, exist_ok=True)
    trechos, fora = plano['manter'], fora_dos(pal, plano['manter'])
    gravar(os.path.join(a.saida, 'palavras.json'), pal)
    gravar(os.path.join(a.saida, 'automatico.json'), {'video': plano['video'], 'manter': trechos})
    audio = not tem_imagem(plano['video'])
    gravar(os.path.join(a.saida, 'video.json'), {'formato': 'vertical', **({'so_audio': True} if audio else {'largura': plano['largura'], 'altura': plano['altura']})})
    escreve(a.saida, pal, fora)
    print(f"{len(pal)} palavras, {len(fora)} já tiradas nos cortes. De {plano['duracao']:.0f} s para {sum(y - x for x, y in trechos):.0f} s.")
    if audio: print('O arquivo é só áudio: o vídeo sai no estilo Sem rosto.')
    elif plano['largura'] > plano['altura']: print('A gravação é deitada: o vídeo sai em pé. Passe ao cortar.py onde está o rosto (--foco x,y).')
