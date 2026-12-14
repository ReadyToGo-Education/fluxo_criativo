#!/usr/bin/env python3
"""Monta o calendário do mês em HTML e em planilha (CSV) a partir do .md.

Uso:
    python3 montar_calendario.py "meus-produtos/{ativo}/entregas/conteudo-social/mes-2027-02-calendario.md"
        [--acento "#c2956b"] [--cta "#38a169"]
        [--fonte-titulo "Plus Jakarta Sans"] [--fonte-texto "Inter"]

Lê as seções "## Equilíbrio do mês", "## Calendário" e "## Legendas" (modelo em
modelo-calendario.md) e grava, ao lado do .md, o .html (para abrir no navegador)
e o .csv (para importar no Google Planilhas ou no Excel). Não altera o .md.
As cores e as fontes vêm do design system do produto; sem ele, ficam as do Severino.

O mesmo .html serve aberto no computador e publicado como artefato do Claude. Em
cada card, o aluno muda o status do post. A marcação fica salva no banco do
artefato (coleção "status", um documento por post, com data e conteúdo para o
Claude achar a linha do .md) e, no computador, no próprio navegador. Marcação
mais antiga que a montagem do .html perde para o status do .md.
"""

import argparse
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path

COLUNAS = {
    "data": "Data",
    "conteudo": "Conteúdo",
    "status": "Status",
    "objetivo": "Objetivo",
    "tipo": "Tipo",
    "formato": "Formato",
    "momento": "Momento",
    "gancho": "Gancho",
    "numero que mede": "Número que mede",
    "resultado": "Resultado",
    "peca": "Peça",
}
OBJETIVOS = ["Descoberta", "Relacionamento", "Conversão", "Remarketing"]
STATUS = ["Não iniciado", "Em produção", "Pronto", "Publicado", "Descartado"]
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
FONTE = re.compile(r"^[A-Za-z0-9 ]{2,40}$")


def chave(texto):
    """Normaliza um nome de coluna ou de seção: sem acento, minúsculo."""
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", texto).strip().lower()


def secoes(md):
    """Separa o .md em {nome da seção ##: linhas} e devolve também o cabeçalho."""
    atual, partes = "_topo", {"_topo": []}
    for linha in md.splitlines():
        if linha.startswith("## "):
            atual = chave(linha[3:])
            partes[atual] = []
        else:
            partes[atual].append(linha)
    return partes


def tabela(linhas):
    """Lê a primeira tabela markdown das linhas e devolve uma lista de dicionários."""
    linhas = [l.strip() for l in linhas if l.strip().startswith("|")]
    if len(linhas) < 2:
        return []
    cab = [chave(c) for c in linhas[0].strip("|").split("|")]
    saida = []
    for linha in linhas[2:]:
        celulas = [c.strip() for c in linha.strip("|").split("|")]
        celulas += [""] * (len(cab) - len(celulas))
        saida.append(dict(zip(cab, celulas)))
    return saida


def meta(linhas_topo):
    """Lê o título e as linhas "- Chave: valor" do topo do arquivo."""
    info = {"titulo": "Calendário de conteúdo"}
    for linha in linhas_topo:
        if linha.startswith("# "):
            info["titulo"] = linha[2:].strip()
        m = re.match(r"^- ([^:]+):\s*(.*)$", linha.strip())
        if m:
            info[chave(m.group(1))] = m.group(2).strip()
    return info


def legendas(linhas):
    """Lê os blocos "### DD/MM/AAAA · tema" e devolve {título: texto}."""
    saida, atual = {}, None
    for linha in linhas:
        if linha.startswith("### "):
            atual = linha[4:].strip()
            saida[atual] = []
        elif atual is not None:
            saida[atual].append(linha)
    return {k: "\n".join(v).strip() for k, v in saida.items()}


def para_data(texto):
    m = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", texto.strip())
    if not m:
        return None
    try:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def legenda_do_post(post, todas):
    """Acha a legenda do post pelo título "data · tema" (ou só pela data, se for única)."""
    tema = re.sub(r"\s*\(.*?\)\s*", " ", post.get("conteudo", "")).strip()
    for titulo, texto in todas.items():
        if titulo.startswith(post.get("data", "")) and tema and chave(tema)[:25] in chave(titulo):
            return texto
    da_data = [t for k, t in todas.items() if k.startswith(post.get("data", "") + " ")]
    return da_data[0] if len(da_data) == 1 and post.get("formato") != "Stories" else ""


