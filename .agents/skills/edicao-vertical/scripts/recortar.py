"""Recorta a pessoa do fundo nos trechos de colagem e de cenário desenhado, e prepara o desenho da sala.

Uso: python recortar.py pasta [--baixar]      (montar.py já chama este passo sozinho)
     python recortar.py --verificar           (diz o que falta instalar, sem mexer em nada)
Lê pasta/cortado.mp4, plano.json e segmentos.json; grava em pasta/recortes/:
  <id>.mkv e <id>.json   a máscara da pessoa quadro a quadro e onde ela está na tela
  <id>-cor.mp4           na Colagem, a imagem da cabeça já centralizada (a máscara dela é o <id>.mkv)
  pessoa.json, cabeca.png, corpo.png   na Colagem, o que foi aprendido da pessoa: medidas, cores da roupa, a cabeça parada
  sala.json              no Cenário, a composição do desenho (o cenario.json do projeto muda o que quiser nela)
  <id>-area.json         onde o título cabe em cada cena de cenário
  mancha.mkv             a tinta que se espalha a partir da pessoa
O recorte usa o Robust Video Matting (código aberto, GPL-3.0), um arquivo de 15 MB. --baixar busca o arquivo: peça o ok antes.
"""
import copy, hashlib, json, os, pickle, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, gravar, ffmpeg, medidas, rodar, Linha, tempo_elemento, em_paralelo, ler_plano, pecas, RECORTE, FPS
try:
    import numpy as np
except ImportError:
    if '--verificar' not in sys.argv and '--baixar' not in sys.argv: sys.exit('Falta o numpy. Com o ok do aluno, rode: pip install onnxruntime numpy')

URL = 'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx'
SHA = '88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828'
MODELO = os.environ.get('EDITOR_RECORTE') or os.path.join(os.path.expanduser('~'), '.edicao-vertical', 'rvm_mobilenetv3_fp32.onnx')
LADO = 960          # lado maior em que a máscara é calculada (a borda sai limpa e roda sem placa de vídeo)
PINCELADA = 0.9     # segundos da pincelada


def verificar():
    import importlib.util
    pacotes = [p for p in ('onnxruntime', 'numpy') if not importlib.util.find_spec(p)]
    if pacotes: print('Falta instalar: pip install ' + ' '.join(pacotes))
    if not os.path.exists(MODELO): print('Falta baixar o recorte (15 MB): python recortar.py --baixar')
    if not pacotes and os.path.exists(MODELO): print('Recorte da pessoa pronto para usar.')


def baixar():
    import urllib.request
    os.makedirs(os.path.dirname(MODELO), exist_ok=True)
    dados = urllib.request.urlopen(URL, timeout=120).read()
    if hashlib.sha256(dados).hexdigest() != SHA:
        sys.exit('O arquivo do recorte veio diferente do esperado e não foi gravado. Tente de novo mais tarde.')
    with open(MODELO, 'wb') as f:
        f.write(dados)
    print(f'Recorte instalado em {MODELO}')


_local = threading.local()


def sessao():
    """Uma sessão por linha de trabalho: as cenas são recortadas ao mesmo tempo."""
    if not hasattr(_local, 's'):
        if not os.path.exists(MODELO):
            sys.exit(f'Falta o arquivo que recorta a pessoa do fundo (15 MB, código aberto). Com o ok do aluno, rode: python recortar.py --baixar\n'
                     f'Ele vem de {URL}')
        try:
            import onnxruntime as ort
        except ImportError:
            sys.exit('Falta o onnxruntime. Com o ok do aluno, rode: pip install onnxruntime numpy')
        op = ort.SessionOptions(); op.intra_op_num_threads = 3; op.log_severity_level = 3
        gpu = [p for p in ('CUDAExecutionProvider', 'DmlExecutionProvider', 'CoreMLExecutionProvider') if p in ort.get_available_providers()]
        _local.s = ort.InferenceSession(MODELO, op, providers=gpu + ['CPUExecutionProvider'])
    return _local.s


class Mascara:
    """Máscara quadro a quadro: a rede lembra dos quadros anteriores, e por isso o contorno não treme."""
    def __init__(self, w, h):
        self.rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
        self.razao = np.array([min(1.0, 400 / max(w, h))], np.float32)

    def __call__(self, rgb):
        x = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        r = self.rec
        s = sessao().run(None, {'src': x, 'r1i': r[0], 'r2i': r[1], 'r3i': r[2], 'r4i': r[3], 'downsample_ratio': self.razao})
        self.rec = s[2:]
        return s[1][0, 0]


def menor(W, H):
    e = min(1.0, LADO / max(W, H))
    return round(W * e / 2) * 2, round(H * e / 2) * 2


def busca(n):
    """Tempo de busca que cai exatamente no quadro n (um pouco antes dele)."""
    return f'{max(0, (n - 0.4) / FPS):.4f}'


