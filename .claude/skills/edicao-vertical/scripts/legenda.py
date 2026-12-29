"""Gera a legenda (arquivo .ass) no padrão de references/legenda.md, já no tempo do vídeo cortado.

Uso: python legenda.py pasta
Lê pasta/palavras.json, pasta/segmentos.json, pasta/plano.json e pasta/design.json.
Grade, Rabisco e Quadro: grava pasta/legendas.ass, no padrão de uma linha de 2 a 4 palavras, letra grossa branca com contorno
escuro e a palavra falada na cor de destaque, dentro da área segura do celular.
Sem rosto, Colagem e Cenário têm legenda própria, na letra do estilo, desenhada no navegador: grava pasta/legenda/*.png
(uma tira por palavra falada) e pasta/legendas.json (quando cada tira entra e a altura dela).
"""
import glob, html, json, math, os, pathlib, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import (ler, gravar, Linha, formato, estilo, tela, visual, tema, ler_plano, tempo_elemento, foto, recorta, em_paralelo,
                   ASSETS, TELA_CHEIA, palco, LEGENDA_PROPRIA, LEGENDA_Y, FAIXA_LEGENDA)

pasta = sys.argv[1]
pal = ler(os.path.join(pasta, 'palavras.json'))
segs = ler(os.path.join(pasta, 'segmentos.json'))
ds = ler(os.path.join(pasta, 'design.json')) if os.path.exists(os.path.join(pasta, 'design.json')) else {}
linha = Linha(segs, pal)
fora = set(segs.get('removidas', []))
mantidas = {i for s in segs['segmentos'] for i in range(s['de'], s['ate'] + 1)} - fora


def rgb(hexa):
    h = hexa.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def cor_ass(hexa, alfa=0):
    r, g, b = rgb(hexa)
    return f'&H{alfa:02X}{b:02X}{g:02X}{r:02X}'


def clara(hexa):
    r, g, b = (c / 255 for c in rgb(hexa))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.3


VERT = formato(pasta) == 'vertical'
ESTILO = estilo(pasta)
PROPRIA = ESTILO in LEGENDA_PROPRIA
fonte = ds.get('fonteLegenda') or ds.get('fonte') or 'Arial'
tam = int(ds.get('tamanhoLegenda', 76 if VERT else 80))
# a palavra falada vai na cor de destaque; se o destaque da marca é escuro, some no contorno: usa amarelo
real = ds.get('destaqueLegenda') or ds.get('destaque') or '#1fc8b6'
if not clara(real):
    real = '#FFD43B'
TEXTO, REAL = cor_ass(ds.get('textoLegenda', '#ffffff')), cor_ass(real)
CONTORNO, SOMBRA = cor_ass(ds.get('contornoLegenda', '#000000')), cor_ass('#000000', 0x70)
BORDA = max(3, round(tam * 0.065))
FORMA = f'1,{BORDA},{max(2, BORDA // 2)}'   # contorno e sombra
# área segura: deitado, acima da barra do player; em pé, acima da faixa que o Instagram cobre e longe dos botões da direita
LETRAS = {'sem-rosto': 20, 'colagem': 38, 'cenario': 13}.get(ESTILO, 16 if VERT else 22)
MAXIMO = {'sem-rosto': 3, 'colagem': 8, 'cenario': 2}.get(ESTILO, 4)   # palavras por legenda
PX, PY, ML, MV = (1080, 1920, 150, 560) if VERT else (1920, 1080, 160, 110)

# palavra curta de ligação não fecha legenda: passa para a próxima ("de", "que", "com"...)
LIGA = {'de', 'da', 'do', 'das', 'dos', 'a', 'o', 'as', 'os', 'e', 'é', 'ou', 'que', 'com', 'para', 'pra', 'em', 'no', 'na',
        'nos', 'nas', 'um', 'uma', 'por', 'pelo', 'pela', 'se', 'ao', 'à', 'mas', 'sem', 'meu', 'minha', 'seu', 'sua',
        'não', 'mais', 'muito', 'tão'}


