"""Funções comuns dos scripts da edição vertical (Reels, Stories e anúncio em pé)."""
import json, os, re, shutil, subprocess, sys, glob
try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(AQUI), 'assets')

# Tipos que cobrem a tela inteira (contam no teto de gráficos por minuto)
TELA_CHEIA = {'numero', 'frase', 'passo', 'comparacao', 'lista', 'icone', 'metodo', 'pilha', 'preco', 'garantia', 'botao',
              'bolinhas', 'linha', 'cartao', 'mapa'}
# Peças que se montam sozinhas (assets/cenas.js): sozinhas numa cena, ou combinadas no tipo "cena"
PECAS = {'janela', 'celular', 'curva', 'barras', 'chaves', 'medidor', 'confronto', 'pilulas', 'pessoas', 'cartoes', 'opcoes', 'icones', 'orbita',
         'publico', 'interruptor', 'envelope', 'documentos', 'notebook', 'calendario', 'relogio', 'busca', 'riscado', 'destaque', 'aviso',
         'bilhete', 'comentario', 'perfil', 'numero', 'recibo', 'pilha', 'preco', 'garantia', 'botao', 'vagas', 'etiquetas', 'texto'}
# peças de papel, só da Colagem (assets/colagem.js): cada item de uma colagem é uma destas, uma das de cima, ou um objeto
PAPEL = {'etiqueta', 'regua', 'apps', 'lista', 'valor', 'polaroid', 'carimbo', 'tecla', 'passo'}
OBJETOS = {'telefone', 'despertador', 'lampada', 'dinheiro', 'caixa', 'celular', 'livro', 'xicara', 'presente', 'megafone', 'lupa', 'carta',
           'tv', 'cadeado', 'coracao', 'alvo'}
CENAS = {'cena', 'janela', 'celular', 'curva', 'barras', 'chaves', 'medidor', 'confronto'}
TELA_CHEIA |= CENAS
SOBRE_ROSTO = {'letreiro', 'palavra', 'rabisco'}
# A pessoa é recortada do fundo e continua em cena: adesivo numa colagem de papel, ou na frente do cenário pintado
RECORTE = {'colagem', 'cenario'}
OFERTA = {'pilha', 'preco', 'garantia', 'botao'}
AUTOMATICOS = TELA_CHEIA | SOBRE_ROSTO | RECORTE | {'broll', 'rosto'}
FPS = 30
MANUAIS = {'som', 'dividida', 'objeto'}

# Em quantas etapas cada gráfico entra (um elemento por vez)
def etapas(el):
    d = el.get('dados') or {}
    # o carimbo ("NUNCA USOU") bate por cima da cena depois que ela está montada
    return _etapas(el) + bool(tem_carimbo(el))


def tem_carimbo(el):
    return el['tipo'] in TELA_CHEIA - OFERTA - {'mapa'} and bool((el.get('dados') or {}).get('carimbo'))


def partes(p):
    """Em quantas partes uma peça entra, uma por palavra marcada em 'etapas'. A mesma conta está em assets/cenas.js."""
    t, n = p.get('peca'), len(p.get('itens') or [])
    if t == 'janela': return max(1, len((p.get('linhas') or [])[:5]))
    if t in LIMITE: return max(1, min(n, LIMITE[t]))
    if t in ('curva', 'medidor', 'notebook', 'interruptor'): return 1 + bool(p.get('texto'))
    if t == 'numero': return 1 + bool(p.get('sub'))
    if t == 'confronto': return max(1, sum(len((p.get(k) or {}).get('itens', [])[:3]) for k in 'ab'))
    if t in ('riscado', 'documentos'): return 2
    if t in ('envelope', 'aviso'): return 1 + min(n, 3)
    if t in ('recibo', 'pilha'): return max(1, min(n, 6) + bool(p.get('total')))
    if t == 'preco': return 1 + bool(p.get('ancora')) + bool(p.get('sub'))
    return 1


def partes_papel(p):
    """Em quantas partes um item da colagem entra. A mesma conta está em assets/colagem.js (partesCol)."""
    t = p.get('peca')
    if t == 'lista': return max(1, min(5, len(p.get('itens') or [])) + bool(p.get('total')))
    return 1 if t in ('valor', 'perfil', 'numero', 'notebook') or t in PAPEL else partes(p)


def pecas(el):
    d = el.get('dados') or {}
    return (d.get('itens') or [])[:4] if el['tipo'] == 'colagem' else d.get('pecas') or []


