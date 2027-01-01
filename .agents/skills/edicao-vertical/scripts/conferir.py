"""Confere os cortes: transcreve o vídeo cortado de novo e compara com as palavras que deviam ter ficado.

Uso: python conferir.py pasta
Precisa de pasta/cortado.mp4 (gerado por montar.py). Mostra palavra comida no corte, sobra de trecho removido
e repetição que a primeira transcrição juntou (gagueira, "a gente tem, a gente tem"). Grava pasta/conferencia.json.
A transcrição é a mesma do /video-editar (whisper.cpp).
"""
import difflib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar, mmss
from aproveitar import junta

P = sys.argv[1]
destino = os.path.join(P, 'conferencia')
AUTO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4, 'scripts', 'video-edicao-automatica.py'))
r = subprocess.run([sys.executable, '-B', AUTO, 'preparar', '--video', os.path.join(P, 'cortado.mp4'), '--pasta', destino, '--legenda'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONUTF8': '1'})
if r.returncode != 0:
    sys.exit(r.stderr[-800:])

n = lambda w: re.sub(r'[^\wà-ú ]', '', re.sub(r'r\$|%', ' ', w.lower())).split()      # "R$ 397" e "75%" contam só o número: o transcritor escreve de vários jeitos
moeda = lambda ws: [x for k, x in enumerate(ws) if not (x[0] in ('reais', 'real') and k and ws[k - 1][0].isdigit())]
# "75%" de um lado e "setenta e cinco por cento" do outro é o mesmo som
EXTENSO = re.compile(r'(um|uma|dois|duas|tr[eê]s|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|quatorze|catorze|quinze|dez[ae]\w+|dezoito|\w+(enta|centos|centas)|vinte|trinta'
                     r'|cem|cento|duzent[oa]s|trezent[oa]s|quinhent[oa]s|mil|milh(ão|ões)|e|por|reais|real)')
numero = lambda a, b: any(x[0].isdigit() for x in a) and all(x[0].isdigit() or EXTENSO.fullmatch(x) for x in a + b)
seg = ler(os.path.join(P, 'segmentos.json'))
fora = set(seg['removidas'])
orig = moeda([(w, p) for p in ler(os.path.join(P, 'palavras.json')) if p['i'] not in fora and p['w'] for w in n(p['w'])])
esperado = [w for w, _ in orig]
# palavra na borda de um trecho mantido (primeira ou última do trecho) é onde um corte pode comer som
borda = {x['de'] for x in seg['segmentos']} | {x['ate'] for x in seg['segmentos']}
ouvidas = moeda([(w, p) for p in junta(ler(os.path.join(destino, 'palavras.json'))['palavras']) for w in n(p['w'])])
novo, ouvidas = [w for w, _ in ouvidas], [p for _, p in ouvidas]
sm = difflib.SequenceMatcher(None, esperado, novo, autojunk=False)
achados = []
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if numero(esperado[a1:a2], novo[b1:b2]) or numero(novo[b1:b2], esperado[a1:a2]): continue
    # só interessa o que o vídeo tem a mais (sobra ou repetição) ou a menos (palavra comida); troca de grafia é ruído
    if op == 'insert' or (op == 'replace' and (b2 - b1) - (a2 - a1) >= 2):
        extra = novo[b1:b2]
        achados.append({'tipo': 'sobra no vídeo', 'em': mmss(ouvidas[b1]['s']),
                        'ouvido': ' '.join(novo[max(0, b1 - 3):b2 + 3]), 'extra': ' '.join(extra), '_t': ouvidas[b1]['s']})
    elif (op == 'delete' or (op == 'replace' and (a2 - a1) - (b2 - b1) >= 2)) and any(p['i'] in borda for _, p in orig[a1:a2]):
        achados.append({'tipo': 'faltando no vídeo', 'em': mmss(ouvidas[min(b1, len(ouvidas) - 1)]['s']),
                        'esperado': ' '.join(esperado[max(0, a1 - 3):a2 + 3]),
                        'esperado_n': ' '.join(esperado[a1:a2]), '_t': ouvidas[min(b1, len(ouvidas) - 1)]['s']})
# o transcritor varia uma palavra aqui e ali; só vale olhar o que encosta num corte ou é repetição longa
cortes = [x['saida'] for x in seg['segmentos'][1:]]
def relevante(a):
    t = a['_t']
    perto = any(abs(t - c) < 0.8 for c in cortes)
    longo = len(a.get('extra', a.get('esperado_n', '')).split()) >= 3
    a['onde'] = 'no corte' if perto else 'repetição ou trecho a mais'
    return perto or longo
achados = [a for a in achados if relevante(a)]
for a in achados:
    a.pop('_t', None); a.pop('esperado_n', None)
gravar(os.path.join(P, 'conferencia.json'), {'semelhanca': round(sm.ratio(), 3), 'achados': achados})
print(f'Semelhança {sm.ratio():.0%} entre o que devia ficar e o que se ouve. {len(achados)} pontos para olhar:')
for a in achados:
    print(f"  {a['em']}  {a['tipo']} ({a['onde']}): " + (f"\"{a['ouvido']}\" (a mais: {a['extra']})" if 'ouvido' in a else f"\"{a['esperado']}\""))