def ate_a_proxima(ini, fim, prox):
    """A frase fica no mínimo 0,4 s e, se a próxima vem logo, espera por ela: um vão de dois quadros pisca."""
    fim = max(fim, ini + 0.4)
    return prox if prox - fim < 0.3 else fim


# número e unidade ficam juntos ("R$ 197", "7 dias", "30 %")
UNIDADE = {'%', 'dias', 'dia', 'mil', 'milhão', 'milhões', 'reais', 'real', 'horas', 'hora', 'minutos', 'anos', 'ano',
           'meses', 'mês', 'semanas', 'vezes', 'x', 'kg', 'clientes', 'pessoas', 'alunos'}


def limpa(w):
    return re.sub(r'[^\wà-úÀ-Ú$%]', '', w.lower())


def numero(w):
    return bool(re.match(r'^[+\-]?(R\$\s?)?\d', w))


def junta(atual, p):
    """True quando a próxima palavra não pode começar legenda nova."""
    ult = atual[-1][0]['w']
    return ult in ('R$', 'US$') or (numero(ult) and limpa(p['w']) in UNIDADE)


# palavras que o corrigir.py juntou na anterior ficam vazias: não contam como buraco na fala
vazias = {p['i'] for p in pal if not p['w']}


def seguida(a, b):
    return all(k in vazias and k in mantidas for k in range(a + 1, b))


# na Colagem cada cena tem a legenda num lugar: a frase quebra junto com a troca de cena
VIRADAS = sorted({round(tempo_elemento(e, linha)[0], 3) for e in ler_plano(pasta)['elementos'] if e['tipo'] in ('colagem', 'rosto', 'broll', 'cenario')} | {round(tempo_elemento(e, linha)[1], 3) for e in ler_plano(pasta)['elementos'] if e['tipo'] == 'cenario'}) if ESTILO in ('colagem', 'cenario') else []
grupos, atual = [], []
for p in pal:
    if p['i'] not in mantidas or not p['w']:
        continue
    t = linha.saida(p['s'])
    if atual:
        txt = ' '.join(x['w'] for x, _ in atual)
        firme = atual[-1][0]['w'][-1] in ('.!?;:' if ESTILO == 'colagem' else '.,!?;:') or t - atual[0][1] > (3.6 if ESTILO == 'colagem' else 2.5) or not seguida(atual[-1][0]['i'], p['i']) or any(atual[-1][1] + .02 < v <= t + .02 for v in VIRADAS)
        cheio = len(atual) >= MAXIMO or len(txt) + 1 + len(p['w']) > LETRAS
        if firme or (cheio and not junta(atual, p)):
            novo = []
            # quebra por tamanho não deixa palavra de ligação sobrando no fim
            if not firme and len(atual) > 1 and limpa(atual[-1][0]['w']) in LIGA:
                novo = [atual.pop()]
            grupos.append(atual); atual = novo
    atual.append((p, t))
if atual: grupos.append(atual)


def ts(t):
    t = max(0, t)
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def mostra(w, ultima):
    w = w.replace('{', '(').replace('}', ')').replace('\\', '/')
    return re.sub(r'[.,;:]+$', '', w) if ultima else w   # sem vírgula nem ponto final; "?" e "!" ficam


