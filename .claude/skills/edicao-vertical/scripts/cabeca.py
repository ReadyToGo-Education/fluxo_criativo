"""Recorta só a cabeça e o cabelo da pessoa (estilo Colagem): o queixo por uma curva, as mechas pela cor do cabelo.

Quem chama é o recortar.py, com a máscara da pessoa já pronta. Aprende em alguns momentos do vídeo onde está o rosto e
qual é a cor do cabelo, da pele e da roupa; depois segue o rosto quadro a quadro. Sem arquivo novo para baixar.
Se a curva sair do queixo, o plano.json corrige: "cabeca": [x0, y0, x1, y1] (o rosto, da raiz do cabelo ao queixo e de
orelha a orelha, em fração do quadro) e "cabelo": "curto" ou "longo".
"""
import numpy as np

LUMA = np.array([.299, .587, .114], np.float32)


def borra(a, r):
    """Média numa janela, por soma acumulada."""
    if r < 1: return a
    for e in (0, 1):
        p = np.pad(a, [(r + 1, r) if k == e else (0, 0) for k in range(a.ndim)], mode='edge')
        s = np.cumsum(p, axis=e, dtype=np.float32 if a.shape[e] < 2400 else np.float64)
        n = a.shape[e]
        a = ((np.take(s, range(2 * r + 1, 2 * r + 1 + n), axis=e) - np.take(s, range(n), axis=e)) / (2 * r + 1)).astype(np.float32)
    return a


def pele(q):
    """Pontos com cor de pele (vale para pele clara e escura: o que se olha é o tom, e não a luz)."""
    x = q.astype(np.float32)
    y = x @ LUMA
    cb, cr = 128 + (x[..., 2] - y) * .564, 128 + (x[..., 0] - y) * .713
    return (cb > 76) & (cb < 130) & (cr > 134) & (cr < 180) & (y > 35)


