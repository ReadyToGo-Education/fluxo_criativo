"""Desenha cada gráfico do plano como PNG no tamanho do vídeo (1920x1080 ou 1080x1920 no vertical), uma imagem por etapa.

Uso: python graficos.py pasta [--so ID,ID]
Lê pasta/plano.json e pasta/design.json; grava pasta/graficos/<id>-<etapa>.png.
O mapa das cenas (tipo "mapa") vira uma folha (<id>-1.png, com a posição de cada cena em <id>-folha.json)
e a volta à cena principal com o círculo (<id>-volta-*.png).
No estilo Sem rosto o fundo é uma imagem à parte (_fundo-<tema>.png); na Colagem, os papéis são
_papel-<nome>.png e o corpo do boneco é _corpo.png (o recortar.py aprende antes o rosto e as cores da pessoa).
Usa assets/graficos.html aberto no Chrome ou Edge sem janela, várias imagens ao mesmo tempo.
"""
import argparse, glob, html, json, math, os, re, sys, urllib.parse, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import (ler, gravar, foto, recorta, etapas, formato, estilo, tela, cenas_do_mapa, quadros, tem_carimbo, tema, visual, ler_plano, em_paralelo, Linha,
                   pecas, ASSETS, TELA_CHEIA, SOBRE_ROSTO, RECORTE, CONTAGEM, VISUAIS_SR, palco, roteiro_cenario, letra_local, tempo_elemento, FPS)

ap = argparse.ArgumentParser(); ap.add_argument('pasta'); ap.add_argument('--so', default='')
a = ap.parse_args()
plano = ler_plano(a.pasta)
ds = ler(os.path.join(a.pasta, 'design.json')) if os.path.exists(os.path.join(a.pasta, 'design.json')) else {}
# arquivos locais do design (fonte, logo) viram file:// para o navegador achar
for k in ('fonteArquivo', 'logo'):
    if ds.get(k) and os.path.exists(os.path.join(a.pasta, ds[k])):
        ds[k] = pathlib.Path(os.path.join(a.pasta, ds[k])).resolve().as_uri()
SO = set(filter(None, a.so.replace(' ', '').split(',')))
saida = os.path.join(a.pasta, 'graficos'); os.makedirs(saida, exist_ok=True)
# print do rabisco e objeto da colagem: o arquivo (relativo à pasta) vira file:// para o navegador achar
for el in plano['elementos']:
    for it in (el.get('dados') or {}).get('itens', []) if el['tipo'] in ('rabisco', 'colagem') else []:
        if isinstance(it, dict) and it.get('imagem'):
            arq = os.path.join(a.pasta, it['imagem'])
            if os.path.exists(arq):
                it['imagem'] = pathlib.Path(arq).resolve().as_uri()
            else:
                print(f"aviso: {el['id']}: não achei {it['imagem']}; " + ('o lugar do print fica marcado com a moldura vazia'
                      if el['tipo'] == 'rabisco' else 'no lugar vai o ícone, ou só a etiqueta'))
    # foto do perfil e capa das opções em teste, nas peças das cenas
    for p in pecas(el):
        for dono, campo in [(p, 'foto')] + [(x, 'imagem') for x in p.get('itens') or [] if isinstance(x, dict)]:
            if dono.get(campo):
                arq = os.path.join(a.pasta, dono[campo])
                if os.path.exists(arq): dono[campo] = pathlib.Path(arq).resolve().as_uri()
                else: print(f"aviso: {el['id']}: não achei {dono.pop(campo)}; no lugar vai o desenho")
FMT = formato(a.pasta)
ESTILO = estilo(a.pasta)  # muda o desenho do rabisco (tinta, fundo, letra) e o fundo das cenas (Sem rosto)
SEM_ROSTO = ESTILO == 'sem-rosto'
if ESTILO == 'cenario' and os.path.exists(os.path.join(a.pasta, 'recortes', 'sala.json')):      # cores escolhidas no cenario.json
    ds['cenario'] = {**(ds.get('cenario') or {}), **(ler(os.path.join(a.pasta, 'recortes', 'sala.json')).get('cores') or {})}