def normaliza(el, est):
    """Deixa a cena no formato que o desenho usa: o tipo "cena" com uma lista de peças. 'janela', 'curva' e as outras são
    um atalho para uma cena de uma peça só; no Sem rosto, os gráficos da Grade (numero, lista, passo...) também viram peças."""
    t, d = el['tipo'], dict(el.get('dados') or {})
    so = lambda p, **x: {**el, 'tipo': 'cena', 'como': t, 'dados': {k: v for k, v in {
        'titulo': d.get('titulo'), 'sub': d.get('subtitulo'), 'numero': None, 'fundo': d.get('fundo'), 'carimbo': d.get('carimbo'), 'rodape': d.get('rodape'),
        'pecas': [q for q in p if q], **x}.items() if v}}
    if t in CENAS - {'cena'}:
        return so([{**{k: v for k, v in d.items() if k not in ('titulo', 'fundo', 'carimbo', 'rodape')}, 'peca': t}])
    if est == 'rabisco':
        return na_mao(el)
    if est == 'colagem':
        return em_papel(el)
    if est == 'cenario' and t in TELA_CHEIA and t != 'mapa':
        return {**el, 'tipo': 'cenario', 'como': t, 'dados': {k: v for k, v in (el.get('dados') or {}).items() if k in ('lugar', 'cartao')}}
    if est != 'sem-rosto' or t not in TELA_CHEIA or t in ('cena', 'mapa'):
        return el
    itens = d.get('itens') or []
    if t == 'numero': return so([{'peca': 'numero', 'valor': d.get('numero'), 'sub': d.get('sub'), 'contar': el.get('contar', True)}], titulo=d.get('rotulo'))
    if t == 'frase': return so([{'peca': 'texto', 'icone': d.get('icone'), 'sub': d.get('sub')}] if d.get('icone') or d.get('sub') else [], titulo=d.get('texto'))
    if t == 'icone': return so([{'peca': 'texto', 'icone': d.get('icone')}], titulo=d.get('texto'))
    if t == 'passo': return so([], numero=str(d.get('numero', '')).zfill(2), titulo=d.get('texto'), sub=d.get('sub'))
    if t == 'metodo': return so([{'peca': 'destaque', 'texto': d.get('nome'), 'sub': d.get('sub'), 'icone': d.get('icone', 'alvo')}], titulo=d.get('rotulo'))
    if t == 'lista': return so([{'peca': 'pilulas', 'itens': [x if isinstance(x, dict) else {'texto': x} for x in itens]}])
    if t == 'comparacao': return so([{'peca': 'cartoes', 'itens': [{'icone': 'x', 'titulo': (d.get('a') or {}).get('valor'), 'texto': (d.get('a') or {}).get('rotulo'), 'tom': 'ruim'},
                                                                  {'icone': 'check', 'titulo': (d.get('b') or {}).get('valor'), 'texto': (d.get('b') or {}).get('rotulo'), 'tom': 'bom'}]}])
    if t == 'bolinhas': return so([{'peca': 'publico', 'total': d.get('total'), 'marcadas': d.get('marcadas')}], rodape=d.get('sub'))
    if t == 'linha': return so([{'peca': 'pilulas', 'itens': [{'texto': x, 'icone': d.get('icone', 'pasta')} for x in itens]}])
    if t == 'cartao':
        if d.get('formato') == 'ficha': return so([{'peca': 'pilulas', 'itens': [x if isinstance(x, dict) else {'texto': x} for x in itens]}])
        return so([{'peca': 'recibo', 'itens': itens, 'total': d.get('total'), 'rotuloTotal': d.get('rotuloTotal')}])
    if t == 'pilha': return so([{'peca': 'pilha', 'itens': itens, 'total': d.get('total')}])
    if t == 'preco': return so([{'peca': 'preco', 'ancora': d.get('ancora'), 'preco': d.get('preco'), 'sub': d.get('sub')}], titulo=d.get('titulo') or 'Hoje, *por apenas*')
    if t == 'garantia': return so([{'peca': 'garantia', 'dias': d.get('dias'), 'texto': d.get('texto') or 'de garantia'}], titulo=d.get('titulo') or '*Risco zero* para você')
    if t == 'botao': return so([{'peca': 'botao', 'texto': d.get('botao') or 'Quero começar'}], titulo=d.get('texto') or 'Clique no botão *abaixo do vídeo*')
    return el


def em_papel(el):
    """No estilo Colagem tudo é colagem: os gráficos da Grade (numero, lista, preco...) viram peças de papel."""
    t, d = el['tipo'], dict(el.get('dados') or {})
    so = lambda *p: {**el, 'tipo': 'colagem', 'como': t, 'dados': {**{k: d[k] for k in ('papel', 'pessoa', 'lado') if k in d}, 'itens': [{k: v for k, v in q.items() if v} for q in p if q]}}
    itens = [x if isinstance(x, dict) else {'texto': x} for x in d.get('itens') or []]
    lim = lambda x: re.sub(r'\*', '', str(x or ''))
    if t == 'colagem' or t not in TELA_CHEIA | {'letreiro', 'palavra'} or t == 'mapa': return el
    if t == 'cena': return so({'peca': 'etiqueta', 'texto': d['titulo']} if d.get('titulo') and len(d.get('pecas') or []) < 3 else None, *(d.get('pecas') or []))
    if t == 'numero': return so({'peca': 'valor', 'valor': d.get('numero'), 'sub': d.get('sub') or d.get('rotulo')})
    if t in ('frase', 'icone'): return so({'icone': d['icone'], 'texto': d.get('texto')} if d.get('icone') else {'peca': 'etiqueta', 'texto': d.get('texto'), 'sub': d.get('sub')})
    if t == 'passo': return so({'peca': 'passo', 'numero': d.get('numero'), 'texto': d.get('texto'), 'sub': d.get('sub')})
    if t == 'metodo': return so({'peca': 'etiqueta', 'texto': d.get('nome'), 'sub': d.get('sub') or d.get('rotulo')})
    if t in ('lista', 'pilha', 'cartao', 'linha'):
        return so({'peca': 'lista', 'titulo': d.get('titulo'), 'itens': itens, 'total': d.get('total'), 'rotuloTotal': d.get('rotuloTotal')})
    if t == 'comparacao': return so({'peca': 'carimbo', 'texto': (d.get('a') or {}).get('valor'), 'sub': lim((d.get('a') or {}).get('rotulo'))},
                                    {'peca': 'carimbo', 'texto': (d.get('b') or {}).get('valor'), 'sub': lim((d.get('b') or {}).get('rotulo'))})
    if t == 'bolinhas': return so({'peca': 'publico', 'total': d.get('total'), 'marcadas': d.get('marcadas')})
    if t == 'preco': return so({'peca': 'valor', 'ancora': d.get('ancora'), 'valor': 'R$ ' + re.sub(r'^R\$\s*', '', str(d.get('preco') or '')), 'sub': d.get('sub'), 'objeto': 'caixa'})
    if t == 'garantia': return so({'peca': 'carimbo', 'texto': 'Garantia', 'sub': f"{d.get('dias', '')} dias".strip()})
    if t == 'botao': return so({'peca': 'tecla', 'texto': d.get('botao') or 'Quero começar'})
    if t == 'letreiro': return so({'peca': 'etiqueta', 'texto': d.get('nome'), 'sub': d.get('credencial')})
    if t == 'palavra': return so({'peca': 'etiqueta', 'texto': d.get('texto')})
    return so({k: v for k, v in d.items()})