def acha_rosto(q, m):
    """Caixa do rosto (x0, y0, x1, y1), em pixels: da raiz do cabelo ao queixo. q é o quadro, m a máscara da pessoa."""
    h, w = m.shape
    lin = np.where((m > .5).mean(1) > .02)[0]
    if not len(lin): return None
    topo = lin[0]
    p = (borra((pele(q) & (m > .6)).astype(np.float32), max(1, w // 200)) > .5)
    larg = p.sum(1)
    # a largura do rosto: a maior da parte de cima, antes do pescoço e do decote
    alto = min(h, topo + round(.62 * (h - topo)))
    ls = np.where(larg[topo:alto] > .03 * w)[0]
    if not len(ls): return None
    ini = topo + ls[0]
    W, melhor = 0, ini
    for y in range(ini, alto):
        if y - ini > 1.25 * max(W, .06 * w): break
        if larg[y] > W: W, melhor = larg[y], y
    faixa = p[max(ini, melhor - round(.35 * W)):melhor + round(.35 * W)]
    xs = np.where(faixa.mean(0) > .5)[0]
    if not len(xs): return None
    x0, x1 = xs[0], xs[-1] + 1
    W = x1 - x0; cx = (x0 + x1) / 2
    # o queixo: perto de 1,5 largura abaixo da raiz do cabelo. A curva é julgada pelos lados da mandíbula, onde a boca não atrapalha
    cinza = borra(q.astype(np.float32) @ LUMA, max(1, w // 250))
    gy, gx = np.gradient(cinza)
    t = np.concatenate([np.linspace(-1.15, -.42, 24), np.linspace(.42, 1.15, 24)])
    nota, chin = -1, ini + 1.5 * W
    for c in np.arange(ini + 1.2 * W, ini + 1.8 * W, 1.0):
        b = .62 * (c - ini)
        X = np.clip((cx + .5 * W * np.sin(t)).astype(int), 0, w - 1); Y = np.clip((c - b * (1 - np.cos(t))).astype(int), 0, h - 1)
        nx, ny = np.sin(t) / (.5 * W), np.cos(t) / b
        g = np.abs(gx[Y, X] * nx + gy[Y, X] * ny) / np.hypot(nx, ny)
        n = float(np.median(np.minimum(g, 12))) * np.exp(-((c - ini) / W - 1.5) ** 2 / .05)
        if n > nota: nota, chin = n, c
    return np.array([x0, ini, x1, chin], np.float32)


def curva(cx, W, chin, H, yy, xx):
    """Quanto cada ponto está acima da curva do queixo (1 dentro, 0 fora). Da altura da boca para cima, entra tudo."""
    b = .62 * H                                             # a parte de baixo do rosto é meia elipse
    d = np.maximum(0, (yy - (chin - b)) / (b * 1.03))
    larg = .53 * W * np.sqrt(np.clip(1 - d ** 2.3, 0, 1))
    borda = max(1.5, W / 70)
    return np.clip((larg - np.abs(xx - cx)) / borda + .5, 0, 1) * (yy < chin * 1.0 + .03 * H)


def geodesico(q, dentro, sementes, voltas):
    """Cada ponto fica com a semente de caminho mais curto, em que atravessar uma mudança de cor custa caro."""
    x = borra(q.astype(np.float32), 1) / 255
    inf = 1e6
    D = [np.where(s, 0, inf).astype(np.float32) for s in sementes]
    viz = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    custo = []
    for dy, dx in viz:
        c = np.abs(x - np.roll(x, (dy, dx), (0, 1))).sum(-1) + .004
        c[~(dentro & np.roll(dentro, (dy, dx), (0, 1)))] = inf
        if dy: c[0 if dy > 0 else -1] = inf
        if dx: c[:, 0 if dx > 0 else -1] = inf
        custo.append(c)
    for _ in range(voltas):
        for k in range(len(D)):
            for (dy, dx), c in zip(viz, custo):
                D[k] = np.minimum(D[k], np.roll(D[k], (dy, dx), (0, 1)) + c)
    return np.argmin(np.stack(D), 0), np.min(np.stack(D), 0) < inf / 2


class Cabeca:
    """Aprende com alguns momentos (quadro, máscara) e depois devolve a máscara da cabeça de cada quadro."""
    B = 5     # bits por cor na tabela

    def __init__(self, amostras, caixa=None, cabelo=None):
        h, w = amostras[0][1].shape
        self.h, self.w = h, w
        rs = [acha_rosto(q, m) for q, m in amostras]
        bons = [r for r in rs if r is not None]
        if caixa is not None: med = np.array(caixa, np.float32) * [w, h, w, h]
        elif bons: med = np.median(np.stack(bons), 0)
        else: raise ValueError('rosto não encontrado')
        self.W, self.H = float(med[2] - med[0]), float(med[3] - med[1])
        # o modelo do rosto sai do momento mais parecido com o do meio; os outros são achados por ele
        k = 0 if caixa is not None else int(np.argmin([np.abs(r - med).sum() if r is not None else 1e9 for r in rs]))
        ref = med if caixa is not None else rs[k]
        self.cx, self.chin = float(ref[0] + ref[2]) / 2, float(ref[3])
        self.f = max(1, round(self.W / 44))                 # o seguimento roda numa cópia pequena
        self.molde = None
        self.molde = self._pedaco(self._mini(amostras[k][0]), self.cx, self.chin)
        self.onde = (self.cx, self.chin)
        self._aprende(amostras, cabelo)

    # ---- seguir o rosto ----
    def _mini(self, q):
        f = self.f; g = (q @ LUMA)[:self.h // f * f, :self.w // f * f]
        return g.reshape(self.h // f, f, self.w // f, f).mean((1, 3)).astype(np.float32)

    def _pedaco(self, g, cx, chin):
        f = self.f; self.pw, self.ph = round(.9 * self.W / f), round(.86 * self.H / f)
        x, y = round(cx / f - self.pw / 2), round((chin - .97 * self.H) / f)
        x, y = max(0, min(g.shape[1] - self.pw, x)), max(0, min(g.shape[0] - self.ph, y))
        self.dx, self.dy = cx / f - x, chin / f - y
        p = g[y:y + self.ph, x:x + self.pw]
        return p - p.mean()

    def segue(self, q, longe=False):
        g, f = self._mini(q), self.f
        X, Y = self.onde[0] / f - self.dx, self.onde[1] / f - self.dy
        r = 26 if longe else 5
        x0, x1 = max(0, int(X) - r), min(g.shape[1] - self.pw, int(X) + r + 1)
        y0, y1 = max(0, int(Y) - r), min(g.shape[0] - self.ph, int(Y) + r + 1)
        if x1 < x0 or y1 < y0: return self.onde
        v = np.lib.stride_tricks.sliding_window_view(g[y0:y1 + self.ph, x0:x1 + self.pw], (self.ph, self.pw))
        e = np.abs(v - v.mean((2, 3), keepdims=True) - self.molde).mean((2, 3))
        j, i = np.unravel_index(np.argmin(e), e.shape)

        def fino(a, b, c):                                  # acha o mínimo entre os pontos, para o contorno não pular de pixel em pixel
            d = a - 2 * b + c
            return 0.0 if d <= 1e-6 else float(np.clip(.5 * (a - c) / d, -.5, .5))
        sx = fino(e[j, i - 1], e[j, i], e[j, i + 1]) if 0 < i < e.shape[1] - 1 else 0
        sy = fino(e[j - 1, i], e[j, i], e[j + 1, i]) if 0 < j < e.shape[0] - 1 else 0
        self.onde = ((x0 + i + sx + self.dx) * f, (y0 + j + sy + self.dy) * f)
        return self.onde

    # ---- cor do cabelo ----
    def _indice(self, q):
        s = 8 - self.B; x = q.astype(np.int32) >> s
        return (x[..., 0] << (2 * self.B)) | (x[..., 1] << self.B) | x[..., 2]

    def _aprende(self, amostras, cabelo):
        W, H, h, w = self.W, self.H, self.h, self.w
        f = max(1, round(W / 60))                           # os momentos de aprender rodam pequenos
        n = 1 << (3 * self.B)
        cab, nao = np.full(n, .02, np.float64), np.full(n, .02, np.float64)
        L, A = round(2.2 * W / f), round(4.2 * H / f)       # janela em volta do queixo, onde o cabelo pode estar
        prev, conta = np.zeros((2 * A, 2 * L), np.float32), np.zeros((2 * A, 2 * L), np.float32)
        abaixo = []
        for q, m in amostras:
            cx, chin = self.segue(q, longe=True)
            hh, ww = h // f, w // f
            p = q[:hh * f, :ww * f].reshape(hh, f, ww, f, 3).mean((1, 3)); a = m[:hh * f, :ww * f].reshape(hh, f, ww, f).mean((1, 3))
            yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32) * f + f / 2
            dx, dy = xx - cx, yy - chin
            corpo = a > .5
            rosto = curva(cx, W, chin, H, yy, xx) > .5
            sk = pele(p)
            miolo = (np.abs(dx) < .36 * W) & (dy < -.12 * H) & (dy > -.86 * H)
            # sementes: cabelo em volta do rosto, acima da orelha; pele no rosto e no pescoço; roupa nos ombros e lá embaixo
            s_cab = corpo & (dy < -.5 * H) & ~miolo & ~sk & ~((np.abs(dx) < .5 * W) & (dy > -.9 * H))
            if s_cab.sum() < 25: s_cab = corpo & (dy < -.92 * H)
            s_pele = corpo & ((miolo & sk) | ((np.abs(dx) < .17 * W) & (dy > .04 * H) & (dy < .3 * H)))
            esq, dir_ = np.argmax(corpo, 1), corpo.shape[1] - np.argmax(corpo[:, ::-1], 1)
            col = np.arange(ww)[None]; ombro = (dir_ - esq)[:, None] > 2.0 * W / f
            s_roupa = corpo & (dy > .45 * H) & ombro & ((col < (esq + .1 * (dir_ - esq))[:, None]) | (col > (dir_ - .1 * (dir_ - esq))[:, None]))
            s_roupa |= corpo & (dy > 2.9 * H)
            rot, ok = geodesico(p, corpo, [s_cab, s_pele | s_roupa], round(3.4 * H / f))
            eh = (rot == 0) & ok & corpo & ~(miolo & sk) & ~((dy < 0) & rosto & sk)
            perto = (np.abs(dx) < 1.6 * W) & (dy < 3 * H) & (dy > -1.6 * H)
            idx = self._indice(p)
            np.add.at(cab, idx[eh & perto], 1); np.add.at(nao, idx[corpo & ~eh & perto], 1)
            lado = (dy > 0) & (dy < .8 * H) & (np.abs(dx) < 1.1 * W)
            abaixo.append((eh & lado).sum() * f * f / (W * H))
            # em que lugares, medidos a partir do queixo, costuma haver cabelo
            i, j = np.floor(dy / f).astype(int) + A, np.floor(dx / f).astype(int) + L
            v = (i >= 0) & (i < 2 * A) & (j >= 0) & (j < 2 * L)
            np.add.at(prev, (i[v], j[v]), eh[v]); np.add.at(conta, (i[v], j[v]), 1)
        self.longo = cabelo == 'longo' if cabelo in ('curto', 'longo') else float(np.median(abaixo)) > .1
        # tabela de cor (cabelo x resto), alisada nas cores vizinhas
        k = 1 << self.B

        def alisa(t):
            t = t.reshape(k, k, k)
            for e in range(3): t = (np.take(t, np.clip(np.arange(k) - 1, 0, k - 1), e) + 2 * t + np.take(t, np.clip(np.arange(k) + 1, 0, k - 1), e)) / 4
            return t.ravel()
        c, o = alisa(alisa(cab)), alisa(alisa(nao))
        self.tab = np.log((c / c.sum() + 2e-6) / (o / o.sum() + 2e-6)).clip(-4, 4).astype(np.float32)
        onde = borra(prev / np.maximum(conta, 1), 2)
        self.onde_cabelo = np.log((onde + .03) / (1.03 - onde)).clip(-3.4, 3).astype(np.float32)
        self.fa, self.A, self.L = f, A, L
        self.ant = None

    def __call__(self, q, m):
        """Máscara (0 a 1) da cabeça com o cabelo, e onde está o queixo (x, y)."""
        cx, chin = self.segue(q)
        W, H, h, w = self.W, self.H, self.h, self.w
        y0, y1 = max(0, int(chin - 2.2 * H)), min(h, int(chin + (3.2 * H if self.longo else .3 * H)))
        x0, x1 = max(0, int(cx - 1.9 * W)), min(w, int(cx + 1.9 * W))
        yy, xx = np.arange(y0, y1, dtype=np.float32)[:, None], np.arange(x0, x1, dtype=np.float32)[None]
        a = m[y0:y1, x0:x1]
        rosto = curva(cx, W, chin, H, yy, xx)
        cima = np.clip((chin - .52 * H - yy) / (.06 * H), 0, 1)           # da orelha para cima, a pessoa inteira
        if self.longo:
            i = np.clip(((yy[:, 0] - chin) / self.fa + self.A).astype(int), 0, 2 * self.A - 1); j = np.clip(((xx[0] - cx) / self.fa + self.L).astype(int), 0, 2 * self.L - 1)
            nota = self.tab[self._indice(q[y0:y1, x0:x1])] + self.onde_cabelo[i][:, j]
            cab = borra(np.clip(nota * .35 + .5, 0, 1), max(1, round(W / 90)))
            cab = np.clip((cab - .5) * 3 + .5, 0, 1)
        else:
            # cabelo curto: ao lado do rosto, entre a orelha e o queixo, só o que encosta nele (costeleta, barba, brinco)
            cab = np.clip((.62 * W - np.abs(xx - cx)) / (W * .03), 0, 1) * np.clip((chin - .22 * H - yy) / (.1 * H), 0, 1)
        k = a * np.maximum(np.maximum(rosto, cima), cab)
        sai = np.zeros((h, w), np.float32); sai[y0:y1, x0:x1] = k
        self.ant = sai if self.ant is None else .35 * self.ant + .65 * sai      # a borda não treme de um quadro para o outro
        return self.ant, (cx, chin)