# o tema de cada cena depende do bloco em que ela cai no vídeo cortado, igual na montagem
_arq = [os.path.join(a.pasta, n) for n in ('segmentos.json', 'palavras.json')]
LINHA = Linha(ler(_arq[0]), ler(_arq[1])) if all(map(os.path.exists, _arq)) else None
GW, GH = tela(FMT)
# as letras vão embutidas: a dos gráficos (a da marca, ou a Poppins) e a de mão (Gochi Hand, ou design.fonteMao)
if not ds.get('fonte') and not ds.get('fonteArquivo'): ds['fonteUrl'] = 'https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=block'
if ds.get('fonteUrl'): ds['fonteUrl'] = letra_local(ds['fonteUrl'], a.pasta)
if any(e['tipo'] == 'rabisco' for e in plano['elementos']) and ds.get('fonteMaoUrl') is not False:
    ds['fonteMaoUrl'] = letra_local(ds.get('fonteMaoUrl') or 'https://fonts.googleapis.com/css2?family=' +
                                    (urllib.parse.quote_plus(ds['fonteMao']) if ds.get('fonteMao') else 'Gochi+Hand') + '&display=block', a.pasta)
# as letras das cenas, da Colagem e do Cenário: o endereço está em LETRAS, no cenas.js
q_ = re.findall(r"^  '?([\w-]+)'?: '(family=[^']+)'", open(os.path.join(ASSETS, 'cenas.js'), encoding='utf-8').read(), re.M)
LETRAS = letra_local(f"https://fonts.googleapis.com/css2?{dict(q_).get(ESTILO) or dict(q_)['sem-rosto']}&display=block", a.pasta) if ESTILO in RECORTE | {'sem-rosto'} or any(e['tipo'] == 'cena' for e in plano['elementos']) else ''
base = pathlib.Path(os.path.join(ASSETS, 'graficos.html')).resolve().as_uri()
QUADROS_CONTAGEM = CONTAGEM[0]   # o número conta em 8 quadros (0,6 s na montagem)
ENTRA, SAI = 5, 4                # quadros da chegada e da saída de cada cena do Sem rosto
QUADROS_RABISCO = 7              # cada desenho se faz em 7 quadros (cerca de 0,6 s), com cara de mão desenhando
tarefas = []                     # as imagens são desenhadas todas juntas, várias ao mesmo tempo


def contagem(texto):
    """Versões intermediárias do número ('+380 h' -> '+48 h', '+142 h'...), com desaceleração no fim."""
    m = re.search(r'\d[\d.]*(?:,\d+)?', texto or '')
    if not m:
        return []
    bruto = m.group()
    dec = len(bruto.split(',')[1]) if ',' in bruto else 0
    milhar = '.' in bruto and dec == 0
    valor = float(bruto.replace('.', '').replace(',', '.'))
    if valor < 5:
        return []
    saida = []
    for i in range(1, QUADROS_CONTAGEM + 1):
        x = i / (QUADROS_CONTAGEM + 1)
        v = valor * (1 - (1 - x) ** 3)
        if dec:
            num = f'{v:.{dec}f}'.replace('.', ',')
        else:
            num = f'{round(v):,}'.replace(',', '.') if milhar else str(round(v))
        saida.append(texto[:m.start()] + num + texto[m.end():])
    return saida


def desenhar(el, k, png, dados=None, prog=None, extra=None, janela=None):
    par = {'tipo': el['tipo'], 'dados': dados or el.get('dados', {}), 'design': ds, 'ate': k, 'formato': FMT, 'estilo': ESTILO, **({'letras': LETRAS} if LETRAS else {})}
    if prog is not None:
        par['prog'] = prog
    if SEM_ROSTO:
        par['visual'] = visual(plano)
        if el['tipo'] in TELA_CHEIA:
            par.update(tema=tema(el, plano, LINHA), semFundo=True)
    par.update(extra or {})
    tarefas.append((png, base + '#' + urllib.parse.quote(json.dumps(par, ensure_ascii=False)), janela, el['id']))