def na_mao(el):
    """No Rabisco tudo é escrito à mão: preço, garantia, lista e os outros gráficos viram desenho na faixa de cima."""
    t, d = el['tipo'], dict(el.get('dados') or {})
    if t not in TELA_CHEIA - CENAS - {'mapa'}: return el
    lim = lambda x: re.sub(r'\*', '', str(x if x is not None else '')).strip()
    nome = lambda x: lim(x.get('texto') or x.get('nome') or x.get('titulo')) if isinstance(x, dict) else lim(x)
    itens, marcas, tit = d.get('itens') or [], list(el.get('etapas') or []), None
    pula = 0                                                # a primeira etapa da Grade é só o fundo ou o título: à mão, ela não existe
    if t == 'preco':
        pula = not d.get('ancora')
        its = [{'texto': lim(d.get('ancora')), 'risca': True}, {'texto': 'R$ ' + re.sub(r'^R\$\s*', '', lim(d.get('preco'))), 'liga': 'seta', 'grande': True, 'circula': True},
               {'texto': lim(d.get('sub')), 'liga': 'nada', 'pequeno': True}]
    elif t == 'garantia': its = [{'icone': 'escudo', 'texto': f"{lim(d.get('dias'))} dias", 'circula': True}, {'texto': lim(d.get('texto')) or 'de garantia', 'liga': 'nada'}]
    elif t == 'botao': its = [{'texto': lim(d.get('chamado')) or 'clique aqui', 'balao': True}]
    elif t == 'numero':
        pula = not d.get('rotulo')
        its = [{'texto': lim(d.get('rotulo'))}, {'texto': lim(d.get('numero')), 'liga': 'nada', 'grande': True, 'circula': True}, {'texto': lim(d.get('sub')), 'liga': 'nada'}]
    elif t == 'passo': its = [{'texto': lim(d.get('numero')), 'grande': True, 'circula': True}, {'texto': lim(d.get('texto')), 'liga': 'nada', 'marca': True}]
    elif t == 'metodo':
        pula = not d.get('rotulo')
        its = [{'texto': lim(d.get('rotulo'))}, {'texto': lim(d.get('nome')), 'liga': 'igual', 'caixa': True}, {'texto': lim(d.get('sub')), 'liga': 'nada'}]
    elif t == 'frase': its = [{'icone': d.get('icone'), 'texto': lim(d.get('texto'))}, {'texto': lim(d.get('sub')), 'liga': 'seta'}]
    elif t == 'icone': its = [{'icone': d.get('icone')}, {'texto': lim(d.get('texto')), 'liga': 'nada'}]
    elif t == 'bolinhas':
        tit, its = lim(d.get('titulo')), [{'texto': f"{lim(d.get('marcadas') or d.get('total'))} de {lim(d.get('total'))}", 'grande': True, 'circula': True}]
        pula = 1
    elif t == 'comparacao':
        lado = lambda k: '\n'.join(filter(None, (lim((d.get(k) or {}).get('valor')), lim((d.get(k) or {}).get('rotulo')))))
        tit, its = lim(d.get('titulo')), [{'texto': lado('a')}, {'texto': lado('b'), 'liga': 'nada', 'circula': True}]
    elif t == 'prova':
        pula, tit = 1, lim(d.get('nome'))
        its = [{'texto': '\n'.join(filter(None, (lim(x.get('numero')), lim(x.get('rotulo'))))), 'liga': 'nada', 'marca': True} for x in itens[:3]]
    else:                                                   # lista, pilha, linha, cartao
        pula, tit = t in ('linha', 'cartao'), lim(d.get('titulo'))
        its = [{**({'icone': x['icone']} if isinstance(x, dict) and x.get('icone') else {'icone': d.get('icone', 'pasta')} if t == 'linha' else {'numero': k + 1} if t == 'lista' else {'icone': 'check'} if t == 'pilha' else {}),
                'texto': nome(x) + (f" {lim(x['valor'])}" if t == 'cartao' and isinstance(x, dict) and x.get('valor') else ''), 'liga': 'seta' if t == 'linha' else 'nada'} for k, x in enumerate(itens)]
        if d.get('total'): its.append({'texto': lim(d['total']), 'liga': 'igual', 'risca': t == 'pilha', 'marca': t == 'cartao', 'grande': True})
    its = [{k: v for k, v in i.items() if v} for i in its if i.get('texto') or i.get('icone')]
    cheio = d.get('lugar') in ('cheio', 'cheia') or len(its) > 3             # mais de três não cabem na faixa de cima
    if t == 'lista': its = [{**i, 'quebra': True} for i in its]              # um item por linha: lado a lado a letra ficaria pequena
    novo = {**el, 'tipo': 'rabisco', 'como': t, 'dados': {**({'titulo': tit} if tit else {}), 'lugar': 'cheio' if cheio else 'topo', 'itens': its}}
    if marcas: novo['etapas'] = marcas[1:] if pula and len(marcas) > len(its) else marcas
    return novo


PAPEIS = ['quadriculado', 'pautado', 'listras', 'riscas', 'noite', 'bolinhas']


def enche_colagem(plano, linha):
    """Na Colagem o vídeo inteiro é papel, menos nos trechos marcados como "rosto" (ou com B-roll). Cada cena fica até a próxima; o que sobrar
    ganha uma cena sozinha, só com a pessoa e a legenda, trocando de papel a cada 4 ou 5 segundos."""
    vis = sorted([e for e in plano['elementos'] if e['tipo'] in AUTOMATICOS], key=lambda e: tempo_elemento(e, linha)[0])
    extra, t = [], 0.0

    def vazias(a, b):
        n = max(1, round((b - a) / 4.6))
        for k in range(n):
            extra.append({'id': f'_p{len(extra) + 1:02d}', 'tipo': 'colagem', 'em': round(a + (b - a) * k / n, 3), 'duracao': round((b - a) / n + .001, 3), 'dados': {'itens': []}})
    for k, e in enumerate(vis + [None]):
        a = tempo_elemento(e, linha)[0] if e else linha.total
        if e and not k and .05 < a < 1.2:                      # a fala demora um instante para começar: a primeira cena já abre o vídeo
            e['duracao'] = round(tempo_elemento(e, linha)[1], 3); e.pop('palavra', None); e['em'] = a = 0
        if a - t > .05:
            ant = vis[k - 1] if k else None
            if ant and ant['tipo'] == 'colagem' and a - t <= 3 and a - tempo_elemento(ant, linha)[0] <= 9:
                ant['duracao'] = round(a - tempo_elemento(ant, linha)[0] + .001, 3)
            elif a - t < 1 and ant and ant['tipo'] in ('colagem', 'rosto'): ant['duracao'] = round(a - tempo_elemento(ant, linha)[0] + .001, 3)
            else: vazias(t, a)
        if e: t = max(t, tempo_elemento(e, linha)[1])
    plano['elementos'] = sorted(plano['elementos'] + extra, key=lambda e: tempo_elemento(e, linha)[0])
    # papel de cada cena: na ordem, sem repetir o da anterior
    n = ant = None
    for i, e in enumerate([e for e in plano['elementos'] if e['tipo'] == 'colagem']):
        d = e['dados'] = dict(e.get('dados') or {})
        n = 0 if n is None else n + 1
        if d.get('papel') not in PAPEIS:
            while PAPEIS[n % len(PAPEIS)] == ant: n += 1
            d['papel'] = PAPEIS[n % len(PAPEIS)]
        ant = d['papel']; e['vez'] = i


