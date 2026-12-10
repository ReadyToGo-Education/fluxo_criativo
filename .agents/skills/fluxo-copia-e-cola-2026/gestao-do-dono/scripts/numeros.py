# -*- coding: utf-8 -*-
"""Contas da gestão do dono, feitas no computador do aluno.

Lê planilhas (.csv, .xlsx), extratos (.ofx) e a saída do coletor de vendas do checkout
(vendas.json) e devolve só totais, contagens e percentuais. Nome, e-mail, CPF e telefone
nunca saem no terminal: colunas com dado pessoal aparecem como "dado pessoal, não exibido"
e servem só para contar clientes (com o valor embaralhado em memória).

Uso:
  python numeros.py perfil ARQUIVO [--aba NOME] [--pular N]
  python numeros.py somar ARQUIVO --valor COL [--por COL ...] [--data COL] [--de AAAA-MM-DD] [--ate AAAA-MM-DD]
                     [--mensal] [--filtro COL=TEXTO ...] [--so-percentual]
  python numeros.py linhas ARQUIVO [--filtro COL=TEXTO ...] [--data COL --de --ate] [--valor COL --acima N] [--limite N]
  python numeros.py clientes ARQUIVO --id COL --data COL [--valor COL] [--filtro COL=TEXTO ...]
  python numeros.py safras ARQUIVO --id COL --data COL [--situacao COL] [--pagas COL --total-parcelas COL]
                     [--contratado COL --recebido COL]
  python numeros.py vendas VENDAS_JSON [--de AAAA-MM-DD] [--ate AAAA-MM-DD] [--so-percentual]
  python numeros.py caixa PREMISSAS_JSON
  python numeros.py alavancas PREMISSAS_JSON

Os formatos de premissas do caixa e das alavancas estão em
.claude/skills/fluxo-copia-e-cola-2026/gestao-do-dono/contas.md.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

for _saida in (sys.stdout, sys.stderr):
    if hasattr(_saida, "reconfigure"):
        _saida.reconfigure(encoding="utf-8")

PESSOAL = re.compile(r"(nome|name|e-?mail|cpf|cnpj|document|telefone|phone|celular|whats|comprador|cliente|buyer|customer|endere|address|cep)", re.I)
LIVRE = re.compile(r"(descri|hist[oó]rico|memo|observ|detalhe|complemento|favorecido|benefici)", re.I)  # pode trazer nome de pessoa
ATIVA = {"ativo", "ativa", "active", "aprovado", "aprovada", "approved", "complete", "completo", "completa", "pago", "paga", "paid", "em dia"}
FORMATOS_DATA = ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S",
                 "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y", "%Y%m%d%H%M%S", "%Y%m%d")


# ---------- leitura ----------

def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t)) if unicodedata.category(c) != "Mn").lower().strip()


def ler_ofx(texto):
    linhas = []
    for bloco in re.findall(r"<STMTTRN>(.*?)(?:</STMTTRN>|(?=<STMTTRN>)|</BANKTRANLIST>)", texto, re.S | re.I):
        def campo(nome):
            m = re.search(rf"<{nome}>([^<\r\n]*)", bloco, re.I)
            return m.group(1).strip() if m else ""
        linhas.append({"data": campo("DTPOSTED")[:8], "valor": campo("TRNAMT"), "tipo": campo("TRNTYPE"),
                       "descricao": campo("MEMO") or campo("NAME")})
    return linhas


def ler(arquivo, aba=None, pular=0):
    p = Path(arquivo)
    if not p.exists():
        raise SystemExit(f"ERRO_ARQUIVO: não encontrei {p}.")
    ext = p.suffix.lower()
    if ext == ".ofx":
        bruto = p.read_bytes()
        texto = bruto.decode("utf-8", "ignore") if b"UTF-8" in bruto[:400].upper() else bruto.decode("latin-1")
        return ler_ofx(texto)
    if ext in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError:
            raise SystemExit("ERRO_XLSX: para ler .xlsx falta o pacote openpyxl. Salve a planilha como .csv e rode de novo.")
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        ws = wb[aba] if aba else wb.worksheets[0]
        rows = [["" if v is None else v for v in r] for r in ws.iter_rows(values_only=True)][pular:]
    elif ext in (".csv", ".txt", ".tsv"):
        bruto = p.read_bytes()
        for cod in ("utf-8-sig", "latin-1"):
            try:
                texto = bruto.decode(cod)
                break
            except UnicodeDecodeError:
                continue
        amostra = "\n".join(texto.splitlines()[pular:pular + 20])
        try:
            sep = csv.Sniffer().sniff(amostra, delimiters=";,\t|").delimiter
        except csv.Error:
            sep = ";" if amostra.count(";") >= amostra.count(",") else ","
        rows = list(csv.reader(io.StringIO(texto), delimiter=sep))[pular:]
    else:
        raise SystemExit(f"ERRO_FORMATO: não sei ler arquivos {ext}. Use .csv, .xlsx ou .ofx.")
    rows = [r for r in rows if any(str(c).strip() for c in r)]
    if not rows:
        return []
    cab = [str(c).strip() or f"coluna_{i + 1}" for i, c in enumerate(rows[0])]
    return [dict(zip(cab, list(r) + [""] * (len(cab) - len(r)))) for r in rows[1:]]


def coluna(linhas, nome):
    if not linhas or not nome:
        return None
    cols = list(linhas[0].keys())
    alvo = sem_acento(nome)
    for c in cols:
        if sem_acento(c) == alvo:
            return c
    achadas = [c for c in cols if alvo in sem_acento(c)]
    if len(achadas) == 1:
        return achadas[0]
    raise SystemExit(f"ERRO_COLUNA: a coluna '{nome}' não foi encontrada ou é ambígua. Colunas: {', '.join(cols)}")


def numero(v):
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).strip().replace("R$", "").replace(" ", "").replace(" ", "")
    if not t:
        return None
    neg = t.startswith("(") and t.endswith(")")
    t = t.strip("()")
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        n = float(t)
    except ValueError:
        return None
    return -n if neg else n


def data(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    t = str(v).strip()
    if not t:
        return None
    t = re.sub(r"\[.*\]$", "", t).replace("Z", "")
    t = re.sub(r"\.\d+$", "", t)
    for f in FORMATOS_DATA:
        try:
            return datetime.strptime(t, f).date()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(t).date()
    except ValueError:
        return None


def moeda(v):
    s = f"{abs(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"-R$ {s}" if v < 0 else f"R$ {s}"


def pct(a, b):
    return f"{(100 * a / b):.1f}%".replace(".", ",") if b else "sem base"


def filtrar(linhas, filtros, col_data=None, de=None, ate=None):
    regras = []
    for f in filtros or []:
        if "=" not in f:
            raise SystemExit(f"ERRO_FILTRO: use COLUNA=TEXTO (recebi '{f}').")
        c, t = f.split("=", 1)
        regras.append((coluna(linhas, c), sem_acento(t)))
    d0 = data(de) if de else None
    d1 = data(ate) if ate else None
    saida, sem_data = [], 0
    for l in linhas:
        if any(t not in sem_acento(l.get(c, "")) for c, t in regras):
            continue
        if col_data and (d0 or d1):
            d = data(l.get(col_data))
            if not d:
                sem_data += 1
                continue
            if (d0 and d < d0) or (d1 and d > d1):
                continue
        saida.append(l)
    if sem_data:
        print(f"AVISO: {sem_data} linhas sem data legível ficaram fora do período.")
    return saida


def tabela(cab, linhas):
    larg = [max(len(str(x)) for x in [h] + [l[i] for l in linhas]) for i, h in enumerate(cab)]
    print(" | ".join(str(h).ljust(larg[i]) for i, h in enumerate(cab)))
    print("-|-".join("-" * w for w in larg))
    for l in linhas:
        print(" | ".join(str(x).ljust(larg[i]) for i, x in enumerate(l)))


# ---------- comandos ----------

def cmd_perfil(a):
    linhas = ler(a.arquivo, a.aba, a.pular)
    print(f"ARQUIVO: {Path(a.arquivo).name}, {len(linhas)} linhas")
    if not linhas:
        return
    for c in linhas[0].keys():
        vals = [l[c] for l in linhas if str(l[c]).strip()]
        pessoal = bool(PESSOAL.search(c)) or any("@" in str(v) for v in vals[:50])
        nums = [numero(v) for v in vals]
        nums_ok = [n for n in nums if n is not None]
        datas = [data(v) for v in vals[:200]]
        if pessoal:
            print(f"- {c}: dado pessoal, não exibido ({len(set(map(str, vals)))} valores distintos)")
        elif LIVRE.search(c):
            print(f"- {c}: texto livre, pode trazer nome de pessoa, não exibido ({len(set(map(str, vals)))} valores distintos)")
        elif vals and len([d for d in datas if d]) >= 0.8 * len(datas):
            todas = [d for d in (data(v) for v in vals) if d]
            print(f"- {c}: data, de {min(todas):%d/%m/%Y} a {max(todas):%d/%m/%Y}")
        elif vals and len(nums_ok) >= 0.8 * len(vals):
            print(f"- {c}: número, soma {moeda(sum(nums_ok)).replace('R$ ', '')}, {len(nums_ok)} preenchidos")
        else:
            dist = defaultdict(int)
            for v in vals:
                dist[str(v).strip()] += 1
            if 0 < len(dist) <= 40:
                itens = ", ".join(f"{k} ({n})" for k, n in sorted(dist.items(), key=lambda x: -x[1]))
                print(f"- {c}: texto com {len(dist)} valores: {itens}")
            else:
                print(f"- {c}: texto livre, {len(dist)} valores distintos (não exibidos)")


def cmd_somar(a):
    linhas = ler(a.arquivo, a.aba, a.pular)
    cv = coluna(linhas, a.valor)
    cd = coluna(linhas, a.data) if a.data else None
    if a.mensal and not cd:
        raise SystemExit("ERRO: --mensal precisa de --data.")
    linhas = filtrar(linhas, a.filtro, cd, a.de, a.ate)
    cps = [coluna(linhas, p) for p in a.por or []] if linhas else []
    for c in cps:
        if PESSOAL.search(c):
            raise SystemExit(f"ERRO_PESSOAL: a coluna '{c}' tem dado pessoal e não pode ser usada para agrupar.")
    grupos, ign = defaultdict(lambda: [0.0, 0]), 0
    for l in linhas:
        n = numero(l.get(cv))
        if n is None:
            ign += 1
            continue
        chave = []
        if a.mensal:
            d = data(l.get(cd))
            chave.append(f"{d:%Y-%m}" if d else "sem data")
        chave += [str(l.get(c, "")).strip() or "(vazio)" for c in cps]
        g = grupos[tuple(chave) or ("total",)]
        g[0] += n
        g[1] += 1
    total = sum(g[0] for g in grupos.values())
    entra = sum(g[0] for g in grupos.values() if g[0] > 0)
    sai = sum(g[0] for g in grupos.values() if g[0] < 0)
    # Percentual sobre o total do mesmo sinal: entradas sobre as entradas, saídas sobre as saídas.
    cab = (["mês"] if a.mensal else []) + (list(cps) or ([] if a.mensal else ["grupo"])) + ["linhas", "% do total do mesmo sinal"] + ([] if a.so_percentual else ["soma"])
    corpo = []
    for k, (s, n) in sorted(grupos.items(), key=lambda x: (x[0][0] if a.mensal else "", x[1][0] < 0, -abs(x[1][0]))):
        corpo.append(list(k) + [n, pct(s, entra if s >= 0 else sai)] + ([] if a.so_percentual else [moeda(s)]))
    tabela(cab, corpo)
    resumo = f"TOTAL: {sum(g[1] for g in grupos.values())} linhas"
    if not a.so_percentual:
        resumo += f", entradas {moeda(entra)}, saídas {moeda(sai)}, saldo {moeda(total)}"
    elif entra:
        resumo += f", saídas equivalem a {pct(-sai, entra)} das entradas"
    print(resumo)
    if ign:
        print(f"AVISO: {ign} linhas sem valor numérico em '{cv}' ficaram fora da soma.")


def mascarar(t):
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[e-mail]", str(t))
    t = re.sub(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}", "[documento]", t)
    t = re.sub(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}", "[telefone]", t)
    return t[:60]


def cmd_linhas(a):
    """Poucas linhas de um grupo, para conferir lançamentos suspeitos. Nunca o arquivo inteiro."""
    linhas = ler(a.arquivo, a.aba, a.pular)
    cd = coluna(linhas, a.data) if a.data else None
    cv = coluna(linhas, a.valor) if a.valor else None
    sel = filtrar(linhas, a.filtro, cd, a.de, a.ate)
    if cv and a.acima is not None:
        sel = [l for l in sel if abs(numero(l.get(cv)) or 0) >= a.acima]
    if cv:
        sel.sort(key=lambda l: -abs(numero(l.get(cv)) or 0))
    limite = min(a.limite, 30)
    cols = [c for c in (linhas[0].keys() if linhas else []) if not PESSOAL.search(c)]
    tabela(cols, [[mascarar(l.get(c, "")) for c in cols] for l in sel[:limite]])
    print(f"MOSTRANDO: {min(len(sel), limite)} de {len(sel)} linhas do filtro (colunas de dado pessoal ficaram de fora).")


def embaralhar(v):
    return hashlib.sha256(sem_acento(v).encode("utf-8")).hexdigest()[:16]


def cmd_clientes(a):
    linhas = ler(a.arquivo, a.aba, a.pular)
    ci, cd = coluna(linhas, a.id), coluna(linhas, a.data)
    cv = coluna(linhas, a.valor) if a.valor else None
    linhas = filtrar(linhas, a.filtro)
    compras = defaultdict(list)
    for l in linhas:
        d = data(l.get(cd))
        if not str(l.get(ci, "")).strip() or not d:
            continue
        compras[embaralhar(l[ci])].append((d, numero(l.get(cv)) or 0.0 if cv else 0.0))
    total = len(compras)
    voltaram = [c for c in compras.values() if len({d for d, _ in c}) > 1]
    print(f"CLIENTES: {total} pessoas diferentes em {sum(len(c) for c in compras.values())} compras")
    print(f"RECOMPRA: {len(voltaram)} compraram mais de uma vez em datas diferentes ({pct(len(voltaram), total)})")
    if cv:
        gasto = [sum(v for _, v in c) for c in compras.values()]
        print(f"VALOR MÉDIO POR CLIENTE NO PERÍODO: {moeda(sum(gasto) / total) if total else 'sem base'}")
    safra = defaultdict(lambda: [0, 0])
    for c in compras.values():
        datas = sorted(d for d, _ in c)
        s = safra[f"{datas[0]:%Y-%m}"]
        s[0] += 1
        s[1] += 1 if datas[-1] > datas[0] else 0
    tabela(["mês da primeira compra", "clientes novos", "voltaram depois", "% que voltou"],
           [[k, v[0], v[1], pct(v[1], v[0])] for k, v in sorted(safra.items())])
    print("OBS: a última safra teve menos tempo para voltar; compare safras com a mesma idade.")


def cmd_safras(a):
    linhas = ler(a.arquivo, a.aba, a.pular)
    ci, cd = coluna(linhas, a.id), coluna(linhas, a.data)
    cs = coluna(linhas, a.situacao) if a.situacao else None
    cp = coluna(linhas, a.pagas) if a.pagas else None
    ct = coluna(linhas, a.total_parcelas) if a.total_parcelas else None
    cc = coluna(linhas, a.contratado) if a.contratado else None
    cr = coluna(linhas, a.recebido) if a.recebido else None
    vistos, s = set(), defaultdict(lambda: {"n": 0, "ativos": 0, "pagas": 0.0, "fim": 0, "com_parc": 0, "contr": 0.0, "receb": 0.0})
    for l in linhas:
        d = data(l.get(cd))
        chave = (embaralhar(l.get(ci, "")), str(d))
        if not d or chave in vistos:
            continue
        vistos.add(chave)
        g = s[f"{d:%Y-%m}"]
        g["n"] += 1
        if cs and sem_acento(l.get(cs, "")) in ATIVA:
            g["ativos"] += 1
        if cp and ct:
            pg, tt = numero(l.get(cp)), numero(l.get(ct))
            if pg is not None and tt:
                g["com_parc"] += 1
                g["pagas"] += pg
                g["fim"] += 1 if pg >= tt else 0
        if cc and cr:
            g["contr"] += numero(l.get(cc)) or 0.0
            g["receb"] += numero(l.get(cr)) or 0.0
    cab = ["safra (mês de entrada)", "entraram"]
    if cs:
        cab += ["seguem ativos", "% ativos"]
    if cp and ct:
        cab += ["média de parcelas pagas", "% chegou ao fim"]
    if cc and cr:
        cab += ["% recebido do contratado"]
    corpo = []
    tot_c = tot_r = 0.0
    for k, g in sorted(s.items()):
        linha = [k, g["n"]]
        if cs:
            linha += [g["ativos"], pct(g["ativos"], g["n"])]
        if cp and ct:
            linha += [f"{g['pagas'] / g['com_parc']:.1f}".replace(".", ",") if g["com_parc"] else "sem base", pct(g["fim"], g["com_parc"])]
        if cc and cr:
            linha += [pct(g["receb"], g["contr"])]
            tot_c += g["contr"]
            tot_r += g["receb"]
        corpo.append(linha)
    tabela(cab, corpo)
    if cc and cr:
        print(f"RECEBIDO SOBRE O CONTRATADO, TODAS AS SAFRAS: {pct(tot_r, tot_c)}")
    print("OBS: safras recentes ainda estão pagando; compare só safras que já tiveram tempo de terminar.")


def origem(rt):
    """Campanha e fonte a partir do rastreio: sck=fonte|campanha|meio|anuncio ou src antigo."""
    rt = (rt or "").strip()
    if not rt:
        return "sem rastreio", ""
    if "|" in rt or "%7c" in rt.lower():
        partes = re.split(r"\||%7[cC]", rt) + ["", ""]
        return partes[0] or "sem fonte", partes[1] or "(sem campanha)"
    m = re.match(r"^([a-z]+)[_-](.+)$", rt, re.I)
    return (m.group(1).lower(), f"anúncio {m.group(2)}") if m else (rt, "")


def cmd_vendas(a):
    bruto = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    pedidos = bruto.get("vendas") or []
    d0, d1 = (data(a.de) if a.de else None), (data(a.ate) if a.ate else None)
    sel = [p for p in pedidos if (not d0 or data(p["t"]) >= d0) and (not d1 or data(p["t"]) <= d1)]
    print(f"VENDAS DO CHECKOUT ({bruto.get('plataforma', '?')}), buscadas em {bruto.get('geradoEm', '?')}: {len(sel)} pedidos no período")
    print("OBS: só vendas aprovadas. Reembolsos e chargebacks não entram nesta conta.")
    if not sel:
        return
    mes = defaultdict(lambda: [0, 0.0, 0.0, 0, 0])
    camp = defaultdict(lambda: [0, 0.0])
    for p in sel:
        g = mes[p["t"][:7]]
        g[0] += 1
        g[1] += p.get("bru") or 0
        g[2] += p.get("liq") or 0
        g[3] += 1 if p.get("b") else 0
        g[4] += 1 if p.get("u") else 0
        fonte, campanha = origem(p.get("rt"))
        c = camp[(fonte, campanha)]
        c[0] += 1
        c[1] += p.get("liq") or 0
    tb = sum(g[1] for g in mes.values())
    tl = sum(g[2] for g in mes.values())
    if a.so_percentual:
        tabela(["mês", "pedidos", "% do bruto", "% com bump", "% com upsell"],
               [[k, g[0], pct(g[1], tb), pct(g[3], g[0]), pct(g[4], g[0])] for k, g in sorted(mes.items())])
    else:
        tabela(["mês", "pedidos", "bruto", "líquido", "% com bump", "% com upsell"],
               [[k, g[0], moeda(g[1]), moeda(g[2]), pct(g[3], g[0]), pct(g[4], g[0])] for k, g in sorted(mes.items())])
        print(f"TOTAL: bruto {moeda(tb)}, líquido {moeda(tl)} ({pct(tl, tb)} do bruto)")
    print()
    tabela(["fonte", "campanha", "pedidos", "% do líquido"] + ([] if a.so_percentual else ["líquido"]),
           [[f, c, v[0], pct(v[1], tl)] + ([] if a.so_percentual else [moeda(v[1])]) for (f, c), v in sorted(camp.items(), key=lambda x: -x[1][1])])


def semana_de(d, inicio):
    return (d - inicio).days // 7


def cmd_caixa(a):
    pr = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    inicio = data(pr["inicio"])
    n = int(pr.get("semanas") or 8)
    ent, sai = [0.0] * n, [0.0] * n

    def espalhar(item, alvo):
        v = float(item["valor"])
        rec = item.get("recorrente")
        if rec == "semanal":
            for i in range(n):
                alvo[i] += v
        elif rec == "mensal":
            dia = int(item.get("dia") or 1)
            d = date(inicio.year, inicio.month, 1)
            while semana_de(d, inicio) < n:
                try:
                    alvo_d = d.replace(day=dia)
                except ValueError:
                    alvo_d = (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
                if 0 <= semana_de(alvo_d, inicio) < n:
                    alvo[semana_de(alvo_d, inicio)] += v
                d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
        else:
            dd = data(item["data"])
            if dd and 0 <= semana_de(dd, inicio) < n:
                alvo[semana_de(dd, inicio)] += v

    for it in pr.get("entradas") or []:
        espalhar(it, ent)
    for it in pr.get("saidas") or []:
        espalhar(it, sai)
    saldo, corpo, primeira_neg, menor = float(pr["saldo_inicial"]), [], None, None
    for i in range(n):
        saldo += ent[i] - sai[i]
        ini = inicio + timedelta(days=7 * i)
        rot = f"{ini:%d/%m} a {ini + timedelta(days=6):%d/%m}"
        corpo.append([rot, moeda(ent[i]), moeda(sai[i]), moeda(saldo)])
        if saldo < 0 and primeira_neg is None:
            primeira_neg = rot
        menor = saldo if menor is None or saldo < menor else menor
    print(f"SALDO INICIAL: {moeda(float(pr['saldo_inicial']))} em {inicio:%d/%m/%Y}")
    tabela(["semana", "entra", "sai", "saldo no fim"], corpo)
    print(f"MENOR SALDO: {moeda(menor)}")
    print(f"PRIMEIRA SEMANA NEGATIVA: {primeira_neg}" if primeira_neg else "PRIMEIRA SEMANA NEGATIVA: nenhuma no período")


def resultado(p):
    vis = float(p["visitas"])
    vendas = vis * float(p["conversao_pct"]) / 100
    rec = vendas * float(p["ticket"])
    rec += vendas * float(p.get("bump_pct", 0)) / 100 * float(p.get("bump_valor", 0))
    rec += vendas * float(p.get("upsell_pct", 0)) / 100 * float(p.get("upsell_valor", 0))
    rec += vendas * float(p.get("recompra_pct", 0)) / 100 * float(p.get("recompra_valor", 0))
    custo = float(p.get("midia", 0)) + rec * float(p.get("custo_variavel_pct", 0)) / 100
    return vendas, rec, rec - custo


def cmd_alavancas(a):
    pr = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    base = pr["base"]
    v0, r0, l0 = resultado(base)
    print(f"HOJE: {v0:.0f} vendas, receita {moeda(r0)}, resultado depois da mídia e dos custos variáveis {moeda(l0)}")
    passo = float(pr.get("melhora_pct", 10))
    nomes = {"visitas": "visitas", "conversao_pct": "conversão", "ticket": "ticket", "bump_pct": "taxa de order bump",
             "upsell_pct": "taxa de upsell", "recompra_pct": "taxa de recompra"}
    corpo = []
    for k, nome in nomes.items():
        if not float(base.get(k, 0) or 0):
            continue
        p = dict(base)
        p[k] = float(base[k]) * (1 + passo / 100)
        if k == "visitas" and pr.get("midia_acompanha_visitas", True):
            p["midia"] = float(base.get("midia", 0)) * (1 + passo / 100)
        _, _, l1 = resultado(p)
        corpo.append([nome, moeda(l1 - l0), pct(l1 - l0, abs(l0)) if l0 else "sem base"])
    corpo.sort(key=lambda x: -numero(x[1].replace("R$", "")))
    print(f"\nSE CADA ALAVANCA MELHORAR {passo:.0f}% (uma de cada vez):")
    tabela(["alavanca", "muda o resultado em", "variação"], corpo)
    for c in pr.get("cenarios") or []:
        p = dict(base, **c.get("muda", {}))
        v1, r1, l1 = resultado(p)
        print(f"\nCENÁRIO {c.get('nome', '')}: {v1:.0f} vendas, receita {moeda(r1)}, resultado {moeda(l1)} ({moeda(l1 - l0)} em relação a hoje)")


def main():
    ap = argparse.ArgumentParser(description="Contas da gestão do dono, sem expor dado pessoal")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def base(nome, ajuda):
        s = sub.add_parser(nome, help=ajuda)
        s.add_argument("arquivo")
        s.add_argument("--aba")
        s.add_argument("--pular", type=int, default=0, help="linhas a pular antes do cabeçalho")
        return s

    base("perfil", "colunas, períodos e totais de um arquivo")
    s = base("somar", "soma por grupo e por mês")
    s.add_argument("--valor", required=True)
    s.add_argument("--por", action="append")
    s.add_argument("--data")
    s.add_argument("--de")
    s.add_argument("--ate")
    s.add_argument("--mensal", action="store_true")
    s.add_argument("--filtro", action="append")
    s.add_argument("--so-percentual", action="store_true")
    s = base("linhas", "até 30 linhas de um filtro, para conferir lançamentos")
    s.add_argument("--filtro", action="append")
    s.add_argument("--data")
    s.add_argument("--de")
    s.add_argument("--ate")
    s.add_argument("--valor")
    s.add_argument("--acima", type=float, help="só lançamentos com valor absoluto a partir deste")
    s.add_argument("--limite", type=int, default=20)
    s = base("clientes", "clientes, recompra e safra da primeira compra")
    s.add_argument("--id", required=True)
    s.add_argument("--data", required=True)
    s.add_argument("--valor")
    s.add_argument("--filtro", action="append")
    s = base("safras", "assinaturas e parcelamentos por mês de entrada")
    s.add_argument("--id", required=True)
    s.add_argument("--data", required=True)
    s.add_argument("--situacao")
    s.add_argument("--pagas")
    s.add_argument("--total-parcelas")
    s.add_argument("--contratado")
    s.add_argument("--recebido")
    s = sub.add_parser("vendas", help="resumo do vendas.json do coletor do checkout")
    s.add_argument("arquivo")
    s.add_argument("--de")
    s.add_argument("--ate")
    s.add_argument("--so-percentual", action="store_true")
    sub.add_parser("caixa", help="projeção de caixa semana a semana").add_argument("arquivo")
    sub.add_parser("alavancas", help="qual alavanca do funil mexe mais no resultado").add_argument("arquivo")
    a = ap.parse_args()
    {"perfil": cmd_perfil, "somar": cmd_somar, "linhas": cmd_linhas, "clientes": cmd_clientes, "safras": cmd_safras,
     "vendas": cmd_vendas, "caixa": cmd_caixa, "alavancas": cmd_alavancas}[a.cmd](a)


if __name__ == "__main__":
    main()