def id_do_post(post):
    """Identificador estável do post: data e um resumo do conteúdo e do formato."""
    d = para_data(post.get("data", ""))
    base = "{}|{}".format(chave(post.get("conteudo", "")), chave(post.get("formato", "")))
    return "p{}-{}".format(d.strftime("%Y%m%d") if d else "0", hashlib.md5(base.encode("utf-8")).hexdigest()[:8])


def opcoes_status(atual):
    lista = STATUS if atual in STATUS else [atual] + STATUS
    return "".join('<option{}>{}</option>'.format(" selected" if s == atual else "", html.escape(s)) for s in lista)


def nivel_objetivo(objetivo):
    """Intensidade da cor de destaque por objetivo (a mesma cor, quatro tons)."""
    tons = {"descoberta": 100, "relacionamento": 65, "conversao": 40, "remarketing": 20}
    return tons.get(chave(objetivo), 10)


def montar_html(info, posts, equilibrio, todas_legendas, opcoes):
    e = html.escape
    fontes = "family={}:wght@400;600;700&family={}:wght@400;500;600".format(
        opcoes.fonte_titulo.replace(" ", "+"), opcoes.fonte_texto.replace(" ", "+"))

    contagem = {o: 0 for o in OBJETIVOS}
    for p in posts:
        if p.get("formato") != "Stories" and p.get("objetivo") in contagem:
            contagem[p["objetivo"]] += 1
    medida = {chave(l.get("objetivo", "")): l.get("numero que mede", "") for l in equilibrio}

    cards_obj = "".join(
        '<div class="obj-card" style="--tom:{t}%"><span class="obj-nome">{o}</span>'
        '<span class="obj-num">{n}</span><span class="obj-medida">{m}</span></div>'.format(
            t=nivel_objetivo(o), o=e(o), n=contagem[o], m=e(medida.get(chave(o), "")))
        for o in OBJETIVOS)

    filtros = "".join('<button class="filtro" data-campo="objetivo" data-valor="{v}">{v}</button>'.format(v=e(o))
                      for o in OBJETIVOS)
    filtros += "".join('<button class="filtro" data-campo="status" data-valor="{v}">{v}</button>'.format(v=e(s))
                       for s in STATUS)

    semanas = {}
    for p in posts:
        d = para_data(p.get("data", ""))
        semana = d.isocalendar()[1] if d else 0
        semanas.setdefault(semana, []).append((d, p))

    blocos = []
    for i, semana in enumerate(sorted(semanas), start=1):
        itens = sorted(semanas[semana], key=lambda x: (x[0] or date.max, x[1].get("formato") == "Stories"))
        inicio, fim = itens[0][0], itens[-1][0]
        periodo = " a ".join(d.strftime("%d/%m") for d in (inicio, fim) if d) if inicio else ""
        cards = []
        for d, p in itens:
            leg = legenda_do_post(p, todas_legendas)
            dia = "{} {}".format(DIAS[d.weekday()], d.strftime("%d/%m")) if d else e(p.get("data", ""))
            cards.append(
                '<article class="post" data-id="{pid}" data-data="{data}" data-objetivo="{obj}" data-status="{st}" style="--tom:{tom}%">'
                '<header><span class="dia">{dia}</span><span class="formato">{fmt}</span></header>'
                '<h3>{cont}</h3>'
                '<p class="mandala"><span class="chip">{obj}</span> {tipo} · {mom}</p>'
                '<p class="gancho">{gancho}</p>'
                '{legenda}'
                '<footer><select class="status" aria-label="Status do post">{opcoes}</select><span class="medida">{medida}</span>'
                '<span class="resultado">{res}</span><span class="peca">{peca}</span></footer>'
                '</article>'.format(
                    pid=id_do_post(p), data=e(p.get("data", "")), opcoes=opcoes_status(p.get("status", "")),
                    obj=e(p.get("objetivo", "")), st=e(p.get("status", "")), tom=nivel_objetivo(p.get("objetivo", "")),
                    dia=e(dia), fmt=e(p.get("formato", "")), cont=e(p.get("conteudo", "")),
                    tipo=e(p.get("tipo", "")), mom=e(p.get("momento", "")), gancho=e(p.get("gancho", "")),
                    legenda='<details><summary>Legenda</summary><p>{}</p></details>'.format(
                        e(leg).replace("\n", "<br>")) if leg else "",
                    medida=e(p.get("numero que mede", "")), res=e(p.get("resultado", "")),
                    peca=e(p.get("peca", ""))))
        blocos.append('<section class="semana"><h2>Semana {} <small>{}</small></h2>'
                      '<div class="grade">{}</div></section>'.format(i, e(periodo), "".join(cards)))

    detalhes = " · ".join(e(info[k]) for k in ("produto", "feed", "stories", "foco do mes") if info.get(k))
    venda = info.get("data de venda", "")
    venda = '<p class="venda">Data de venda: {}</p>'.format(e(venda)) if venda and chave(venda) != "nenhuma" else ""

    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{titulo}</title>
