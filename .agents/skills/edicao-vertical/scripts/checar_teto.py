"""Confere o plano contra o teto de edição (references/teto-edicao.md). Sai com código 1 se algo passa do teto.

Uso: python checar_teto.py pasta
Lê pasta/plano.json, pasta/segmentos.json e pasta/palavras.json; grava pasta/teto.json com o resultado.
O teto muda com o estilo do plano (references/estilos/). No Sem rosto e na Colagem, que cobrem o vídeo inteiro, o que se confere é o ritmo.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar, Linha, tempo_elemento, poe_duracao, mmss, estilo, formato, limite_rabisco, cenas_do_mapa, tem_carimbo, etapas, ESTILOS, MAPA_MAX, TELA_CHEIA, SOBRE_ROSTO, CENAS, RECORTE, LIMITE, ASSETS, PECAS, PAPEL, OBJETOS, PAPEIS, VISUAIS_SR

pasta = sys.argv[1]
plano = ler(os.path.join(pasta, 'plano.json'))
segs = ler(os.path.join(pasta, 'segmentos.json'))
pal = ler(os.path.join(pasta, 'palavras.json'))
linha = Linha(segs, pal)
poe_duracao(plano, linha)
EST = estilo(pasta)
E = ESTILOS[EST]
VERT = formato(pasta) == 'vertical'
SEM_ROSTO, COLAGEM, CENARIO = (EST == x for x in ('sem-rosto', 'colagem', 'cenario'))
blocos = sorted(plano.get('blocos', []), key=lambda b: b['palavra'])
for b in blocos:
    b['t'] = linha.da_palavra(b['palavra'])


def bloco_de(t):
    atual = None
    for b in blocos:
        if b['t'] <= t + 0.01:
            atual = b
    return atual['n'] if atual else 0


# desenhos à mão do Rabisco: o banco do desenho.js, mais os ícones simples do graficos.html
DESENHOS_MAO = set(re.findall(r"^  (\w+): ?(?:\[|boneco)", open(os.path.join(ASSETS, 'desenho.js'), encoding='utf-8').read(), re.M)) | \
    set(re.findall(r"^  (\w+):'<", open(os.path.join(ASSETS, 'graficos.html'), encoding='utf-8').read(), re.M))
DESIGN = ler(os.path.join(pasta, 'design.json')) if os.path.exists(os.path.join(pasta, 'design.json')) else {}
erros, avisos = [], []
if plano.get('estilo') not in ESTILOS:
    erros.append('Falta "estilo" no plano.json: rabisco, colagem, cenario ou sem-rosto.')
els = []
for el in plano['elementos']:
    t0, t1 = tempo_elemento(el, linha)
    els.append({**el, 't0': t0, 't1': t1, 'b': el.get('bloco') or bloco_de(t0)})
els.sort(key=lambda e: e['t0'])
visuais = [e for e in els if e['tipo'] in TELA_CHEIA | SOBRE_ROSTO | RECORTE | {'broll', 'dividida', 'rosto'}]
cheia = [e for e in els if e['tipo'] in TELA_CHEIA]
# rabisco tira a atenção do rosto como um gráfico: entra na conta por minuto (o mapa das cenas conta como uma cena)
fortes = sorted(cheia + [e for e in els if e['tipo'] == 'rabisco' or e['tipo'] in RECORTE], key=lambda e: e['t0'])

# 1. um elemento por vez
# a montagem tira o anterior quando o próximo entra; só é erro se o anterior ficar curto demais para ler
# o nome da pessoa fica embaixo e convive com o desenho à mão
juntos = lambda x, y: {x['tipo'], y['tipo']} == {'letreiro', 'rabisco'}
for x, y in zip(visuais, visuais[1:]):
    if y['t0'] < x['t1'] - 0.05 and not juntos(x, y):
        sobra = y['t0'] - x['t0']
        msg = f"{mmss(y['t0'])}: {y['id']} entra antes de {x['id']} acabar; {x['id']} fica {sobra:.1f} s."
        curto = 1.2 if COLAGEM else 2
        if not COLAGEM or sobra < curto:                       # na Colagem, uma cena emenda na outra
            (erros if sobra < curto and x['tipo'] in TELA_CHEIA | (RECORTE if COLAGEM else set()) else avisos).append(msg + (' Curto demais para ler.' if sobra < curto else ''))
        x['t1'] = y['t0']

# 2. gráficos em tela cheia por minuto (janela móvel de 60 s)
for e in fortes:
    janela = [x for x in fortes if e['t0'] <= x['t0'] < e['t0'] + 60]
    limite = E['abre'] if e['t0'] < 60 or e['b'] == 4 else E['fortes']
    if len(janela) > limite:
        nome = 'colagens' if COLAGEM else 'cenários' if CENARIO else 'cenas' if SEM_ROSTO else 'gráficos e rabiscos'
        erros.append(f"{mmss(e['t0'])}: {len(janela)} {nome} em 60 s (teto {limite} no estilo {E['nome']}).")
        break

def palavras(txt):
    return len(str(txt or '').replace('*', '').split())


def icones():
    """Nomes de desenho que existem: os da página dos gráficos, os das cenas e os que o design.json traz."""
    ds = os.path.join(pasta, 'design.json')
    if not ICONES:
        for arq in ('graficos.html', 'cenas.js'):
            ICONES.update(re.findall(r"([\w-]+):\s*'<", open(os.path.join(ASSETS, arq), encoding='utf-8').read()))
        ICONES.update((ler(ds).get('icones') or {}) if os.path.exists(ds) else {})
    return ICONES


ICONES = set()


def confere_peca(p, onde, e):
    """Uma peça: do campo "pecas" de uma cena, ou um item da colagem."""
    t, its = p.get('peca'), [x for x in p.get('itens') or []]
    existe = PECAS | (PAPEL | OBJETOS if e['tipo'] == 'colagem' or COLAGEM else set())
    if t and t not in existe:
        erros.append(f"{onde}: não existe a peça '{t}'. Use uma das de references/plano.md: {', '.join(sorted(existe))}.")
    if t in LIMITE and not (t == 'celular' and COLAGEM and not its) and not (2 if t == 'barras' else 1) <= len(its) <= LIMITE[t]:
        erros.append(f"{onde}: '{t}' tem {len(its)} itens (de {2 if t == 'barras' else 1} a {LIMITE[t]}).")
    for k in ('imagem', 'foto'):
        if p.get(k) and not os.path.exists(os.path.join(pasta, p[k])):
            avisos.append(f"{onde}: falta a foto {p[k]}; vai para a lista do que conseguir.")
    nomes = [p.get('icone')] + [x.get('icone') if isinstance(x, dict) else x if t in ('apps', 'orbita', 'icones') else None for x in its]
    for n in nomes:
        if n and n not in icones():
            erros.append(f"{onde}: não existe o desenho '{n}'. Use um dos nomes de references/plano.md, ou uma imagem.")
    if t == 'curva' and not p.get('pontos') and p.get('sentido') not in ('sobe', 'desce'):
        erros.append(f"{onde}: a curva precisa de 'sentido' (sobe ou desce) ou de 'pontos'.")
    if t == 'medidor' and not isinstance(p.get('valor'), (int, float)):
        erros.append(f"{onde}: o medidor precisa de 'valor', de 0 a 100.")
    if t == 'regua' and p.get('valor') is not None and not isinstance(p['valor'], (int, float)):
        erros.append(f"{onde}: a régua precisa de 'valor' em número, de 0 a 100 (até onde a barra enche).")
    longas = {'janela': 7, 'celular': 7, 'pilulas': 6, 'lista': 6, 'chaves': 5}
    for x in p.get('linhas') or its:
        x = (x.get('texto') or x.get('nome')) if isinstance(x, dict) else x
        if t in longas and palavras(x) > longas[t]:
            erros.append(f"{onde}: '{x}' passa de {longas[t]} palavras.")


def confere_cena(e):
    """Quantidade e tamanho do que vai escrito nas cenas que se montam, na colagem e no cenário."""
    d, t, onde = e.get('dados') or {}, e['tipo'], f"{mmss(e['t0'])}: {e['id']}"
    if tem_carimbo(e) and palavras(d['carimbo']) > 3:
        erros.append(f"{onde}: o carimbo tem {palavras(d['carimbo'])} palavras (máximo 3).")
    if t in CENAS and palavras(d.get('titulo')) > 6:
        erros.append(f"{onde}: o título tem {palavras(d['titulo'])} palavras (máximo 6).")
    if t == 'janela' and not 1 <= len(d.get('linhas') or []) <= 5:
        erros.append(f"{onde} tem {len(d.get('linhas') or [])} linhas (de 1 a 5).")
    if t in LIMITE and not (0 if t == 'colagem' else 2 if t == 'barras' else 1) <= len(d.get('itens') or []) <= LIMITE[t]:
        erros.append(f"{onde} tem {len(d.get('itens') or [])} itens (de {2 if t == 'barras' else 1} a {LIMITE[t]}).")
    if t in ('janela', 'celular'):
        for x in d.get('linhas') or d.get('itens') or []:
            x = x.get('texto') if isinstance(x, dict) else x
            if palavras(x) > 7:
                erros.append(f"{onde}: '{x}' passa de 7 palavras.")
    if t == 'curva' and not d.get('pontos') and d.get('sentido') not in ('sobe', 'desce'):
        erros.append(f"{onde}: a curva precisa de 'sentido' (sobe ou desce) ou de 'pontos'.")
    if t == 'medidor' and not isinstance(d.get('valor'), (int, float)):
        erros.append(f"{onde}: o medidor precisa de 'valor', de 0 a 100.")
    if t == 'confronto':
        for k in 'ab':
            n = len((d.get(k) or {}).get('itens') or [])
            if not 1 <= n <= 3:
                erros.append(f"{onde}: o lado '{k}' tem {n} itens (de 1 a 3).")
    if t == 'colagem':
        for x in d.get('itens') or []:
            confere_peca(x, onde, e)
            if not any(x.get(k) for k in ('peca', 'objeto', 'imagem', 'icone', 'emoji', 'texto')):
                erros.append(f"{onde} tem um item vazio: ponha 'peca', 'imagem', 'icone' ou 'texto'.")
            if palavras(x.get('texto')) > 3 and x.get('peca') != 'busca':
                erros.append(f"{onde}: '{x['texto']}' passa de 3 palavras. A etiqueta é curta: a frase já está na legenda.")
        if d.get('papel') and d['papel'] not in PAPEIS:
            avisos.append(f"{onde}: não existe o papel '{d['papel']}' ({', '.join(PAPEIS)}); sai o da vez.")
    if t == 'cena':
        ps = d.get('pecas') or []
        for x in ps: confere_peca(x, onde, e)
        if not ps and not d.get('titulo'):
            erros.append(f"{onde}: a cena não tem título nem peça.")
        if len(ps) > 3:
            erros.append(f"{onde}: {len(ps)} peças numa cena só (máximo 3).")
    if t in RECORTE and EST not in RECORTE:
        avisos.append(f"{onde} ({t}) é de outro estilo. No {E['nome']}, use só uma linguagem de imagem.")


# 3. duração e texto
for e in els:
    dur = e['t1'] - e['t0']
    if e['tipo'] in TELA_CHEIA:
        mind, maxd = (6, 12) if e['tipo'] == 'mapa' else (1.5, 9) if COLAGEM else (2.5, 25) if SEM_ROSTO else (4, 12) if CENARIO else \
            (3, 12 if e['tipo'] in {'pilha', 'lista', 'cartao'} | CENAS else 8)
        if dur < mind or dur > maxd:
            avisos.append(f"{mmss(e['t0'])}: {e['id']} dura {dur:.1f} s (o normal é de {mind} a {maxd} s).")
    if e['tipo'] == 'mapa':
        # o mapa junta as cenas de rabisco que vieram antes e volta para a principal
        cenas = cenas_do_mapa(e, plano, pasta)
        dm = e.get('dados') or {}
        if len(cenas) < 2:
            erros.append(f"{mmss(e['t0'])}: {e['id']} é um mapa com {len(cenas)} cena de rabisco antes dele (precisa de 2 ou mais).")
        if dm.get('principal') and dm['principal'] not in [c['id'] for c in cenas]:
            erros.append(f"{mmss(e['t0'])}: {e['id']}: a cena principal {dm['principal']} não está no mapa.")
        rab_antes = len([x for x in els if x['tipo'] == 'rabisco' and x['t0'] < e['t0']])
        if not dm.get('cenas') and rab_antes > MAPA_MAX:
            avisos.append(f"{mmss(e['t0'])}: {e['id']} junta só as {MAPA_MAX} últimas de {rab_antes} cenas. Escolha as que contam a história em 'cenas'.")
    if e['tipo'] == 'cartao':
        dc = e.get('dados') or {}
        if dc.get('formato', 'recibo') not in ('recibo', 'ficha'):
            erros.append(f"{mmss(e['t0'])}: {e['id']}: o formato do cartão é 'recibo' ou 'ficha'.")
        lim = 4 if dc.get('formato') == 'ficha' else 6
        if not dc.get('itens') or len(dc['itens']) > lim:
            erros.append(f"{mmss(e['t0'])}: {e['id']} tem {len(dc.get('itens') or [])} linhas (de 1 a {lim}).")
    txt = (e.get('dados') or {}).get('texto', '')
    if txt and len(txt.replace('*', '').split()) > 6:
        erros.append(f"{mmss(e['t0'])}: {e['id']} tem {len(txt.split())} palavras na tela (máximo 6).")
    if e['tipo'] == 'rabisco':
        d_ = e.get('dados') or {}
        its = d_.get('itens', [])
        lim = limite_rabisco(d_)
        if not its or len(its) > lim:
            erros.append(f"{mmss(e['t0'])}: {e['id']} tem {len(its)} desenhos (de 1 a {lim}" + ('' if lim > 3 else ' na faixa de cima; "lugar": "cheio" usa a tela toda') + ').')
        if len([i for i in its if i.get('icone')]) > 4:
            erros.append(f"{mmss(e['t0'])}: {e['id']} tem mais de 4 desenhos numa cena só; divida em duas.")
        lista_ = d_.get('titulo') and any(i.get('numero') is not None or re.match(r'\d{1,2}[ .)\-]+\D', str(i.get('texto', ''))) for i in its)
        for it in its:
            n_, max_ = len(re.sub(r'^\d{1,2}[ .)\-]+', '', str(it.get('texto', ''))).split()), 6 if lista_ else 4
            if n_ > max_:
                erros.append(f"{mmss(e['t0'])}: {e['id']}: '{it['texto']}' passa de {max_} palavras.")
            if not any(it.get(k) for k in ('icone', 'texto', 'imagem')):
                erros.append(f"{mmss(e['t0'])}: {e['id']} tem um item sem ícone e sem texto.")
            if it.get('escolha') and not all(it['escolha'].get(k) for k in ('nao', 'sim')):
                erros.append(f"{mmss(e['t0'])}: {e['id']}: a escolha precisa de 'nao' e 'sim'.")
            if it.get('icone') and it['icone'] not in DESENHOS_MAO and it['icone'] not in {**(DESIGN.get('icones') or {}), **(DESIGN.get('desenhos') or {})}:
                avisos.append(f"{mmss(e['t0'])}: {e['id']}: não existe o desenho '{it['icone']}' no banco; desenhe em design.json, no campo 'desenhos' (references/plano.md), ou troque.")
            if it.get('balao') and not it.get('texto'):
                erros.append(f"{mmss(e['t0'])}: {e['id']}: o balão precisa da palavra do chamado em 'texto'.")
            if it.get('imagem') and not os.path.exists(os.path.join(pasta, it['imagem'])):
                avisos.append(f"{mmss(e['t0'])}: {e['id']}: falta o print {it['imagem']}; vai para a lista do que conseguir.")
        novos = len([i for i in its if not i.get('pronto')])
        if novos > 1 and len(e.get('etapas') or []) < novos:
            avisos.append(f"{mmss(e['t0'])}: {e['id']} sem 'etapas': os desenhos entram em sequência, não na fala.")
        if dur < 3 or dur > E['rabisco_max']:
            avisos.append(f"{mmss(e['t0'])}: {e['id']} dura {dur:.1f} s (o normal no estilo {E['nome']} é de 4 a {E['rabisco_max']} s).")
        novo = next((k for k, i in enumerate(its) if not i.get('pronto')), len(its))
        if any(i.get('pronto') for i in its[novo:]):
            avisos.append(f"{mmss(e['t0'])}: {e['id']}: os itens 'pronto' vêm antes dos novos.")
    curta, longa = (1.5, 9) if e['tipo'] == 'colagem' else (4, 12)
    if e['tipo'] in RECORTE and (dur < curta or dur > longa):
        avisos.append(f"{mmss(e['t0'])}: {e['id']} dura {dur:.1f} s (o normal é de {curta} a {longa} s).")
    confere_cena(e)
    if e['tipo'] == 'broll' and not e.get('arquivo'):
        avisos.append(f"{mmss(e['t0'])}: {e['id']} é B-roll sem arquivo; vai para a lista do que gravar.")

# 4. rosto parado: em vídeo curto, algo muda antes de 20 s (corte com troca de enquadramento conta)
PARADO = 20
S = segs['segmentos']
mudancas = sorted({b['saida'] for a_, b in zip(S, S[1:]) if a_['zoom'] != b['zoom']} | {e['t0'] for e in visuais})
ultimo = 0.0
for m in ([] if SEM_ROSTO or COLAGEM else mudancas + [linha.total]):
    if m - ultimo > PARADO:
        avisos.append(f"{mmss(ultimo)} a {mmss(m)}: {m - ultimo:.0f} s de rosto sem mudança (máximo {PARADO} s).")
    ultimo = m

# no Sem rosto não há rosto para segurar a tela: nada de tela vazia, e algo muda a cada poucos segundos
if SEM_ROSTO:
    fim = 0.0
    for e in [e for e in visuais if e['tipo'] in TELA_CHEIA | {'rosto', 'broll'}] + [{'t0': linha.total, 't1': linha.total, 'tipo': '', 'id': 'o fim'}]:
        if e['t0'] - fim > 1:
            erros.append(f"{mmss(fim)} a {mmss(e['t0'])}: {e['t0'] - fim:.1f} s de tela vazia antes de {e['id']}. Estique a cena anterior ou ponha outra.")
        fim = max(fim, e['t1'])
    passos = []
    for e in visuais:
        if e['tipo'] in ('rosto', 'broll'):          # imagem em movimento: conta como mudança o tempo todo
            passos += [e['t0'] + k for k in range(0, int(e['t1'] - e['t0']) + 1, 4)]
            continue
        marcas = e.get('etapas') or []
        passos += [e['t0']] + [min(max(e['t0'], linha.da_palavra(i)), e['t1']) for i in marcas]
        if len(marcas) < etapas(e): passos.append(e['t0'] + min(0.7 * (etapas(e) - 1), (e['t1'] - e['t0']) / 2))
    antes = 0.0
    for m in sorted(passos) + [linha.total]:
        if m - antes > 8:
            avisos.append(f"{mmss(antes)} a {mmss(m)}: {m - antes:.0f} s sem nada mudar na tela (o ritmo é de 2 a 5 s).")
        antes = m
    if len(cheia) >= 8:
        jeito = lambda e: ' e '.join(p.get('peca') or '' for p in (e.get('dados') or {}).get('pecas') or []) or 'frase' if e['tipo'] == 'cena' else e['tipo']
        for x, y, z, w in zip(cheia, cheia[1:], cheia[2:], cheia[3:]):
            if jeito(x) == jeito(y) == jeito(z) == jeito(w):
                avisos.append(f"{mmss(x['t0'])}: 4 cenas seguidas de {jeito(x)}. Varie a peça."); break
        frases = len([e for e in cheia if jeito(e) == 'frase'])
        if frases > len(cheia) * .4:
            avisos.append(f"{frases} das {len(cheia)} cenas são frase escrita: vira slide. Mostre a ideia com janela, celular, curva, chaves ou medidor.")

# na Colagem o papel cobre o vídeo todo (o que sobra sai só com a pessoa, trocando de papel): o que se confere é se há objeto na fala
if COLAGEM:
    com = [e for e in visuais if e['tipo'] in TELA_CHEIA | RECORTE | {'rosto', 'broll', 'letreiro', 'palavra'}]
    fim = 0.0
    for t0, t1 in [(e['t0'], e['t1']) for e in com] + [(linha.total, linha.total)]:
        if t0 - fim > 15:
            avisos.append(f"{mmss(fim)} a {mmss(t0)}: {t0 - fim:.0f} s só com a pessoa no papel. Ponha um objeto da fala (o ritmo é um a cada 3 a 6 s).")
        fim = max(fim, t1)
    jeito = lambda e: [x.get('peca') or 'objeto' for x in (e.get('dados') or {}).get('itens') or []] if e['tipo'] == 'colagem' else [e['tipo']]
    for x, y, z in zip(com, com[1:], com[2:]):
        if jeito(x) and jeito(x) == jeito(y) == jeito(z) and jeito(x) != ['rosto']:
            avisos.append(f"{mmss(x['t0'])}: 3 colagens seguidas iguais ({', '.join(jeito(x))}). Varie a peça."); break
if CENARIO:
    desenhos = [e for e in visuais if e['tipo'] in RECORTE | TELA_CHEIA - {'mapa'}]
    if desenhos and desenhos[0]['t0'] > 3:
        avisos.append(f"O primeiro cenário só entra em {mmss(desenhos[0]['t0'])}. Neste estilo ele abre o vídeo: a sala vira desenho no primeiro segundo.")
    for x, y in zip(desenhos, desenhos[1:]):
        if 0.1 < y['t0'] - x['t1'] < 2.8:
            avisos.append(f"{mmss(x['t1'])}: só {y['t0'] - x['t1']:.1f} s de gravação entre {x['id']} e {y['id']}. Emende os dois ou deixe 3 s ou mais.")
if SEM_ROSTO and plano.get('visual') and plano['visual'] not in VISUAIS_SR:
    avisos.append(f"Não existe o visual '{plano['visual']}' ({', '.join(VISUAIS_SR)}); sai o 'luz'.")

# 5. regras por bloco
porb = {}
for e in cheia: porb.setdefault(e['b'], []).append(e)
if len([e for e in els if e['tipo'] == 'letreiro']) > 1:
    erros.append('O letreiro com nome aparece mais de uma vez.')
gancho = [e for e in visuais if e['t0'] < 30]
if len(gancho) > E['gancho']:
    erros.append(f"{len(gancho)} elementos nos primeiros 30 s (teto {E['gancho']} no estilo {E['nome']}).")
# fechamento: o bloco com esse nome (10 no roteiro de 10 blocos; 8 em plano antigo), senão o último
fecha = next((b['n'] for b in blocos if b.get('nome', '').lower().startswith('fecha')), blocos[-1]['n'] if blocos else 0)
if not SEM_ROSTO and not COLAGEM and len(porb.get(fecha, [])) > 1 and not all(e['tipo'] == 'botao' for e in porb[fecha][1:]):
    avisos.append('Fechamento com mais de 1 gráfico: deixe o rosto falar.')
# o preço pode estar escrito em qualquer desenho; no Cenário o título é a própria fala, e ele já sai na parede
preco_escrito = CENARIO or any('R$' in str(e.get('dados')) for e in els)
if any('oferta' in b.get('nome', '').lower() for b in blocos) and not any(e['tipo'] == 'preco' for e in els) and not preco_escrito:
    avisos.append('O preço não aparece na tela no bloco da oferta.')
sons = [e for e in els if e['tipo'] == 'som']
for e in sons:
    if len([x for x in sons if e['t0'] <= x['t0'] < e['t0'] + 60]) > 3:
        erros.append(f"{mmss(e['t0'])}: mais de 3 efeitos sonoros em 60 s."); break

total = linha.total
# piso da regra de quantidade: no Rabisco a referência tem uma cena a cada 5 a 8 s; no Cenário, uma na abertura já segura
contam = [e for e in visuais if e['tipo'] != 'letreiro']
ALVO = 12 if EST == 'rabisco' else 60
if not SEM_ROSTO and not COLAGEM and total >= 20 and len(contam) < total / ALVO - .5:
    avisos.append(f"Edição magra: {len(contam)} elementos em {total:.0f} s. No estilo {E['nome']}, ponha pelo menos 1 a cada {ALVO} s "
                  "(references/teto-edicao.md, regra de quantidade).")
res = {'ok': not erros, 'erros': erros, 'avisos': avisos,
       'medidas': {'estilo': EST, 'duracao': round(total, 1), 'graficos': len(cheia),
                   'graficos_por_min': round(len(cheia) / (total / 60), 2) if total else 0,
                   'elementos_por_min': round(len(contam) / (total / 60), 2) if total else 0,
                   'tela_cheia_pct': round(sum(e['t1'] - e['t0'] for e in cheia) / total * 100) if total else 0}}
gravar(os.path.join(pasta, 'teto.json'), res)
print(('Dentro do teto.' if res['ok'] else 'Passou do teto:') + f" {res['medidas']}")
for m in erros: print('  ERRO ', m)
for m in avisos: print('  aviso', m)
sys.exit(0 if res['ok'] else 1)
