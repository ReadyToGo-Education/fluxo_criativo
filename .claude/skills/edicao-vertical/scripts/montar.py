"""Monta o vídeo final: corta, alterna o enquadramento, põe gráficos, recortes, B-roll, legenda e música.

Uso: python montar.py VIDEO pasta [--musica arquivo] [--rapido] [--formato horizontal|vertical]
Lê de pasta: segmentos.json, plano.json, palavras.json, legendas.ass, graficos/*.png, design.json.
Grava pasta/cortado.mp4 (passo 1) e pasta/video-editado.mp4 (final). --rapido gera uma prévia na metade do tamanho.
O formato vem de plano.json ou de video.json (vertical 1080x1920, horizontal 1920x1080).
No estilo Sem rosto, VIDEO pode ser só o áudio da fala (.m4a, .mp3, .wav).
O vídeo é montado em blocos, vários ao mesmo tempo, e os blocos são emendados no fim.
"""
import argparse, glob, hashlib, json, math, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import (ler, ffmpeg, rodar, Linha, tempo_elemento, etapas, quadros, formato, estilo, tela, tema, tem_imagem, em_paralelo,
                   ler_plano, visual, TELA_CHEIA, SOBRE_ROSTO, RECORTE, CONTAGEM, FPS, FAIXA_LEGENDA, VISUAIS_SR, gravar, medidas, palco, tela_do_notebook)

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('pasta'); ap.add_argument('--musica', default='')
ap.add_argument('--rapido', action='store_true'); ap.add_argument('--pular-corte', action='store_true')
ap.add_argument('--formato', choices=['horizontal', 'vertical'], default='')
a = ap.parse_args()
P = a.pasta
FF = ffmpeg()
FMT = a.formato or formato(P)
W, H = tela(FMT, a.rapido)
ESTILO = estilo(P)
SEM_ROSTO = ESTILO == 'sem-rosto'
segs = ler(os.path.join(P, 'segmentos.json'))
pal = ler(os.path.join(P, 'palavras.json'))
plano = ler_plano(P) if os.path.exists(os.path.join(P, 'plano.json')) else {'elementos': []}
linha = Linha(segs, pal)
cortado = os.path.join(P, 'cortado.mp4')
# na colagem e no cenário desenhado a pessoa fica do mesmo tamanho do começo ao fim: o corte dali não alterna o enquadramento
for el in plano['elementos']:
    if el['tipo'] in RECORTE:
        t0, t1 = tempo_elemento(el, linha)
        for s in segs['segmentos']:
            if s['saida'] < t1 and s['saida'] + s['fim'] - s['ini'] > t0:
                s['zoom'] = 1.0
# a mesma gravação com os mesmos cortes não precisa ser cortada de novo: a montagem começa direto nas camadas
MARCA = hashlib.sha1(json.dumps([[(s['ini'], s['fim'], s['zoom']) for s in segs['segmentos']], segs.get('foco'), W, H, os.path.getsize(a.video),
                                 int(os.path.getmtime(a.video))]).encode()).hexdigest()
marca_arq = os.path.join(P, 'cortado.json')
ja_cortado = os.path.exists(cortado) and os.path.exists(marca_arq) and ler(marca_arq).get('marca') == MARCA
CALADO = [FF, '-y', '-hide_banner', '-loglevel', 'error']


def emenda(partes, tmp, nome):
    """Junta os pedaços (arquivo, quadros). A duração vai escrita: a que o arquivo declara sobra meio quadro e atrasa a cada emenda."""
    lista = os.path.join(tmp, nome)
    with open(lista, 'w', encoding='utf-8') as f:
        f.writelines(f"file '{x.replace(os.sep, '/')}'\nduration {q / FPS:.6f}\n" for x, q in partes)
    return ['-f', 'concat', '-safe', '0', '-i', lista]


