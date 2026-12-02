"""Confere se tudo o que o editor rápido precisa está instalado. NÃO instala nada.

Uso: {python} verificar.py

Lista o que falta e o comando para instalar. Quem instala é o Claude, e só depois de o aluno
confirmar (pacotes Python e downloads grandes: navegador do Playwright, cerca de 150 MB, e
modelo de transcrição small, cerca de 460 MB)."""
import importlib.util
import platform
import shutil
import subprocess
import sys

from comum import utf8

utf8()
py = sys.executable
so = platform.system()
faltas = []

# 1. ffmpeg e ffprobe (com libass, para queimar a legenda)
for prog in ("ffmpeg", "ffprobe"):
    if shutil.which(prog):
        print(f"[ok] {prog}")
    else:
        dica = {"Darwin": "brew install ffmpeg", "Windows": "winget install Gyan.FFmpeg"}.get(so, "sudo apt install ffmpeg")
        print(f"[falta] {prog}: instalar com  {dica}  (depois fechar e abrir o terminal)")
        faltas.append(prog)
if shutil.which("ffmpeg"):
    filtros = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if " ass " in filtros:
        print("[ok] ffmpeg queima legenda (libass)")
    else:
        print("[aviso] este ffmpeg não queima legenda (falta libass). O vídeo sai sem legenda queimada; a legenda.srt continua sendo gerada.")

# 2. pacotes Python
pacotes = {"faster_whisper": "faster-whisper", "playwright": "playwright", "PIL": "pillow"}
faltam_pip = [pip for mod, pip in pacotes.items() if not importlib.util.find_spec(mod)]
for mod, pip in pacotes.items():
    print(f"[ok] {pip}" if pip not in faltam_pip else f"[falta] {pip}")
if faltam_pip:
    print(f"   comando: \"{py}\" -m pip install --user {' '.join(faltam_pip)}")
    faltas.append("pacotes")

# 3. navegador do Playwright (download de cerca de 150 MB)
if importlib.util.find_spec("playwright"):
    ok_nav = False
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            b.close()
            ok_nav = True
    except Exception:
        ok_nav = False
    if ok_nav:
        print("[ok] navegador do Playwright")
    else:
        print("[falta] navegador do Playwright (download de cerca de 150 MB)")
        print(f"   comando: \"{py}\" -m playwright install chromium")
        faltas.append("navegador")
else:
    print("[falta] navegador do Playwright (instalar depois do pacote playwright, download de cerca de 150 MB)")
    faltas.append("navegador")

# 4. modelo de transcrição (download de cerca de 460 MB na primeira transcrição)
if importlib.util.find_spec("faster_whisper"):
    try:
        from faster_whisper.utils import download_model
        download_model("small", local_files_only=True)
        print("[ok] modelo de transcrição (small)")
    except Exception:
        print("[falta] modelo de transcrição small (download de cerca de 460 MB)")
        print("   baixa sozinho ao rodar transcrever.py com --permitir-download")
        faltas.append("modelo")
else:
    print("[falta] modelo de transcrição small (baixa na primeira transcrição, cerca de 460 MB)")
    faltas.append("modelo")

print("\nTUDO PRONTO" if not faltas else "\nAINDA FALTA: " + ", ".join(faltas))
sys.exit(0 if not faltas else 1)