def palco(el, fmt, pessoa=None):
    """Onde fica cada coisa numa cena de colagem (medido na referência 05): a área dos objetos, a legenda e a pessoa.
    pessoa: medidas de recortar.py (o quanto o cabelo desce depois do queixo, em alturas de cabeça)."""
    d = el.get('dados') or {}; its = (d.get('itens') or [])[:4]; vez = el.get('vez', 0); V = fmt == 'vertical'
    nomes = [i.get('peca') for i in its]
    modo = d.get('pessoa') if d.get('pessoa') in ('corpo', 'cabeca', 'nenhuma') else None
    if 'notebook' in nomes and not next(i for i in its if i.get('peca') == 'notebook').get('imagem') and len(its) == 1: modo = 'tela'
    alto = any(i.get('peca') == 'valor' and i.get('objeto') for i in its) or d.get('alto')
    modo = modo or ('cabeca' if alto or its and vez % 3 == 1 else 'corpo')
    desce = (pessoa or {}).get('desce', 0)                      # o cabelo passa do queixo: 1 = uma altura de cabeça
    lado = d.get('lado') if d.get('lado') in ('esquerda', 'direita') else ('direita', 'esquerda')[vez % 2]
    p = {'modo': modo, 'lado': None, 'solto': None}
    if V:
        if not its:
            grande = vez % 3 == 2 and modo == 'corpo'
            p.update(area=None, legenda=(540, 520 if grande else 775), x=540, chin=1075 if grande else 1215, alt=400 if grande else 335)
            if modo == 'cabeca': p.update(legenda=(540, 640), chin=1330, alt=520)
        elif modo == 'tela': p.update(area=(80, 230, 920, 700), legenda=(540, 1080), x=540, chin=0, alt=0)
        elif modo == 'nenhuma': p.update(area=(80, 260, 920, 1000), legenda=(540, 1420), x=540, chin=0, alt=0)
        elif len(its) >= 3 and all(n not in LARGAS for n in nomes):
            p.update(modo='corpo', area=(60, 170, 960, 510), legenda=(540, 790), x=720, chin=1270, alt=350, solto=(50, 1080, 420, 640, 2))      # três objetos soltos: sempre o corpinho
        elif len(its) >= 2 and nomes[-1] not in LARGAS and all(n in LARGAS for n in nomes[:-1]):
            # a peça em cima, a cabeça à esquerda e o objeto ao lado dela
            p.update(modo='cabeca', area=(90, 220 if len(its) > 2 else 200, 900, 960 if len(its) > 2 else 740), legenda=(430, 1290 if len(its) > 2 else 1060), x=310, alt=350)
            t = p['legenda'][1] + 95
            p.update(chin=round(max(t + 350, min(1740, 1950 - desce * 350))), solto=(570, t, 460, 440, len(its) - 1))
        else:
            a = (80, 170, 920, 1010 if alto else 700)
            leg = a[1] + a[3] + 100
            topo = leg + 105
            p.update(area=a, legenda=(540, leg), x=540, alt=290 if modo == 'corpo' else 350)
            p['chin'] = topo + p['alt'] if modo == 'corpo' else round(max(topo + p['alt'], min(1740, 1950 - desce * p['alt'])))
    else:
        x = 1500 if lado == 'direita' else 420
        meio = 620 if lado == 'direita' else 1300
        if modo == 'tela': p.update(area=(410, 90, 1100, 720), legenda=(960, 920), x=960, chin=0, alt=0)
        elif modo == 'nenhuma': p.update(area=(260, 90, 1400, 720), legenda=(960, 920), x=960, chin=0, alt=0)
        else:
            p.update(area=(meio - 520, 80, 1040, 730) if its else None, legenda=(meio, 915 if its else 540), x=x, lado=lado)
            if modo == 'corpo': p.update(alt=320, chin=410)
            else: p.update(alt=470, chin=round(max(660, min(860, 1110 - desce * 470))))
    if its and any(n == 'regua' for n in nomes) and V and len(its) == 1: p['area'] = (p['area'][0], 380, p['area'][2], 480)
    return p


def tela_do_notebook(area):
    """A tela do computador desenhado (assets/colagem.css, .not): centro, topo e base, para a pessoa ao vivo entrar nela."""
    x, y, w, h = area
    te = .84 * w / 1.5
    topo = y + (h - te - 44) / 2
    return x + w / 2, topo + 18, topo + te - 18


# itens que ocupam a largura toda (os outros são objetos soltos, que cabem dois lado a lado)
LARGAS = {'regua', 'perfil', 'notebook', 'busca', 'apps', 'chaves', 'lista', 'calendario', 'valor', 'etiqueta', 'passo'} | (PECAS - {'celular'})


def ler_plano(pasta):
    """O plano pronto para desenhar e montar (o checar_teto.py e o mapa.py leem o plano.json como foi escrito)."""
    plano = ler(os.path.join(pasta, 'plano.json'))
    est = plano.get('estilo') if plano.get('estilo') in ESTILOS else 'grade'
    arq = [os.path.join(pasta, n) for n in ('segmentos.json', 'palavras.json')]
    if all(map(os.path.exists, arq)): poe_duracao(plano, Linha(ler(arq[0]), ler(arq[1])))
    plano['elementos'] = [normaliza(e, est) for e in plano['elementos']]
    if est == 'colagem':
        if not all(map(os.path.exists, arq)): sys.exit('Falta segmentos.json ou palavras.json: rode aproveitar.py e cortar.py antes.')
        enche_colagem(plano, Linha(ler(arq[0]), ler(arq[1])))
    if est == 'cenario':
        for i, e in enumerate([e for e in plano['elementos'] if e['tipo'] == 'cenario']): e['vez'] = i
    return plano