def quadros_de(video, n0, n1, w, h, corte=''):
    """Lê os quadros n0 a n1 do vídeo cortado, um por um, em RGB. corte: filtro crop, para ler só um pedaço da tela."""
    p = subprocess.Popen([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-ss', busca(n0), '-i', video, '-frames:v', str(n1 - n0),
                          '-vf', f'{corte}scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    try:
        while True:
            b = p.stdout.read(w * h * 3)
            if len(b) < w * h * 3: break
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally:
        p.stdout.close(); p.kill(); p.wait()


def cena(video, el, n0, n1, W, H, saida):
    """Grava a máscara da pessoa nos quadros n0 a n1 e a caixa em que ela fica."""
    w, h = menor(W, H)
    arq, info = os.path.join(saida, f"{el['id']}.mkv"), os.path.join(saida, f"{el['id']}.json")
    chave = [n0, n1, W, H, origem(video)]
    if os.path.exists(arq) and os.path.exists(info) and ler(info).get('chave') == chave:
        return ler(info)
    enc = subprocess.Popen([ffmpeg(), '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{w}x{h}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'ffv1', arq], stdin=subprocess.PIPE)
    m, caixas, soma, n = Mascara(w, h), [], np.zeros((h, w), np.float32), 0
    for q in quadros_de(video, n0, n1, w, h):
        a = m(q)
        enc.stdin.write((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
        soma += a; n += 1
        xs, ys = np.where((a > .5).mean(0) > .01)[0], np.where((a > .5).mean(1) > .01)[0]
        if len(xs) and len(ys): caixas.append((xs[0] / w, ys[0] / h, (xs[-1] + 1) / w, (ys[-1] + 1) / h))
    enc.stdin.close(); enc.wait()
    if len(caixas) < max(1, n * .5):
        sys.exit(f"{el['id']}: não achei a pessoa neste trecho. Troque a colagem ou o cenário de lugar, para um momento em que ela aparece.")
    c = np.array(caixas)
    cx = [float(np.percentile(c[:, k], p)) for k, p in ((0, 3), (1, 3), (2, 97), (3, 97))]
    d = {'chave': chave, 'quadros': n, 'caixa': [round(v, 4) for v in cx]}
    media = soma / max(1, n)
    np.save(os.path.join(saida, f"{el['id']}-media.npy"), (media * 255).astype(np.uint8))
    gravar(info, d)
    return d


def origem(video):
    """O que identifica o vídeo cortado: a marca do montar.py (os mesmos cortes dão o mesmo recorte) ou o arquivo."""
    m = os.path.join(os.path.dirname(video), 'cortado.json')
    return ler(m)['marca'] if os.path.exists(m) else [os.path.getsize(video), int(os.path.getmtime(video))]


def momentos(segs, quantos, fora=()):
    """Tempos espalhados pelo vídeo cortado, longe das emendas, só em trechos sem zoom e fora dos intervalos de 'fora'."""
    livres = [(s['saida'] + .1, s['saida'] + s['fim'] - s['ini'] - .1) for s in segs['segmentos']]
    livres = [(a, b) for a, b in livres if b > a and not any(a < y and b > x for x, y in fora)] or [(0, .1)]
    total, sai = sum(b - a for a, b in livres), []
    for k in range(quantos):
        alvo = total * (k + .5) / quantos
        for a, b in livres:
            if alvo <= b - a: sai.append(a + alvo); break
            alvo -= b - a
    return sai


# ---------- a cabeça da colagem ----------
class Pessoa:
    """O que a colagem precisa saber da pessoa: onde fica a cabeça no vídeo, o tamanho do recorte e as cores da roupa."""
    ALT = 420   # do alto do cabelo ao queixo, em pixels de trabalho (o maior tamanho em que a cabeça aparece)

    def __init__(self, video, segs, plano, W, H, fora):
        from cabeca import Cabeca, acha_rosto, pele
        w, h = menor(W, H)
        ns = [int(t * FPS) for t in momentos(segs, 12, fora)]

        def olha(n):
            q = next(quadros_de(video, n, n + 1, w, h), None)
            if q is None: return None
            m = Mascara(w, h); m(q); m(q); a = m(q)
            return n, q, a, acha_rosto(q, a)
        vistos = [x for x in em_paralelo([lambda n=n: olha(n) for n in ns], 4) if x]
        cx = plano.get('cabeca')
        rostos = [(n, a, np.array(cx, np.float32) * [w, h, w, h] if cx else r) for n, q, a, r in vistos if cx or r is not None]
        if not rostos:
            sys.exit('Colagem: não achei o rosto. Olhe um quadro de cortado.mp4 e ponha no plano.json "cabeca": [x0, y0, x1, y1] '
                     '(da raiz do cabelo ao queixo e de orelha a orelha, em fração da tela).')
        LW = float(np.median([r[2] - r[0] for _, _, r in rostos])); LH = float(np.median([r[3] - r[1] for _, _, r in rostos]))
        rostos = [x for x in rostos if abs((x[2][2] - x[2][0]) / LW - 1) < .3] or rostos

        def alto(a, r):
            c = (a[:, max(0, int(r[0])):int(r[2])] > .5).any(1)
            return int(np.argmax(c)) if c.any() else r[1]
        topos, k = [alto(a, r) for _, a, r in rostos], W / w
        alt = float(np.median([r[3] - t for (_, _, r), t in zip(rostos, topos)])) * k
        self.z = min(1.0, self.ALT / alt)                                    # escala de trabalho em relação ao vídeo
        xs, ys = [(r[0] + r[2]) / 2 for _, _, r in rostos], [r[3] for _, _, r in rostos]
        lim = lambda v, t: int(min(max(0, v), t) / 2) * 2
        x0, x1 = lim((min(xs) - 2.1 * LW) * k, W), lim((max(xs) + 2.1 * LW) * k, W)
        y0, y1 = lim((min(topos) - .3 * LH) * k, H), lim((max(ys) + 3.2 * LH) * k, H)
        self.corte = (x0, y0, x1 - x0, y1 - y0)
        am = [x for x in em_paralelo([lambda n=n: self._amostra(video, n) for n, _, _ in rostos], 4)]
        cz = None
        if cx: cz = [(cx[0] * W - x0) / (x1 - x0), (cx[1] * H - y0) / (y1 - y0), (cx[2] * W - x0) / (x1 - x0), (cx[3] * H - y0) / (y1 - y0)]
        self.C = Cabeca(am, cz, plano.get('cabelo'))
        # quanto a cabeça com o cabelo ocupa em volta do queixo, e quanto ela anda no quadro
        lados, onde, feitas = [], [], []
        for q, a in am:
            c = copy.copy(self.C); c.ant = None; c.segue(q, longe=True); s, (px, py) = c(q, a)
            yy, xx = np.where((s > .5).sum(1) > 2)[0], np.where((s > .5).sum(0) > 2)[0]
            if len(yy) and len(xx): lados.append((px - xx[0], xx[-1] - px, py - yy[0], yy[-1] - py)); onde.append((px, py)); feitas.append((q, a, s, px, py))
        L = np.percentile(np.array(lados), 85, axis=0); f = .04 * self.C.H
        self.esq, self.dir, self.cima, self.baixo = (float(v + f) for v in L)
        self.alt = float(np.median([l[2] for l in lados]))
        P = np.array(onde); mx, my = .4 * self.C.W, .22 * self.C.H
        hh, ww = am[0][1].shape
        c0, c1 = max(0, int((P[:, 0].min() - self.esq - mx) / 2) * 2), min(ww, int((P[:, 0].max() + self.dir + mx) / 2) * 2)
        l0, l1 = max(0, int((P[:, 1].min() - self.cima - my) / 2) * 2), min(hh, int((P[:, 1].max() + self.baixo + my) / 2) * 2)
        # daqui em diante só se lê o pedaço da tela onde a cabeça anda
        z = self.z
        self.corte = (x0 + round(c0 / z / 2) * 2, y0 + round(l0 / z / 2) * 2, round((c1 - c0) / z / 2) * 2, round((l1 - l0) / z / 2) * 2)
        self.corte = (*self.corte[:2], min(self.corte[2], (W - self.corte[0]) // 2 * 2), min(self.corte[3], (H - self.corte[1]) // 2 * 2))
        self.centro = (float(np.median(P[:, 0])) - c0, float(np.median(P[:, 1])) - l0)
        self.w, self.h = int((self.esq + self.dir) / 2) * 2, int((self.cima + self.baixo) / 2) * 2
        self._cores(feitas, pele)
        self.parada = feitas[int(np.argmin([np.abs(np.array((x[3], x[4])) - np.median(P, 0)).sum() for x in feitas]))]

    def tam(self):
        return max(2, round(self.corte[2] * self.z / 2) * 2), max(2, round(self.corte[3] * self.z / 2) * 2)

    def filtro(self):
        x, y, w, h = self.corte
        return f'crop={w}:{h}:{x}:{y},'

    def _amostra(self, video, n):
        w, h = self.tam()
        q = next(quadros_de(video, n, n + 1, w, h, self.filtro()))
        m = Mascara(w, h); m(q); m(q)
        return q, m(q)

    def _cores(self, feitas, pele):
        """Cores da roupa e da pele, para o corpinho de papel sair vestido como a pessoa."""
        W, H = self.C.W, self.C.H; junta = {'casaco': [], 'blusa': [], 'pele': []}
        for q, a, s, cx, ch in feitas:
            yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
            dx, dy, p = np.abs(xx - cx) / W, (yy - ch) / H, pele(q)
            roupa = (a > .9) & (s < .1) & ~p
            junta['casaco'].append(q[roupa & (dx > .75) & (dx < 1.6) & (dy > .4) & (dy < 1.8)])
            junta['blusa'].append(q[roupa & (dx < .22) & (dy > .4) & (dy < 1.1)])
            junta['pele'].append(q[(s > .9) & p & (dy < -.15) & (dy > -.8) & (dx < .4)])
        self.cores = {k: '#%02x%02x%02x' % tuple(int(c) for c in np.median(np.concatenate(v), 0)) for k, v in junta.items() if sum(map(len, v)) > 200}

    def recorta(self, img, x, y):
        """O pedaço da cabeça com o queixo num ponto fixo, lido entre os pixels (sem degrau quando ela anda devagar)."""
        x0, y0 = x - self.esq, y - self.cima
        ix, iy = int(np.floor(x0)), int(np.floor(y0)); fx, fy = x0 - ix, y0 - iy
        X, Y = np.clip(np.arange(ix, ix + self.w + 1), 0, img.shape[1] - 1), np.clip(np.arange(iy, iy + self.h + 1), 0, img.shape[0] - 1)
        p = img[Y[0]:Y[-1] + 1, X[0]:X[-1] + 1] if X[-1] - X[0] == self.w and Y[-1] - Y[0] == self.h else img[Y][:, X]
        p = p.astype(np.float32)
        p = p[:, :-1] * (1 - fx) + p[:, 1:] * fx
        return p[:-1] * (1 - fy) + p[1:] * fy

    def cena(self, video, el, n0, n1, saida, chave):
        cor, arq, info = (os.path.join(saida, el['id'] + x) for x in ('-cor.mp4', '.mkv', '.json'))
        w, h = self.tam()
        grava = lambda fmt, cod, sai: subprocess.Popen([ffmpeg(), '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', f'{self.w}x{self.h}',
                                                        '-r', str(FPS), '-i', '-', *cod, sai], stdin=subprocess.PIPE)
        a, b = grava('rgb24', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-threads', '2', '-pix_fmt', 'yuv420p'], cor), grava('gray', ['-c:v', 'ffv1'], arq)
        C, M, onde, n = copy.copy(self.C), Mascara(w, h), None, 0
        C.ant, C.onde, C.w, C.h = None, self.centro, w, h
        for q in quadros_de(video, n0, n1, w, h, self.filtro()):
            m = M(q)
            if onde is None: m = M(q); C.segue(q, longe=True)
            s, (cx, ch) = C(q, m)
            # segue a cabeça com calma: o balanço curto dela, falando, continua no vídeo
            onde = [cx, ch] if onde is None else [o + .16 * (v - o) for o, v in zip(onde, (cx, ch))]
            a.stdin.write((self.recorta(q, *onde) + .5).astype(np.uint8).tobytes())
            b.stdin.write((np.clip(self.recorta(s, *onde), 0, 1) * 255 + .5).astype(np.uint8).tobytes())
            n += 1
        for p in (a, b): p.stdin.close(); p.wait()
        gravar(info, {'chave': chave, 'quadros': n})


def corpo_foto(pasta, saida):
    """O corpo que o aluno mandou (corpo.jpg ou corpo.png, em pé e inteiro): sem o fundo e sem a cabeça."""
    from cabeca import acha_rosto
    foto = next((os.path.join(pasta, 'corpo' + x) for x in ('.png', '.jpg', '.jpeg', '.webp') if os.path.exists(os.path.join(pasta, 'corpo' + x))), None)
    if not foto: return None
    w0, h0 = medidas(foto); e = min(1, 1400 / max(w0, h0)); w, h = round(w0 * e / 2) * 2, round(h0 * e / 2) * 2
    q = np.frombuffer(subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i', foto, '-vf', f'scale={w}:{h}', '-frames:v', '1', '-f', 'rawvideo',
                                      '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(h, w, 3)
    m = Mascara(w, h)
    for _ in range(4): a = m(q)
    r = acha_rosto(q, a)
    if r is None:
        print('aviso: não achei o rosto em ' + os.path.basename(foto) + '; o corpo vai desenhado'); return None
    a = a.copy(); chin = int(r[3] - .04 * (r[3] - r[1])); a[:chin] = 0
    # do pescoço para cima da linha do ombro, só o pescoço: o cabelo da foto não sobra atrás da cabeça do vídeo
    cx, L, yy, xx = (r[0] + r[2]) / 2, r[2] - r[0], *np.mgrid[0:h, 0:w]
    a[(yy < chin + .22 * (r[3] - r[1])) & (np.abs(xx - cx) > .34 * L)] = 0
    ys, xs = np.where((a > .5).any(1))[0], np.where((a > .5).any(0))[0]
    c = (slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1))
    png(os.path.join(saida, 'corpo.png'), np.dstack([q, (np.clip(a, 0, 1) * 255).astype(np.uint8)])[c])
    return {'pescoco': round(float((cx - xs[0]) / len(xs)), 4), 'razao': round(len(xs) / len(ys), 4)}


def cabecas(pasta, plano, segs, video, saida, els, quadro, tempos, W, H):
    """A cabeça de cada cena de colagem. Devolve as medidas para o montar.py."""
    base = [origem(video), W, H, plano.get('cabeca'), plano.get('cabelo'), 4]
    arq = os.path.join(saida, 'pessoa.json')
    chave = lambda e: [*base, *map(quadro, tempos[e['id']])]
    precisa = [e for e in els if (e['dados'].get('pessoa') != 'nenhuma')]
    pronta = lambda e: all(os.path.exists(os.path.join(saida, e['id'] + x)) for x in ('.mkv', '-cor.mp4', '.json')) and ler(os.path.join(saida, e['id'] + '.json')).get('chave') == chave(e)
    falta = [e for e in precisa if not pronta(e)]
    foto = next((x for x in ('corpo.png', 'corpo.jpg', 'corpo.jpeg', 'corpo.webp') if os.path.exists(os.path.join(pasta, x))), '')
    foto = [foto, os.path.getsize(os.path.join(pasta, foto))] if foto else []
    velho = ler(arq) if os.path.exists(arq) else {}
    if falta or velho.get('base') != base or velho.get('foto') != foto:
        fora = [tempo_elemento(e, Linha(segs, ler(os.path.join(pasta, 'palavras.json')))) for e in plano['elementos'] if e['tipo'] in ('rosto', 'broll')]
        p = Pessoa(video, segs, plano, W, H, [f for f in fora])
        # as cenas vão em processos separados, cada um com a sua parte (dentro de um processo só, o Python faz uma conta por vez)
        filas = [[] for _ in range(max(1, min(len(falta), 6, (os.cpu_count() or 4) // 3)))]
        for e in sorted(falta, key=lambda e: tempos[e['id']][0] - tempos[e['id']][1]):
            min(filas, key=lambda f: sum(b - a for _, a, b, _ in f)).append((e['id'], *map(quadro, tempos[e['id']]), chave(e)))
        guarda = os.path.join(saida, '_pessoa.tmp')
        if falta:
            with open(guarda, 'wb') as f: pickle.dump(p, f)
            em_paralelo([lambda f=f: rodar([sys.executable, os.path.abspath(__file__), pasta, '--cenas', json.dumps(f)]) for f in filas], len(filas))
            os.remove(guarda)
        q, _, s, cx, ch = p.parada
        png(os.path.join(saida, 'cabeca.png'), np.dstack([p.recorta(q, cx, ch), np.clip(p.recorta(s, cx, ch), 0, 1) * 255]).astype(np.uint8))
        novo = {'base': base, 'foto': foto, 'w': p.w, 'h': p.h, 'cx': round(p.esq, 1), 'chin': round(p.cima, 1), 'alt': round(p.alt, 1), 'desce': round(p.baixo / p.alt, 3),
                'cores': p.cores, 'cabelo': 'longo' if p.C.longo else 'curto', 'corpo': corpo_foto(pasta, saida)}
        gravar(arq, novo)
        # o corpinho e as peças que mostram a cabeça (régua, perfil, foto) são desenhados de novo, agora com a pessoa certa
        so = ['_corpo'] + [e['id'] for e in els if any(x.get('peca') in ('regua', 'perfil') or x.get('peca') == 'polaroid' and not x.get('imagem') for x in pecas(e))]
        rodar([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'graficos.py'), pasta, '--so', ','.join(so)])
        velho = novo
    print(f"Recorte: {len(precisa)} cenas de colagem ({len(falta)} novas), cabelo {velho['cabelo']}")
    return velho


# ---------- o cenário desenhado ----------
def media_caixa(a, r):
    """Média numa janela (2r+1) x (2r+1), por soma acumulada: o tempo não cresce com o tamanho da janela."""
    for e in (0, 1):
        p = np.pad(a, [(r + 1, r) if k == e else (0, 0) for k in range(a.ndim)], mode='edge')
        s = np.cumsum(p, axis=e, dtype=np.float64)
        n = a.shape[e]
        s = np.take(s, range(2 * r + 1, 2 * r + 1 + n), axis=e) - np.take(s, range(0, n), axis=e)
        a = (s / (2 * r + 1)).astype(np.float32)
    return a


def png(arq, img):
    h, w = img.shape[:2]
    subprocess.run([ffmpeg(), '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba' if img.shape[2] == 4 else 'rgb24', '-s', f'{w}x{h}',
                    '-i', '-', '-frames:v', '1', '-update', '1', arq], input=img.tobytes(), check=True)


# ---------- o cenário desenhado ----------
def silhueta(els, saida):
    """Onde a pessoa fica nas cenas de cenário, em pixels do desenho: alto da cabeça, ombros, base e os lados livres."""
    ocupa = np.max([np.load(os.path.join(saida, f"{e['id']}-media.npy")) for e in els], 0) > 40
    h, w = ocupa.shape
    TW, TH = (1080, 1920) if h > w else (1920, 1080)
    lin = np.where(ocupa.mean(1) > .012)[0]
    larg = ocupa.sum(1).astype(np.float32)
    topo, base = int(lin[0]), int(lin[-1])
    meio = larg[topo:topo + max(4, (base - topo) * 6 // 10)]
    ombro = topo + int(np.argmax(meio > .72 * meio.max()))
    ombro = max(ombro, topo + int((base - topo) * .22))
    faixa = np.where(ocupa[topo:ombro + 1].any(0))[0]
    cab = np.where(ocupa[topo:topo + max(2, (ombro - topo) * 6 // 10)].any(0))[0]
    corpo = np.where(ocupa[ombro:base + 1].mean(0) > .1)[0]
    k = TW / w
    return {'W': TW, 'H': TH, 'topo': round(topo * k), 'ombro': round(ombro * k), 'base': round(base * k), 'esq': round(faixa[0] * k), 'dir': round((faixa[-1] + 1) * k), 'cabeca': [round(cab[0] * k), round((cab[-1] + 1) * k)],
            'corpo': [round(corpo[0] * k), round((corpo[-1] + 1) * k)]}


def area_titulo(p, pedido=None):
    """Onde o título cabe: acima da cabeça (em pé) ou do lado mais livre (deitado). Sem espaço ('baixo'), não há título: a fala segue na legenda."""
    W, H = p['W'], p['H']
    if H > W:
        y0 = 225 if p['topo'] > 600 else 110
        alto = p['topo'] - 20 - y0
        if alto < 210: return {'lugar': 'baixo', 'x': 100, 'y': 1330, 'w': 880, 'h': 430}
        return {'lugar': 'cima', 'x': 120, 'y': y0, 'w': 840, 'h': round(min(640, alto))}
    livre = {'esquerda': p['corpo'][0] - 40 - 90, 'direita': W - 90 - p['corpo'][1] - 40}
    lado = pedido if pedido in livre and livre[pedido] > 300 else max(livre, key=livre.get)
    if livre[lado] < 300: return {'lugar': 'baixo', 'x': 200, 'y': 640, 'w': 1520, 'h': 380, 'alinha': 'meio'}
    g = round(min(840, livre[lado]))
    return {'lugar': lado, 'x': 90 if lado == 'esquerda' else W - 90 - g, 'y': 90, 'w': g, 'h': round(max(380, min(640, p['ombro'] - 40)))}


ASSENTO, PAREDE = {'sofa', 'poltrona', 'cama'}, {'estante', 'prateleira', 'janela', 'porta', 'lousa', 'tv', 'espelho', 'relogio'}


def sala(p, dele, area):
    """A composição do desenho. Sai sozinha, em volta da pessoa: sofá atrás dos ombros, planta, quadro, luminária e lustre (e a mesa, se ela está atrás de uma).
    O cenario.json do projeto troca o que quiser, para o desenho repetir os móveis de verdade dela."""
    W, H, V = p['W'], p['H'], p['H'] > p['W']
    s = {'moveis': [], 'enfeites': []}
    y = round(min(max(p['ombro'] + (110 if V else 60), p['topo'] + .15 * H), H - 260))
    mesa = p['base'] < H * .965
    if V: sofa = {'tipo': 'sofa', 'x': 45, 'y': y, 'w': 990, 'h': H - y + 40}
    else: sofa = {'tipo': 'sofa', 'x': 110, 'y': y, 'w': 1700, 'h': H - y + 40, 'almofada': 230}
    s['moveis'].append(sofa)
    if mesa:
        ym = p['base'] - 46
        s['moveis'].append({'tipo': 'mesa', 'x': 0, 'y': ym, 'w': W, 'h': H - ym})
        if ym - y < 330: sofa['almofada'] = max(150, min(230, ym - y + 40))
    # de que lado vão os enfeites: em pé, a planta e o quadro à esquerda e a luminária à direita; deitado, tudo do lado oposto ao do título
    def planta(x0, x1, teto=250):
        l = round(min(teto, x1 - x0))
        if l < 130: return
        h = round(l * 1.22); pl = {'tipo': 'planta', 'x': round(x0 + (min(teto * 1.1, x1 - x0) - l) / 2), 'y': y + 14 - h, 'w': l, 'h': h}
        q = round(l * .54); alto = pl['y'] - round(q * 1.2) - (14 if V else 22)
        s['enfeites'].append(pl)
        if alto > 20: s['enfeites'].insert(0, {'tipo': 'quadro', 'x': round(pl['x'] + l * .02), 'y': alto, 'w': q, 'h': round(q * 1.2)})
        return pl

    def abajur(x0, x1):
        l = round(min(205, x1 - x0))
        if l < 110: return
        alto = max(30, min(p['topo'] - 8, y - 380)) if V else max(60, y - 480)
        s['enfeites'].append({'tipo': 'abajur', 'x': round(x1 - l), 'y': alto, 'w': l, 'h': y - alto + 20})
    if V: pl = planta(36, p['esq'] - 14); abajur(p['dir'] + 14, W - 34)
    elif area['lugar'] == 'esquerda': pl = planta(p['dir'] + 40, W - 280, 270); abajur(p['dir'] + 330, W - 70)
    else: pl = planta(280, p['esq'] - 40, 270); abajur(70, 275)
    if V and p['topo'] > 600: s['lustre'] = {'x': W // 2 - 125, 'y': -4, 'w': 250, 'h': 215}
    if not V and area['lugar'] != 'baixo':
        livre = (p['dir'], W) if area['lugar'] == 'esquerda' else (0, p['esq'])
        if livre[1] - livre[0] > 860: s['lustre'] = {'x': round(sum(livre) / 2 - 125), 'y': -4, 'w': 250, 'h': 215}
    # o que ela pediu entra no lugar do padrão do mesmo tipo; o resto do padrão fica, menos o que cairia em cima ou ficaria no ar
    fora = set(dele.get('sem') or [])
    for k in ('moveis', 'enfeites'):
        novos = dele.get(k) or []; tipos = {o['tipo'] for o in novos} | fora
        if tipos & ASSENTO: tipos |= ASSENTO
        s[k] = [o for o in s[k] if o['tipo'] not in tipos] + novos
    s['moveis'].sort(key=lambda o: 0 if o['tipo'] in PAREDE else 2 if o['tipo'] in ('mesa', 'bancada') else 1)
    dela = [*(dele.get('moveis') or []), *(dele.get('enfeites') or [])]
    chao = any(o['tipo'] in ASSENTO | {'bancada'} for o in s['moveis'])
    def cobre(a, b):
        l = min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x']); h = min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])
        return l > 0 and h > 0 and l * h > .25 * min(a['w'] * a['h'], b['w'] * b['h'])
    s['enfeites'] = [o for o in s['enfeites'] if o in dela or (chao or o['tipo'] == 'quadro') and not any(cobre(o, d) for d in dela if d['tipo'] not in ASSENTO | {'mesa', 'bancada'})]
    s.update({k: v for k, v in dele.items() if k in ('frente', 'lustre', 'imagem')})
    if 'lustre' in fora: s['lustre'] = None
    pl = next((o for o in s['enfeites'] if o['tipo'] in ('planta', 'plantaalta')), None) or next(iter(s['enfeites']), None)
    r = {}
    if pl: r['raios'] = {'tipo': 'raios', 'x': pl['x'] + pl['w'] / 2, 'y': pl['y'] + pl['h'] * .5, 'r': max(pl['w'], pl['h']) * .56}
    chao = p['base'] - 46 if mesa else H
    dx = min(W - 60, p['corpo'][1] + 150) if not V else 985
    r['brilhos'] = {'tipo': 'brilhos', 'pontos': [{'x': dx - 175, 'y': y + 64, 't': 46}, {'x': dx, 'y': y + 100, 't': 62},
                                                  {'x': 112 if V else 300, 'y': min(H - 120, chao + 130) if mesa else H - 125, 't': 64, 'forma': 'estrela', **({'cor': '#cb1f2c'} if mesa else {})}]}
    em_cima = lambda q: any(o['x'] - 40 < q['x'] < o['x'] + o['w'] + 40 and o['y'] - 40 < q['y'] < o['y'] + o['h'] + 40 for o in s.get('frente') or [])
    r['brilhos']['pontos'] = [q for q in r['brilhos']['pontos'] if not em_cima(q)]      # nada de estrela em cima da xícara ou dos livros
    if pl and pl['x'] + pl['w'] * .8 + 95 < (p['cabeca'][0] if pl['x'] < p['cabeca'][0] else W):
        r['seta'] = {'tipo': 'seta', 'x': pl['x'] + pl['w'] * .8, 'y': pl['y'] + 26, 'dx': 58, 'dy': -165}
    x0, x1, y0, y1 = area['x'], area['x'] + area['w'], area['y'], area['y'] + area['h']
    t = '#cb1f2c'
    y1 = min([y1] + [o['y'] + 10 for o in s['enfeites']]) if V else y1         # as estrelas de baixo não encostam na luminária
    if area['lugar'] != 'baixo':
        r['estrelas'] = {'tipo': 'brilhos', 'pontos': [{'x': max(48, x0 - 52), 'y': y0 + 46, 't': 44, 'cor': t}, {'x': min(W - 56, x1 + 44), 'y': y0 + 20, 't': 48, 'cor': t, 'forma': 'estrela'},
                                                       {'x': max(48, x0 - 40), 'y': y1 - 40, 't': 38, 'cor': t}, {'x': min(W - 50, x1 + 40), 'y': y1 - 60, 't': 38, 'cor': t}]}
    s['rabiscos'] = {**r, **(dele.get('rabiscos') or {})}
    return s


def mancha(W, H, p, saida):
    """A tinta que toma conta da tela: nasce em volta da pessoa e se espalha em lascas, com a borda seca do pincel. Um vídeo de máscara para chegar e um para sair."""
    w, h = round(W / 2 / 2) * 2, round(H / 2 / 2) * 2
    ent, sai = os.path.join(saida, 'mancha.mkv'), os.path.join(saida, 'mancha-sai.mkv')
    g = np.random.default_rng(8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = w / p['W']; cx, cy = (p['corpo'][0] + p['corpo'][1]) / 2 * k, (p['topo'] * .8 + p['base'] * .2) * k
    d = np.hypot((xx - cx) * 1.12, (yy - cy) * .82); d /= max(np.hypot(max(cx, w - cx) * 1.12, max(cy, h - cy) * .82), 1)
    # lascas: cada pedaço da parede (células de um mosaico irregular) recebe a tinta um pouco antes ou depois do vizinho
    n = 150; px, py, atraso = g.uniform(0, w, n), g.uniform(0, h, n), g.uniform(-.17, .17, n)
    q = (yy + (media_caixa(g.normal(0, 1, (h, w)).astype(np.float32), 5) * 60)), (xx + (media_caixa(g.normal(0, 1, (h, w)).astype(np.float32), 5) * 60))
    perto, qual = np.full((h, w), 1e9, np.float32), np.zeros((h, w), np.int16)
    for i in range(n):
        v = (q[1] - px[i]) ** 2 + (q[0] - py[i]) ** 2
        m = v < perto; perto[m] = v[m]; qual[m] = i
    lasca = media_caixa(atraso[qual].astype(np.float32), 5)
    # borda seca: cerdas finas, só em alguns trechos do contorno
    fino = media_caixa(g.normal(0, 1, (h, w)).astype(np.float32), 1); fino /= abs(fino).max()
    onde = np.clip(media_caixa(g.normal(0, 1, (h, w)).astype(np.float32), 34) * 60, 0, 1)
    tempo = d + lasca + fino * (.012 + .16 * onde)
    tempo = (tempo - tempo.min()) / (tempo.max() - tempo.min())
    quadros = lambda q, frente: np.stack([(np.clip((x - tempo) / .012, 0, 1) * 255).astype(np.uint8) for x in frente(np.arange(1, q + 1) / q)])
    grava = lambda arq, v: subprocess.run([ffmpeg(), '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{w}x{h}', '-r', str(FPS),
                                           '-i', '-', '-c:v', 'ffv1', arq], input=v.tobytes(), check=True)
    grava(ent, quadros(round(PINCELADA * FPS), lambda x: 1.03 * (1 - (1 - x) ** 2.1)))        # sai rápida e chega devagar nos cantos
    grava(sai, quadros(round(.4 * FPS), lambda x: 1.03 * (1 - x) ** 1.5))
    return ent, sai


def desenho(pasta, plano, els, tempos, saida, W, H, chave):
    """Prepara a sala, a mancha e o título das cenas de cenário e manda desenhar o que mudou. Devolve as medidas da pessoa."""
    p = silhueta(els, saida)
    arq, ped = os.path.join(pasta, 'cenario.json'), {}
    if os.path.exists(arq): ped = ler(arq)
    img = next((n for n in ('cenario.png', 'cenario.jpg', 'cenario.webp') if os.path.exists(os.path.join(pasta, n))), None)
    if img: ped['imagem'] = img
    s = sala(p, ped, area_titulo(p))
    ds = os.path.join(pasta, 'design.json')
    marca = [chave, s, ped, ler(ds).get('cenario') if os.path.exists(ds) else None, 5]
    arq, so = os.path.join(saida, 'sala.json'), []
    velho = ler(arq) if os.path.exists(arq) else {}
    if json.loads(json.dumps(marca)) != velho.get('marca') or not os.path.exists(os.path.join(pasta, 'graficos', f"_risco-brilhos-6.png")):
        mancha(W, H, p, saida); so.append('_sala')
    gravar(arq, {**s, 'marca': marca, 'pessoa': p, 'cores': ped.get('cores') or {}})
    for e in els:
        a = {'area': area_titulo(silhueta([e], saida), (e.get('dados') or {}).get('lugar')), 't': list(tempos[e['id']]), 'dados': e.get('dados'), 'vez': e.get('vez')}
        # o título não troca de altura de uma cena para a outra: usa a menor caixa entre a da cena e a da sala
        info = os.path.join(saida, f"{e['id']}-area.json")
        if so or not os.path.exists(info) or ler(info) != json.loads(json.dumps(a)) or not os.path.exists(os.path.join(pasta, 'graficos', f"{e['id']}-titulo.json")): so.append(e['id'])
        gravar(info, a)
        if a['area']['lugar'] == 'baixo':
            print(f"aviso: {e['id']}: não sobra parede em volta da pessoa para o título: a sala vira desenho e a fala segue na legenda. Gravando de mais longe, o título fica na parede, atrás dela.")
    if so: rodar([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'graficos.py'), pasta, '--so', ','.join(so)])
    return p


def recortes(pasta, W, H, tempos=None):
    """Faz tudo o que falta para as cenas de recorte do plano. Devolve {id: dados} (ou as medidas da cabeça, na Colagem) e as medidas da pessoa no Cenário."""
    plano, segs = ler_plano(pasta), ler(os.path.join(pasta, 'segmentos.json'))
    els = [e for e in plano['elementos'] if e['tipo'] in RECORTE]
    if not els: return {}, {}
    video, saida = os.path.join(pasta, 'cortado.mp4'), os.path.join(pasta, 'recortes')
    os.makedirs(saida, exist_ok=True)
    linha = Linha(segs, ler(os.path.join(pasta, 'palavras.json')))
    if tempos is None:
        tempos = {e['id']: tempo_elemento(e, linha) for e in els}
    els = [e for e in els if e['id'] in tempos]
    # a mesma conta de quadro do montar.py (a folga evita 123 virar 122,999): a máscara cai no quadro certo da pessoa
    quadro = lambda t: int(t * FPS + 1e-6)
    if plano.get('estilo') == 'colagem':
        return cabecas(pasta, plano, segs, video, saida, els, quadro, tempos, W, H), {}
    feitos = em_paralelo([lambda e=e: cena(video, e, *map(quadro, tempos[e['id']]), W, H, saida) for e in els], max(1, min(4, (os.cpu_count() or 4) // 4)))
    medida = {}
    ceno = [e for e in els if e['tipo'] == 'cenario']
    if ceno: medida = desenho(pasta, plano, ceno, tempos, saida, W, H, origem(video))
    print(f'Recorte: {len(els)} cenas')
    return {e['id']: f for e, f in zip(els, feitos)}, medida


if __name__ == '__main__':
    if '--cenas' in sys.argv:                 # uso interno: um processo por parte das cenas da colagem
        saida = os.path.join(sys.argv[1], 'recortes')
        with open(os.path.join(saida, '_pessoa.tmp'), 'rb') as f: p = pickle.load(f)
        for i, n0, n1, chave in json.loads(sys.argv[3]): p.cena(os.path.join(sys.argv[1], 'cortado.mp4'), {'id': i}, n0, n1, saida, chave)
        sys.exit()
    if '--verificar' in sys.argv:
        sys.exit(verificar())
    if '--baixar' in sys.argv:
        baixar()
    pasta = next((a for a in sys.argv[1:] if not a.startswith('--')), '')
    if pasta and os.path.exists(os.path.join(pasta, 'cortado.mp4')):
        recortes(pasta, *medidas(os.path.join(pasta, 'cortado.mp4')))
    elif pasta and '--baixar' not in sys.argv:
        sys.exit('Falta o cortado.mp4: rode montar.py primeiro (ele corta o vídeo e já chama este passo).')