def lote(k, itens):
    """Vários quadros numa página só (uma grade), fotografada de uma vez e recortada: abrir o navegador é a parte lenta."""
    col = min(len(itens), 4 if GW > GH else 6)
    lin = math.ceil(len(itens) / col)
    pag, junto = os.path.abspath(os.path.join(saida, f'_lote-{k}.html')), os.path.abspath(os.path.join(saida, f'_lote-{k}.png'))
    with open(pag, 'w', encoding='utf-8') as f:
        f.write('<!DOCTYPE html><meta charset="utf-8"><style>html,body{margin:0;background:transparent}iframe{position:absolute;border:0}</style>' +
                ''.join(f'<iframe src="{html.escape(url)}" style="left:{i % col * GW}px;top:{i // col * GH}px;width:{GW}px;height:{GH}px"></iframe>'
                        for i, (_, url, _, _) in enumerate(itens)))
    try:
        foto(pathlib.Path(pag).as_uri(), junto, col * GW, lin * GH)
        recorta(junto, [i[0] for i in itens], GW, GH, col)
    finally:
        for f in (pag, junto):
            if os.path.exists(f): os.remove(f)


def desenha_fila():
    juntas, soltas = [t for t in tarefas if not t[2]], [t for t in tarefas if t[2]]
    tam = 12
    lotes = [juntas[i:i + tam] for i in range(0, len(juntas), tam)]
    em_paralelo([lambda k=k, l=l: lote(k, l) for k, l in enumerate(lotes)] +
                [lambda t=t: foto(t[1], t[0], *t[2], apara=True) for t in soltas], 5)
    tarefas.clear()


def recorte(el):
    """Onde ficam os desenhos de uma cena de rabisco no quadro (x, y, largura, altura): é o pedaço que vai para a folha do mapa."""
    return (0, 240, 1080, 1320) if (el.get('dados') or {}).get('lugar') == 'cheio' else (0, 250, 1080, 640)


def arredores(el):
    """O que o desenho à mão precisa saber da tela: onde está o rosto, e se há um nome embaixo, para o desenho acabar antes."""
    d = {'foco': (ler(_arq[0]).get('foco') if LINHA else None) or [.5, .35]}
    if LINHA:
        t0, t1 = tempo_elemento(el, LINHA)
        for e in plano['elementos']:
            if e['tipo'] != 'letreiro': continue
            a0, a1 = tempo_elemento(e, LINHA)
            if a0 < t1 - .05 and a1 > t0 + .05: d['ocupado'] = 'tudo' if (e.get('dados') or {}).get('termo') or d.get('ocupado') == 'tudo' else 'esquerda'
    return d


