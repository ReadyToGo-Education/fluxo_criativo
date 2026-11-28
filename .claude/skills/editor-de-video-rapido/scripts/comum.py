"""Funções comuns aos scripts do editor de vídeo rápido.

Todo script recebe --pasta PASTA_DO_VIDEO (meus-produtos/{ativo}/entregas/videos/{slug}/).
Os arquivos de trabalho (transcrição, cortes, legendas, animações, vídeo final) são lidos
e gravados SEMPRE dentro dessa pasta, nunca no diretório de onde o script foi chamado."""
import os
import sys


def utf8():
    """Evita erro de acentuação ao imprimir no terminal do Windows."""
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _raiz_do_projeto(pasta):
    """Pasta com CLAUDE.md e .claude/ é a raiz do repositório: não é lugar de trabalho."""
    return os.path.isfile(os.path.join(pasta, "CLAUDE.md")) and os.path.isdir(os.path.join(pasta, ".claude"))


def preparar(arquivo=False, uso=""):
    """Lê --pasta, confere a pasta, resolve o arquivo de entrada (se houver) e entra na pasta.

    Devolve a lista de argumentos sem o --pasta. Se arquivo=True, o primeiro argumento
    (vídeo ou imagem) volta como caminho absoluto: pode ser um caminho completo, um caminho
    relativo ao terminal ou só o nome de um arquivo que já está dentro da pasta de trabalho."""
    utf8()
    args = sys.argv[1:]
    if "--pasta" not in args or args.index("--pasta") + 1 >= len(args):
        sys.exit("Falta a pasta de trabalho. Uso: " + uso)
    i = args.index("--pasta")
    pasta = os.path.abspath(args[i + 1])
    args = args[:i] + args[i + 2:]
    if _raiz_do_projeto(pasta):
        sys.exit("A pasta de trabalho não pode ser a raiz do projeto. Use meus-produtos/{ativo}/entregas/videos/{slug}/.")
    os.makedirs(pasta, exist_ok=True)
    if arquivo:
        if not args:
            sys.exit("Falta o arquivo de entrada. Uso: " + uso)
        a = args[0]
        if os.path.isabs(a):
            caminho = a
        elif os.path.exists(a):
            caminho = os.path.abspath(a)
        else:
            caminho = os.path.join(pasta, a)
        if not os.path.exists(caminho):
            sys.exit(f"Arquivo não encontrado: {a}")
        args[0] = caminho
    os.chdir(pasta)
    return args
