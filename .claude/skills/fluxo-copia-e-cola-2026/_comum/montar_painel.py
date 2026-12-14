#!/usr/bin/env python3
"""Monta uma página de números (HTML) a partir de um ou mais .md sem dado pessoal.

Uso:
    python3 montar_painel.py --titulo "Medidor do grupo" --rotulo "Comunidade que renova" \
        --entrada "<pasta>/medicao-2027-03-31.md" [--entrada "<outro>.md"] \
        --saida "<pasta>/painel-medidor.html" [--destaque "frase em destaque"] \
        [--acento "#c2956b"] [--cta "#38a169"] [--fonte-titulo "Plus Jakarta Sans"] [--fonte-texto "Inter"]

Usado pelo medidor da comunidade e pela análise de MQL do Fluxo Copia e Cola 2026.
Lê títulos (#, ##, ###), parágrafos, listas, tabelas e negrito do .md e grava um
HTML único, que abre no navegador e pode ser publicado como artefato do Claude
(regras em _comum/artefato.md). As cores e as fontes vêm do design system do
produto; sem ele, ficam as do Severino.

Antes de gravar, confere se há e-mail, telefone ou CPF no texto. Se houver, não
grava nada e sai com ERRO_DADO_PESSOAL, dizendo só o arquivo e a linha (nunca o valor).
"""

import argparse
import html
import re
import sys
from pathlib import Path

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
FONTE = re.compile(r"^[A-Za-z0-9 ]{2,40}$")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
CPF = re.compile(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)")
SEQUENCIA = re.compile(r"(?<![\d.,])\+?\(?\d[\d\s().-]{8,}\d(?![\d,]|\.\d)")
DATA = re.compile(r"\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}")


def parece_telefone(trecho):
    """Sequência com 10 a 13 dígitos que não é data nem número com separador de milhar."""
    if DATA.search(trecho):
        return False
    digitos = re.sub(r"\D", "", trecho)
    return 10 <= len(digitos) <= 13


def conferir_dado_pessoal(nome, texto):
    """Devolve as linhas (número e tipo) com cara de dado pessoal."""
    achados = []
    for n, linha in enumerate(texto.splitlines(), start=1):
        if EMAIL.search(linha):
            achados.append((n, "e-mail"))
        elif CPF.search(linha):
            achados.append((n, "CPF"))
        elif any(parece_telefone(m.group(0)) for m in SEQUENCIA.finditer(linha)):
            achados.append((n, "telefone"))
    return [(nome, n, tipo) for n, tipo in achados]


def inline(texto):
    """Escapa o texto e aplica **negrito** e `código`."""
    t = html.escape(texto)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