def _etapas(el):
    d, t = el.get('dados') or {}, el['tipo']
    if t in CENAS - {'cena'}: return partes({**d, 'peca': t})
    if t == 'cena': return max(1, sum(map(partes, pecas(el))))
    if t == 'colagem': return sum(map(partes_papel, pecas(el)))
    if t == 'cenario': return 1
    if t == 'lista': return max(1, len(d.get('itens', [])))
    if t == 'pilha': return len(d.get('itens', [])) + (1 if d.get('total') else 0)
    if t == 'numero': return 1 + bool(d.get('numero')) + bool(d.get('sub'))
    if t in ('comparacao', 'passo', 'garantia'): return 2
    if t == 'preco': return 2 + bool(d.get('sub'))
    if t == 'metodo': return 2 + bool(d.get('sub'))
    if t == 'frase': return 1 + bool(d.get('sub'))
    if t == 'icone': return 2
    if t == 'bolinhas': return 2
    if t == 'linha': return 1 + len(d.get('itens', [])[:5])
    if t == 'cartao':
        # recibo: o papel, uma etapa por linha e o total; ficha: o título e uma etapa por linha
        if d.get('formato') == 'ficha': return 1 + len(d.get('itens', [])[:4])
        return 1 + len(d.get('itens', [])[:6]) + bool(d.get('total'))
    if t == 'rabisco':
        # itens com "pronto" já aparecem desenhados (a lista do quadro que volta com um item a mais): não contam como etapa
        its = d.get('itens', [])[:limite_rabisco(d)]
        return max(1, len([i for i in its if not i.get('pronto')]))
    return 1


LIMITE = {'celular': 5, 'barras': 5, 'chaves': 4, 'pilulas': 5, 'pessoas': 4, 'cartoes': 2, 'opcoes': 3, 'colagem': 3}


def partes_titulo(texto):
    """O título do cenário entra pedaço por pedaço: cada palavra, com *a palavra-chave* inteira numa parte só."""
    import re
    return re.findall(r'\*[^*]+\*[^\s*]*|[^\s*]+', texto or '')


# Quadros parciais de cada etapa (quantos, e em quantos segundos passam): é o que faz a cena se montar na frente da pessoa
TRACO = {'rabisco': (7, 0.6)}
# as peças: a letra digitada, a curva desenhada, o ponteiro andando; as outras só chegam (crescendo de 90% a 100%)
TRACO_PECA = {'janela': (14, 1.2), 'curva': (14, 1.2), 'barras': (6, 0.45), 'medidor': (10, 0.8), 'icones': (12, 1.1), 'orbita': (10, 0.9),
              'publico': (12, 1.1), 'calendario': (12, 1.2), 'relogio': (12, 1.1), 'busca': (10, 0.9), 'comentario': (10, 0.9), 'numero': (10, 0.7),
              'interruptor': (5, 0.3), 'riscado': (4, 0.2), 'opcoes': (7, 0.5), 'vagas': (10, 0.9), 'botao': (6, 0.5),
              'regua': (14, 1.3), 'valor': (10, 0.8), 'perfil': (4, 0.17), 'tecla': (7, 0.6), 'lista': (4, 0.2)}
CHEGA = (4, 0.17)
CONTAGEM = (8, 0.6)   # número que conta até o valor


def peca_da_etapa(el, k):
    """A peça que entra na etapa k (a partir de 1) e qual parte dela."""
    for p in pecas(el):
        n = partes_papel(p) if el['tipo'] == 'colagem' else partes(p)
        if k <= n: return p, k
        k -= n
    return None, k


def quadros(el, k):
    """(quantos quadros parciais a etapa k tem, em quanto tempo passam). Número e recibo da Grade têm a contagem à parte."""
    if tem_carimbo(el) and k == etapas(el): return 2, 0.1
    if el['tipo'] in ('cena', 'colagem'):
        p, j = peca_da_etapa(el, k)
        if not p: return 0, 0
        if j > 1 and p.get('peca') in ('curva', 'medidor', 'numero', 'interruptor'): return CHEGA   # a segunda parte é só o rótulo
        return TRACO_PECA.get(p.get('peca'), CHEGA)
    return TRACO.get(el['tipo'], (0, CONTAGEM[1]))


MAPA_MAX = 9  # cenas numa folha do mapa; mais que isso, a letra fica pequena demais quando a câmera se afasta


def cenas_do_mapa(el, plano, pasta):
    """As cenas de rabisco que o mapa junta, na ordem em que aparecem: as de dados.cenas, ou as que vêm antes dele (as 9 últimas)."""
    d = el.get('dados') or {}
    rab = [e for e in plano['elementos'] if e['tipo'] == 'rabisco']
    if d.get('cenas'):
        por_id = {e['id']: e for e in rab}
        return [por_id[i] for i in d['cenas'] if i in por_id][:MAPA_MAX]
    seg, pal = os.path.join(pasta, 'segmentos.json'), os.path.join(pasta, 'palavras.json')
    linha = Linha(ler(seg), ler(pal)) if os.path.exists(seg) and os.path.exists(pal) else None
    quando = (lambda e: tempo_elemento(e, linha)[0]) if linha else (lambda e: e.get('palavra', 0))
    return sorted([e for e in rab if quando(e) < quando(el)], key=quando)[-MAPA_MAX:]


def limite_rabisco(d):
    """Quantos desenhos cabem num rabisco: 3 na faixa de cima, 6 na tela toda."""
    return 6 if d.get('lugar') == 'cheio' else 3


# Os estilos de edição. Esta skill usa rabisco, colagem, cenario e sem-rosto (references/estilos/); grade e quadro são do vídeo deitado.
ESTILOS = {
    # fortes: gráfico em tela cheia + rabisco, por minuto; 'abre': o mesmo no primeiro minuto e no mecanismo do problema
    'grade':   {'nome': 'Grade',   'fortes': 2, 'abre': 3, 'gancho': 2, 'rabisco_max': 15},
    # rabisco: vídeo curto vai no ritmo da referência 02, uma cena a cada 5 a 8 s
    'rabisco': {'nome': 'Rabisco', 'fortes': 12, 'abre': 12, 'gancho': 6, 'rabisco_max': 12},
    'quadro':  {'nome': 'Quadro',  'fortes': 3, 'abre': 4, 'gancho': 2, 'rabisco_max': 20},
    # colagem: o papel cobre o vídeo inteiro, com objetos novos a cada 3 a 6 s; quem limita é a duração de cada cena
    'colagem': {'nome': 'Colagem', 'fortes': 16, 'abre': 18, 'gancho': 10, 'rabisco_max': 12},
    'cenario': {'nome': 'Cenário desenhado', 'fortes': 5, 'abre': 6, 'gancho': 3, 'rabisco_max': 12},
    # sem rosto: as cenas cobrem o vídeo inteiro, uma emendada na outra; quem limita é a duração de cada cena
    'sem-rosto': {'nome': 'Sem rosto', 'fortes': 12, 'abre': 12, 'gancho': 6, 'rabisco_max': 20},
}