<meta name="claude:search" content="Calendário mensal de conteúdo para Instagram, organizado por semana. Cada card traz a data, o formato, o objetivo da Mandala, o gancho e a legenda do post, com filtros por objetivo e por status e um seletor para marcar o andamento de cada post. Também chamado de planejamento editorial ou agenda de posts.">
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
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: '{fonte_texto}', sans-serif; color: var(--ink); line-height: 1.6;
  background-color: var(--bg);
  background-image:
    radial-gradient(circle at 20% 50%, color-mix(in srgb, var(--warm) 6%, transparent) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, color-mix(in srgb, var(--warm) 4%, transparent) 0%, transparent 40%);
  padding: 48px 24px;
}}
.wrap {{ max-width: 1180px; margin: 0 auto; }}
h1, h2, h3 {{ font-family: '{fonte_titulo}', sans-serif; letter-spacing: -0.02em; }}
.section-label {{ font-size: 0.75rem; font-weight: 500; letter-spacing: 0.15em; text-transform: uppercase; color: #6c6c6c; margin-bottom: 0.75rem; }}
h1 {{ font-size: clamp(1.75rem, 4vw, 2.5rem); line-height: 1.15; margin-bottom: 0.5rem; }}
.detalhes {{ color: #52525b; margin-bottom: 0.25rem; }}
.venda {{ font-weight: 600; color: var(--cta-color); }}
.objetivos {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 2rem 0; }}
.obj-card {{ background: var(--surface); border: var(--border-flat); border-radius: 16px; padding: 1.25rem;
  border-top: 6px solid color-mix(in srgb, var(--warm) var(--tom), var(--surface)); display: flex; flex-direction: column; gap: 0.25rem; }}
.obj-nome {{ font-weight: 600; }}
.obj-num {{ font-family: '{fonte_titulo}', sans-serif; font-size: 2rem; font-weight: 700; line-height: 1; }}
.obj-medida {{ font-size: 0.85rem; color: #52525b; }}
.filtros {{ display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 2rem; }}
.filtro {{ font: inherit; font-size: 0.85rem; padding: 6px 14px; border-radius: 50px; border: var(--border-flat);
  background: transparent; color: var(--ink); cursor: pointer; transition: all 0.3s ease; }}
.filtro:hover, .filtro.ativo {{ background: var(--ink); color: var(--bg); }}
.semana {{ margin-bottom: 2.5rem; }}
.semana h2 {{ font-size: 1.25rem; margin-bottom: 1rem; }}
.semana h2 small {{ font-weight: 400; color: #6c6c6c; font-size: 0.9rem; margin-left: 0.5rem; }}
.grade {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 1rem; }}
.post {{ background: #fff; border: var(--border-flat); border-radius: 16px; padding: 1.25rem; display: flex; flex-direction: column; gap: 0.5rem;
  border-left: 6px solid color-mix(in srgb, var(--warm) var(--tom), var(--surface)); transition: all 0.3s ease; }}
.post:hover {{ transform: translateY(-3px); box-shadow: 0 10px 28px rgba(0,0,0,0.08); }}
.post header {{ display: flex; justify-content: space-between; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; color: #52525b; }}
.post h3 {{ font-size: 1.05rem; line-height: 1.35; }}
.chip {{ display: inline-block; font-size: 0.75rem; font-weight: 600; padding: 2px 10px; border-radius: 50px;
  background: color-mix(in srgb, var(--warm) var(--tom), var(--surface)); }}
.mandala {{ font-size: 0.85rem; color: #3f3f46; }}
.gancho {{ font-size: 0.9rem; border-left: 2px solid var(--accent); padding-left: 0.75rem; }}
details {{ font-size: 0.9rem; }}
summary {{ cursor: pointer; font-weight: 600; color: var(--cta-color); }}
details p {{ margin-top: 0.5rem; color: #3f3f46; }}
.post footer {{ display: flex; flex-wrap: wrap; gap: 0.5rem; font-size: 0.8rem; color: #52525b; margin-top: auto; padding-top: 0.5rem; border-top: 1px solid var(--accent); }}
.status {{ font: inherit; font-weight: 600; color: var(--ink); background: transparent; border: 1px solid var(--accent);
  border-radius: 50px; padding: 2px 8px; cursor: pointer; max-width: 100%; }}
.status:focus-visible {{ outline: 2px solid var(--ink); outline-offset: 2px; }}
.aviso-status {{ font-size: 0.85rem; color: #52525b; margin: -1.25rem 0 2rem; }}
.resultado:not(:empty) {{ color: var(--cta-color); font-weight: 600; }}
.post[data-status="Publicado"] {{ opacity: 0.85; }}
.post[data-status="Descartado"] {{ opacity: 0.45; }}
.oculto {{ display: none; }}
@media (max-width: 768px) {{ .objetivos {{ grid-template-columns: repeat(2, 1fr); }} body {{ padding: 32px 16px; }} }}
@media print {{ .filtros {{ display: none; }} details {{ display: block; }} .post {{ break-inside: avoid; }} }}
</style>
</head>
<body>
<div class="wrap">
  <p class="section-label">Calendário de conteúdo</p>
  <h1>{titulo}</h1>
  <p class="detalhes">{detalhes}</p>
  {venda}
  <div class="objetivos">{cards_obj}</div>
  <div class="filtros"><button class="filtro ativo" data-campo="todos" data-valor="">Todos</button>{filtros}</div>
  <p class="aviso-status" id="aviso-status">Mude o status de cada post na lista do card. A marcação fica salva.</p>
  {blocos}
</div>
<script>
{{
const GERADO = {gerado};
const MES = {mes};
let filtro = {{ campo: 'todos', valor: '' }};
let banco = null;
function aplicarFiltro() {{
  document.querySelectorAll('.post').forEach(function (p) {{
    var ok = filtro.campo === 'todos' || p.dataset[filtro.campo] === filtro.valor;
    p.classList.toggle('oculto', !ok);
  }});
}}
document.querySelectorAll('.filtro').forEach(function (b) {{
  b.addEventListener('click', function () {{
    document.querySelectorAll('.filtro').forEach(function (x) {{ x.classList.remove('ativo'); }});
    b.classList.add('ativo');
    filtro = {{ campo: b.dataset.campo, valor: b.dataset.valor }};
    aplicarFiltro();
  }});
}});
// Status marcado na página: vale só se for mais novo que a montagem deste arquivo.
function maisNovo(em) {{ return !!em && Date.parse(em) > Date.parse(GERADO); }}
function chaveLocal(id) {{ return 'calendario:' + MES + ':' + id; }}
function marcar(card, status) {{
  var sel = card.querySelector('select.status');
  if (!Array.prototype.some.call(sel.options, function (o) {{ return o.value === status; }})) return;
  sel.value = status; card.dataset.status = status;
}}
function aviso(txt) {{ document.getElementById('aviso-status').textContent = txt; }}
document.querySelectorAll('.post').forEach(function (card) {{
  try {{
    var salvo = JSON.parse(localStorage.getItem(chaveLocal(card.dataset.id)) || 'null');
    if (salvo && maisNovo(salvo.em)) marcar(card, salvo.status);
  }} catch (e) {{}}
  card.querySelector('select.status').addEventListener('change', function (ev) {{
    var status = ev.target.value;
    var item = {{ status: status, em: new Date().toISOString(), data: card.dataset.data,
      conteudo: card.querySelector('h3').textContent }};
    card.dataset.status = status;
    aplicarFiltro();
    try {{ localStorage.setItem(chaveLocal(card.dataset.id), JSON.stringify(item)); }} catch (e) {{}}
    if (!banco) {{ aviso('Status salvo neste navegador.'); return; }}
    banco.doc('status/' + card.dataset.id).set(item)
      .then(function () {{ aviso('Status salvo na página.'); }})
      .catch(function () {{ aviso('Não consegui salvar na página agora. A marcação ficou neste navegador.'); }});
  }});
}});
aplicarFiltro();
// Publicado como artefato do Claude, o status fica no banco da página.
(async function () {{
  try {{
    banco = window.claude && window.claude.use ? await window.claude.use('db') : null;
    if (!banco) return;
    var snap = await banco.collection('status').limit(1000).get();
    snap.docs.forEach(function (d) {{
      if (!d.exists) return;
      var item = d.data();
      var card = document.querySelector('.post[data-id="' + String(d.id).replace(/[^a-z0-9-]/g, '') + '"]');
      if (card && item && maisNovo(item.em)) marcar(card, String(item.status || ''));
    }});
    aplicarFiltro();
  }} catch (e) {{ banco = null; }}
}})();
}}
</script>
</body>
</html>
""".format(titulo=e(info.get("titulo", "")), fontes=fontes, acento=opcoes.acento, cta=opcoes.cta,
           fonte_titulo=opcoes.fonte_titulo, fonte_texto=opcoes.fonte_texto, detalhes=detalhes,
           venda=venda, cards_obj=cards_obj, filtros=filtros, blocos="".join(blocos),
           gerado=json.dumps(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")),
           mes=json.dumps(re.sub(r"[^0-9a-z-]", "", chave(info.get("mes", "")))))


def gravar_csv(caminho, posts, todas_legendas):
    """Planilha na ordem: data, conteúdo, status, objetivo, tipo, formato, legenda e o resto."""
    ordem = ["data", "conteudo", "status", "objetivo", "tipo", "formato", "legenda",
             "momento", "gancho", "numero que mede", "resultado", "peca"]
    nomes = [COLUNAS.get(c, "Legenda") for c in ordem]
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(nomes)
        for p in posts:
            linha = dict(p, legenda=legenda_do_post(p, todas_legendas))
            w.writerow([linha.get(c, "") for c in ordem])


def main():
    # Acentos corretos no terminal do Windows.
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap =argparse.ArgumentParser(description="Monta o calendário do mês em HTML e CSV.")
    ap.add_argument("md", help="caminho do mes-aaaa-mm-calendario.md")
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

    origem = Path(opcoes.md)
    if not origem.exists():
        sys.exit("Calendário não encontrado: {}".format(origem))
    partes = secoes(origem.read_text(encoding="utf-8"))
    posts = tabela(partes.get("calendario", []))
    if not posts:
        sys.exit("Não achei a tabela da seção '## Calendário' em {}.".format(origem))
    faltando = [n for c, n in COLUNAS.items() if c not in posts[0]]
    if faltando:
        sys.exit("Faltam colunas no calendário: {}.".format(", ".join(faltando)))

    info = meta(partes.get("_topo", []))
    equilibrio = tabela(partes.get("equilibrio do mes", []))
    todas_legendas = legendas(partes.get("legendas", []))

    destino_html = origem.with_suffix(".html")
    destino_csv = origem.with_suffix(".csv")
    destino_html.write_text(montar_html(info, posts, equilibrio, todas_legendas, opcoes), encoding="utf-8")
    gravar_csv(destino_csv, posts, todas_legendas)

    sem_data = [p.get("data", "") for p in posts if not para_data(p.get("data", ""))]
    print("Calendário montado: {} posts.".format(len(posts)))
    print("HTML: {}".format(destino_html.resolve()))
    print("Planilha: {}".format(destino_csv.resolve()))
    if sem_data:
        print("Atenção: datas fora do formato DD/MM/AAAA: {}".format(", ".join(sem_data)))


if __name__ == "__main__":
    main()
