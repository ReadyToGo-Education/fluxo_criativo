"""Transcreve o vídeo gravado (ou só o áudio, no estilo Sem rosto) com o tempo de cada palavra.

Uso: python transcrever.py VIDEO --saida pasta [--modelo small] [--formato horizontal|vertical]
--formato: só para gravação em áudio, que não tem tamanho de tela (sem ele, sai vertical).
Gera pasta/palavras.json: [{"i": 0, "w": "Se", "s": 0.12, "e": 0.30}, ...] e pasta/transcricao.txt (palavras numeradas,
para o Claude achar repetições e erros e escrever o plano apontando o índice da palavra).
Precisa de: pip install faster-whisper (baixa o modelo na primeira vez).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import gravar, ffmpeg, medidas, tem_imagem

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('--saida', default='.'); ap.add_argument('--modelo', default='small')
ap.add_argument('--gpu', action='store_true', help='usa a placa de vídeo (precisa de CUDA instalado)')
ap.add_argument('--formato', choices=['horizontal', 'vertical'], default='vertical')
a = ap.parse_args()
try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit('Falta o transcritor. Rode: pip install faster-whisper')

os.makedirs(a.saida, exist_ok=True)
# o áudio é lido pelo ffmpeg (16 kHz, mono): evita depender da biblioteca de áudio do transcritor
import subprocess, numpy as np
bruto = subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i', a.video, '-vn', '-ac', '1', '-ar', '16000',
                        '-f', 'f32le', '-'], capture_output=True).stdout
audio = np.frombuffer(bruto, dtype=np.float32)
if audio.size == 0 or float(np.abs(audio).max()) < 0.001:
    sys.exit('O vídeo não tem som (a faixa de áudio está muda). Confira se o microfone foi gravado e mande outro arquivo.')
pico = float(np.abs(audio).max())
if pico < 0.05:
    # microfone baixo: sobe o volume só para transcrever (o vídeo final é normalizado na montagem)
    audio = audio * (0.5 / pico)
    print(f'Áudio baixo (pico {20 * np.log10(pico):.0f} dB): aumentei o volume para transcrever.')
modelo = WhisperModel(a.modelo, device='cuda' if a.gpu else 'cpu', compute_type='int8')
segs, info = modelo.transcribe(audio, language='pt', word_timestamps=True, vad_filter=False,
                               condition_on_previous_text=False)
pal = []
for s in segs:
    for w in s.words or []:
        txt = w.word.strip()
        if pal and txt and (txt[0] == '%' or txt[0] == '$' and pal[-1]['w'] in ('R', 'US') or pal[-1]['w'] in ('R$', 'US$')):      # "75" "%" e "R" "$" "397" são uma palavra só na tela
            pal[-1].update(w=pal[-1]['w'] + ('' if txt[0] in '%$' else ' ') + txt, e=round(w.end, 3))
        elif txt:
            pal.append({'i': len(pal), 'w': txt, 's': round(w.start, 3), 'e': round(w.end, 3)})



def acerta_tempo(pal, audio, passo=320):
    """Leva o começo e o fim de cada palavra para onde a voz está. O transcritor erra dos dois lados: acaba a palavra antes da hora
    (e o corte come o "reais" de "397 reais") ou a estica por cima do silêncio (e a pausa fica no vídeo)."""
    q = audio[:len(audio) // passo * passo].reshape(-1, passo)
    if len(q) < 50: return
    db = 20 * np.log10(np.sqrt((q ** 2).mean(1)) + 1e-6)
    baixo, alto = np.percentile(db, 8), np.percentile(db, 85)
    voz = db > max(alto - 30, baixo + .3 * (alto - baixo))           # quadros de 20 ms com voz (o respiro e o chiado da sala ficam de fora)

    def anda(k, lado, fim, no_maximo):
        """Segue a voz a partir do quadro k. Um buraco de até 100 ms é a boca fechando no meio da palavra, não o fim dela."""
        ultimo, vazio, n = k, 0, 0
        while 0 <= k < len(voz) and (k < fim if lado > 0 else k >= fim) and vazio <= 5 and n < no_maximo:
            if voz[k]: ultimo, vazio = k + (lado > 0), 0
            else: vazio += 1
            k += lado; n += 1
        return ultimo

    for x, p in enumerate(pal):                                      # a voz continua depois do fim marcado, ou já vinha antes do começo
        prox, ant = pal[x + 1]['s'] if x + 1 < len(pal) else len(voz) / 50, pal[x - 1]['e'] if x else 0
        f = anda(int(p['e'] * 50), 1, int(prox * 50) - 1, 45)
        if f / 50 > p['e'] + .04: p['e'] = round(f / 50, 3)
        c = anda(int(p['s'] * 50) - 1, -1, int(ant * 50) + 1, 30)
        if c / 50 < p['s'] - .06: p['s'] = round(c / 50, 3)
    for p in pal:                                                    # palavra esticada por cima de uma pausa
        a0, a1 = int(p['s'] * 50), min(len(voz), int(p['e'] * 50) + 1)
        com = np.flatnonzero(voz[a0:a1])
        if len(com) and com[0] > 8: p['s'] = round((a0 + com[0]) / 50 - .04, 3); a0 += int(com[0]) - 2
        elif len(com) and a1 - a0 - com[-1] > 12: p['e'] = round((a0 + com[-1]) / 50 + .06, 3); a1 = a0 + int(com[-1]) + 3
        if a1 - a0 < 35: continue
        ini, melhor, tam = a0, a0, 0
        for k in range(a0, a1 + 1):                                  # a maior pausa dentro dela
            if k < a1 and not voz[k]: continue
            if k - ini > tam: melhor, tam = ini, k - ini
            ini = k + 1
        if tam < 18: continue
        antes, depois = voz[a0:melhor].sum(), voz[melhor + tam:a1].sum()
        if min(antes, depois) > 6: continue                          # há fala dos dois lados: não mexe
        if depois >= antes: p['s'] = round((melhor + tam) / 50 - .04, 3)
        else: p['e'] = round(melhor / 50 + .06, 3)


acerta_tempo(pal, audio)
gravar(os.path.join(a.saida, 'palavras.json'), pal)
# formato do vídeo (vertical 9:16 ou horizontal 16:9), para o corte, os gráficos e a legenda saírem no tamanho certo
if tem_imagem(a.video):
    vw, vh = medidas(a.video)
    gravar(os.path.join(a.saida, 'video.json'), {'formato': 'vertical' if vh > vw else 'horizontal', 'largura': vw, 'altura': vh})
else:
    gravar(os.path.join(a.saida, 'video.json'), {'formato': a.formato, 'so_audio': True})
    print(f'O arquivo é só áudio: o vídeo sai no estilo Sem rosto ({a.formato}).')

# transcrição legível: uma linha a cada pausa maior, com o índice da primeira palavra
linhas, atual = [], []
for k, p in enumerate(pal):
    if atual and (p['s'] - pal[k - 1]['e'] > 0.6 or len(atual) >= 14):
        linhas.append(atual); atual = []
    atual.append(p)
if atual: linhas.append(atual)
with open(os.path.join(a.saida, 'transcricao.txt'), 'w', encoding='utf-8') as f:
    for l in linhas:
        f.write(f"[{l[0]['i']}-{l[-1]['i']}] {int(l[0]['s']//60)}:{l[0]['s']%60:05.2f}  " + ' '.join(p['w'] for p in l) + '\n')
print(f'{len(pal)} palavras, {pal[-1]["e"]:.0f} s de fala' if pal else 'Nenhuma fala encontrada')
