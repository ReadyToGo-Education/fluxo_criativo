"""Corrige palavras da transcrição (nomes, números, termos) sem mexer no tempo delas.

Uso: python corrigir.py pasta "4=late" "45-46=adestradora" "103-106=R$ 197"
Cada item troca uma palavra (i=texto) ou junta uma faixa (i-j=texto: o texto fica na primeira, as outras somem da legenda
mas continuam no vídeo). Grava pasta/palavras.json e refaz pasta/transcricao.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar
from aproveitar import escreve, fora_dos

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
auto = os.path.join(pasta, 'automatico.json')
escreve(pasta, pal, fora_dos(pal, ler(auto)['manter']) if os.path.exists(auto) else ())
print(f'{len(trocas)} correções')
