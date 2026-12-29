"""Corrige palavras da transcrição (nomes, números, termos) sem mexer no tempo delas.

Uso: python corrigir.py pasta "4=late" "45-46=adestradora" "103-106=R$ 197"
Cada item troca uma palavra (i=texto) ou junta uma faixa (i-j=texto: o texto fica na primeira, as outras somem da legenda
mas continuam no vídeo). Grava pasta/palavras.json e refaz pasta/transcricao.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar

pasta, trocas = sys.argv[1], sys.argv[2:]
pal = ler(os.path.join(pasta, 'palavras.json'))
for t in trocas:
    faixa, _, texto = t.partition('=')
    i, _, j = faixa.partition('-')
    i, j = int(i), int(j or i)
    pal[i]['w'] = texto
    if j > i:
        pal[i]['e'] = pal[j]['e']
        for k in range(i + 1, j + 1):
            pal[k]['w'] = ''
gravar(os.path.join(pasta, 'palavras.json'), pal)
with open(os.path.join(pasta, 'transcricao.txt'), 'w', encoding='utf-8') as f:
    atual = []
    for k, p in enumerate(pal):
        if atual and (p['s'] - pal[k - 1]['e'] > 0.6 or len(atual) >= 14):
            f.write(f"[{atual[0]['i']}-{atual[-1]['i']}] {int(atual[0]['s']//60)}:{atual[0]['s']%60:05.2f}  "
                    + ' '.join(x['w'] for x in atual if x['w']) + '\n'); atual = []
        atual.append(p)
    if atual:
        f.write(f"[{atual[0]['i']}-{atual[-1]['i']}] {int(atual[0]['s']//60)}:{atual[0]['s']%60:05.2f}  "
                + ' '.join(x['w'] for x in atual if x['w']) + '\n')
print(f'{len(trocas)} correções')
