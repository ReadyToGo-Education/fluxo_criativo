#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise de MQL: cruza a pesquisa de captação, a lista de leads e as vendas.

Tudo roda no computador do aluno, só com a biblioteca padrão do Python, sem
internet e sem ler o .env. Nome, e-mail e telefone nunca aparecem na tela nem
nos relatórios: só vão para as listas de público, gravadas em arquivo.

Três comandos:

  inspecionar  Mostra o que foi encontrado em cada campanha: arquivos, colunas
               reconhecidas, perguntas fechadas da pesquisa e quantas vendas
               casaram com os leads. Não calcula nada.

  analisar     Calcula a conversão de cada resposta e das combinações de duas
               respostas, monta os perfis (4 por padrão), confere se o padrão se
               repete de uma campanha para outra e quais criativos trazem cada
               perfil. Grava:
                 numeros-AAAA-MM-DD.md    tabelas, sem dado pessoal
                 modelo-perfis.json       o que a previsão usa
                 listas/publico-perfil-X.csv   e-mail e telefone por perfil

  prever       Usa o modelo-perfis.json na captação em andamento: conta os leads
               de cada perfil e aplica a conversão das campanhas passadas para
               estimar vendas e faturamento, com a faixa de incerteza. Grava:
                 previsao-AAAA-MM-DD.md
                 listas/perfis-captacao-atual.csv   e-mail, telefone e perfil

Pastas esperadas (dentro de meus-produtos/{ativo}/entregas/trafego/mql/):

  dados/{campanha}/pesquisa*.csv|xlsx   respostas da pesquisa de captação
  dados/{campanha}/leads*.csv|xlsx      lista de leads com UTM (opcional)
  dados/{campanha}/vendas*.csv|xlsx     vendas exportadas da Hotmart ou da Kiwify
  captacao-atual/pesquisa*  e  captacao-atual/leads*   (só para prever)

Uso:
  python3 analise-mql.py inspecionar --pasta <pasta mql>
  python3 analise-mql.py analisar --pasta <pasta mql> [--regua 1000] [--perfis 4]
      [--produto "nome do produto"] [--ignorar "Pergunta"] [--coluna email="Nome da coluna"]
  python3 analise-mql.py prever --pasta <pasta mql> [--preco 997] [--leads-esperados 15000]