# Passo 1: cada trecho mantido vira um pedaço, com o enquadramento dele e um micro fade no áudio (sem estalo).
# Cada pedaço tem quadros inteiros e áudio do mesmo tamanho exato (sem compressão até a emenda): nada atrasa depois de muitos cortes.
if not ja_cortado and not (a.pular_corte and os.path.exists(cortado) and medidas(cortado) == (W, H)):      # a prévia corta pequeno: a versão final corta de novo
    tmp = tempfile.mkdtemp(prefix='edicao-')
    imagem_no_video = tem_imagem(a.video)
    if not imagem_no_video and not SEM_ROSTO:
        sys.exit('O arquivo é só áudio. Só o estilo Sem rosto monta o vídeo sem imagem: ponha "estilo": "sem-rosto" no plano.json, ou mande o vídeo.')

    def pedaco(k, s):
        q = max(1, round((s['fim'] - s['ini']) * FPS))
        dur = q / FPS
        z = s['zoom']
        # start_time=0: o corte raramente cai no começo de um quadro, e sem isso a imagem do pedaço nasce um quadro depois do áudio
        # zoom puxa um pouco para cima, onde fica o rosto; gravação deitada que sai vertical corta em volta do rosto (foco x)
        fx, fy = segs.get('foco', [0.5, 0.35])
        vf = (f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{fx}:(ih-ih/{z})*{fy}," if z != 1.0 else '') + \
             f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:'clip(iw*{fx}-{W}/2,0,iw-{W})':(ih-{H})/2,fps={FPS}:start_time=0,setsar=1," \
             f"tpad=stop_mode=clone:stop_duration=1"
        n = q * 48000 // FPS
        af = f"aresample=48000,apad,atrim=end_sample={n},afade=t=in:d=0.015,afade=t=out:st={max(0, dur - 0.02):.4f}:d=0.02"
        out = os.path.join(tmp, f'{k:05d}.mov')
        entrada = ['-ss', f"{s['ini']:.4f}", '-t', f'{dur + 0.2:.4f}', '-i', a.video]
        if imagem_no_video:
            imagem = ['-map', '0:v:0', '-map', '0:a:0', '-vf', vf]
        else:
            entrada += ['-f', 'lavfi', '-i', f'color=c=0x101214:s={W}x{H}:r={FPS}:d={dur + 1:.3f}']
            imagem = ['-map', '1:v:0', '-map', '0:a:0', '-vf', 'setsar=1']
        rodar(CALADO + entrada + imagem + ['-af', af, '-frames:v', str(q), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-threads', '4',
                                           '-pix_fmt', 'yuv420p', '-video_track_timescale', '15360', '-c:a', 'pcm_s16le', '-ac', '2', out])
        return out, q
    lista = em_paralelo([lambda k=k, s=s: pedaco(k, s) for k, s in enumerate(segs['segmentos'])])
    rodar(CALADO + emenda(lista, tmp, 'lista.txt') + ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', cortado])
    gravar(marca_arq, {'marca': MARCA})
    shutil.rmtree(tmp, ignore_errors=True)
    print(f'Passo 1: {len(lista)} trechos juntados em cortado.mp4')


def no_quadro(t):
    """Tempo no começo do quadro: o elemento entra e sai junto com a imagem, sem sobra de um quadro."""
    return math.floor(t * FPS + 1e-6) / FPS


# Passo 2: camadas por cima do vídeo cortado
# um elemento por vez: se o próximo entra antes, este sai quando ele entra
VISUAIS = TELA_CHEIA | SOBRE_ROSTO | RECORTE | {'broll', 'rosto'}
fila = sorted([e for e in plano['elementos'] if e['tipo'] in VISUAIS], key=lambda e: tempo_elemento(e, linha)[0])
total = no_quadro(linha.total)
tempos = {}
for k, el in enumerate(fila):
    t0, t1 = tempo_elemento(el, linha)
    # o nome da pessoa fica embaixo: aparece junto com o desenho à mão, sem tirar ele da tela
    seg_ = next((e for e in fila[k + 1:] if {e['tipo'], el['tipo']} != {'letreiro', 'rabisco'}), None)
    if seg_:
        t1 = min(t1, tempo_elemento(seg_, linha)[0])
    tempos[el['id']] = (no_quadro(t0), no_quadro(min(t1, linha.total)))
curtos = {el['id'] for el in fila if tempos[el['id']][1] - tempos[el['id']][0] < 0.5}
for i in sorted(curtos):
    print(f"aviso: {i} ficou com {tempos[i][1] - tempos[i][0]:.1f} s e saiu da montagem")

# colagem e cenário desenhado: a pessoa é recortada só nos trechos em que eles aparecem
CORTES, MEDIDA = {}, {}
if any(e['tipo'] in RECORTE for e in fila):
    from recortar import recortes, busca
    CORTES, MEDIDA = recortes(P, W, H, {i: t for i, t in tempos.items() if i not in curtos})

# Sem rosto: o fundo do tema cobre a gravação o tempo todo, menos nos trechos marcados como "rosto"
fundos = []
if SEM_ROSTO:
    ini, tm = 0.0, next((tema(e, plano, linha) for e in fila if e['tipo'] in TELA_CHEIA), VISUAIS_SR[visual(plano)][0])
    for el in fila:
        t0, t1 = tempos[el['id']]
        if el['tipo'] == 'rosto':
            if t0 > ini: fundos.append((ini, t0, tm))
            ini = t1
        elif el['tipo'] in TELA_CHEIA:
            novo = tema(el, plano, linha)
            if novo != tm:
                if t0 > ini: fundos.append((ini, t0, tm))
                ini, tm = max(ini, t0), novo
    if total > ini: fundos.append((ini, total, tm))


class Bloco:
    """Um pedaço da linha do tempo, com as entradas e os filtros dele. O relógio é o do vídeo inteiro."""
    def __init__(self, n0, n1):
        self.n0, self.n1 = n0, n1
        self.t0, self.t1 = n0 / FPS, n1 / FPS
        self.entradas, self.filtros, self.n = [], [], 0
        i = self.entra(['-ss', f'{max(0, (n0 - 0.4) / FPS):.4f}', '-i', cortado])
        self.filtros.append(f'[{i}:v]settb=1/15360,setpts=(N+{n0})/({FPS}*TB),scale={W}:{H},setsar=1[base]')
        self.atual = '[base]'

    def entra(self, args):
        self.entradas += args
        self.n += 1
        return self.n - 1

    def poe(self, camada, x, y, a0, a1):
        """Sobrepõe uma camada pronta ao que já está montado, de a0 até o quadro antes de a1."""
        sai = f'[v{len(self.filtros)}]'
        self.filtros.append(f"{self.atual}{camada}overlay={x}:{y}:eof_action=pass:enable='between(t,{a0 - 0.002:.4f},{a1 - 0.018:.4f})'{sai}")
        self.atual = sai

    def nome(self):
        return f'[g{len(self.filtros)}]'


# toda camada dura um pouco mais do que aparece: o ffmpeg descarta o último quadro de uma entrada que acaba, e a tela piscaria
SOBRA = 0.2


def desde(t):
    """Põe o primeiro quadro da camada exatamente no quadro de t. Imagem parada entra com relógio de 1/25 s, que não acerta
    os quadros de 1/30 s: a camada começaria antes ou depois da máscara dela, e a tela piscaria."""
    return f'settb=1/15360,setpts=(N+{round(t * FPS)})/({FPS}*TB)'


def repete(a0, dur):
    """Imagem parada que vira vídeo de a0 em diante. Ela é lida e ajustada uma vez só (o "-loop" do ffmpeg relê a cada quadro)."""
    return f'loop=loop=-1:size=1,{desde(a0)},trim=end={a0 + dur + SOBRA:.4f}'


def imagem_parada(B, img, a0, a1, acende=None):
    """Imagem sem movimento nenhum: o fundo do Sem rosto e o papel da colagem. Com 'acende', ela aparece aos poucos a partir dali."""
    i = B.entra(['-i', img])
    g = B.nome()
    fade = '' if acende is None else f',fade=t=in:st={acende:.3f}:d={TROCA}:alpha=1'
    B.filtros.append(f'[{i}:v]format=rgba,scale={W}:{H},{repete(a0, a1 - a0)}{fade}{g}')
    B.poe(g, 0, 0, a0, a1)


TROCA = 0.3   # um fundo vira o outro em 0,3 s


def fundo(B, a0, a1, tm, acende):
    """Fundo do Sem rosto: a imagem do tema e as duas luzes que passeiam devagar por cima dela."""
    g = os.path.join(P, 'graficos', '%s-' + tm + '.png')
    if not os.path.exists(g % '_fundo'):
        sys.exit(f"Falta {g % '_fundo'}. Rode graficos.py antes.")
    imagem_parada(B, g % '_fundo', a0, a1, acende)
    for n, (ax, ay, per, fase) in enumerate(((0.075, 0.012, 11, 0), (0.075, 0.012, 13, 2.2)), 1):
        if not os.path.exists(g % f'_luz{n}'):
            continue
        i, l = B.entra(['-i', g % f'_luz{n}']), B.nome()
        fade = '' if acende is None else f',fade=t=in:st={acende:.3f}:d={TROCA}:alpha=1'
        w, h = W * 6 // 5, H * 6 // 5                       # a camada é maior que a tela: ao passear, a borda dela nunca aparece
        B.filtros.append(f'[{i}:v]format=rgba,scale={w}:{h},{repete(a0, a1 - a0)}{fade}{l}')
        B.poe(l, f"'{(W - w) // 2}+{W * ax:.0f}*sin(6.2832*t/{per}+{fase})'", f"'{(H - h) // 2}+{H * ay:.0f}*sin(6.2832*t/{per * 0.7:.1f}+{fase})'", a0, a1)


def barra(B):
    """Barra de progresso em pedaços, um por bloco do roteiro, enchendo com um ponto que anda (visual luz do Sem rosto)."""
    g = os.path.join(P, 'graficos', '_barra%s.png')
    if not (SEM_ROSTO and os.path.exists(g % 0)):
        return
    e, (x, y, larg) = min(W, H) / 1080, ((140, 1381, 800) if H > W else (310, 880, 1300))
    pos, livres = f'clip(t/{total:.3f},0,1)', []
    ini = B.t0
    for el in fila:                                         # some nos trechos em que o rosto aparece
        if el['tipo'] == 'rosto':
            a0, a1 = tempos[el['id']]
            livres.append((ini, a0)); ini = a1
    for a0, a1 in livres + [(ini, B.t1)]:
        a0, a1 = max(a0, B.t0), min(a1, B.t1)
        if a1 <= a0 + 0.05: continue
        for n in (0, 1):
            i, l = B.entra(['-i', g % n]), B.nome()
            corta = f",geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte(X,W*clip(T/{total:.3f},0,1)),alpha(X,Y),0)'" if n else ''
            B.filtros.append(f'[{i}:v]format=rgba,crop={larg}:40:0:0,scale={round(larg * e / 2) * 2}:{round(20 * e) * 2},{repete(a0, a1 - a0)}{corta}{l}')
            B.poe(l, round(x * e), round((y - 20) * e), a0, a1)
        i, l = B.entra(['-i', g % 'p']), B.nome()
        B.filtros.append(f'[{i}:v]format=rgba,crop=100:100:0:0,scale={round(50 * e) * 2}:-2,{repete(a0, a1 - a0)}{l}')
        B.poe(l, f"'{(x - 50) * e:.1f}+{larg * e:.1f}*{pos}'", round((y - 50) * e), a0, a1)


LEGENDAS = ler(os.path.join(P, 'legendas.json')) if os.path.exists(os.path.join(P, 'legendas.json')) else []
if MEDIDA:
    # Cenário: dentro do desenho a fala é o título da parede, e a legenda some. Ela fica (no lugar de sempre) se o título for fixo ou se não houver parede para ele
    na_parede = {e['id'] for e in fila if e['tipo'] == 'cenario' and e['id'] in tempos and e['id'] not in curtos and ler(os.path.join(P, 'graficos', f"{e['id']}-titulo.json"))['lugar'] != 'baixo'}
    LEGENDAS = [l for l in LEGENDAS if l.get('cena') not in na_parede or l['fixo']]
    if H > W and MEDIDA['topo'] > 520:                   # em pé, na gravação normal, ela fica na parede, logo acima da cabeça
        for l in LEGENDAS:
            if not l.get('cena'): l['y'] = MEDIDA['topo'] - 175


def legendas(B, k, tmp):
    """Legenda desenhada na letra do estilo: uma tira de imagem por quadro do vídeo, na altura que o legenda.py marcou."""
    e = min(W, H) / 1080
    for y, x in sorted({(l['y'], l.get('x', 0)) for l in LEGENDAS if l['b'] > B.t0 and l['a'] < B.t1}):
        quadro = {}
        for l in LEGENDAS:
            if (l['y'], l.get('x', 0)) == (y, x):
                for n in range(max(B.n0, round(l['a'] * FPS)), min(B.n1, round(l['b'] * FPS))): quadro[n] = l['png']
        n0, n1 = min(quadro, default=0), max(quadro, default=-1) + 1
        if n1 <= n0: continue
        arq = os.path.join(tmp, f'legenda-{k:04d}-{y}-{x}.txt')
        base = os.path.abspath(os.path.join(P, 'legenda')).replace(os.sep, '/')
        with open(arq, 'w', encoding='utf-8') as f:
            f.writelines(f"file '{base}/{quadro.get(n, 'vazio.png')}'\n" for n in [*range(n0, n1), n1 - 1])
        i, l = B.entra(['-f', 'concat', '-safe', '0', '-i', arq]), B.nome()
        B.filtros.append(f'[{i}:v]settb=1/15360,setpts=(N+{n0})/({FPS}*TB),format=rgba,scale={W}:{round(FAIXA_LEGENDA * e / 2) * 2}{l}')
        B.poe(l, round(x * e), round((y - FAIXA_LEGENDA / 2) * e), n0 / FPS, n1 / FPS)


def camada(B, img, a0, a1, t0, t1, cheia=False, entra=0.0, corre=False, sobe=True, apaga=True):
    """Uma imagem por cima do vídeo, visível de a0 a a1. O relógio do movimento é o do elemento (t0 a t1), sem salto entre etapas."""
    # começo e fim caem em quadro inteiro: a camada seguinte entra no quadro em que esta sai, sem um quadro vazio no meio
    a0, a1 = no_quadro(a0), no_quadro(a1)
    if a1 <= a0:
        return
    d, dur = t1 - a0, t1 - t0
    i = B.entra(['-i', img])
    # movimento discreto: zoom lento de 3% no tempo todo (só tela cheia) e entrada subindo 30 px em 0,3 s
    z = f"(1+0.03*max(0,t-{t0:.3f})/{max(dur, 0.1):.3f})"
    zoom = (f"scale=w='if(isnan(t),{W},max({W},trunc({W}*{z}/2)*2))':"
            f"h='if(isnan(t),{H},max({H},trunc({H}*{z}/2)*2))':eval=frame,crop={W}:{H}," if cheia else '')
    fade_in = f"fade=t=in:st={a0:.3f}:d={entra}:alpha=1," if entra else ''
    # estilo Rabisco: a cena sai deslizando para a esquerda (0,35 s), como uma folha que corre para a próxima
    sai = 0.35 if corre else 0.15
    g = B.nome()
    fade_out = f",fade=t=out:st={max(a0, t1 - sai):.3f}:d={sai}:alpha=1" if apaga else ''
    B.filtros.append(f"[{i}:v]format=rgba,scale={W}:{H},{repete(a0, d)}{',' + (zoom + fade_in).rstrip(',') if zoom + fade_in else ''}{fade_out}{g}")
    y = f"'max(0,{30 * min(W, H) // 1080}*(1-(t-{t0:.3f})/0.3))'" if sobe else '0'
    x = f"'-{W}*max(0,(t-{t1 - sai:.3f})/{sai})'" if corre else '0'
    B.poe(g, x, y, a0, a1)


def mapa(B, el, t0, t1):
    """Mapa das cenas: começa perto da última cena, se afasta em 1,5 s até mostrar todas, segura e volta para a cena
    principal, onde a ideia central ganha um círculo. A câmera é um scale + crop que muda a cada quadro."""
    g = os.path.join(P, 'graficos')
    folha, lay_arq = os.path.join(g, f"{el['id']}-1.png"), os.path.join(g, f"{el['id']}-folha.json")
    if not os.path.exists(folha) or not os.path.exists(lay_arq):
        sys.exit(f"Falta a folha do mapa {el['id']}. Rode graficos.py antes.")
    lay = ler(lay_arq)
    LW, LH = lay['lona']
    V = lay['vistas']
    dur = t1 - t0
    k = min(1.0, dur / 6.5)                      # mapa curto: tudo um pouco mais rápido
    pre, afasta, volta = 0.3 * k, 1.5 * k, 1.0 * k
    fim = min(2.5, max(1.5 * k, dur - pre - afasta - volta - 1.2 * k))
    segura = max(0.3, dur - pre - afasta - volta - fim)
    marcas = [t0, t0 + pre, t0 + pre + afasta, t0 + pre + afasta + segura, t0 + pre + afasta + segura + volta]
    marcas[-1] = troca = no_quadro(marcas[-1])
    chaves = [V['ultima'], V['ultima'], V['todas'], V['todas'], V['principal']]

    def anima(vals):
        # de uma chave para a outra com entrada e saída suaves (smoothstep)
        e = f'{vals[-1]:.4f}'
        for (ta, va), (tb, vb) in reversed(list(zip(zip(marcas, vals), zip(marcas[1:], vals[1:])))):
            if abs(vb - va) < 1e-6:
                seg = f'{va:.4f}'
            else:
                q = f'clip((t-{ta:.3f})/{tb - ta:.3f},0,1)'
                seg = f'({va:.4f}+({vb - va:.4f})*{q}*{q}*(3-2*{q}))'
            e = f'if(lt(t,{tb:.3f}),{seg},{e})'
        return e
    cx, cy = anima([v[0] for v in chaves]), anima([v[1] for v in chaves])
    zz = f"({W}/exp({anima([math.log(v[2]) for v in chaves])}))"   # pixels da saída por pixel do quadro
    camera = (f"scale=w='if(isnan(t),{W},trunc({LW}*{zz}))':h='if(isnan(t),{H},trunc({LH}*{zz}))':eval=frame,"
              f"crop={W}:{H}:x='if(isnan(t),0,clip(({cx})*iw/{LW}-ow/2,0,iw-ow))':y='if(isnan(t),0,clip(({cy})*ih/{LH}-oh/2,0,ih-oh))'")
    # volta: a cena principal por cima do rosto, primeiro sem o círculo, depois o círculo traço a traço
    corre = ESTILO == 'rabisco'
    a = troca - 0.25
    camada(B, os.path.join(g, f"{el['id']}-volta-0.png"), a, troca + 0.3, a, t1, corre=corre, sobe=False)
    cs = sorted(glob.glob(os.path.join(g, f"{el['id']}-volta-c*.png")), key=lambda f: int(f.rsplit('-c', 1)[1][:-4]))
    dt = 0.6 / (len(cs) + 1)
    for c, q in enumerate(cs):
        camada(B, q, troca + 0.3 + c * dt, troca + 0.3 + (c + 1) * dt, a, t1, corre=corre, sobe=False)
    camada(B, os.path.join(g, f"{el['id']}-volta.png"), troca + 0.3 + len(cs) * dt, t1, a, t1, corre=corre, sobe=False)
    # a folha por cima, até a câmera chegar na cena principal; aí some e fica a cena sobre o rosto
    i = B.entra(['-i', folha])
    f = B.nome()
    B.filtros.append(f"[{i}:v]format=rgba,{repete(t0, troca - t0)},{camera},"
                     f"fade=t=in:st={t0:.3f}:d=0.2:alpha=1,fade=t=out:st={troca - 0.25:.3f}:d=0.25:alpha=1{f}")
    B.poe(f, 0, 0, t0, troca)


def cena(B, el, t0, t1):
    """As etapas de um gráfico, desenho, colagem ou título: cada parte entra na palavra dela e se monta em quadros curtos."""
    k, dur = etapas(el), t1 - t0
    # etapas entram uma depois da outra na primeira metade do tempo do gráfico
    passo = min(0.7, dur * 0.5 / max(1, k - 1)) if k > 1 else 0
    # 'etapas': a palavra em que cada parte entra (lista que acompanha a fala); sem isso, entram em sequência rápida
    marcas = el.get('etapas') or []
    # rabisco com itens "pronto": eles aparecem já na entrada, antes do item novo começar a se desenhar
    base = os.path.join(P, 'graficos', f"{el['id']}-0.png")
    recorte, folha = el['tipo'] == 'colagem', el['tipo'] == 'rabisco'
    espera = 0
    # no Sem rosto a cena chega e sai desfocando, em quadros curtos: uma vira a outra sem tela vazia no meio
    solta = SEM_ROSTO and el['tipo'] == 'cena'
    fim = t1
    if solta:
        lado = lambda q: sorted(glob.glob(os.path.join(P, 'graficos', f"{glob.escape(el['id'])}-{q}*.png")))
        chega, sai = lado('entra'), lado('sai')
        espera, t1 = len(chega) / FPS, t1 - len(sai) / FPS
        for c, q in enumerate(chega): camada(B, q, t0 + c / FPS, t0 + (c + 1) / FPS, t0, fim, cheia=True, sobe=False, apaga=False)
        for c, q in enumerate(sai): camada(B, q, t1 + c / FPS, t1 + (c + 1) / FPS, t0, fim, cheia=True, sobe=False, apaga=False)
    def comeca(j):
        ini = t0 + (j - 1) * passo
        if len(marcas) >= j:
            ini = min(max(t0, linha.da_palavra(marcas[j - 1])), t1 - 0.3)
        return max(ini, t0 + espera)
    for j in range(1, k + 1):
        png = os.path.join(P, 'graficos', f"{el['id']}-{j}.png")
        if not os.path.exists(png):
            sys.exit(f'Falta {png}. Rode graficos.py antes.')
        ini = comeca(j)
        if ini >= t1 - 0.05:
            continue
        # no Sem rosto, na Colagem e no desenho à mão a etapa nova toma o lugar da anterior: empilhadas, o vidro, as sombras e a faixa escura iriam somando
        ate = min([t1] + [comeca(q) for q in range(j + 1, k + 1) if comeca(q) > ini]) if solta or recorte or folha else t1
        camadas = [(base, t0 + (espera if solta else 0), ini)] if j == 1 and os.path.exists(base) and ini > t0 + 0.05 else []
        # número contando, traço do rabisco, letra digitada: quadros curtos antes da imagem final da etapa
        conta = sorted(glob.glob(os.path.join(P, 'graficos', f"{el['id']}-{j}-c*.png")),
                       key=lambda f: int(f.rsplit('-c', 1)[1][:-4]))
        dt = (quadros(el, j)[1] or CONTAGEM[1]) / (len(conta) + 1) if conta else 0
        dt = min(dt, (t1 - ini) * 0.7 / (len(conta) + 1))
        for c, quadro in enumerate(conta):
            camadas.append((quadro, ini + c * dt, ini + (c + 1) * dt))
        camadas = [(q, a0, min(a1, ate)) for q, a0, a1 in camadas] + [(png, ini + len(conta) * dt, ate)]
        for c, (img, a0, a1) in enumerate(camadas):
            if a0 >= a1 - 0.02:
                continue
            if solta:
                camada(B, img, a0, a1, t0, fim, cheia=True, sobe=False, apaga=False)
                continue
            entra = 0 if recorte else (0.25 if (j == 1 and c == 0) else (0.12 if c == 0 and not conta else 0))
            camada(B, img, a0, a1, t0, t1, cheia=el['tipo'] in TELA_CHEIA, entra=entra,
                   corre=ESTILO == 'rabisco' and folha, sobe=not recorte and not folha)


def pessoa(B, el, t0, t1, filtro_video, filtro_mascara):
    """A pessoa recortada: os quadros do vídeo cortado com a máscara do recortar.py. Devolve o nome da camada e o da máscara livre."""
    n0, n1 = round(t0 * FPS), round(t1 * FPS)
    v = B.entra(['-ss', busca(n0), '-t', f'{(n1 - n0) / FPS + SOBRA:.4f}', '-i', cortado])
    m = B.entra(['-i', os.path.join(P, 'recortes', f"{el['id']}.mkv")])
    g = B.nome()
    B.filtros.append(f"[{m}:v]settb=1/15360,setpts=(N+{n0})/({FPS}*TB),format=gray,{filtro_mascara},tpad=stop_mode=clone:stop_duration={SOBRA},split[ma{m}][mb{m}]")
    B.filtros.append(f"[{v}:v]settb=1/15360,setpts=(N+{n0})/({FPS}*TB),{filtro_video},format=rgba[pv{v}]")
    B.filtros.append(f"[pv{v}][ma{m}]alphamerge{g}")
    return g, f'[mb{m}]'


def colagem(B, el, t0, t1):
    """Papel estampado, os objetos colados e a pessoa: a cabeça do vídeo (com o cabelo) sobre o corpinho de papel, ou só a cabeça."""
    imagem_parada(B, os.path.join(P, 'graficos', f"_papel-{el['dados']['papel']}.png"), t0, t1)
    lugar = palco(el, FMT, CORTES)
    if lugar['area']: cena(B, el, t0, t1)
    if lugar['modo'] == 'nenhuma': return
    e1, dur = min(W, H) / 1080, t1 - t0
    corte, alt, chin = None, lugar['alt'], lugar['chin']
    if lugar['modo'] == 'tela':                                     # a pessoa ao vivo dentro do computador desenhado
        _, topo, corte = tela_do_notebook(lugar['area'])
        alt = (corte - topo) * .54; chin = topo + 44 + (corte - topo - 44) * .1 + alt
    s = alt / CORTES['alt'] * e1
    par = lambda v: max(2, round(v / 2) * 2)
    pw, ph = par(CORTES['w'] * s), par(CORTES['h'] * s)
    ox, oy = lugar['x'] * e1 - CORTES['cx'] * s, chin * e1 - CORTES['chin'] * s
    # chega num pulinho: sobe 46 px em 0,2 s
    pulo = f"+{46 * e1:.1f}*pow(max(0\\,1-(t-{t0:.3f})/0.2)\\,2)" if lugar['modo'] != 'tela' else ''
    n0, j = round(t0 * FPS), len(B.filtros)
    v = B.entra(['-i', os.path.join(P, 'recortes', f"{el['id']}-cor.mp4")])
    m = B.entra(['-i', os.path.join(P, 'recortes', f"{el['id']}.mkv")])
    b = par(30 * e1)                                                # espaço da borda branca em volta do recorte
    pad = f'pad={pw + 2 * b}:{ph + 2 * b}:{b}:{b}'
    relogio = f'settb=1/15360,setpts=(N+{n0})/({FPS}*TB)'
    fim = f'tpad=stop_mode=clone:stop_duration={SOBRA}'
    if corte:
        vis = par(min(ph, corte * e1 - oy))
        B.filtros.append(f"[{v}:v]{relogio},scale={pw}:{ph}:flags=lanczos,crop={pw}:{vis}:0:0,{fim},format=rgba[pv{j}]")
        B.filtros.append(f"[{m}:v]{relogio},format=gray,scale={pw}:{ph}:flags=bicubic,crop={pw}:{vis}:0:0,{fim}[pm{j}]")
        B.filtros.append(f"[pv{j}][pm{j}]alphamerge[pg{j}]")
        B.poe(f'[pg{j}]', round(ox), round(oy), t0, t1)
        return
    B.filtros.append(f"[{v}:v]{relogio},scale={pw}:{ph}:flags=lanczos,{pad}:color=white,{fim},format=rgba[pv{j}]")
    B.filtros.append(f"[{m}:v]{relogio},format=gray,scale={pw}:{ph}:flags=bicubic,lut=c0='clip((val-60)*1.5,0,255)',{pad}:color=black,{fim},split[pm{j}][pl{j}]")
    B.filtros.append(f"[pv{j}][pm{j}]alphamerge[pg{j}]")
    # borda do adesivo: a máscara borrada e cortada num nível baixo vira um contorno liso, uns 9 px para fora
    cor = lambda c: f'color=c={c}:s={pw + 2 * b}x{ph + 2 * b}:r={FPS}:d={dur + SOBRA:.3f},{desde(t0)},format=rgba'
    B.filtros.append(f"[pl{j}]gblur=sigma={7.5 * e1:.2f}:steps=2,lut=c0='clip((val-30)*{14 / e1:.1f},0,255)',split[bo{j}][so{j}]")
    B.filtros.append(f"[so{j}]lut=c0='val*0.38',gblur=sigma={8 * e1:.2f}[sp{j}]")
    B.filtros.append(f"{cor('0x14100a')}[pr{j}];[pr{j}][sp{j}]alphamerge[somb{j}]")
    B.filtros.append(f"{cor('white')}[br{j}];[br{j}][bo{j}]alphamerge[bord{j}]")
    x, y = round(ox) - b, round(oy) - b
    B.poe(f'[somb{j}]', x + round(6 * e1), f"'{y + round(12 * e1)}{pulo}'", t0, t1)
    B.poe(f'[bord{j}]', x, f"'{y}{pulo}'", t0, t1)
    if lugar['modo'] == 'corpo':
        k = lugar['alt'] / 334 / 1.6 * e1                           # o desenho está em escala 1,6, com o pescoço em (metade, 60)
        lx, ly = (1080, 1920) if H > W else (1920, 1080)
        i = B.entra(['-i', os.path.join(P, 'graficos', '_corpo.png')])
        B.filtros.append(f"[{i}:v]format=rgba,crop=900:1070:{lx // 2 - 450}:0,scale={par(900 * k)}:{par(1070 * k)}:flags=lanczos,{repete(t0, dur)}[co{j}]")
        B.poe(f'[co{j}]', round(lugar['x'] * e1 - 450 * k), f"'{round(chin * e1 - 72 * k)}{pulo}'", t0, t1)
    B.poe(f'[pg{j}]', x, f"'{y}{pulo}'", t0, t1)


def tira(B, tmp, nome, quadros_, n0):
    """Sequência de imagens, uma por quadro do vídeo a partir de n0 (quadros_: lista de arquivos). Devolve a entrada dela."""
    arq = os.path.join(tmp, f'{nome}-{B.n0}.txt')
    with open(arq, 'w', encoding='utf-8') as f:
        f.writelines(f"file '{os.path.abspath(x).replace(os.sep, '/')}'\n" for x in [*quadros_, quadros_[-1]])
    return B.entra(['-f', 'concat', '-safe', '0', '-i', arq])


def cenario(B, el, t0, t1, tmp):
    """O cenário vira ilustração: a tinta se espalha a partir da pessoa, os enfeites pulam, o título cresce atrás dela com as palavras da fala.
    No fim a tinta recolhe, ou a cena encolhe num cartão sobre fundo escuro."""
    G = os.path.join(P, 'graficos'); R = os.path.join(P, 'recortes')
    s, tt = ler(os.path.join(R, 'sala.json')), ler(os.path.join(G, f"{el['id']}-titulo.json"))
    e, n0, n1 = min(W, H) / 1080, round(t0 * FPS), round(t1 * FPS)
    relogio = f'settb=1/15360,setpts=(N+{n0})/({FPS}*TB)'
    par = lambda v: max(2, round(v / 2) * 2)
    # duas cenas de cenário coladas são uma só: a tinta não sai e volta no meio
    vizinho = lambda k: any(x['tipo'] == 'cenario' and x['id'] != el['id'] and abs(tempos[x['id']][k] - (t0, t1)[1 - k]) < .05 for x in usados)
    chega, sai = not vizinho(1), not vizinho(0) and not tt['cartao']
    j = len(B.filtros)
    if s.get('imagem'):
        i = B.entra(['-i', os.path.join(P, s['imagem'])])
        B.filtros.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,{repete(t0, t1 - t0)},format=gbrp[sa{j}]")
    else:
        fr = [os.path.join(G, f'_sala-{k}.png') for k in range(1, 12)]
        i = tira(B, tmp, f"{el['id']}-sala", [f for f in fr for _ in (0, 1)] if chega else fr[-1:], n0)
        B.filtros.append(f"[{i}:v]{relogio},scale={W}:{H},setsar=1,format=gbrp,tpad=stop_mode=clone:stop_duration={t1 - t0 + SOBRA:.3f}[sa{j}]")
    atual = f'[sa{j}]'

    def cola(entrada, prep, x, y, a0, a1):
        nonlocal atual
        q = len(B.filtros); na, nb = round(a0 * FPS), round(a1 * FPS)
        B.filtros.append(f"[{entrada}:v]settb=1/15360,setpts=(N+{na})/({FPS}*TB),format=rgba,{prep}[ra{q}]")
        B.filtros.append(f"{atual}[ra{q}]overlay={x}:{y}:format=gbrp:eof_action=pass:enable='between(t,{na / FPS - .002:.4f},{nb / FPS - .018:.4f})'[rb{q}]")
        atual = f'[rb{q}]'
    # rabiscos: 4 quadros se desenhando, depois a linha treme de leve, como desenho feito quadro a quadro
    for nome, a0, a1 in tt['rabiscos']:
        fs = [os.path.join(G, f'_risco-{nome}-{k}.png') for k in range(1, 7)]
        q = round(a1 * FPS) - round(a0 * FPS)
        if q < 8 or not os.path.exists(fs[0]): continue
        cola(tira(B, tmp, f"{el['id']}-{nome}", [fs[k // 2] if k < 8 else fs[4 + k // 6 % 2] for k in range(q)], n0), f'scale={W}:{H}', 0, 0, a0, a1)
    if s.get('lustre') and not s.get('imagem'):
        l, fs = s['lustre'], [os.path.join(G, f'_lustre-{k}.png') for k in range(12)]
        lw, lh = 2 * l['w'], l['h'] + 60
        cola(tira(B, tmp, f"{el['id']}-lustre", [fs[(n0 + k) // 6 % 12] for k in range(n1 - n0)], n0), f'crop={lw}:{lh}:0:0,scale={par(lw * e)}:{par(lh * e)}',
             round((l['x'] - l['w'] / 2) * e), round(l['y'] * e), t0, t1)
    # aproxima devagar (3% na cena), sem degrau: a conta é feita entre os pixels
    z = f'(1-1/(1+0.03*min(1,on/{max(1, n1 - n0)})))'
    cx, cy = .5, .62
    B.filtros.append(f"{atual}perspective=x0='W*{z}*{cx}':y0='H*{z}*{cy}':x1='W-W*{z}*{1 - cx}':y1='H*{z}*{cy}':x2='W*{z}*{cx}':y2='H-H*{z}*{1 - cy:.2f}':x3='W-W*{z}*{1 - cx}':y3='H-H*{z}*{1 - cy:.2f}':eval=frame,format=rgba[zz{j}]")
    atual = f'[zz{j}]'
    # a máscara da tinta: chega, fica cheia e recolhe
    if chega or sai:
        ne = 27 if chega else 0; ns = 12 if sai else 0; meio = max(1, n1 - n0 - ne - ns)
        lado = f'scale={W}:{H}:flags=bicubic,format=gray,setsar=1'
        ps = []
        if chega:
            m = B.entra(['-i', os.path.join(R, 'mancha.mkv')])
            B.filtros.append(f"[{m}:v]settb=1/15360,setpts=N/({FPS}*TB),{lado},tpad=stop_mode=clone:stop_duration={meio / FPS + (0 if sai else SOBRA):.4f}[mc{j}]"); ps.append(f'[mc{j}]')
        else:
            B.filtros.append(f"color=c=white:s={W}x{H}:r={FPS}:d={meio / FPS:.4f},settb=1/15360,setpts=N/({FPS}*TB),format=gray,setsar=1[mc{j}]"); ps.append(f'[mc{j}]')
        if sai:
            m = B.entra(['-i', os.path.join(R, 'mancha-sai.mkv')])
            B.filtros.append(f"[{m}:v]settb=1/15360,setpts=N/({FPS}*TB),{lado},tpad=stop_mode=clone:stop_duration={SOBRA}[ms{j}]"); ps.append(f'[ms{j}]')
        B.filtros.append(f"{''.join(ps)}{f'concat=n=2:v=1,' if len(ps) > 1 else ''}{relogio}[mt{j}]")
        B.filtros.append(f'{atual}[mt{j}]alphamerge[mz{j}]'); atual = f'[mz{j}]'
    B.poe(atual, 0, 0, t0, t1)

    def titulo():
        qs = {}
        for (n, k), (prox, _) in zip(tt['quadros'], tt['quadros'][1:] + [[n1, 0]]):
            for q in range(max(n, n0), min(prox, n1)): qs[q] = os.path.join(G, f"{el['id']}-t{k}.png")
        fim = n1 - (9 if sai else 0)                                # as letras saem antes de a tinta recolher
        qs = {q: v for q, v in qs.items() if q < fim}
        if not qs: return
        a0 = min(qs); i = tira(B, tmp, f"{el['id']}-titulo", [qs[q] for q in range(a0, fim)], n0); g = B.nome()
        B.filtros.append(f"[{i}:v]settb=1/15360,setpts=(N+{a0})/({FPS}*TB),format=rgba,scale={par(tt['w'] * e)}:{par(tt['h'] * e)}{g}")
        B.poe(g, round(tt['x'] * e), round(tt['y'] * e), a0 / FPS, fim / FPS)
    titulo()                                                        # sem parede livre não há título: quem escreve a fala é a legenda, grande, na frente
    g, livre = pessoa(B, el, t0, t1, f'scale={W}:{H}', f"scale={W}:{H}:flags=bicubic,lut=c0='clip((val-24)*1.12,0,255)'")
    # sombra leve da pessoa na parede pintada
    B.filtros.append(f"{livre}lut=c0='val*0.2',gblur=sigma={9 * e:.1f}[sm{j}];color=c=0x5a1f1a:s={W}x{H}:r={FPS}:d={t1 - t0 + SOBRA:.3f},{desde(t0)},format=rgba[sc{j}];[sc{j}][sm{j}]alphamerge[ss{j}]")
    B.poe(f'[ss{j}]', round(9 * e), round(7 * e), t0 + (.35 if chega else 0), t1 - (.3 if sai else 0))
    B.poe(g, 0, 0, t0, t1)
    if tt['cartao']:
        # a cena inteira encolhe para um cartão no meio da tela, sobre um vermelho quase preto
        tc = no_quadro(tt['cartao']); u = f'min(1,max(0,(t-{tc:.3f})/0.32))'; k = f'(1-0.255*(1-pow(1-{u},3)))'
        B.filtros.append(f"{B.atual}split[ca{j}][cb{j}];[cb{j}]scale=w='if(isnan(t),{W},trunc({W}*{k}/2)*2)':h='if(isnan(t),{H},trunc({H}*{k}/2)*2)':eval=frame[cc{j}]")
        B.filtros.append(f"[ca{j}]drawbox=x=0:y=0:w=iw:h=ih:color=0x260206:t=fill:enable='between(t,{tc - .002:.4f},{t1 - .018:.4f})'[cd{j}]")
        B.filtros.append(f"[cd{j}][cc{j}]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,{tc - .002:.4f},{t1 - .018:.4f})'[ce{j}]")
        B.atual = f'[ce{j}]'


def broll(B, el, t0, t1):
    arq, dur = os.path.join(P, el['arquivo']), t1 - t0
    imagem = arq.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    i = B.entra((['-loop', '1'] if imagem else []) + ['-t', f'{dur + SOBRA:.3f}', '-i', arq])
    # imagem parada ganha um zoom lento (5% no tempo todo); vídeo entra mudo
    mov = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
           f"zoompan=z='1+0.05*on/({dur:.3f}*30)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps=30,"
           if imagem else f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,")
    g = B.nome()
    B.filtros.append(f"[{i}:v]{mov}format=rgba,fade=t=in:st=0:d=0.2:alpha=1,fade=t=out:st={max(0, dur - 0.2):.3f}:d=0.2:alpha=1,"
                     f"{desde(t0)}{g}")
    B.poe(g, 0, 0, t0, t1)


ass = os.path.join(P, 'legendas.ass')
versao = re.search(r'version n?(\d+)\.', subprocess.run([FF, '-version'], capture_output=True, text=True, errors='replace').stdout)


def monta(k, n0, n1, els, tmp):
    """Monta um bloco (só imagem) e devolve o arquivo dele."""
    B = Bloco(n0, n1)
    for j, (f0, f1, tm) in enumerate(fundos):
        antes, depois = j > 0 and fundos[j - 1][1] >= f0 - 0.001, j + 1 < len(fundos) and fundos[j + 1][0] <= f1 + 0.001
        a0, a1 = max(f0, B.t0), min(f1 + (TROCA if depois else 0), B.t1)      # o fundo que sai fica por baixo até o novo acender
        if a1 > a0 + 0.001:
            fundo(B, a0, a1, tm, f0 if antes else None)
    for el in els:
        t0, t1 = tempos[el['id']]
        if el['tipo'] == 'mapa': mapa(B, el, t0, t1)
        elif el['tipo'] == 'colagem': colagem(B, el, t0, t1)
        elif el['tipo'] == 'cenario': cenario(B, el, t0, t1, tmp)
        elif el['tipo'] in TELA_CHEIA | SOBRE_ROSTO: cena(B, el, t0, t1)
        elif el['tipo'] == 'broll' and el.get('arquivo') and os.path.exists(os.path.join(P, el['arquivo'])): broll(B, el, t0, t1)
    barra(B)
    legendas(B, k, tmp)
    if os.path.exists(ass) and not LEGENDAS:
        fontes = os.path.join(P, 'fontes')
        caminho = ass.replace('\\', '/').replace(':', '\\:')
        extra = f":fontsdir='{fontes.replace(os.sep, '/').replace(':', chr(92) + ':')}'" if os.path.isdir(fontes) else ''
        B.filtros.append(f"{B.atual}subtitles='{caminho}'{extra}[vf]"); B.atual = '[vf]'
    B.filtros.append(f'{B.atual}setpts=PTS-{B.t0:.6f}/TB[fim]')
    # os filtros vão num arquivo: com muitas camadas a linha de comando passa do limite do Windows (32 mil letras)
    script = os.path.join(tmp, f'filtro-{k:04d}.txt')
    with open(script, 'w', encoding='utf-8') as f:
        f.write(';\n'.join(B.filtros))
    out = os.path.join(tmp, f'{k:04d}.mp4')
    # ffmpeg 7 ou mais novo lê a opção de um arquivo com "-/"; os antigos usam -filter_complex_script
    opcao = ['-filter_complex_script', script] if versao and int(versao[1]) < 7 else ['-/filter_complex', script]
    rodar(CALADO + B.entradas + opcao + ['-map', '[fim]', '-an', '-frames:v', str(n1 - n0), '-r', str(FPS), '-c:v', 'libx264',
          '-preset', 'veryfast' if a.rapido else 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-video_track_timescale', '15360', out])
    return (out, n1 - n0), B.n


def som(tmp):
    """O áudio inteiro de uma vez: música baixa, corte de ronco abaixo de 70 Hz e volume padrão de vídeo online (-14 LUFS)."""
    entradas, f, fonte = ['-i', cortado], '', '[0:a]'
    if a.musica:
        entradas += ['-stream_loop', '-1', '-i', a.musica]
        f = (f"[1:a]volume=0.08,afade=t=out:st={max(0, total - 3):.2f}:d=3,atrim=0:{total:.2f}[mus];"
             f"[0:a][mus]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[af];")
        fonte = '[af]'
    out = os.path.join(tmp, 'som.m4a')
    rodar(CALADO + entradas + ['-filter_complex', f'{f}{fonte}highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]', '-map', '[a]',
                               '-c:a', 'aac', '-b:a', '192k', out])
    return out, 0


# blocos: a emenda cai sempre na entrada de um elemento, nunca no meio dele
usados = [e for e in fila if e['id'] not in curtos]
peso = lambda e: len(glob.glob(os.path.join(P, 'graficos', glob.escape(e['id']) + '-*.png')))
fim_n = round(total * FPS)
blocos, atual, carga, ini = [], [], 0, 0
for el in usados:
    n = round(tempos[el['id']][0] * FPS)
    livre = all(round(tempos[e['id']][1] * FPS) <= n for e in atual)      # o nome da pessoa entra com um desenho ainda na tela
    if n > ini and atual and livre and (n - ini >= 15 * FPS or carga + peso(el) > 60):
        blocos.append((ini, n, atual)); atual, carga, ini = [], 0, n
    atual.append(el); carga += peso(el)
blocos.append((ini, fim_n, atual))
tmp = tempfile.mkdtemp(prefix='edicao-')
partes = em_paralelo([lambda: som(tmp)] + [lambda k=k, b=b: monta(k, *b, tmp) for k, b in enumerate(blocos)], max(2, min(4, (os.cpu_count() or 4) // 4)))
final = os.path.join(P, 'video-previa.mp4' if a.rapido else 'video-editado.mp4')
rodar(CALADO + emenda([p for p, _ in partes[1:]], tmp, 'blocos.txt') + ['-i', partes[0][0], '-map', '0:v', '-map', '1:a', '-c', 'copy',
      '-movflags', '+faststart', final])
shutil.rmtree(tmp, ignore_errors=True)
print(f'Pronto: {final} ({FMT}, {W}x{H}, {sum(n for _, n in partes) - len(blocos)} camadas em {len(blocos)} blocos)')