def mapa(el):
    """Folha com as cenas lado a lado (na ordem em que apareceram), as três vistas da câmera e a volta à cena principal."""
    cenas = cenas_do_mapa(el, plano, a.pasta)
    if len(cenas) < 2:
        sys.exit(f"{el['id']}: o mapa precisa de pelo menos 2 cenas de rabisco antes dele.")
    finais = [os.path.join(saida, f"{c['id']}-{etapas(c)}.png") for c in cenas]
    for f in finais:
        if not os.path.exists(f):
            sys.exit(f'Falta {f}: desenhe as cenas de rabisco antes do mapa (graficos.py sem --so).')
    d = el.get('dados') or {}
    rec = [recorte(c) for c in cenas]
    cw, ch, vao = max(r[2] for r in rec), max(r[3] for r in rec), 80
    # colunas: a folha fica com o formato mais parecido com o da área livre, que acaba antes da legenda
    N, topo, pe = len(cenas), round(GH * .1), round(GH * .64)
    col = min(range(1, N + 1), key=lambda c: abs(math.log((c * cw) / (math.ceil(N / c) * ch) / (GW / (pe - topo)))))
    lin = math.ceil(N / col)
    fw, fh = col * cw + (col - 1) * vao, lin * ch + (lin - 1) * vao
    lugar = []
    for k, r in enumerate(rec):
        li, co = divmod(k, col)
        sobra = col - min(col, N - li * col)               # a última linha fica centralizada
        x = co * (cw + vao) + sobra * (cw + vao) / 2 + (cw - r[2]) / 2
        y = li * (ch + vao) + (ch - r[3]) / 2
        # cada cena encaixa na grade de 80 px da folha: a grade da faixa continua na folha, sem emenda
        lugar.append((r[0] + round((x - r[0]) / 80) * 80, r[1] + round((y - r[1]) / 80) * 80))
    # vistas da câmera (centro x, centro y, largura vista), em pixels do quadro
    def vista_cena(k):
        (x, y), r = lugar[k], rec[k]
        return [x - r[0] + GW / 2, y - r[1] + GH / 2, GW]
    principal = d.get('principal') or next((c['id'] for c in cenas if any(i.get('circula') for i in c['dados'].get('itens', []))), cenas[0]['id'])
    kp = next((k for k, c in enumerate(cenas) if c['id'] == principal), 0)
    margem = 120
    vw = max(fw + 2 * margem, fh * GW / (pe - topo))
    vistas = {'ultima': vista_cena(N - 1), 'todas': [fw / 2, fh / 2 + (GH - topo - pe) / 2 * vw / GW, vw], 'principal': vista_cena(kp)}
    # a lona (o que é desenhado) cobre a folha e as três vistas
    caixas = [(0, 0, fw, fh)] + [(cx - v / 2, cy - v * GH / GW / 2, cx + v / 2, cy + v * GH / GW / 2) for cx, cy, v in vistas.values()]
    x0, y0 = math.floor(min(c[0] for c in caixas) / 80) * 80, math.floor(min(c[1] for c in caixas) / 80) * 80
    x1, y1 = max(c[2] for c in caixas), max(c[3] for c in caixas)
    LW, LH = x1 - x0, y1 - y0
    for v in vistas.values():
        v[0] -= x0; v[1] -= y0
    esc = min(1.0, math.sqrt(14e6 / (LW * LH)))           # folha grande é desenhada menor (a câmera amplia na montagem)
    iw, ih = round(LW * esc), round(LH * esc)
    dados = {'largura': iw, 'altura': ih, 'escala': esc, 'grade': True,
             'fundo': '#060709',   # a cor da faixa do rabisco
             'cenas': [{'src': pathlib.Path(f).resolve().as_uri(), 'x': round((x - x0) * esc), 'y': round((y - y0) * esc),
                        'w': round(r[2] * esc), 'h': round(r[3] * esc), 'sx': round(r[0] * esc), 'sy': round(r[1] * esc),
                        'fw': round(GW * esc), 'fh': round(GH * esc)} for f, (x, y), r in zip(finais, lugar, rec)]}
    desenhar(el, 1, os.path.abspath(os.path.join(saida, f"{el['id']}-1.png")), dados, janela=(iw, ih))
    gravar(os.path.join(saida, f"{el['id']}-folha.json"),
           {'lona': [round(LW, 1), round(LH, 1)], 'quadro': [GW, GH], 'vistas': {k: [round(n, 1) for n in v] for k, v in vistas.items()},
            'cenas': [c['id'] for c in cenas], 'principal': cenas[kp]['id']})
    # volta à cena principal: tudo desenhado e a ideia central ganha um círculo, traço a traço
    pr = cenas[kp]
    its = pr['dados'].get('itens', [])
    central = d.get('central')
    if central is None:
        central = next((k for k, i in enumerate(pr['dados'].get('itens', [])) if i.get('circula')), len(its) - 1)
    n = etapas(pr)
    feitos = 1
    for c in range(0, QUADROS_RABISCO + 2):
        nome = 'volta-0' if c == 0 else ('volta' if c == QUADROS_RABISCO + 1 else f'volta-c{c}')
        desenhar(pr, n, os.path.abspath(os.path.join(saida, f"{el['id']}-{nome}.png")),
                 extra={**arredores(pr), 'semCirculo': True, 'circulo': round(c / (QUADROS_RABISCO + 1), 3), 'central': central})
        feitos += 1
    print(f"{el['id']}: mapa com {N} cenas ({col} x {lin}), folha {iw}x{ih}, volta para {pr['id']}")
    return feitos