if PROPRIA:
    plano = ler_plano(pasta)
    W, H = tela(formato(pasta))
    VIS = visual(plano) if ESTILO == 'sem-rosto' else ESTILO
    MEIO = LEGENDA_Y[VIS][0 if VERT else 1]
    tempos = [(el, *tempo_elemento(el, linha)) for el in plano['elementos']]

    # palavras-chave: as que estão entre *asteriscos* nas cenas, as de plano.palavrasChave e os números
    def textos(x):
        if isinstance(x, str): yield x
        elif isinstance(x, dict): yield from (t for v in x.values() for t in textos(v))
        elif isinstance(x, list): yield from (t for v in x for t in textos(v))
    # as da cena só acendem enquanto ela está na tela; as do plano, no vídeo todo
    vale = lambda ws: {w for w in map(limpa, ws) if len(w) > 2 and w not in LIGA}
    GERAIS = vale(x for w in plano.get('palavrasChave', []) for x in [w, *w.split()])
    chaves_de = lambda el: GERAIS | vale(w for t in textos((el or {}).get('dados')) for trecho in re.findall(r'\*([^*]+)\*', t) for w in trecho.split())

    def cena_em(t):
        return next(((el, a, b) for el, a, b in reversed(tempos) if a - 0.01 <= t < b), (None, 0, 1e9))

    def duas_linhas(ws):
        """Colagem: até duas linhas de tamanho parecido."""
        if len(' '.join(ws)) <= 20: return [ws]
        k = min(range(1, len(ws)), key=lambda k: abs(len(' '.join(ws[:k])) - len(' '.join(ws[k:]))))
        return [ws[:k], ws[k:]]

    pasta_l = os.path.join(pasta, 'legenda'); os.makedirs(pasta_l, exist_ok=True)
    for velho in glob.glob(os.path.join(pasta_l, '*')): os.remove(velho)
    tiras, lista = [], []
    for k, g in enumerate(grupos):
        ini, fim = g[0][1], linha.saida(g[-1][0]['e']) + 0.15
        if k + 1 < len(grupos): fim = ate_a_proxima(ini, fim, grupos[k + 1][0][1])
        el, ca, cb = cena_em((ini + fim) / 2)
        if ESTILO in ('colagem', 'cenario'):               # a legenda muda de lugar com a cena: a palavra dita bem na troca espera a cena dela
            ini, fim = max(ini, ca), min(fim, cb)
        # dentro do desenho a fala já é o título gigante: o montar.py só usa estas tiras se o título for fixo ou não couber na parede
        dentro = {'cena': el['id'], 'fixo': bool((el.get('dados') or {}).get('texto'))} if ESTILO == 'cenario' and el and el['tipo'] == 'cenario' else {}
        ws = [mostra(x['w'], j == len(g) - 1) for j, (x, _) in enumerate(g)]
        chaves = chaves_de(el)
        cls, var = VIS, ''
        if VIS == 'blocos' and el and el['tipo'] in TELA_CHEIA and tema(el, plano, linha) == 'papel': cls += ' papel'
        if VIS == 'cenario': var = f"--c:{['#fbf08a', '#ff8cc6', '#b5f2ff'][k % 3]}"
        y, x0 = MEIO, 0
        if VIS == 'colagem':
            # cada cena tem a legenda num lugar: entre o objeto e a cabeça, ou do outro lado da tela
            if el and el['tipo'] == 'colagem':
                lx, y = palco(el, formato(pasta))['legenda']; x0 = lx - W // 2
            else: y = 1400 if VERT else 930
        for j in range(len(g)):
            a = ini if j == 0 else max(ini, g[j][1])
            b = fim if j + 1 == len(g) else min(fim, g[j + 1][1])
            if b - a < 0.02: continue
            i = -1; linhas = []
            for ln in (duas_linhas(ws) if VIS == 'colagem' else [ws]):
                x = []
                for w in ln:
                    i += 1
                    c = ('k ' if limpa(w) in chaves or numero(w) else '') + ('f' if i > j else '')
                    x.append(f'<i class="{c.strip()}">{html.escape(w)}</i>')
                linhas.append(' '.join(x))
            texto = ''.join(f'<b>{x}</b>' for x in linhas) if len(linhas) > 1 else linhas[0]
            nome = f'{len(tiras):04d}.png'
            tiras.append((nome, cls, var, texto)); lista.append({'a': round(a, 3), 'b': round(b, 3), 'png': nome, 'y': y, 'x': x0, **dentro})
    # a cor da palavra-chave: o destaque da marca, claro o bastante para aparecer na caixa escura
    marca = ds.get('destaqueLegenda') or ds.get('destaque') or '#ff3344'
    if VIS == 'editorial': marca = ds.get('destaqueLegenda') or '#f6b944'
    r0 = rgb(marca)
    while 0.2126 * r0[0] + 0.7152 * r0[1] + 0.0722 * r0[2] < 92: r0 = tuple(min(255, round(c + (255 - c) * 0.12)) for c in r0)
    raiz = f"--k:rgb{r0};--tinta:{ds.get('tintaLegenda', '#16324f')};--brilho:{ds.get('brilhoLegenda', '#fbf3b0')};--tam:{70 if VERT else 74}px"
    fontes = 'family=Inter:opsz,wght@14..32,700..900&family=DM+Serif+Display'
    css = pathlib.Path(os.path.join(ASSETS, 'legenda.css')).resolve().as_uri()
    col, por = (4, 48) if VERT else (2, 24)

    def folha(n, its):
        pag, junto = (os.path.abspath(os.path.join(pasta_l, f'_{n}.{x}')) for x in ('html', 'png'))
        F = FAIXA_LEGENDA
        with open(pag, 'w', encoding='utf-8') as f:
            f.write(f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fontes}&display=block">'
                    f'<link rel="stylesheet" href="{css}"><body style="{raiz}">' +
                    ''.join(f'<div class="t {c}" style="left:{i % col * W}px;top:{i // col * F}px;width:{W}px;height:{F}px;{v}"><p>{t}</p></div>'
                            for i, (_, c, v, t) in enumerate(its)) +
                    # legenda mais larga que a área segura encolhe até caber
                    f"<script>document.fonts.ready.then(()=>document.querySelectorAll('.t p').forEach(p=>{{const m={W}-{150 if VERT else 860 if VIS == 'colagem' else 300};if(p.offsetWidth>m)p.style.zoom=m/p.offsetWidth}}))</script>")
        foto(pathlib.Path(pag).as_uri(), junto, col * W, -(-len(its) // col) * F)
        recorta(junto, [os.path.join(pasta_l, i[0]) for i in its], W, F, col)
        os.remove(pag); os.remove(junto)
    tiras.append(('vazio.png', VIS, '', ''))
    em_paralelo([lambda n=n: folha(n, tiras[n:n + por]) for n in range(0, len(tiras), por)], 4)
    gravar(os.path.join(pasta, 'legendas.json'), lista)
    velha = os.path.join(pasta, 'legendas.ass')
    if os.path.exists(velha): os.remove(velha)
    print(f'{len(grupos)} legendas ({len(lista)} tiras) na letra do estilo, em {pasta_l}')
    sys.exit()

velha = os.path.join(pasta, 'legendas.json')
if os.path.exists(velha): os.remove(velha)   # o projeto trocou de estilo
eventos = []
for k, g in enumerate(grupos):
    ini = g[0][1]
    fim = linha.saida(g[-1][0]['e'])
    if k + 1 < len(grupos):
        fim = ate_a_proxima(ini, fim, grupos[k + 1][0][1])
    palavras = [mostra(x['w'], j == len(g) - 1) for j, (x, _) in enumerate(g)]
    # um evento por palavra falada: a frase inteira na tela, com a palavra da vez na cor de destaque
    for j in range(len(g)):
        a = ini if j == 0 else max(ini, g[j][1])
        b = fim if j + 1 == len(g) else min(fim, g[j + 1][1])
        if b - a < 0.02:
            continue
        txt = ' '.join(f'{{\\1c{REAL}}}{w}{{\\1c{TEXTO}}}' if i == j else w
                       for i, w in enumerate(palavras))
        eventos.append(f'Dialogue: 0,{ts(a)},{ts(b)},Legenda,,0,0,0,,{txt}')

with open(os.path.join(pasta, 'legendas.ass'), 'w', encoding='utf-8') as f:
    f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {PX}
PlayResY: {PY}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Legenda,{fonte},{tam},{TEXTO},{TEXTO},{CONTORNO},{SOMBRA},-1,0,0,0,100,100,1,0,{FORMA},2,{ML},{ML},{MV},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(eventos) + '\n')
print(f'{len(grupos)} legendas ({len(eventos)} trocas de palavra em destaque), letra {fonte} {tam} px')