def celulas(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def eh_numero(texto):
    limpo = re.sub(r"<[^>]+>|[*⚠]", "", texto).strip()
    return bool(re.match(r"^(R\$\s?)?[-+]?[\d.,]+\s?(%|x)?$", limpo))


def bloco_tabela(linhas):
    cab = celulas(linhas[0])
    corpo = [celulas(l) for l in linhas[2:]]
    th = "".join("<th>{}</th>".format(inline(c)) for c in cab)
    trs = []
    for linha in corpo:
        linha += [""] * (len(cab) - len(linha))
        tds = "".join('<td{}>{}</td>'.format(' class="num"' if eh_numero(c) else "", inline(c)) for c in linha[:len(cab)])
        trs.append("<tr>{}</tr>".format(tds))
    classe = "stack" if len(cab) <= 4 else ""
    return '<div class="scroll"><table class="{}"><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>'.format(
        classe, th, "".join(trs))


def md_para_html(texto, nivel_base):
    """Converte o .md. nivel_base desloca os títulos (o # do arquivo vira h2 na página)."""
    saida, i = [], 0
    linhas = texto.splitlines()
    lista = []

    def fechar_lista():
        if lista:
            saida.append("<ul>{}</ul>".format("".join("<li>{}</li>".format(inline(x)) for x in lista)))
            lista.clear()

    while i < len(linhas):
        linha = linhas[i].rstrip()
        m = re.match(r"^(#{1,4})\s+(.*)$", linha)
        if m:
            fechar_lista()
            n = min(6, len(m.group(1)) + nivel_base)
            saida.append("<h{0}>{1}</h{0}>".format(n, inline(m.group(2))))
        elif linha.strip().startswith("|"):
            fechar_lista()
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bloco.append(linhas[i])
                i += 1
            if len(bloco) >= 2:
                saida.append(bloco_tabela(bloco))
            continue
        elif re.match(r"^\s*([-*]|\d+\.)\s+", linha):
            lista.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", linha))
        elif not linha.strip():
            fechar_lista()
        else:
            fechar_lista()
            saida.append("<p>{}</p>".format(inline(linha.strip())))
        i += 1
    fechar_lista()
    return "\n".join(saida)


def montar(titulo, rotulo, destaque, partes, opcoes):
    e = html.escape
    fontes = "family={}:wght@400;600;700&family={}:wght@400;500;600".format(
        opcoes.fonte_titulo.replace(" ", "+"), opcoes.fonte_texto.replace(" ", "+"))
    destaque_html = '<p class="destaque">{}</p>'.format(inline(destaque)) if destaque else ""
    secoes = "".join('<section class="parte">{}</section>'.format(p) for p in partes)
    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{titulo}</title>
<meta name="claude:search" content="Página de números agregados, com tabelas e contagens, sem dado pessoal. Mostra indicadores, comparações e próximos passos em seções com títulos. Também chamada de painel de indicadores ou relatório de números.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fontes}&display=swap" rel="stylesheet">
<style>
:root {{
  --bg: #fafafa;
  --surface: #f0f0f2;
  --ink: #18181b;
  --accent: #d4d4d8;
  --warm: {acento};
  --border-flat: 1.5px solid #18181b;
  --cta-color: {cta};
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; min-width: 0; }}
body {{
  font-family: '{fonte_texto}', sans-serif; color: var(--ink); line-height: 1.6;
  background-color: var(--bg);
  background-image:
    radial-gradient(circle at 20% 50%, color-mix(in srgb, var(--warm) 6%, transparent) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, color-mix(in srgb, var(--warm) 4%, transparent) 0%, transparent 40%);
  padding: 48px 24px; overflow-x: clip;
}}
.wrap {{ max-width: 1080px; margin: 0 auto; }}
h1, h2, h3, h4, h5 {{ font-family: '{fonte_titulo}', sans-serif; letter-spacing: -0.02em; line-height: 1.2; }}
.section-label {{ font-size: 0.75rem; font-weight: 500; letter-spacing: 0.15em; text-transform: uppercase; color: #6c6c6c; margin-bottom: 0.75rem; }}
h1 {{ font-size: clamp(1.75rem, 4vw, 2.5rem); line-height: 1.15; margin-bottom: 1rem; }}
.destaque {{ background: var(--surface); border: var(--border-flat); border-left: 6px solid var(--warm); border-radius: 16px;
  padding: 1.25rem 1.5rem; font-size: 1.1rem; font-weight: 600; margin-bottom: 2rem; }}
.parte {{ background: #fff; border: var(--border-flat); border-radius: 16px; padding: 1.5rem; margin-bottom: 1.5rem; }}
.parte h2 {{ font-size: 1.5rem; margin: 0 0 0.75rem; }}
.parte h3 {{ font-size: 1.15rem; margin: 1.5rem 0 0.5rem; padding-top: 1rem; border-top: 1px solid var(--accent); }}
.parte h4, .parte h5 {{ font-size: 1rem; margin: 1.25rem 0 0.5rem; }}
.parte p {{ margin: 0.5rem 0; color: #3f3f46; }}
.parte ul {{ margin: 0.5rem 0 0.5rem 1.25rem; color: #3f3f46; }}
strong {{ color: var(--ink); }}
code {{ font-size: 0.85em; background: var(--surface); padding: 1px 6px; border-radius: 6px; overflow-wrap: anywhere; }}
.scroll {{ overflow-x: auto; margin: 0.75rem 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 0.9rem; }}
th {{ text-align: left; font-weight: 600; border-bottom: 2px solid var(--ink); padding: 8px 10px; white-space: nowrap; }}
td {{ border-bottom: 1px solid var(--accent); padding: 8px 10px; vertical-align: top; }}
td.num {{ text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }}
tbody tr:hover {{ background: color-mix(in srgb, var(--warm) 8%, transparent); }}
.rodape {{ font-size: 0.85rem; color: #6c6c6c; margin-top: 1rem; }}
@media (max-width: 600px) {{
  body {{ padding: 32px 16px; }}
  table {{ font-size: 13px; }}
  .stack thead {{ display: none; }}
  .stack tr {{ display: grid; padding-block: 10px; border-bottom: 1px solid var(--accent); }}
  .stack td {{ display: flow-root; border: 0; padding: 3px 0; padding-inline-start: 8em; text-align: start; white-space: normal; }}
  .stack td::before {{ content: attr(data-l); float: inline-start; width: 7.5em; margin-inline-start: -8em; font-weight: 600; }}
  .stack td:empty {{ display: none; }}
}}
@media print {{ .parte {{ break-inside: avoid; }} }}
</style>
</head>
<body>
<div class="wrap">
  <p class="section-label">{rotulo}</p>
  <h1>{titulo}</h1>
  {destaque}
  {secoes}
  <p class="rodape">Só números agregados: nenhum nome, telefone ou e-mail.</p>
</div>
<script>
{{
  document.querySelectorAll('.stack').forEach(function (t) {{
    var nomes = Array.prototype.map.call(t.rows[0].cells, function (c) {{ return c.textContent; }});
    Array.prototype.forEach.call(t.tBodies[0].rows, function (r) {{
      Array.prototype.forEach.call(r.cells, function (c, i) {{ c.dataset.l = nomes[i] || ''; }});
    }});
  }});
}}
</script>
</body>
</html>
""".format(titulo=e(titulo), rotulo=e(rotulo), destaque=destaque_html, secoes=secoes, fontes=fontes,
           acento=opcoes.acento, cta=opcoes.cta, fonte_titulo=opcoes.fonte_titulo, fonte_texto=opcoes.fonte_texto)


def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Monta uma página de números a partir de .md sem dado pessoal.")
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--rotulo", default="Fluxo Copia e Cola")
    ap.add_argument("--entrada", action="append", required=True, help=".md de entrada (pode repetir)")
    ap.add_argument("--saida", required=True, help="caminho do .html")
    ap.add_argument("--destaque", default="", help="frase em destaque no topo")
    ap.add_argument("--acento", default="#c2956b", help="cor de destaque (hex)")
    ap.add_argument("--cta", default="#38a169", help="cor de chamada (hex)")
    ap.add_argument("--fonte-titulo", default="Plus Jakarta Sans")
    ap.add_argument("--fonte-texto", default="Inter")
    opcoes = ap.parse_args()

    for cor in (opcoes.acento, opcoes.cta):
        if not HEX.match(cor):
            sys.exit("Cor inválida: {}. Use o formato #rrggbb.".format(cor))
    for fonte in (opcoes.fonte_titulo, opcoes.fonte_texto):
        if not FONTE.match(fonte):
            sys.exit("Nome de fonte inválido: {}.".format(fonte))

    textos, achados = [], conferir_dado_pessoal("--destaque", opcoes.destaque) + conferir_dado_pessoal("--titulo", opcoes.titulo)
    for caminho in opcoes.entrada:
        arq = Path(caminho)
        if not arq.exists():
            sys.exit("Arquivo não encontrado: {}".format(arq))
        texto = arq.read_text(encoding="utf-8-sig")
        achados += conferir_dado_pessoal(arq.name, texto)
        textos.append(texto)
    if achados:
        print("ERRO_DADO_PESSOAL: a página não foi gravada. Linhas com cara de dado pessoal:")
        for nome, n, tipo in achados:
            print("  {} linha {}: {}".format(nome, n, tipo))
        return 7

    partes = [md_para_html(t, 1) for t in textos]
    destino = Path(opcoes.saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(montar(opcoes.titulo, opcoes.rotulo, opcoes.destaque, partes, opcoes), encoding="utf-8")
    print("Página montada: {}".format(destino.resolve()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