def sala():
    """Cenário desenhado: a sala com os enfeites pulando (_sala-1 a 11), o lustre balançando e os rabiscos. Uma vez só, para o vídeo todo."""
    s = ler(os.path.join(a.pasta, 'recortes', 'sala.json'))
    arq = lambda n: os.path.abspath(os.path.join(saida, n))
    for velho in glob.glob(arq('_sala*.png')) + [x for n in ('_lustre', '_risco', '_enfeite', '_parede', '_moveis') for x in glob.glob(arq(n + '*.png'))]: os.remove(velho)
    if not s.get('imagem'):
        # primeiro as camadas, uma imagem de cada; os quadros da animação só movem essas imagens
        pecas_ = [(0, {**s['lustre'], 'tipo': 'lustre'})] if s.get('lustre') else []
        pecas_ += list(enumerate((s.get('enfeites') or []) + (s.get('frente') or []), 1))
        for tipo in ('parede', 'moveis'): desenhar({'id': '_sala', 'tipo': tipo}, 1, arq(f'_{tipo}.png'), extra={'sala': s}, janela=(GW, GH))
        for k, o in pecas_:
            tam = (math.ceil(o['w']) + 80, math.ceil(o['h']) + 80)
            desenhar({'id': '_sala', 'tipo': 'enfeite'}, 1, arq(f'_enfeite-{k}.png'), extra={'o': o, 'pagina': tam}, janela=tam)
        desenha_fila()
        pint = {'pintadas': pathlib.Path(saida).resolve().as_uri() + '/'}
        for k in range(1, SALA + 1): desenhar({'id': '_sala', 'tipo': 'sala'}, 1, arq(f'_sala-{k}.png'), extra={'sala': s, 'q': round(k / SALA, 3), **pint})
        if s.get('lustre'):
            l = s['lustre']
            for k in range(LUSTRE):                            # um vaivém inteiro; a caixa é maior que o lustre para ele não sair dela
                desenhar({'id': '_lustre', 'tipo': 'lustre'}, 1, arq(f'_lustre-{k}.png'), extra={**pint, 'lustre': l, 'angulo': round(3.2 * math.sin(2 * math.pi * k / LUSTRE), 2)})
    for nome, r in (s.get('rabiscos') or {}).items():
        for k in range(1, 7):                                  # 4 quadros desenhando e 2 tremendo
            desenhar({'id': '_risco', 'tipo': 'riscos'}, 1, arq(f'_risco-{nome}-{k}.png'), extra={'risco': r, 'p': min(1, k / 4), 'vez': max(0, k - 4)})
    return SALA + LUSTRE + 6 * len(s.get('rabiscos') or {})


SALA, LUSTRE = 11, 12


