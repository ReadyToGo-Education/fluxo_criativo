"""Transcreve o vídeo com o tempo de cada palavra.

Uso: {python} transcrever.py VIDEO --pasta PASTA [--modelo small] [--permitir-download]

Gera, dentro da PASTA, transcricao.json (palavras com início e fim) e transcricao.txt
(frases numeradas com tempo). Se o modelo ainda não estiver no computador, só baixa
(cerca de 460 MB no small) com --permitir-download, depois de o aluno confirmar."""
import json
import sys

from comum import preparar

args = preparar(arquivo=True, uso="transcrever.py VIDEO --pasta PASTA [--modelo small] [--permitir-download]")
from faster_whisper import WhisperModel

video = args[0]
modelo = args[args.index("--modelo") + 1] if "--modelo" in args else "small"
permitir = "--permitir-download" in args
try:
    m = WhisperModel(modelo, device="auto", compute_type="int8", local_files_only=True)
except Exception:
    if not permitir:
        print("MODELO AUSENTE: o modelo de transcrição ainda não está no computador (download de cerca de 460 MB no small).")
        print("Peça a confirmação do aluno e rode de novo com --permitir-download.")
        sys.exit(2)
    print("Baixando o modelo de transcrição (só na primeira vez)...", flush=True)
    m = WhisperModel(modelo, device="auto", compute_type="int8")
segs, info = m.transcribe(video, language="pt", word_timestamps=True, vad_filter=False)
frases, palavras = [], []
for s in segs:
    ws = [{"w": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2)} for w in (s.words or [])]
    palavras += ws
    frases.append({"n": len(frases) + 1, "ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip()})
    print(f"[{len(frases)}] {s.start:.1f}s", s.text.strip()[:70], flush=True)
json.dump({"frases": frases, "palavras": palavras, "duracao": info.duration}, open("transcricao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open("transcricao.txt", "w", encoding="utf-8") as f:
    for fr in frases:
        f.write(f"[{fr['n']}] {fr['ini']:.2f}-{fr['fim']:.2f}  {fr['texto']}\n")
print("ok: transcricao.json e transcricao.txt")
