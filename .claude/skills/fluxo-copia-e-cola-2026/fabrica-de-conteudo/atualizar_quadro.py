"""Atualiza o Quadro.html da Fábrica de Conteúdo lendo as pastas.

Uso:
  python3 atualizar_quadro.py "<caminho da Fábrica>"            atualiza o quadro
  python3 atualizar_quadro.py "<caminho da Fábrica>" --criar    cria as pastas na primeira vez e atualiza
  python3 atualizar_quadro.py "<caminho da Fábrica>" --artefato atualiza e grava também o Quadro-artefato.html
(no Windows, se python3 não existir:  py -3 atualizar_quadro.py "<caminho>")

A Fábrica fica em meus-produtos/{ativo}/entregas/fabrica/. O script lê
3. Peças-filhas (A fazer, Prontos, Publicados) e 1. Matéria-prima, monta a foto
dos dados e troca só o bloco <script id="dados"> do Quadro.html. Se o
Quadro.html não existir, copia o modelo que fica ao lado deste script.
Com --artefato, grava também o Quadro-artefato.html: o modelo com a mesma foto,
marcado para ser publicado como artefato do Claude (só mostra, sem conectar às
pastas). Regras da publicação em _comum/artefato.md.
Usa só a biblioteca padrão do Python.
"""
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

COLUNAS = ["A fazer", "Prontos", "Publicados"]
SECOES_ORG = ["Roteiro", "Legenda"]
SECOES_ADS = ["Roteiro", "Texto principal", "Título", "Descrição"]
MODELO = Path(__file__).resolve().parent / "quadro.html"
PASTAS_INICIAIS = [
    "1. Matéria-prima/Usadas",
    "2. Textos-mãe",
    "3. Peças-filhas/A fazer",
    "3. Peças-filhas/Prontos",
    "3. Peças-filhas/Publicados",
    "3. Peças-filhas/Descartados",
]


def ler_texto(caminho):
    try:
        return caminho.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except (OSError, UnicodeDecodeError):
        return ""


def ler_post(md, nome_pasta, coluna):
    linhas = md.split("\n")

    def campo(n):
        m = re.search(r"^- " + re.escape(n) + r":\s*(.*)$", md, re.M)
        return m.group(1).strip() if m else ""

    def secao(n):
        try:
            i = next(k for k, l in enumerate(linhas) if l.strip() == "## " + n)
        except StopIteration:
            return ""
        fim = next((k for k in range(i + 1, len(linhas)) if linhas[k].startswith("## ")), len(linhas))
        return "\n".join(linhas[i + 1:fim]).strip()

    t = re.search(r"^# (.*)$", md, re.M)
    titulo = t.group(1) if t else ""
    numero = campo("Número")
    if not numero:
        m = re.match(r"^(ORG|ADS) \d+", nome_pasta)
        numero = m.group(0) if m else ""
    tipo = "ads" if numero.startswith("ADS") else "org"
    mae = campo("Texto-mãe")
    return {
        "pasta": nome_pasta,
        "coluna": coluna,
        "numero": numero,
        "tipo": tipo,
        "formato": campo("Formato"),
        "gancho": re.sub(r"^(ORG|ADS) \d+\s*·\s*", "", titulo),
        "familia": "Sem texto-mãe" if not mae or re.search(r"post direto", mae, re.I) else mae,
        "angulo": re.sub(r"\s*\(.*\)$", "", campo("Ângulo")),
        "objetivo": campo("Objetivo"),
        "momento": campo("Momento"),
        "referencia": campo("Referência"),
        "secoes": {n: secao(n) for n in (SECOES_ADS if tipo == "ads" else SECOES_ORG)},
    }


def chave_numero(p):
    m = re.match(r"(ORG|ADS) (\d+)", p["numero"])
    return (m.group(1), int(m.group(2))) if m else ("ZZZ", 0)


def criar_estrutura(raiz):
    for p in PASTAS_INICIAIS:
        (raiz / p).mkdir(parents=True, exist_ok=True)
    numeracao = raiz / "3. Peças-filhas" / "numeracao.txt"
    if not numeracao.exists():
        numeracao.write_text("ORG 000\nADS 000\n", encoding="utf-8")


def main():
    for saida in (sys.stdout, sys.stderr):
        try:
            saida.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = [a for a in sys.argv[1:] if a not in ("--criar", "--artefato")]
    if not args:
        sys.exit("Informe o caminho da Fábrica de Conteúdo.")
    raiz = Path(args[0]).expanduser()
    if "--criar" in sys.argv:
        criar_estrutura(raiz)
    pecas = raiz / "3. Peças-filhas"
    if not pecas.is_dir():
        sys.exit(f"Não achei a pasta 3. Peças-filhas em {raiz}. Na primeira vez, rode com --criar.")

    posts = []
    for coluna in COLUNAS:
        c = pecas / coluna
        c.mkdir(exist_ok=True)
        for d in sorted(c.iterdir()):
            if d.is_dir() and not d.name.startswith("."):
                posts.append(ler_post(ler_texto(d / "post.md"), d.name, coluna))
    posts.sort(key=chave_numero)

    ideias = []
    mp = raiz / "1. Matéria-prima"
    if mp.is_dir():
        for f in mp.iterdir():
            if f.is_file() and not f.name.startswith("."):
                n = f.stem
                if n not in ideias:
                    ideias.append(n)
    ideias.sort()

    dados = {"atualizado": date.today().strftime("%d/%m/%Y"), "posts": posts, "ideias": ideias}
    bloco = json.dumps(dados, ensure_ascii=False, indent=2).replace("</", "<\\/")

    quadro = raiz / "Quadro.html"
    if not quadro.exists():
        shutil.copyfile(MODELO, quadro)
    html = quadro.read_text(encoding="utf-8")
    padrao = re.compile(r'(<script id="dados" type="application/json">)([\s\S]*?)(</script>)')
    if not padrao.search(html):
        sys.exit("O Quadro.html não tem o bloco de dados. Apague o Quadro.html e rode de novo para receber o modelo.")
    html = padrao.sub(lambda m: m.group(1) + "\n" + bloco + "\n" + m.group(3), html, count=1)
    quadro.write_text(html, encoding="utf-8")
    if "--artefato" in sys.argv:
        modelo = MODELO.read_text(encoding="utf-8").replace('<html lang="pt-BR">', '<html lang="pt-BR" data-modo="artefato">', 1)
        modelo = padrao.sub(lambda m: m.group(1) + "\n" + bloco + "\n" + m.group(3), modelo, count=1)
        (raiz / "Quadro-artefato.html").write_text(modelo, encoding="utf-8")
        print(f"Página para o artefato: {(raiz / 'Quadro-artefato.html').resolve()}")
    por_coluna = {c: sum(1 for p in posts if p["coluna"] == c) for c in COLUNAS}
    print(f"Quadro atualizado. Peças: {len(posts)} ({', '.join(f'{k}: {v}' for k, v in por_coluna.items())}). Ideias na matéria-prima: {len(ideias)}.")


if __name__ == "__main__":
    main()