def estilo(pasta):
    """'grade' (padrão), 'rabisco', 'quadro', 'sem-rosto', 'colagem' ou 'cenario': o que estiver em plano.json."""
    arq = os.path.join(pasta, 'plano.json')
    e = ler(arq).get('estilo') if os.path.exists(arq) else None
    return e if e in ESTILOS else 'grade'


# O visual do Sem rosto (campo "visual" do plano.json) e os fundos de cada um. Medidos nas referências da 04.
VISUAIS_SR = {
    'luz': ['escuro'],                                         # quase preto, com feixes de luz na cor da marca; o mesmo do começo ao fim
    'editorial': ['azul', 'creme', 'verde', 'lilas'],          # tons claros com círculos grandes e título serifado
    'blocos': ['noite', 'papel', 'marca', 'papel'],            # cada bloco num fundo: escuro com brilho no meio, papel com pontinhos
}


# Estilos com legenda própria, desenhada no navegador com a letra do estilo (os outros usam a legenda .ass padrão)
LEGENDA_PROPRIA = {'sem-rosto', 'colagem', 'cenario'}
# meio da legenda na altura do quadro, em pé e deitado; medido nas referências
LEGENDA_Y = {'luz': (1455, 962), 'editorial': (1455, 962), 'blocos': (1222, 962), 'colagem': (985, 930), 'cenario': (1400, 930)}
FAIXA_LEGENDA = 300   # altura da tira em que a legenda é desenhada


def visual(plano):
    return plano.get('visual') if plano.get('visual') in VISUAIS_SR else 'luz'


def tema(el, plano, linha=None):
    """Fundo da cena no estilo Sem rosto. Sem dados.fundo, segue a ordem do visual: por bloco, ou a cada 2 cenas no editorial."""
    ordem = VISUAIS_SR[visual(plano)]
    f = (el.get('dados') or {}).get('fundo')
    if f in ordem or f == 'alerta': return f
    f = {'claro': 'papel', 'escuro': 'noite', 'cor': 'marca'}.get(f)          # nomes antigos
    if f in ordem: return f
    quando = (lambda x: linha.da_palavra(x['palavra']) if 'palavra' in x else float(x['em'])) if linha else (lambda x: x.get('palavra', 0))
    if visual(plano) == 'editorial':
        n = len([e for e in plano['elementos'] if e['tipo'] in TELA_CHEIA and quando(e) < quando(el) - 0.01]) // 2
    else:
        n = max(0, len([b for b in plano.get('blocos', []) if quando(b) <= quando(el) + 0.01]) - 1)
    return ordem[n % len(ordem)]


def ler(caminho):
    with open(caminho, encoding='utf-8') as f:
        return json.load(f)


def gravar(caminho, dados):
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def ffmpeg():
    exe = shutil.which('ffmpeg')
    if not exe:
        sys.exit('ffmpeg não encontrado. No Windows: winget install Gyan.FFmpeg ; no Mac: brew install ffmpeg')
    return exe


def chrome():
    cand = [shutil.which(n) for n in ('chrome', 'google-chrome', 'chromium', 'msedge')]
    cand += [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
             r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
             r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
             '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
             '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    for c in cand:
        if c and os.path.exists(c):
            return c
    sys.exit('Chrome ou Edge não encontrado: os gráficos são desenhados com o navegador sem janela.')


def letra_local(url, pasta):
    """Baixa a letra do Google Fonts uma vez por projeto e a embute numa folha de estilo (graficos/_letra-*.css). O navegador sem janela não
    espera a letra chegar pela internet: sem isso, o texto podia ser medido, ou fotografado, com outra letra. Sem internet, devolve o próprio endereço."""
    if not str(url).startswith('https://fonts.googleapis.com/'): return url
    import base64, hashlib, pathlib, urllib.request
    arq = os.path.join(pasta, 'graficos', f'_letra-{hashlib.sha1(url.encode()).hexdigest()[:10]}.css')
    if not os.path.exists(arq):
        # o endereço do navegador faz o Google mandar o formato compacto (woff2)
        pega = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'}), timeout=15).read()
        try:
            css = pega(url).decode('utf-8')
            partes_ = re.findall(r'/\* ([\w-]+) \*/\s*(@font-face \{.*?\})', css, re.S) or [('latin', css)]
            css = '\n'.join(b for nome, b in partes_ if nome in ('latin', 'latin-ext'))
            css = re.sub(r'url\((https:[^)]+)\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode(pega(m[1])).decode() + ')', css)
            if 'base64' not in css: return url
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            with open(arq, 'w', encoding='utf-8') as f: f.write(css)
        except Exception:
            return url
    return pathlib.Path(arq).resolve().as_uri()


FOLGA = 200


def foto(pagina, png, largura, altura, apara=False):
    """O navegador sem janela abre a página e salva a imagem. Tenta de novo se ele falhar ou empacar (acontece com muitos ao mesmo tempo).
    A janela é pedida mais alta que a página: o navegador desconta a barra dele da altura e pinta essa faixa de baixo às pressas,
    às vezes com buracos. A imagem sai com a sobra embaixo: quem chama recorta, ou passa apara=True."""
    alvo = png + '.folga.png' if apara else png
    for vez in range(3):
        if os.path.exists(alvo): os.remove(alvo)
        abre([chrome(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
              f'--window-size={largura},{altura + FOLGA}', '--default-background-color=00000000', '--virtual-time-budget=4000',
              '--allow-file-access-from-files', f'--screenshot={alvo}', pagina])
        if os.path.exists(alvo) and os.path.getsize(alvo):
            if apara:
                recorta(alvo, [png], largura, altura, 1); os.remove(alvo)
            return
    sys.exit(f'O navegador não gravou {png}. Rode de novo.')


def abre(args, limite=60):
    """Roda o navegador com limite de tempo: se ele empaca, os processos que ele abriu são encerrados e quem chamou tenta de novo."""
    nt = os.name == 'nt'
    p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=not nt)
    try: p.wait(limite)
    except subprocess.TimeoutExpired:
        if nt: subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)
        else:
            import signal
            os.killpg(p.pid, signal.SIGKILL)
        p.wait()