Códigos de saída: 0 ok, 1 erro de arquivo ou de uso, 2 amostra pequena demais.
"""

import argparse
import csv
import io
import json
import math
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

LETRAS_PERFIL = "ABCDEF"
MAX_OPCOES = 20          # pergunta com mais opções que isso é tratada como aberta
APROVADA = {"aprovado", "aprovada", "completo", "completa", "approved", "complete", "paid",
            "pago", "paga", "concluido", "concluida"}
Z90 = 1.645              # 90% de confiança


# ---------------------------------------------------------------------------
# Leitura de arquivos
# ---------------------------------------------------------------------------

def simples(texto):
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", t).strip()


def ler_xlsx(caminho):
    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        textos = []
        if "xl/sharedStrings.xml" in nomes:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(m + "si"):
                textos.append("".join(t.text or "" for t in si.iter(m + "t")))
        folhas = [n for n in nomes if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)]
        if not folhas:
            raise SystemExit(f"ERRO_ARQUIVO: não achei a planilha dentro de {Path(caminho).name}.")
        folha = ET.fromstring(z.read(min(folhas, key=lambda n: int(re.findall(r"\d+", n)[-1]))))
    linhas = []
    for row in folha.iter(m + "row"):
        valores = {}
        for c in row.findall(m + "c"):
            letras = re.match(r"[A-Z]+", c.get("r", "A1")).group(0)
            indice = 0
            for letra in letras:
                indice = indice * 26 + ord(letra) - 64
            tipo, v = c.get("t"), c.find(m + "v")
            if tipo == "s" and v is not None:
                valor = textos[int(v.text)]
            elif tipo == "inlineStr":
                valor = "".join(t.text or "" for t in c.iter(m + "t"))
            else:
                valor = v.text if v is not None and v.text is not None else ""
                if re.fullmatch(r"\d+\.0", valor):
                    valor = valor[:-2]
            valores[indice - 1] = valor
        if valores:
            linhas.append([valores.get(i, "") for i in range(max(valores) + 1)])
    if not linhas:
        return [], []
    cab = [str(c).strip() for c in linhas[0]]
    return cab, [dict(zip(cab, l + [""] * (len(cab) - len(l)))) for l in linhas[1:]]


def ler_tabela(caminho):
    caminho = Path(caminho)
    sufixo = caminho.suffix.lower()
    if sufixo == ".xlsx":
        return ler_xlsx(caminho)
    if sufixo == ".xls":
        raise SystemExit(f"ERRO_FORMATO: {caminho.name} está no formato antigo do Excel. "
                         "Abra e salve como CSV ou como .xlsx.")
    bruto = caminho.read_bytes()
    for cod in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            texto = bruto.decode(cod)
            break
        except UnicodeDecodeError:
            continue
    try:
        dialeto = csv.Sniffer().sniff(texto[:5000], delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
    leitor = csv.DictReader(io.StringIO(texto), dialect=dialeto)
    linhas = list(leitor)
    return [c.strip() for c in (leitor.fieldnames or [])], linhas


def achar_arquivo(pasta, prefixo):
    achados = sorted(p for p in Path(pasta).iterdir()
                     if p.is_file() and simples(p.name).startswith(prefixo)
                     and p.suffix.lower() in (".csv", ".txt", ".xlsx", ".xls"))
    return achados


# ---------------------------------------------------------------------------
# Colunas e chaves
# ---------------------------------------------------------------------------

PAPEIS = {
    "email": ["email do comprador", "e-mail do comprador", "email", "e-mail", "e mail"],
    "telefone": ["telefone", "celular", "whatsapp", "phone", "fone"],
    "nome": ["nome do comprador", "nome completo", "nome", "name", "comprador", "cliente"],
    "status": ["status da transacao", "status", "situacao"],
    "valor": ["valor de compra", "valor da compra", "preco", "valor total", "valor", "total", "price"],
    "produto": ["nome do produto", "produto", "product"],
    "criativo": ["utm_content", "utm content", "utmcontent"],
    "campanha_utm": ["utm_campaign", "utm campaign", "utmcampaign"],
    "sck": ["sck"],
}
EVITAR = {
    "email": ("afiliado", "produtor", "coprodutor"),
    "nome": ("produto", "product", "afiliado", "produtor", "oferta", "campanha", "utm"),
    "valor": ("taxa", "comissao", "frete", "cupom", "desconto", "afiliado"),
    "status": ("assinatura", "recorrencia"),
}
IGNORAR_PERGUNTA = ("data", "hora", "carimbo", "timestamp", "enviado em", "submitted", "ip",
                    "url", "link", "pagina", "page", "cpf", "documento", "token", "utm", "sck",
                    "src", "fbclid", "gclid", "origem", "id do", "codigo")


def mapear_colunas(cab, forcadas):
    papeis = {}
    for papel, pedacos in PAPEIS.items():
        if papel in forcadas and forcadas[papel] in cab:
            papeis[papel] = forcadas[papel]
            continue
        for pedaco in pedacos:
            achada = next((c for c in cab if pedaco in simples(c)
                           and not any(e in simples(c) for e in EVITAR.get(papel, ()))), None)
            if achada:
                papeis[papel] = achada
                break
    return papeis


def norm_email(texto):
    t = re.sub(r"\s+", "", str(texto or "")).lower()
    return t if re.fullmatch(r"[^@]+@[^@]+\.[^@]+", t) else ""


def norm_telefone(texto):
    d = re.sub(r"\D", "", str(texto or "")).lstrip("0")
    if len(d) in (10, 11):
        d = "55" + d
    return d if len(d) in (12, 13) and d.startswith("55") else ""


def chaves(linha, papeis):
    k = []
    e = norm_email(linha.get(papeis.get("email")))
    t = norm_telefone(linha.get(papeis.get("telefone")))
    if e:
        k.append("e:" + e)
    if t:
        k.append("t:" + t)
    return k, e, t


def criativo_da_linha(linha, papeis):
    for papel in ("criativo", "campanha_utm"):
        v = str(linha.get(papeis.get(papel)) or "").strip()
        if v:
            return v[:80]
    sck = str(linha.get(papeis.get("sck")) or "").strip()
    if sck:
        partes = re.split(r"\||%7c", sck, flags=re.I)
        return (partes[3] if len(partes) > 3 and partes[3] else sck)[:80]
    return ""


def perguntas_da_pesquisa(cab, linhas, papeis, ignorar, forcar):
    usadas = set(papeis.values())
    fechadas, abertas = [], []
    total = max(len(linhas), 1)
    for c in cab:
        if not c or c in usadas or simples(c) in ignorar:
            continue
        s = simples(c)
        if c not in forcar and (any(p in s for p in IGNORAR_PERGUNTA) or s in ("id", "nome", "name")):
            continue
        valores = [simples(l.get(c)) for l in linhas if str(l.get(c) or "").strip()]
        distintos = len(set(valores))
        preenchido = len(valores) / total
        if c in forcar or (2 <= distintos <= MAX_OPCOES and distintos <= max(2, len(valores) / 2)
                           and preenchido >= 0.2):
            fechadas.append(c)
        elif valores:
            abertas.append(c)
    return fechadas, abertas


# ---------------------------------------------------------------------------
# Montagem das campanhas
# ---------------------------------------------------------------------------

def carregar_campanha(pasta, args, com_vendas=True):
    forcadas = dict(args.coluna or [])
    ignorar = {simples(i) for i in (args.ignorar or [])}
    forcar = set(args.pergunta or [])
    info = {"nome": Path(pasta).name, "avisos": []}

    pessoas = []
    indice = {}

    def pessoa_por(ks):
        for k in ks:
            if k in indice:
                return indice[k]
        p = {"chaves": set(), "email": "", "telefone": "", "respostas": {}, "criativo": "",
             "lead": False, "respondeu": False, "comprou": False}
        pessoas.append(p)
        return p

    def registrar(p, ks, e, t):
        for k in ks:
            indice.setdefault(k, p)
            p["chaves"].add(k)
        p["email"] = p["email"] or e
        p["telefone"] = p["telefone"] or t

    # leads
    arquivos_leads = achar_arquivo(pasta, "lead")
    info["arquivo_leads"] = [a.name for a in arquivos_leads]
    info["leads_linhas"] = 0
    for arq in arquivos_leads:
        cab, linhas = ler_tabela(arq)
        papeis = mapear_colunas(cab, forcadas)
        info["colunas_leads"] = {k: v for k, v in papeis.items() if k in ("email", "telefone", "criativo", "campanha_utm", "sck")}
        info["leads_linhas"] += len(linhas)
        if "email" not in papeis and "telefone" not in papeis:
            info["avisos"].append(f"{arq.name}: sem coluna de e-mail nem de telefone, ficou de fora.")
            continue
        for l in linhas:
            ks, e, t = chaves(l, papeis)
            if not ks:
                continue
            p = pessoa_por(ks)
            registrar(p, ks, e, t)
            p["lead"] = True
            p["criativo"] = p["criativo"] or criativo_da_linha(l, papeis)

    # pesquisa
    arquivos_pesquisa = achar_arquivo(pasta, "pesquisa")
    info["arquivo_pesquisa"] = [a.name for a in arquivos_pesquisa]
    info["pesquisa_linhas"] = 0
    info["perguntas"], info["abertas"] = [], []
    for arq in arquivos_pesquisa:
        cab, linhas = ler_tabela(arq)
        papeis = mapear_colunas(cab, forcadas)
        papeis_id = {k: v for k, v in papeis.items() if k in ("email", "telefone", "nome", "criativo", "campanha_utm", "sck")}
        info["colunas_pesquisa"] = {k: v for k, v in papeis_id.items() if k != "nome"}
        info["pesquisa_linhas"] += len(linhas)
        if "email" not in papeis and "telefone" not in papeis:
            info["avisos"].append(f"{arq.name}: sem coluna de e-mail nem de telefone, ficou de fora.")
            continue
        fechadas, abertas = perguntas_da_pesquisa(cab, linhas, papeis_id, ignorar, forcar)
        info["perguntas"] += [c for c in fechadas if c not in info["perguntas"]]
        info["abertas"] += [c for c in abertas if c not in info["abertas"]]
        for l in linhas:
            ks, e, t = chaves(l, papeis_id)
            if not ks:
                continue
            respostas = {c: str(l.get(c)).strip() for c in fechadas if str(l.get(c) or "").strip()}
            if not respostas:
                continue
            p = pessoa_por(ks)
            registrar(p, ks, e, t)
            p["respostas"] = respostas          # a última resposta vale
            p["respondeu"] = True
            p["criativo"] = p["criativo"] or criativo_da_linha(l, papeis_id)

    # vendas
    info["vendas_aprovadas"] = 0
    info["vendas_casadas"] = 0
    info["valores"] = []
    if com_vendas:
        arquivos_vendas = achar_arquivo(pasta, "venda") + achar_arquivo(pasta, "compra")
        info["arquivo_vendas"] = [a.name for a in arquivos_vendas]
        compradores = set()
        sem_status = False
        for arq in arquivos_vendas:
            cab, linhas = ler_tabela(arq)
            papeis = mapear_colunas(cab, forcadas)
            info["colunas_vendas"] = {k: v for k, v in papeis.items() if k in ("email", "telefone", "status", "valor", "produto")}
            if "email" not in papeis and "telefone" not in papeis:
                info["avisos"].append(f"{arq.name}: sem coluna de e-mail nem de telefone do comprador.")
                continue
            sem_status = sem_status or "status" not in papeis
            for l in linhas:
                if args.produto and "produto" in papeis and simples(args.produto) not in simples(l.get(papeis["produto"])):
                    continue
                if "status" in papeis:
                    palavras = set(re.split(r"[^a-z]+", simples(l.get(papeis["status"])))) - {""}
                    if not palavras & APROVADA:
                        continue
                ks, _, _ = chaves(l, papeis)
                if not ks or any(k in compradores for k in ks):
                    continue
                compradores.update(ks)
                info["vendas_aprovadas"] += 1
                if "valor" in papeis:
                    v = valor_numerico(l.get(papeis["valor"]))
                    if v:
                        info["valores"].append(v)
                if any(k in indice for k in ks):
                    info["vendas_casadas"] += 1
        if sem_status:
            info["avisos"].append("A planilha de vendas não tem coluna de status: todas as linhas foram contadas como aprovadas.")
        for p in pessoas:
            p["comprou"] = any(k in compradores for k in p["chaves"])
    if not info["arquivo_pesquisa"]:
        info["avisos"].append("Não achei o arquivo da pesquisa (o nome precisa começar com 'pesquisa').")
    return pessoas, info


def valor_numerico(texto):
    t = re.sub(r"[^\d,.\-]", "", str(texto or ""))
    if not t:
        return 0.0
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return 0.0


def pastas_de_campanha(base):
    dados = Path(base) / "dados"
    if not dados.exists():
        raise SystemExit(f"ERRO_PASTA: não achei a pasta {dados}. Crie uma subpasta por campanha dentro dela.")
    pastas = sorted(p for p in dados.iterdir() if p.is_dir())
    if not pastas and any(dados.iterdir()):
        pastas = [dados]
    if not pastas:
        raise SystemExit("ERRO_PASTA: a pasta dados/ está vazia.")
    return pastas


# ---------------------------------------------------------------------------
# Contas
# ---------------------------------------------------------------------------

def pct(x):
    return f"{x * 100:.1f}%".replace(".", ",")


def num(x):
    return f"{x:,.0f}".replace(",", ".")


def vezes(x):
    return f"{x:.1f}x".replace(".", ",")


def reais(x):
    inteiro = f"{x:,.0f}".replace(",", ".")
    return f"R$ {inteiro}"


def wilson(v, n):
    if n == 0:
        return 0.0, 0.0
    p = v / n
    den = 1 + Z90 ** 2 / n
    centro = (p + Z90 ** 2 / (2 * n)) / den
    margem = Z90 * math.sqrt(p * (1 - p) / n + Z90 ** 2 / (4 * n * n)) / den
    return max(0.0, centro - margem), min(1.0, centro + margem)


def chave_resposta(q, a):
    return simples(q) + "||" + simples(a)


def pesos(resp, regua):
    """Peso de cada resposta: o quanto ela converte acima ou abaixo da média,
    puxado para a média quando tem pouca gente (régua como contrapeso)."""
    n_tot = len(resp)
    v_tot = sum(1 for p in resp if p["comprou"])
    media = v_tot / n_tot if n_tot else 0
    cont = defaultdict(lambda: [0, 0])
    for p in resp:
        for q, a in p["respostas"].items():
            c = cont[chave_resposta(q, a)]
            c[0] += 1
            c[1] += p["comprou"]
    w = {}
    for k, (n, v) in cont.items():
        suave = (v + regua * media) / (n + regua) if media else 0
        w[k] = math.log(suave / media) if media and suave > 0 else 0.0
    return w, media


def nota(p, w):
    return sum(w.get(chave_resposta(q, a), 0.0) for q, a in p["respostas"].items())


def cortes(notas, n_perfis):
    ordem = sorted(notas, reverse=True)
    if not ordem:
        return []
    return [ordem[min(len(ordem) - 1, max(0, round(len(ordem) * i / n_perfis) - 1))] for i in range(1, n_perfis)]


def perfil_da_nota(x, cts):
    for i, c in enumerate(cts):
        if x >= c:
            return LETRAS_PERFIL[i]
    return LETRAS_PERFIL[len(cts)]


# ---------------------------------------------------------------------------
# Comandos
# ---------------------------------------------------------------------------

def cmd_inspecionar(args):
    for pasta in pastas_de_campanha(args.pasta):
        pessoas, info = carregar_campanha(pasta, args)
        resp = sum(1 for p in pessoas if p["respondeu"])
        leads = sum(1 for p in pessoas if p["lead"] or p["respondeu"])
        print(f"\n=== Campanha: {info['nome']} ===")
        print(f"Arquivos: pesquisa {info['arquivo_pesquisa'] or '-'} | leads {info['arquivo_leads'] or '-'} | vendas {info.get('arquivo_vendas') or '-'}")
        print(f"Colunas da pesquisa: {info.get('colunas_pesquisa', {})}")
        print(f"Colunas dos leads: {info.get('colunas_leads', {})}")
        print(f"Colunas das vendas: {info.get('colunas_vendas', {})}")
        print(f"Linhas: pesquisa {num(info['pesquisa_linhas'])}, leads {num(info['leads_linhas'])}")
        print(f"Pessoas únicas: {num(leads)} | responderam a pesquisa: {num(resp)}")
        print(f"Vendas aprovadas: {num(info['vendas_aprovadas'])} | encontradas entre os leads: {num(info['vendas_casadas'])}"
              + (f" ({pct(info['vendas_casadas'] / info['vendas_aprovadas'])})" if info["vendas_aprovadas"] else ""))
        com_criativo = sum(1 for p in pessoas if p["criativo"])
        print(f"Leads com criativo (UTM) identificado: {num(com_criativo)}")
        print("Perguntas fechadas (entram na análise):")
        for q in info["perguntas"]:
            opcoes = len({simples(p['respostas'][q]) for p in pessoas if q in p["respostas"]})
            print(f"  - {q} ({opcoes} opções)")
        if info["abertas"]:
            print("Ficaram de fora (abertas ou com opções demais): " + " | ".join(info["abertas"]))
        for a in info["avisos"]:
            print("AVISO: " + a)
    return 0


def cmd_analisar(args):
    base = Path(args.pasta)
    campanhas = []
    for pasta in pastas_de_campanha(base):
        pessoas, info = carregar_campanha(pasta, args)
        campanhas.append((info, pessoas))

    nomes_q = {}
    for info, _ in campanhas:
        for q in info["perguntas"]:
            nomes_q.setdefault(simples(q), q)
    nomes_a = {}
    for info, pessoas in campanhas:
        for p in pessoas:
            p["campanha"] = info["nome"]
            p["respostas"] = {nomes_q[simples(q)]: a for q, a in p["respostas"].items()}
            for q, a in p["respostas"].items():
                nomes_a.setdefault(chave_resposta(q, a), a)

    todas = [p for _, ps in campanhas for p in ps]
    resp = [p for p in todas if p["respondeu"]]
    n_resp = len(resp)
    v_resp = sum(1 for p in resp if p["comprou"])
    if n_resp == 0 or v_resp < 5:
        print(f"AMOSTRA_PEQUENA: {num(n_resp)} leads responderam e {num(v_resp)} compraram. "
              "Com menos de 5 vendas entre quem respondeu não dá para separar perfis.")
        return 2
    regua = args.regua or (1000 if n_resp >= 10000 else max(100, int(round(n_resp / 10, -1))))
    n_perfis = args.perfis or (4 if n_resp / 4 >= regua else 3)
    w, media = pesos(resp, regua)
    avisos = [a for info, _ in campanhas for a in info["avisos"]]
    for info, _ in campanhas:
        if info["vendas_aprovadas"] and info["vendas_casadas"] / info["vendas_aprovadas"] < 0.6:
            avisos.append(f"{info['nome']}: só {pct(info['vendas_casadas'] / info['vendas_aprovadas'])} das vendas foram "
                          "encontradas entre os leads. Exporte de novo com a coluna de telefone nas três bases.")
    if v_resp < 30:
        avisos.append(f"Só {v_resp} vendas entre quem respondeu: trate os perfis como hipótese a confirmar na próxima campanha.")
    if len(campanhas) < 3:
        avisos.append(f"Análise com {len(campanhas)} campanha(s). O recomendado são pelo menos 3, porque um pico sozinho pode ter sazonalidade.")
    if len(campanhas) == 1:
        avisos.append("Com uma campanha só, a conversão de cada perfil é medida nos mesmos dados que criaram os perfis "
                      "e tende a sair otimista, principalmente a do Perfil A.")

    # perfis na base inteira
    for p in resp:
        p["nota"] = nota(p, w)
    cts = cortes([p["nota"] for p in resp], n_perfis)
    for p in resp:
        p["perfil"] = perfil_da_nota(p["nota"], cts)
    letras = LETRAS_PERFIL[:n_perfis]

    # conferência fora da amostra: pesos de outras campanhas aplicados a cada uma
    fora = {}
    if len(campanhas) >= 2:
        for info, pessoas in campanhas:
            outras = [p for p in resp if p["campanha"] != info["nome"]]
            if not outras or not any(p["comprou"] for p in outras):
                continue
            w2, _ = pesos(outras, regua)
            c2 = cortes([nota(p, w2) for p in outras], n_perfis)
            cont = {l: [0, 0] for l in letras}
            for p in resp:
                if p["campanha"] == info["nome"]:
                    l = perfil_da_nota(nota(p, w2), c2)
                    cont[l][0] += 1
                    cont[l][1] += p["comprou"]
            fora[info["nome"]] = cont

    # taxas por perfil
    taxas = {}
    for l in letras:
        grupo = [p for p in resp if p["perfil"] == l]
        n, v = len(grupo), sum(1 for p in grupo if p["comprou"])
        if fora:
            nf = sum(fora[c][l][0] for c in fora)
            vf = sum(fora[c][l][1] for c in fora)
            por_camp = [fora[c][l][1] / fora[c][l][0] for c in fora if fora[c][l][0]]
            taxas[l] = {"leads": n, "vendas": v, "conv": vf / nf if nf else 0,
                        "min": min(por_camp) if por_camp else 0, "max": max(por_camp) if por_camp else 0,
                        "fonte": "outras campanhas"}
        else:
            lo, hi = wilson(v, n)
            taxas[l] = {"leads": n, "vendas": v, "conv": v / n if n else 0, "min": lo, "max": hi,
                        "fonte": "mesma campanha"}

    nao_resp = [p for p in todas if p["lead"] and not p["respondeu"]]
    conv_nao_resp = (sum(1 for p in nao_resp if p["comprou"]) / len(nao_resp)) if nao_resp else None
    valores = [v for info, _ in campanhas for v in info["valores"]]
    ticket = sum(valores) / len(valores) if valores else None

    # ---------- relatório ----------
    hoje = date.today().isoformat()
    L = []
    L.append(f"# Números da análise de MQL ({hoje})\n")
    L.append("Arquivo gerado pelo script, sem nenhum dado pessoal. A leitura fica no `analise-mql-*.md`.\n")
    L.append("## Base\n")
    L.append("| Campanha | Leads | Responderam | Vendas aprovadas | Vendas encontradas nos leads | Conversão de quem respondeu |")
    L.append("|---|---|---|---|---|---|")
    for info, ps in campanhas:
        r = [p for p in ps if p["respondeu"]]
        vr = sum(1 for p in r if p["comprou"])
        lt = sum(1 for p in ps if p["lead"] or p["respondeu"])
        casadas = pct(info["vendas_casadas"] / info["vendas_aprovadas"]) if info["vendas_aprovadas"] else "-"
        L.append(f"| {info['nome']} | {num(lt)} | {num(len(r))} | {num(info['vendas_aprovadas'])} | {casadas} | {pct(vr / len(r)) if r else '-'} |")
    L.append(f"\nMédia de conversão de quem respondeu: **{pct(media)}** ({num(v_resp)} vendas em {num(n_resp)} leads).")
    if conv_nao_resp is not None:
        L.append(f"Conversão de quem não respondeu a pesquisa: {pct(conv_nao_resp)} ({num(len(nao_resp))} leads).")
    if ticket:
        L.append(f"Valor médio das vendas aprovadas: {reais(ticket)}.")
    L.append(f"Régua de amostra usada: **{num(regua)} leads por grupo**. Grupo abaixo dela aparece com ⚠ e não deve mudar a campanha sozinho.\n")
    if avisos:
        L.append("### Avisos\n")
        L += [f"- {a}" for a in avisos]
        L.append("")

    # por pergunta
    cont = defaultdict(lambda: [0, 0])
    for p in resp:
        for q, a in p["respostas"].items():
            c = cont[chave_resposta(q, a)]
            c[0] += 1
            c[1] += p["comprou"]
    separacao = []
    L.append("## Conversão por resposta\n")
    for qn, q in nomes_q.items():
        linhas = [(k, n, v) for k, (n, v) in cont.items() if k.startswith(qn + "||")]
        if not linhas:
            continue
        linhas.sort(key=lambda x: -(x[2] / x[1]))
        validas = [v / n for _, n, v in linhas if n >= regua]
        if len(validas) >= 2 and min(validas) > 0:
            separacao.append((max(validas) / min(validas), q))
        elif len(validas) >= 2:
            separacao.append((float("inf"), q))
        L.append(f"### {q}\n")
        L.append("| Resposta | Leads | Vendas | Conversão | Contra a média |")
        L.append("|---|---|---|---|---|")
        for k, n, v in linhas:
            aviso = " ⚠" if n < regua else ""
            L.append(f"| {nomes_a.get(k, k)}{aviso} | {num(n)} | {num(v)} | {pct(v / n)} | {vezes(v / n / media)} |")
        L.append("")
    separacao.sort(reverse=True)
    L.append("## Perguntas que mais separam quem compra\n")
    L.append("Diferença entre a resposta que mais converte e a que menos converte, só com respostas acima da régua.\n")
    L.append("| Pergunta | Diferença |")
    L.append("|---|---|")
    for x, q in separacao:
        L.append(f"| {q} | {'só uma resposta vendeu' if x == float('inf') else vezes(x)} |")
    sem = [q for q in nomes_q.values() if q not in {s[1] for s in separacao}]
    if sem:
        L.append("\nSem respostas suficientes acima da régua para comparar: " + "; ".join(sem) + ".")
    L.append("")

    # combinações
    combos = defaultdict(lambda: [0, 0])
    for p in resp:
        itens = sorted(p["respostas"].items())
        for i in range(len(itens)):
            for j in range(i + 1, len(itens)):
                k = (chave_resposta(*itens[i]), chave_resposta(*itens[j]))
                combos[k][0] += 1
                combos[k][1] += p["comprou"]
    acima = [(v / n, n, v, k) for k, (n, v) in combos.items() if n >= regua]
    promissoras = [(v / n, n, v, k) for k, (n, v) in combos.items() if regua / 4 <= n < regua and v / n >= 2 * media]
    acima.sort(reverse=True)
    promissoras.sort(reverse=True)

    def rotulo(k):
        return " + ".join(f"{nomes_q.get(x.split('||')[0], '')}: {nomes_a.get(x, x)}" for x in k)

    L.append("## Combinações de duas respostas\n")
    if acima:
        L.append("As que mais convertem (acima da régua):\n")
        L.append("| Combinação | Leads | Vendas | Conversão | Contra a média |")
        L.append("|---|---|---|---|---|")
        for c, n, v, k in acima[:10]:
            L.append(f"| {rotulo(k)} | {num(n)} | {num(v)} | {pct(c)} | {vezes(c / media)} |")
        L.append("\nAs que menos convertem (acima da régua):\n")
        L.append("| Combinação | Leads | Vendas | Conversão | Contra a média |")
        L.append("|---|---|---|---|---|")
        for c, n, v, k in sorted(acima)[:5]:
            L.append(f"| {rotulo(k)} | {num(n)} | {num(v)} | {pct(c)} | {vezes(c / media)} |")
    else:
        L.append("Nenhuma combinação de duas respostas passou da régua.")
    if promissoras:
        L.append("\nPromissoras, mas com pouca gente (abaixo da régua, não mudar a campanha por elas):\n")
        L.append("| Combinação | Leads | Vendas | Conversão |")
        L.append("|---|---|---|---|")
        for c, n, v, k in promissoras[:5]:
            L.append(f"| {rotulo(k)} ⚠ | {num(n)} | {num(v)} | {pct(c)} |")
    L.append("")

    # perfis
    L.append(f"## Os {n_perfis} perfis\n")
    L.append("Critério: cada resposta ganha um peso pelo quanto converte acima ou abaixo da média (puxado para a média quando "
             "tem pouca gente). A nota do lead é a soma dos pesos das respostas dele. Os leads são ordenados pela nota e "
             f"divididos em {n_perfis} grupos do mesmo tamanho, do que mais converte (Perfil A) ao que menos converte.\n")
    L.append("| Perfil | Leads | Vendas | Conversão | Faixa provável | De onde vem a faixa |")
    L.append("|---|---|---|---|---|---|")
    for l in letras:
        t = taxas[l]
        L.append(f"| {l} | {num(t['leads'])}{' ⚠' if t['leads'] < regua else ''} | {num(t['vendas'])} | {pct(t['conv'])} | "
                 f"{pct(t['min'])} a {pct(t['max'])} | {t['fonte']} |")
    if taxas[letras[-1]]["conv"] > 0:
        L.append(f"\nDiferença entre o Perfil A e o Perfil {letras[-1]}: {vezes(taxas['A']['conv'] / taxas[letras[-1]]['conv'])}.")
    L.append("")
    if fora:
        L.append("### O padrão se repete em cada campanha?\n")
        L.append("Cada campanha foi classificada só com os pesos das outras (assim a campanha não confirma a si mesma).\n")
        L.append("| Campanha | " + " | ".join(f"Perfil {l}" for l in letras) + " | Ordem mantida |")
        L.append("|---|" + "---|" * (n_perfis + 1))
        mantida = 0
        for c, cont_c in fora.items():
            convs = [cont_c[l][1] / cont_c[l][0] if cont_c[l][0] else 0 for l in letras]
            ok = all(convs[i] >= convs[i + 1] for i in range(len(convs) - 1))
            a_maior = convs[0] > convs[-1]
            mantida += ok
            L.append(f"| {c} | " + " | ".join(f"{pct(x)} ({num(cont_c[l][0])})" for x, l in zip(convs, letras))
                     + f" | {'sim' if ok else ('só A acima do último' if a_maior else 'não')} |")
        L.append(f"\nOrdem completa mantida em {mantida} de {len(fora)} campanhas.\n")

    # o que caracteriza cada perfil
    L.append("### O que caracteriza cada perfil\n")
    L.append("Respostas mais comuns no perfil do que na base inteira (só as que aparecem em pelo menos 25% do perfil e pelo menos 1,2x mais que na base).\n")
    total_resp = Counter()
    for p in resp:
        for q, a in p["respostas"].items():
            total_resp[chave_resposta(q, a)] += 1
    for l in letras:
        grupo = [p for p in resp if p["perfil"] == l]
        c = Counter(chave_resposta(q, a) for p in grupo for q, a in p["respostas"].items())
        destaques = []
        for k, n in c.items():
            dentro, fora_base = n / len(grupo), total_resp[k] / n_resp
            if dentro >= 0.25 and fora_base > 0 and dentro / fora_base >= 1.2:
                destaques.append((dentro / fora_base, dentro, fora_base, k))
        destaques.sort(reverse=True)
        L.append(f"**Perfil {l}**\n")
        if not destaques:
            L.append("- Nenhuma resposta se destaca neste perfil.")
        for razao, dentro, fora_base, k in destaques[:5]:
            L.append(f"- {nomes_q.get(k.split('||')[0], '')}: {nomes_a.get(k, k)}. {pct(dentro)} no perfil, {pct(fora_base)} na base ({vezes(razao)}).")
        L.append("")

    # criativos
    por_criativo = defaultdict(lambda: {"leads": 0, "resp": 0, "vendas": 0, **{l: 0 for l in letras}})
    for p in todas:
        if not p["criativo"] or not (p["lead"] or p["respondeu"]):
            continue
        c = por_criativo[p["criativo"]]
        c["leads"] += 1
        c["vendas"] += p["comprou"]
        if p["respondeu"]:
            c["resp"] += 1
            c[p["perfil"]] += 1
    minimo = max(30, regua // 10)
    lista_criativos = [(k, c) for k, c in por_criativo.items() if c["resp"] >= minimo]
    L.append("## Criativos que trazem cada perfil\n")
    if lista_criativos:
        lista_criativos.sort(key=lambda x: -(x[1]["A"] / x[1]["resp"]))
        L.append(f"Só criativos com pelo menos {minimo} leads que responderam. Identificação pela UTM (utm_content, utm_campaign ou sck).\n")
        L.append("| Criativo | Leads | Conversão | " + " | ".join(f"% Perfil {l}" for l in letras) + " |")
        L.append("|---|---|---|" + "---|" * n_perfis)
        for k, c in lista_criativos[:15]:
            L.append(f"| {k} | {num(c['leads'])} | {pct(c['vendas'] / c['leads'])} | "
                     + " | ".join(pct(c[l] / c["resp"]) for l in letras) + " |")
        L.append(f"\nNa base inteira, cada perfil é cerca de {pct(1 / n_perfis)} dos leads que responderam.")
    else:
        L.append("Sem UTM nos leads (ou criativos com poucos leads): não dá para ligar perfil a criativo. "
                 "Na próxima captação, use UTM em todo link de anúncio e página.")
    L.append("")

    destino = base / f"numeros-{hoje}.md"
    destino.write_text("\n".join(L), encoding="utf-8")

    # modelo para a previsão
    modelo = {"gerado_em": hoje, "regua": regua, "perfis": letras, "media": media, "pesos": w, "cortes": cts,
              "taxas": taxas, "conv_nao_respondeu": conv_nao_resp, "ticket_medio": ticket,
              "perguntas": list(nomes_q.values()), "campanhas": [i["nome"] for i, _ in campanhas],
              "vendas_entre_respondentes": v_resp, "respondentes": n_resp}
    (base / "modelo-perfis.json").write_text(json.dumps(modelo, ensure_ascii=False, indent=1), encoding="utf-8")

    # listas de público (dado pessoal só em arquivo)
    pasta_listas = base / "listas"
    pasta_listas.mkdir(exist_ok=True)
    for l in letras:
        vistos = set()
        with open(pasta_listas / f"publico-perfil-{l.lower()}.csv", "w", encoding="utf-8-sig", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["email", "telefone"])
            for p in resp:
                if p["perfil"] == l and (p["email"] or p["telefone"]):
                    chave = p["email"] or p["telefone"]
                    if chave not in vistos:
                        vistos.add(chave)
                        wr.writerow([p["email"], p["telefone"]])

    print(f"Campanhas: {len(campanhas)} | leads que responderam: {num(n_resp)} | vendas entre eles: {num(v_resp)}")
    print(f"Média: {pct(media)} | régua: {num(regua)} leads | perfis: {n_perfis}")
    for l in letras:
        t = taxas[l]
        print(f"Perfil {l}: {num(t['leads'])} leads, conversão {pct(t['conv'])} (faixa {pct(t['min'])} a {pct(t['max'])}, {t['fonte']})")
    for a in avisos:
        print("AVISO: " + a)
    print(f"Números: {destino.resolve()}")
    print(f"Modelo: {(base / 'modelo-perfis.json').resolve()}")
    print(f"Listas de público: {pasta_listas.resolve()}")
    return 0


def cmd_prever(args):
    base = Path(args.pasta)
    arq_modelo = base / "modelo-perfis.json"
    if not arq_modelo.exists():
        raise SystemExit("ERRO_MODELO: rode a análise antes (falta o modelo-perfis.json).")
    modelo = json.loads(arq_modelo.read_text(encoding="utf-8"))
    pasta = base / "captacao-atual"
    if not pasta.exists():
        raise SystemExit(f"ERRO_PASTA: não achei a pasta {pasta}.")
    pessoas, info = carregar_campanha(pasta, args, com_vendas=False)
    nomes_modelo = {simples(q) for q in modelo["perguntas"]}
    em_comum = [q for q in info["perguntas"] if simples(q) in nomes_modelo]
    w, cts, letras, taxas = modelo["pesos"], modelo["cortes"], modelo["perfis"], modelo["taxas"]

    resp = [p for p in pessoas if p["respondeu"]]
    nao_resp = [p for p in pessoas if p["lead"] and not p["respondeu"]]
    respostas_novas = 0
    respostas_total = 0
    for p in resp:
        for q, a in p["respostas"].items():
            respostas_total += 1
            if chave_resposta(q, a) not in w:
                respostas_novas += 1
        p["perfil"] = perfil_da_nota(nota(p, w), cts)
    cont = Counter(p["perfil"] for p in resp)

    fator = 1.0
    leads_hoje = len(resp) + len(nao_resp)
    if args.leads_esperados and leads_hoje:
        fator = max(1.0, args.leads_esperados / leads_hoje)
    preco = args.preco or modelo.get("ticket_medio")

    linhas, esp, baixo, alto = [], 0.0, 0.0, 0.0
    for l in letras:
        n = cont.get(l, 0) * fator
        t = taxas[l]
        e, lo, hi = n * t["conv"], n * t["min"], n * t["max"]
        esp, baixo, alto = esp + e, baixo + lo, alto + hi
        linhas.append((f"Perfil {l}", n, t["conv"], e, lo, hi))
    cnr = modelo.get("conv_nao_respondeu")
    if nao_resp and cnr is not None:
        n = len(nao_resp) * fator
        esp, baixo, alto = esp + n * cnr, baixo + n * cnr * 0.7, alto + n * cnr * 1.3
        linhas.append(("Não respondeu", n, cnr, n * cnr, n * cnr * 0.7, n * cnr * 1.3))
    baixo = max(0.0, baixo - Z90 * math.sqrt(max(baixo, 0)))
    alto = alto + Z90 * math.sqrt(max(alto, 0))

    hoje = date.today().isoformat()
    L = [f"# Previsão do próximo carrinho ({hoje})\n",
         "Arquivo gerado pelo script, sem nenhum dado pessoal.\n",
         f"Modelo usado: análise de {modelo['gerado_em']} ({', '.join(modelo['campanhas'])}).",
         f"Leads na captação atual: {num(leads_hoje)} ({num(len(resp))} responderam a pesquisa)."]
    if fator > 1:
        L.append(f"Projeção para {num(args.leads_esperados)} leads no fim da captação (cerca de {vezes(fator)} os leads de hoje), com a mesma mistura de perfis.")
    L.append("\n## A conta\n")
    L.append("| Grupo | Leads | Conversão das campanhas passadas | Vendas esperadas | Cenário baixo | Cenário alto |")
    L.append("|---|---|---|---|---|---|")
    for nome, n, c, e, lo, hi in linhas:
        L.append(f"| {nome} | {num(n)} | {pct(c)} | {e:.0f} | {lo:.0f} | {hi:.0f} |")
    L.append(f"| **Total** | {num(sum(x[1] for x in linhas))} | | **{esp:.0f}** | **{baixo:.0f}** | **{alto:.0f}** |")
    if preco:
        L.append(f"\nPreço usado: {reais(preco)}{' (valor médio das vendas passadas)' if not args.preco else ''}.")
        L.append(f"Faturamento esperado: **{reais(esp * preco)}**, numa faixa de {reais(baixo * preco)} a {reais(alto * preco)}.")
    L.append("\nComo a faixa é feita: a conversão mais baixa e a mais alta que cada perfil teve nas campanhas passadas, "
             "mais a variação natural de números pequenos (90% de confiança). Quem não respondeu a pesquisa entra com "
             "a conversão histórica dele, 30% para baixo ou para cima.\n")
    L.append("## Avisos\n")
    if len(em_comum) < len(modelo["perguntas"]):
        L.append(f"- A pesquisa atual tem {len(em_comum)} das {len(modelo['perguntas'])} perguntas do modelo. Pergunta que mudou de texto não entra no cálculo.")
    if respostas_total and respostas_novas / respostas_total > 0.2:
        L.append(f"- {pct(respostas_novas / respostas_total)} das respostas de hoje não existiam nas campanhas passadas (opção nova ou texto diferente). A previsão fica mais fraca.")
    if fator > 1:
        L.append("- A projeção supõe que os leads que ainda vão entrar terão a mesma mistura de perfis de hoje.")
    L.append("- A previsão vale para a mesma oferta, preço e forma de vender das campanhas passadas. Mudou a oferta, mudou a conta.")
    L.append("- É uma estimativa para decidir, não uma promessa de resultado.")
    L.append("")

    por_criativo = defaultdict(lambda: Counter())
    for p in resp:
        if p["criativo"]:
            por_criativo[p["criativo"]][p["perfil"]] += 1
    lista = [(k, c) for k, c in por_criativo.items() if sum(c.values()) >= 30]
    if lista:
        lista.sort(key=lambda x: -(x[1]["A"] / sum(x[1].values())))
        L.append("## Criativos da captação atual por perfil\n")
        L.append("Para decidir durante a captação: quais criativos trazem mais Perfil A.\n")
        L.append("| Criativo | Responderam | " + " | ".join(f"% Perfil {l}" for l in letras) + " |")
        L.append("|---|---|" + "---|" * len(letras))
        for k, c in lista[:15]:
            tot = sum(c.values())
            L.append(f"| {k} | {num(tot)} | " + " | ".join(pct(c[l] / tot) for l in letras) + " |")
        L.append("")
    destino = base / f"previsao-{hoje}.md"
    destino.write_text("\n".join(L), encoding="utf-8")

    pasta_listas = base / "listas"
    pasta_listas.mkdir(exist_ok=True)
    with open(pasta_listas / "perfis-captacao-atual.csv", "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["email", "telefone", "perfil"])
        for p in resp:
            wr.writerow([p["email"], p["telefone"], p["perfil"]])

    print(f"Leads hoje: {num(leads_hoje)} | responderam: {num(len(resp))} | " +
          " | ".join(f"Perfil {l}: {num(cont.get(l, 0))}" for l in letras))
    print(f"Vendas esperadas: {esp:.0f} (faixa {baixo:.0f} a {alto:.0f})")
    if preco:
        print(f"Faturamento esperado: {reais(esp * preco)} (faixa {reais(baixo * preco)} a {reais(alto * preco)})")
    print(f"Previsão: {destino.resolve()}")
    print(f"Lista com o perfil de cada lead: {(pasta_listas / 'perfis-captacao-atual.csv').resolve()}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Análise de MQL: pesquisa x leads x vendas.")
    sub = ap.add_subparsers(dest="comando", required=True)

    def comuns(p):
        p.add_argument("--pasta", required=True, help="Pasta mql/ do produto")
        p.add_argument("--produto", help="Só conta as vendas deste produto (parte do nome)")
        p.add_argument("--ignorar", action="append", help="Pergunta que não entra na análise (texto do cabeçalho)")
        p.add_argument("--pergunta", action="append", help="Força uma coluna a entrar como pergunta")
        p.add_argument("--coluna", action="append", type=lambda s: tuple(s.split("=", 1)),
                       help='Indica a coluna de um papel, ex.: email="Email do Comprador"')

    comuns(sub.add_parser("inspecionar"))
    a = sub.add_parser("analisar")
    comuns(a)
    a.add_argument("--regua", type=int, help="Leads mínimos por grupo (padrão: 1.000, ou 10%% dos que responderam em bases menores)")
    a.add_argument("--perfis", type=int, choices=(3, 4), help="Quantos perfis (padrão 4)")
    p = sub.add_parser("prever")
    comuns(p)
    p.add_argument("--preco", type=float, help="Preço do próximo carrinho")
    p.add_argument("--leads-esperados", type=int, help="Quantos leads você espera no fim da captação")
    args = ap.parse_args()
    return {"inspecionar": cmd_inspecionar, "analisar": cmd_analisar, "prever": cmd_prever}[args.comando](args)


if __name__ == "__main__":
    sys.exit(main())