def titulo(el, area, t0, t1):
    """O título gigante, quadro a quadro (15 por segundo enquanto se mexe): cada letra cresce da base na hora em que a palavra é dita,
    e uma onda passa pela linha quando a tela se completa. Grava <id>-t<n>.png e <id>-titulo.json (onde vai e em que quadros)."""
    tl = roteiro_cenario(el, t0, t1, ler(_arq[0]), ler(_arq[1]), LINHA, 11 if area['w'] > 700 else 8, 2 if area['h'] < 600 else 3)
    m = 60; cx = {'w': area['w'] + 2 * m, 'h': area['h'] + 2 * m, 'm': m, 'teto': 330 if FMT == 'vertical' else 300, 'vao': 24, 'alinha': area.get('alinha', 'esquerda'), 'meio': FMT != 'vertical'}
    n0, quad, tiras = round(t0 * FPS), [], []
    if area['lugar'] == 'baixo':                           # não sobra parede: a fala fica na legenda
        tl['telas'], tl['rabiscos'] = [], [r for r in tl['rabiscos'] if r[0] not in ('seta', 'estrelas')]
    for tela_ in tl['telas']:
        letras = [(i, j, a_ + .03 * k) for i, l in enumerate(tela_['linhas']) for j, (w, a_) in enumerate(l['palavras']) for k in range(len(w))]
        pronta = max((a_ + .03 * len(w) for l in tela_['linhas'] for w, a_ in l['palavras'])) + .3      # todas as letras em pé
        ini, fim = max(n0, round(tela_['a'] * FPS)), round(tela_['b'] * FPS)
        ultimo = None
        for n in range(ini, max(ini + 1, fim), 2):
            t = n / FPS + .034; linhas = []
            for i, l in enumerate(tela_['linhas']):
                tot = sum(len(w) for w, _ in l['palavras']); c, ps = 0, []
                for w, a_ in l['palavras']:
                    q = []
                    for k in range(len(w)):
                        u = min(1, max(0, (t - a_ - .03 * k) / .26)); v = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2     # passa um pouco do tamanho e volta
                        onda = math.exp(-(((c + .5) / max(tot, 1) - ((t - pronta) / .75 * 1.7 - .35)) / .3) ** 2) if pronta < t < pronta + .75 and not l.get('pequena') and tot > 4 else 0
                        q.append(round(max(0, v) * (1 + .2 * onda), 2)); c += 1
                    ps.append([w, q])
                linhas.append({'palavras': ps, 'pequena': bool(l.get('pequena')), 'marca': bool(l.get('marca')), 'papel': t > l['palavras'][0][1]})
            chave = json.dumps(linhas, ensure_ascii=False)
            if chave != ultimo: tiras.append({'linhas': linhas}); ultimo = chave
            quad.append((n, len(tiras)))
    for velho in glob.glob(os.path.join(saida, f"{glob.escape(el['id'])}-t*.png")): os.remove(velho)
    col = 4; por = col * max(1, 7600 // (cx['h'] * col // 2))
    for k in range(0, len(tiras), por):
        p = tiras[k:k + por]; c_ = min(col, len(p)); lin = -(-len(p) // c_)
        folhas.append(([os.path.abspath(os.path.join(saida, f"{el['id']}-t{k + i + 1}.png")) for i in range(len(p))], c_, lin, cx, p))
    gravar(os.path.join(saida, f"{el['id']}-titulo.json"), {'x': area['x'] - m, 'y': area['y'] - m, 'w': cx['w'], 'h': cx['h'], 'quadros': quad, 'area': area,
                                                           'rabiscos': tl['rabiscos'], 'cartao': tl['cartao'], 'lugar': area['lugar'], 't': [t0, t1]})
    return len(tiras)


folhas = []


def folha_titulo(n, arqs, col, lin, cx, quadros_):
    junto = os.path.abspath(os.path.join(saida, f'_titulo-{n}.png'))
    par = {'tipo': 'tituloCenario', 'dados': {}, 'design': ds, 'formato': FMT, 'estilo': ESTILO, 'caixa': cx, 'col': col, 'pagina': [col * cx['w'], lin * cx['h']], 'quadros': quadros_}
    # a página é longa demais para o endereço do navegador no Windows: vai num arquivo que só abre a outra
    pag = os.path.abspath(os.path.join(saida, f'_titulo-{n}.html'))
    with open(pag, 'w', encoding='utf-8') as f:
        f.write(f'<!DOCTYPE html><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}}iframe{{position:absolute;left:0;top:0;border:0;width:{col * cx["w"]}px;height:{lin * cx["h"]}px}}</style>'
                f'<iframe src="{html.escape(base + "#" + urllib.parse.quote(json.dumps(par, ensure_ascii=False)))}"></iframe>')
    try:
        foto(pathlib.Path(pag).as_uri(), junto, col * cx['w'], lin * cx['h'])
        recorta(junto, arqs, cx['w'], cx['h'], col)
    finally:
        for f in (pag, junto):
            if os.path.exists(f): os.remove(f)


feitos = 0
if ESTILO == 'cenario' and os.path.exists(os.path.join(a.pasta, 'recortes', 'sala.json')) and (not SO or '_sala' in SO): feitos += sala()
if SEM_ROSTO:
    # um fundo por tema, usado por todas as cenas e nos intervalos em que só a legenda está na tela, e as duas luzes que passeiam por cima dele
    ordem = VISUAIS_SR[visual(plano)]
    for tm in sorted({tema(e, plano, LINHA) for e in plano['elementos'] if e['tipo'] in TELA_CHEIA} | {ordem[0]}):
        for luz in (0, 1, 2):
            if luz and visual(plano) == 'blocos': continue
            nome = f'_luz{luz}-{tm}.png' if luz else f'_fundo-{tm}.png'
            desenhar({'id': '_fundo', 'tipo': 'fundo'}, 1, os.path.abspath(os.path.join(saida, nome)),
                     extra={'tema': tm, 'luz': luz, 'lado': ordem.index(tm) % 2 if tm in ordem else 0})
            feitos += 1
    if visual(plano) == 'luz' and plano.get('barra', True):
        # barra de progresso: um pedaço por bloco do roteiro, apagada (0), acesa (1) e o ponto (p)
        fim = LINHA.total if LINHA else 60
        ini = sorted({0.0} | {LINHA.da_palavra(b['palavra']) if 'palavra' in b else float(b['em']) for b in plano.get('blocos', [])}) if LINHA else [0.0]
        ini = [t for k, t in enumerate(ini) if k == 0 or fim - t > fim * 0.02] if len(ini) > 2 else [fim * k / 7 for k in range(7)]
        ped = [round((b - x) / fim, 4) for x, b in zip(ini, ini[1:] + [fim])]
        for nome, tipo, cor in (('0', 'barra', 'rgba(255,255,255,.3)'), ('1', 'barra', 'var(--acento)'), ('p', 'ponto', 'var(--acento)')):
            desenhar({'id': '_barra', 'tipo': tipo}, 1, os.path.abspath(os.path.join(saida, f'_barra{nome}.png')),
                     extra={'cor': cor, 'pedacos': ped, 'larg': 800 if FMT == 'vertical' else 1300, 'alto': 40})
            feitos += 1
    else:
        for velho in glob.glob(os.path.join(saida, '_barra*.png')): os.remove(velho)
# Colagem: o que o recortar.py aprendeu da pessoa (a foto da cabeça, as cores da roupa e a foto de corpo que ela mandou)
_pes = os.path.join(a.pasta, 'recortes', 'pessoa.json')
PESSOA = ler(_pes) if ESTILO == 'colagem' and os.path.exists(_pes) else {}
uri = lambda n: pathlib.Path(os.path.join(a.pasta, 'recortes', n)).resolve().as_uri()
if ESTILO == 'colagem':
    if not SO:
        for nome in sorted({e['dados']['papel'] for e in plano['elementos'] if e['tipo'] == 'colagem'}):
            desenhar({'id': '_papel', 'tipo': 'papel'}, 1, os.path.abspath(os.path.join(saida, f'_papel-{nome}.png')), extra={'papel': nome}); feitos += 1
    if not SO or '_corpo' in SO:
        c = PESSOA.get('corpo')
        ext = {'boneco': {'x': GW / 2, 'y': 60, 'escala': 1.6}, 'cores': {**PESSOA.get('cores', {}), **(ds.get('boneco') or {})}}
        if c: ext.update(foto=uri('corpo.png'), pescoco=c['pescoco'], larg=round(585 * 1.6 * c['razao']))
        desenhar({'id': '_corpo', 'tipo': 'corpofoto' if c else 'boneco'}, 1, os.path.abspath(os.path.join(saida, '_corpo.png')), extra=ext); feitos += 1
for el in plano['elementos']:
    if el['tipo'] == 'mapa' or el['tipo'] not in TELA_CHEIA | SOBRE_ROSTO | RECORTE or (SO and el['id'] not in SO):
        continue
    n = etapas(el)
    for velho in glob.glob(os.path.join(saida, f"{el['id']}-*.png")):
        os.remove(velho)
    vez = {}
    if el['tipo'] == 'colagem':
        lugar = palco(el, FMT, PESSOA)
        if not lugar['area']: continue                       # cena só com o papel, a pessoa e a legenda
        vez = {'n': el['vez'], 'area': lugar['area'], 'solto': lugar['solto'], **({'rosto': uri('cabeca.png'), 'pele': PESSOA['cores'].get('pele')} if PESSOA else {})}
    elif el['tipo'] == 'rabisco': vez = arredores(el)
    # título do cenário: o recortar.py mede onde a pessoa não está e chama este script de novo; antes disso não há o que desenhar
    if el['tipo'] == 'cenario':
        livre = os.path.join(a.pasta, 'recortes', f"{el['id']}-area.json")
        if os.path.exists(livre): d_ = ler(livre); feitos += titulo(el, d_['area'], *d_['t'])
        continue
    bate = tem_carimbo(el)
    # a primeira parte espera a palavra dela: até lá, fica na tela a cena só com o título, e não o fundo vazio
    marcas = el.get('etapas') or []
    if el['tipo'] == 'cena' and (SEM_ROSTO or marcas and (el.get('dados') or {}).get('titulo') and marcas[0] != el.get('palavra')):
        desenhar(el, 0, os.path.abspath(os.path.join(saida, f"{el['id']}-0.png")))
        feitos += 1
    if el['tipo'] == 'cena' and SEM_ROSTO:
        # a cena chega e sai desfocando: uma vira a outra, e a tela nunca fica vazia
        for quando, k, q in (('entra', 0, ENTRA), ('sai', n, SAI)):
            for c in range(1, q + 1):
                x = c / (q + 1) if quando == 'entra' else 1 - c / (q + 1)
                desenhar(el, k, os.path.abspath(os.path.join(saida, f"{el['id']}-{quando}{c}.png")),
                         extra={quando: round(x, 3), **({'carimbo': 1} if bate and quando == 'sai' else {})})
                feitos += 1
    for k in range(1, n + 1):
        ext = {**vez, 'carimbo': 1} if bate and k == n else vez
        desenhar(el, k, os.path.abspath(os.path.join(saida, f"{el['id']}-{k}.png")), extra=ext)
        feitos += 1
        # quadros parciais da etapa: a letra digitada, a curva desenhada, a barra subindo, o carimbo batendo
        nq = quadros(el, k)[0] if el['tipo'] != 'rabisco' else 0
        for c in range(1, nq + 1):
            x = round(c / (nq + 1), 3)
            desenhar(el, k, os.path.abspath(os.path.join(saida, f"{el['id']}-{k}-c{c}.png")), prog=None if bate and k == n else x,
                     extra={**ext, 'carimbo': x} if bate and k == n else ext)
            feitos += 1
    if bate:
        n -= 1   # daqui para baixo, só as etapas da própria cena
    # número grande: quadros da contagem, na etapa em que o número aparece (a 2ª)
    if el['tipo'] == 'numero' and el.get('contar', True):
        for c, txt in enumerate(contagem(el.get('dados', {}).get('numero', '')), 1):
            desenhar(el, 2, os.path.abspath(os.path.join(saida, f"{el['id']}-2-c{c}.png")), {**el['dados'], 'numero': txt})
            feitos += 1
    # recibo: o total conta até o valor, como o número grande
    if el['tipo'] == 'cartao' and el.get('dados', {}).get('total') and el.get('contar', True):
        for c, txt in enumerate(contagem(el['dados']['total']), 1):
            desenhar(el, n, os.path.abspath(os.path.join(saida, f"{el['id']}-{n}-c{c}.png")), {**el['dados'], 'total': txt})
            feitos += 1
    # rabisco: cada item se desenha traço a traço; os quadros parciais entram antes da imagem final da etapa
    if el['tipo'] == 'rabisco':
        for k in range(1, n + 1):
            for c in range(1, QUADROS_RABISCO + 1):
                desenhar(el, k, os.path.abspath(os.path.join(saida, f"{el['id']}-{k}-c{c}.png")), prog=round(c / (QUADROS_RABISCO + 1), 3), extra=vez)
                feitos += 1
        # lista que volta com itens "pronto": um quadro só com eles, que fica na tela até o item novo começar
        if any(i.get('pronto') for i in el.get('dados', {}).get('itens', [])):
            desenhar(el, 1, os.path.abspath(os.path.join(saida, f"{el['id']}-0.png")), prog=0, extra=vez)
            feitos += 1
desenha_fila()
# o mapa vem por último: ele junta as cenas de rabisco já desenhadas
for el in plano['elementos']:
    if el['tipo'] == 'mapa' and (not SO or el['id'] in SO):
        for velho in glob.glob(os.path.join(saida, f"{el['id']}-*.png")):
            os.remove(velho)
        feitos += mapa(el)
desenha_fila()
em_paralelo([lambda n=n, f=f: folha_titulo(n, *f) for n, f in enumerate(folhas)], 5)
print(f'{feitos} imagens em {saida} ({FMT}, {GW}x{GH}, estilo {ESTILO})')