def recorta(junto, itens, w, h, col):
    """Corta uma imagem em grade (col colunas de w x h) nos arquivos de itens."""
    n = len(itens)
    corta = f'[0:v]format=rgba,split={n}' + ''.join(f'[s{i}]' for i in range(n)) + ';' + \
            ';'.join(f'[s{i}]crop={w}:{h}:{i % col * w}:{i // col * h}[o{i}]' for i in range(n))
    rodar([ffmpeg(), '-y', '-hide_banner', '-loglevel', 'error', '-i', junto, '-filter_complex', corta] +
          [x for i, png in enumerate(itens) for x in ('-map', f'[o{i}]', '-frames:v', '1', '-update', '1', png)])


def rodar(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        sys.exit('Falhou: ' + ' '.join(map(str, args[:6])) + ' ...\n' + r.stderr[-1500:])
    return r


def duracao(video):
    import re
    r = subprocess.run([ffmpeg(), '-hide_banner', '-i', video], capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r.stderr)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0


def tem_imagem(video):
    """False quando o arquivo é só áudio (estilo Sem rosto gravado no gravador do celular). Capa de mp3 não conta."""
    r = subprocess.run([ffmpeg(), '-hide_banner', '-i', video], capture_output=True, text=True, encoding='utf-8', errors='replace')
    return any('Video:' in l and 'attached pic' not in l for l in r.stderr.splitlines())


def em_paralelo(tarefas, quantos=None):
    """Roda funções ao mesmo tempo (Chrome e ffmpeg são processos à parte) e devolve os resultados em ordem."""
    from concurrent.futures import ThreadPoolExecutor
    quantos = quantos or max(1, min(6, (os.cpu_count() or 4) // 3))
    with ThreadPoolExecutor(quantos) as ex:
        futuros = [ex.submit(t) for t in tarefas]
        try:
            return [f.result() for f in futuros]
        except BaseException:
            for f in futuros: f.cancel()
            raise


class Linha:
    """Converte tempo do vídeo gravado em tempo do vídeo cortado (e índice de palavra em tempo)."""
    def __init__(self, segmentos, palavras=None):
        self.seg = segmentos['segmentos']
        self.pal = palavras or []

    def saida(self, t):
        for s in self.seg:
            if s['ini'] <= t <= s['fim']:
                return s['saida'] + (t - s['ini'])
        # tempo cortado: vai para o começo do próximo trecho mantido
        for s in self.seg:
            if s['ini'] > t:
                return s['saida']
        return self.seg[-1]['saida'] + self.seg[-1]['fim'] - self.seg[-1]['ini']

    def da_palavra(self, i):
        return self.saida(self.pal[i]['s'])

    @property
    def total(self):
        s = self.seg[-1]
        return s['saida'] + s['fim'] - s['ini']


# palavra curta que abre uma frase: no título do cenário ela vai pequena, na primeira linha
ABRE = {'e', 'o', 'a', 'os', 'as', 'um', 'uma', 'de', 'do', 'da', 'dos', 'das', 'em', 'no', 'na', 'nos', 'nas', 'que', 'se', 'com', 'por', 'pra', 'para', 'ao', 'mas',
        'isso', 'esse', 'essa', 'este', 'esta', 'é', 'eu', 'ele', 'ela', 'você', 'seu', 'sua', 'meu', 'minha', 'são', 'foi', 'só', 'já', 'até', 'como', 'quando', 'então', 'porque', 'ou', 'te', 'me'}


def falas(segs, pal, linha):
    """As palavras que ficaram no vídeo cortado, com o tempo delas: [(palavra, começo, fim)]."""
    fora = set(segs.get('removidas', []))
    ficam = {i for s in segs['segmentos'] for i in range(s['de'], s['ate'] + 1)} - fora
    return [(p['w'], linha.saida(p['s']), linha.saida(p['e'])) for p in pal if p['i'] in ficam and p['w']]


def roteiro_cenario(el, t0, t1, segs, pal, linha, largo=11, linhas_max=3):
    """O que acontece numa cena do Cenário desenhado: as telas do título, os rabiscos e a hora em que a cena vira um cartão.
    O título são as palavras da própria fala, em telas de 2 a 6 palavras; "texto" troca por um título fixo, que entra na fala dele.
    Devolve {'telas': [{'a','b','linhas':[{'palavras':[(texto, tempo)], 'pequena', 'marca'}]}], 'rabiscos': [(nome, a, b)], 'cartao': tempo ou None}."""
    d = el.get('dados') or {}
    limpo = lambda w: re.sub(r'[*]|[.,;:]+$', '', w)
    fim_util = t1 - .1
    if d.get('texto'):
        ws = d['texto'].split(); marcas = el.get('etapas') or []; ts = []
        ditas = [(re.sub(r'\W', '', w.lower()), a) for w, a, _ in falas(segs, pal, linha) if t0 - .05 <= a < t1]
        na_fala, q = [], -1                                    # o título inteiro foi dito, na ordem? Então cada palavra entra na hora dela
        for w in ws:
            q = next((i for i, (x, _) in enumerate(ditas) if i > q and x == re.sub(r'\W', '', w.lower())), None)
            if q is None: break
            na_fala.append(ditas[q][1])
        junto = len(na_fala) == len(ws) and na_fala[-1] - na_fala[0] < .9 * len(ws)
        for k in range(len(ws)):                               # cada palavra na etapa dela, ou quando é dita, ou uma atrás da outra
            ts.append(max(t0 + .3, linha.da_palavra(marcas[k]) if k < len(marcas) else na_fala[k] if junto else (ts[-1] + .28 if ts else t0 + .45)))
        grupos = [list(zip(ws, ts))]
    else:
        def cheio(g):                                          # as palavrinhas do começo vão pequenas, em cima: não contam
            n = 0
            while n < min(3, len(g) - 1) and limpo(g[n][0]).lower() in ABRE: n += 1
            return len(g) - n > 5 or sum(len(x) + 1 for x, _ in g[n:]) - 1 > largo * 2 + 5
        frases, at, solta = [], [], 0
        for w, a, b in falas(segs, pal, linha):
            if a < t0 - .05 or a >= fim_util - .15: continue
            if at and (at[-1][0][-1] in '.!?;:' or (at[-1][0][-1] == ',' and sum(len(x) + 1 for x, _ in at) >= 9) or a - solta > .7): frases.append(at); at = []
            at.append((w, max(a, t0 + .12))); solta = b
        if at: frases.append(at)
        # frase comprida: reparte em telas parecidas, sem palavra de ligação no fim nem palavra sozinha
        grupos = []
        def reparte(f):
            if not cheio(f): return [f]
            melhor = min(range(1, len(f)), key=lambda k: abs(sum(len(x) for x, _ in f[:k]) - sum(len(x) for x, _ in f[k:])) + 9 * (limpo(f[k - 1][0]).lower() in ABRE)
                         + 9 * (k < 2 or len(f) - k < 2) + (30 if cheio(f[:k]) else 0))
            return reparte(f[:melhor]) + reparte(f[melhor:])
        for f in frases: grupos += reparte(f)
    telas = []
    for k, g in enumerate(grupos):
        ws = [(limpo(w), a, '*' in w or bool(re.search(r'\d', w))) for w, a in g]
        n = 0
        while n < min(3, len(ws) - 1) and ws[n][0].lower() in ABRE: n += 1
        if sum(len(w) for w, _, _ in ws[n:]) < 4: n = 0
        resto, linhas = ws[n:], []
        if n: linhas.append({'palavras': [(w, a) for w, a, _ in ws[:n]], 'pequena': True})
        total = sum(len(w) for w, _, _ in resto) + len(resto) - 1
        q = min(len(resto), max(1, -(-total // (largo + 1))), linhas_max)
        if q == 1 and len(resto) > 1 and total > largo: q = 2
        # reparte em q linhas de tamanho parecido
        from itertools import combinations
        tam = lambda x: sum(len(w) for w, _, _ in x) + len(x) - 1
        def custo(c):                                          # linhas parecidas, e a do número o mais curta possível (é a do marca-texto)
            p = [resto[i:j] for i, j in zip((0,) + c, c + (len(resto),))]
            return max(map(tam, p)) * 2 - min(map(tam, p)) + 1.6 * min([tam(x) for x in p if any(m for *_, m in x)], default=0)
        if q == 1 and len(resto) > 2 and any(m for *_, m in resto) and linhas_max > 1: q = 2
        cortes = min(combinations(range(1, len(resto)), q - 1), key=custo)
        for i, j in zip((0,) + cortes, cortes + (len(resto),)):
            linhas.append({'palavras': [(w, a) for w, a, _ in resto[i:j]], **({'marca': True} if any(m for *_, m in resto[i:j]) and not any(x.get('marca') for x in linhas) else {})})
        telas.append({'a': round(g[0][1], 3), 'b': round(grupos[k + 1][0][1] if k + 1 < len(grupos) else t1, 3), 'linhas': linhas})
    # rabiscos: os raios na planta e os brilhos no sofá quando a sala termina de se pintar; a seta para o título; as estrelas em volta da tela com marca-texto
    ra, u = [], t0 + 1.05
    if t1 - t0 > 2.4: ra += [('raios', u, min(u + 1.5, t1)), ('brilhos', u + .1, min(u + 1.6, t1))]
    if t1 - u - 1.9 > 1: ra.append(('seta', u + 1.9, min(u + 3.4, t1)))
    marcada = next((t for t in telas if any(x.get('marca') for x in t['linhas'])), None)
    if marcada and marcada['b'] - marcada['a'] > .7: ra.append(('estrelas', marcada['a'] + .25, marcada['b']))
    # a última tela pode virar um cartão sobre fundo escuro (uma cena sim, outra não, ou "cartao": true/false)
    quer = d.get('cartao', el.get('vez', 0) % 2 == 1)
    ult = next((t['a'] for t in reversed(telas[1:]) if t1 - t['a'] > 1.3), t0 + 2.2)
    return {'telas': telas, 'rabiscos': ra, 'cartao': round(ult, 3) if quer and t1 - ult > 1.2 and ult - t0 > 1.6 else None}


def poe_duracao(plano, linha):
    """Quem escreve o plano não precisa fazer conta: "ate" é a última palavra em que o elemento fica na tela, e no Sem rosto e na Colagem
    o elemento sem "duracao" vai até o próximo entrar (na Colagem, no máximo 6 s)."""
    est = plano.get('estilo')
    els = [e for e in plano['elementos'] if e['tipo'] not in MANUAIS]
    entra = sorted(tempo_elemento(e, linha)[0] for e in els)
    for e in els:
        t0 = tempo_elemento(e, linha)[0]
        if 'ate' in e: e['duracao'] = round(max(.5, linha.saida(linha.pal[e['ate']]['e']) + .15 - t0), 3)
        elif 'duracao' not in e and est in ('sem-rosto', 'colagem'):
            d = next((t for t in entra if t > t0 + .3), linha.total) - t0
            e['duracao'] = round(min(d, 6) if est == 'colagem' else d, 3)
        if est == 'sem-rosto':                                  # nunca fica tela vazia: a cena espera a próxima entrar
            prox = next((t for t in entra if t > t0 + .3), linha.total)
            if 0 < prox - t0 - float(e.get('duracao', 5)) < 3: e['duracao'] = round(prox - t0, 3)


def tempo_elemento(el, linha):
    """Início e fim do elemento no vídeo cortado. Aceita 'palavra' (índice) ou 'em' (segundos do vídeo cortado)."""
    t0 = linha.da_palavra(el['palavra']) if 'palavra' in el else float(el['em'])
    return t0, t0 + float(el.get('duracao', 5))


def medidas(video):
    """Largura e altura como o vídeo aparece na tela (celular grava deitado e marca a rotação)."""
    import re
    r = subprocess.run([ffmpeg(), '-hide_banner', '-i', video], capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'Video:.*?(\d{2,5})x(\d{2,5})', r.stderr)
    if not m:
        return 0, 0
    w, h = int(m[1]), int(m[2])
    rot = re.search(r'rotat(?:e|ion of)\s*:?\s*(-?\d+)', r.stderr)
    if rot and abs(int(rot[1])) % 180 == 90:
        w, h = h, w
    return w, h


def formato(pasta):
    """'vertical' (9:16), também quando a gravação é deitada. O 'horizontal' só sai se estiver escrito em plano.json."""
    arq = os.path.join(pasta, 'plano.json')
    f = ler(arq).get('formato') if os.path.exists(arq) else None
    return f if f in ('vertical', 'horizontal') else 'vertical'


def tela(fmt, rapido=False):
    """Tamanho do quadro final."""
    w, h = (1080, 1920) if fmt == 'vertical' else (1920, 1080)
    return (w // 2, h // 2) if rapido else (w, h)


def mmss(t):
    return f'{int(t // 60)}:{int(t % 60):02d}'
