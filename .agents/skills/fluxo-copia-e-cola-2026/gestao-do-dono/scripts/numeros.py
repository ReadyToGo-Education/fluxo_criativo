# -*- coding: utf-8 -*-
"""Contas da gestão do dono, feitas no computador do aluno.

Lê planilhas (.csv, .xlsx), extratos (.ofx) e a saída do coletor de vendas do checkout
(vendas.json) e devolve só totais, contagens e percentuais. Nome, e-mail, CPF e telefone
nunca saem no terminal: colunas com dado pessoal aparecem como "dado pessoal, não exibido"
e servem só para contar clientes (com o valor embaralhado em memória).

Uso:
  python numeros.py perfil ARQUIVO [--aba NOME] [--pular N]
  python numeros.py somar ARQUIVO --valor COL [--por COL ...] [--situacao COL] [--data COL] [--de AAAA-MM-DD]
                     [--ate AAAA-MM-DD] [--mensal] [--filtro FILTRO ...] [--so-percentual]
  python numeros.py linhas ARQUIVO [--filtro FILTRO ...] [--data COL --de --ate] [--valor COL --acima N] [--limite N]
  python numeros.py duplicados ARQUIVO --data COL --valor COL [--outro ARQUIVO2 --outro-data COL --outro-valor COL]
                     [--dias N] [--filtro FILTRO ...]
  python numeros.py clientes ARQUIVO --id COL --data COL [--valor COL] [--filtro FILTRO ...]
  python numeros.py safras ARQUIVO --id COL --data COL [--situacao COL] [--pagas COL --total-parcelas COL]
                     [--contratado COL --recebido COL]
  python numeros.py vendas VENDAS_JSON [--de AAAA-MM-DD] [--ate AAAA-MM-DD] [--so-percentual]
  python numeros.py caixa PREMISSAS_JSON
  python numeros.py alavancas PREMISSAS_JSON

FILTRO (pode repetir; todos precisam valer ao mesmo tempo):
  COL=texto          a coluna contém o texto (sem diferença de maiúscula e acento)
  COL=texto1|texto2  contém qualquer um dos textos ("ou")
  COL!=texto1|texto2 não contém nenhum dos textos (exclusão)
  Ex.: --filtro "Status=aprovad|complet"   --filtro "Status!=cancel|expirad"

--situacao COL agrupa as vendas pela tabela de situacao-das-vendas.md (venda paga, em risco,
devolvida, não concluída, em andamento) e mostra a receita bruta do fechamento.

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

# Coluna de pessoa: sempre dado pessoal.
PESSOA = re.compile(r"(comprador|cliente|afiliad|aluno|buyer|customer|affiliate|student|e-?mail|cpf|cnpj|document|telefone|"
                    r"phone|celular|whats|endere|address|\bcep\b|sobrenome|surname)", re.I)
# "Nome" ou "name" sozinho é de pessoa, salvo quando é nome de campanha, produto, oferta e afins.
NOME = re.compile(r"(nome|name)", re.I)
NOME_DE_COISA = re.compile(r"(campanha|campaign|conjunto|ad ?set|an[uú]ncio|\bads?\b|criativo|creative|produto|product|"
                           r"oferta|offer|plano|\bplan\b|categoria|category|conta de an|account|p[aá]gina|page|evento|event|"
                           r"checkout|cupom|coupon|lista|list)", re.I)


def eh_pessoal(col):
    c = str(col)
    if PESSOA.search(c):
        return True
    return bool(NOME.search(c)) and not NOME_DE_COISA.search(c)


LIVRE = re.compile(r"(descri|hist[oó]rico|memo|observ|detalhe|complemento|favorecido|benefici)", re.I)  # pode trazer nome de pessoa
ATIVA = {"ativo", "ativa", "active", "aprovado", "aprovada", "approved", "complete", "completo", "completa", "pago", "paga", "paid", "em dia"}
# Linhas de saldo do extrato do banco (não são lançamentos e não entram na soma).
SALDO = re.compile(r"^(s ?a ?l ?d ?o|sdo)\b", re.I)

# Situação das vendas: tabela de situacao-das-vendas.md. A ordem importa (o primeiro que casar vale).
SITUACOES = [
    ("em risco: reclamada", r"reclamad|dispute|protest|refund_requested|pending_refund|reembolso solicitado|solicitacao de reembolso"),
    ("devolvida: reembolsada", r"reembolsad|refunded|estornad"),
    ("devolvida: chargeback", r"charge ?back|chargedback|contestad"),
    ("em andamento (não é venda)", r"iniciad|started|aguardando|waiting|boleto gerado|billet|printed|em analise|under_anal|pending|processando"),
    ("não concluída (não é venda)", r"cancelad|cancelled|canceled|expirad|expired|atrasad|vencid|overdue|delayed|recusad|refused|no_funds|bloquead|blocked"),
    # Completa quer dizer só que a garantia acabou; o dinheiro é liberado pelo prazo do meio de pagamento.
    ("paga: completa (garantia encerrada)", r"complet"),
    ("paga: aprovada (na garantia) ou pago", r"aprovad|approved|\bpag[oa]\b|\bpaid\b"),
]
ENTRA_NA_BRUTA = ("paga:", "em risco:", "devolvida:")

FORMATOS_DATA = ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S",
                 "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y", "%Y%m%d%H%M%S", "%Y%m%d")


# ---------- leitura ----------

def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t)) if unicodedata.category(c) != "Mn").lower().strip()


def situacao(v):
    t = sem_acento(v)
    for nome, padrao in SITUACOES:
        if re.search(padrao, t):
            return nome
    return "status não reconhecido"


def irmao_de_extrato(p):
    """Avisa quando o mesmo extrato veio em .ofx e em .csv (somar os dois conta tudo duas vezes)."""
    outros = {".ofx": (".csv", ".xlsx", ".txt"), ".csv": (".ofx",), ".xlsx": (".ofx",), ".txt": (".ofx",)}.get(p.suffix.lower(), ())
    for ext in outros:
        q = p.with_suffix(ext)
        if q.exists():
            print(f"AVISO: existe também {q.name} na mesma pasta. Se for o mesmo extrato, use só um dos dois "
                  f"(de preferência o .ofx) para não contar os lançamentos duas vezes.")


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
    irmao_de_extrato(p)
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
        todas = texto.splitlines()
        # Amostra tirada do meio do arquivo: as primeiras linhas podem ser texto do banco antes da tabela.
        meio = max(pular, min(10, len(todas) // 3))
        amostra = "\n".join(todas[meio:meio + 30]) or "\n".join(todas[pular:pular + 20])
        sep = separador(amostra)
        rows = list(csv.reader(io.StringIO(texto), delimiter=sep))
        if not pular:
            n = linhas_antes_da_tabela(rows)
            if n:
                cab_real = sep.join(str(c).strip() for c in rows[n])
                raise SystemExit(f"ERRO_CABECALHO: as {n} primeiras linhas de {p.name} são texto do banco antes da tabela "
                                 f"(a tabela começa em: {cab_real[:80]}). Rode de novo com --pular {n}.")
        rows = rows[pular:]
    else:
        raise SystemExit(f"ERRO_FORMATO: não sei ler arquivos {ext}. Use .csv, .xlsx ou .ofx.")
    rows = [r for r in rows if any(str(c).strip() for c in r)]
    if not rows:
        return []
    cab = [str(c).strip() or f"coluna_{i + 1}" for i, c in enumerate(rows[0])]
    corpo = [r for r in rows[1:] if not linha_de_saldo(r)]
    if len(corpo) < len(rows) - 1:
        print(f"AVISO: descartei {len(rows) - 1 - len(corpo)} linhas de saldo do banco (SALDO ANTERIOR, SALDO DO DIA, "
              f"SALDO FINAL e parecidas). Elas não são lançamentos e não entram em nenhuma soma.")
    return [dict(zip(cab, list(r) + [""] * (len(cab) - len(r)))) for r in corpo]


def separador(amostra):
    """O separador que dá o mesmo número de colunas (mais de uma) no maior número de linhas."""
    melhor, nota = ";", (-1, 0)
    for sep in (";", "\t", "|", ","):
        cont = [len(r) for r in csv.reader(io.StringIO(amostra), delimiter=sep) if r]
        if not cont:
            continue
        moda = max(set(cont), key=cont.count)
        if moda < 2:
            continue
        n = (cont.count(moda), 0)
        if n > nota:
            melhor, nota = sep, n
    return melhor


def linha_de_saldo(r):
    """Linha de saldo do extrato: alguma célula de texto começa com "saldo" (ex.: SALDO DO DIA, S A L D O)."""
    for c in r:
        t = sem_acento(c)
        if t and numero(c) is None and data(c) is None and SALDO.match(t):
            return True
    return False


def linhas_antes_da_tabela(rows):
    """Quantas linhas de texto do banco vêm antes do cabeçalho da tabela (0 se a tabela já começa na primeira)."""
    contagem = [len(r) if any(str(c).strip() for c in r) else 0 for r in rows]
    corpo = [n for n in contagem[10:60] if n] or [n for n in contagem if n]
    if not corpo:
        return 0
    largura = max(set(corpo), key=corpo.count)
    if largura < 2:
        return 0
    for i, n in enumerate(contagem[:30]):
        if n >= largura:
            return i if i and all(m < largura for m in contagem[:i]) else 0
    return 0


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
            raise SystemExit(f"ERRO_FILTRO: use COLUNA=TEXTO, COLUNA=TEXTO1|TEXTO2 ou COLUNA!=TEXTO (recebi '{f}').")
        c, t = f.split("=", 1)
        nega = c.endswith("!")
        textos = [sem_acento(x) for x in t.split("|") if x.strip()]
        if not textos:
            raise SystemExit(f"ERRO_FILTRO: faltou o texto depois do '=' em '{f}'.")
        regras.append((coluna(linhas, c.rstrip("!")), textos, nega))
    if (de or ate) and not col_data:
        raise SystemExit("ERRO_PERIODO: --de e --ate precisam de --data COLUNA (a coluna de data do arquivo). Sem ela o período não seria aplicado.")
    d0 = data(de) if de else None
    d1 = data(ate) if ate else None
    saida, sem_data = [], 0
    for l in linhas:
        if any(any(t in sem_acento(l.get(c, "")) for t in ts) == nega for c, ts, nega in regras):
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
        pessoal = eh_pessoal(c) or any("@" in str(v) for v in vals[:50])
        nums = [numero(v) for v in vals]
        nums_ok = [n for n in nums if n is not None]
        datas = [data(v) for v in vals[:200]]
        vazios = len(linhas) - len(vals)
        rot = f"{c} ({vazios} linhas vazias)" if vazios else c
        if pessoal:
            print(f"- {rot}: dado pessoal, não exibido ({len(set(map(str, vals)))} valores distintos)")
        elif LIVRE.search(c):
            print(f"- {rot}: texto livre, pode trazer nome de pessoa, não exibido ({len(set(map(str, vals)))} valores distintos)")
        elif vals and len([d for d in datas if d]) >= 0.8 * len(datas):
            todas = [d for d in (data(v) for v in vals) if d]
            print(f"- {rot}: data, de {min(todas):%d/%m/%Y} a {max(todas):%d/%m/%Y}")
        elif vals and len(nums_ok) >= 0.8 * len(vals):
            print(f"- {rot}: número, soma {moeda(sum(nums_ok)).replace('R$ ', '')}, {len(nums_ok)} preenchidos")
        else:
            dist = defaultdict(int)
            for v in vals:
                dist[str(v).strip()] += 1
            if 0 < len(dist) <= 40:
                itens = ", ".join(f"{k} ({n})" for k, n in sorted(dist.items(), key=lambda x: -x[1]))
                print(f"- {rot}: texto com {len(dist)} valores: {itens}")
            else:
                print(f"- {rot}: texto livre, {len(dist)} valores distintos (não exibidos)")


def cmd_somar(a):
    linhas = ler(a.arquivo, a.aba, a.pular)
    cv = coluna(linhas, a.valor)
    cd = coluna(linhas, a.data) if a.data else None
    if a.mensal and not cd:
        raise SystemExit("ERRO: --mensal precisa de --data.")
    cs = coluna(linhas, a.situacao) if a.situacao else None
    linhas = filtrar(linhas, a.filtro, cd, a.de, a.ate)
    cps = [coluna(linhas, p) for p in a.por or []] if linhas else []
    for c in cps:
        if eh_pessoal(c):
            raise SystemExit(f"ERRO_PESSOAL: a coluna '{c}' tem dado pessoal e não pode ser usada para agrupar.")
    grupos, ign = defaultdict(lambda: [0.0, 0]), 0
    ent_l = sai_l = 0.0  # entradas e saídas lançamento a lançamento (não o saldo de cada grupo)
    for l in linhas:
        n = numero(l.get(cv))
        if n is None:
            ign += 1
            continue
        if n > 0:
            ent_l += n
        else:
            sai_l += n
        chave = []
        if a.mensal:
            d = data(l.get(cd))
            chave.append(f"{d:%Y-%m}" if d else "sem data")
        if cs:
            chave.append(situacao(l.get(cs, "")))
        chave += [str(l.get(c, "")).strip() or "(vazio)" for c in cps]
        g = grupos[tuple(chave) or ("total",)]
        g[0] += n
        g[1] += 1
    total = sum(g[0] for g in grupos.values())
    entra = sum(g[0] for g in grupos.values() if g[0] > 0)
    sai = sum(g[0] for g in grupos.values() if g[0] < 0)
    # Percentual sobre o total do mesmo sinal: entradas sobre as entradas, saídas sobre as saídas.
    cab = (["mês"] if a.mensal else []) + (["situação"] if cs else []) + (list(cps) or ([] if a.mensal or cs else ["grupo"])) + ["linhas", "% do total do mesmo sinal"] + ([] if a.so_percentual else ["soma"])
    corpo = []
    for k, (s, n) in sorted(grupos.items(), key=lambda x: (x[0][0] if a.mensal else "", x[1][0] < 0, -abs(x[1][0]))):
        corpo.append(list(k) + [n, pct(s, entra if s >= 0 else sai)] + ([] if a.so_percentual else [moeda(s)]))
    tabela(cab, corpo)
    resumo = f"TOTAL: {sum(g[1] for g in grupos.values())} linhas"
    if not a.so_percentual:
        resumo += f", entradas {moeda(ent_l)}, saídas {moeda(sai_l)}, saldo {moeda(total)}"
    elif ent_l:
        resumo += f", saídas equivalem a {pct(-sai_l, ent_l)} das entradas"
    print(resumo)
    if cs:
        resumo_situacao(linhas, cs, cv, a.so_percentual)
    if ign:
        print(f"AVISO: {ign} linhas sem valor numérico em '{cv}' ficaram fora da soma.")


def resumo_situacao(linhas, cs, cv, so_pct):
    """Linhas do fechamento pela tabela de situacao-das-vendas.md."""
    soma, nomes = defaultdict(float), defaultdict(set)
    for l in linhas:
        s = situacao(l.get(cs, ""))
        soma[s] += numero(l.get(cv)) or 0.0
        nomes[s].add(str(l.get(cs, "")).strip() or "(vazio)")
    bruta = sum(v for k, v in soma.items() if k.startswith(ENTRA_NA_BRUTA))
    devol = sum(v for k, v in soma.items() if k.startswith("devolvida:"))
    risco = soma.get("em risco: reclamada", 0.0)
    fora = sum(v for k, v in soma.items() if not k.startswith(ENTRA_NA_BRUTA))
    f = (lambda v: pct(v, bruta)) if so_pct else moeda
    print(f"\nPELA SITUAÇÃO DAS VENDAS (coluna '{cv}'):")
    print(f"- Entra na receita bruta (paga, reclamada, reembolsada e chargeback): {f(bruta)}")
    print(f"- (-) Reembolsos e chargebacks: {f(devol)}")
    print(f"- Vendas mantidas: {f(bruta - devol)}, das quais em risco (reclamada, pedido de reembolso aberto): {f(risco)}")
    print(f"- Fora da receita (não concluída e em andamento): {f(fora)}")
    for k in sorted(nomes):
        print(f"  {k}: {', '.join(sorted(nomes[k]))}")
    if "status não reconhecido" in soma:
        print("AVISO: há status que a tabela não conhece. Confira em situacao-das-vendas.md e pergunte ao aluno antes de somar.")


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
    cols = [c for c in (linhas[0].keys() if linhas else []) if not eh_pessoal(c)]
    tabela(cols, [[mascarar(l.get(c, "")) for c in cols] for l in sel[:limite]])
    print(f"MOSTRANDO: {min(len(sel), limite)} de {len(sel)} linhas do filtro (colunas de dado pessoal ficaram de fora).")


def cmd_duplicados(a):
    """Mesmo valor e mesma data dentro de um arquivo, ou o mesmo lançamento em dois arquivos (planilha e extrato)."""
    linhas = ler(a.arquivo, a.aba, a.pular)
    cd, cv = coluna(linhas, a.data), coluna(linhas, a.valor)
    linhas = filtrar(linhas, a.filtro)
    cols = [c for c in (linhas[0].keys() if linhas else []) if not eh_pessoal(c) and c not in (cd, cv)]

    def resumo(l, ccols):
        return mascarar(" / ".join(str(l.get(c, "")).strip() for c in ccols if str(l.get(c, "")).strip()))[:50]

    def chaves(ls, col_d, col_v):
        out = []
        for l in ls:
            d, v = data(l.get(col_d)), numero(l.get(col_v))
            if d and v:
                out.append((d, round(abs(v), 2), l))
        return out

    a_ = chaves(linhas, cd, cv)
    if not a.outro:
        grupos = defaultdict(list)
        for d, v, l in a_:
            grupos[(d, v)].append(l)
        rep = [(k, g) for k, g in grupos.items() if len(g) > 1]
        rep.sort(key=lambda x: (x[0][0], -x[0][1]))
        tabela(["data", "valor", "vezes", "lançamentos"],
               [[f"{d:%d/%m/%Y}", moeda(v), len(g), " | ".join(resumo(l, cols) for l in g)[:110]] for (d, v), g in rep[:30]])
        print(f"REPETIDOS: {len(rep)} grupos com mesma data e mesmo valor (mostrando até 30). "
              f"Repetido nem sempre é erro: duas cobranças iguais no mesmo dia podem ser legítimas. Confirme com o aluno.")
        return
    outras = ler(a.outro, None, a.outro_pular)
    od, ov = coluna(outras, a.outro_data), coluna(outras, a.outro_valor)
    ocols = [c for c in (outras[0].keys() if outras else []) if not eh_pessoal(c) and c not in (od, ov)]
    b_ = chaves(outras, od, ov)
    usados, pares = set(), []
    for d, v, l in sorted(a_, key=lambda x: x[0]):
        cand = [(abs((d2 - d).days), j) for j, (d2, v2, _) in enumerate(b_) if j not in usados and v2 == v and abs((d2 - d).days) <= a.dias]
        if cand:
            _, j = min(cand)
            usados.add(j)
            pares.append((d, v, l, b_[j]))
    tabela(["data", "valor", Path(a.arquivo).name[:30], "data no outro", Path(a.outro).name[:30]],
           [[f"{d:%d/%m/%Y}", moeda(v), resumo(l, cols), f"{d2:%d/%m/%Y}", resumo(l2, ocols)] for d, v, l, (d2, _, l2) in pares[:30]])
    soma = sum(v for _, v, _, _ in pares)
    print(f"NOS DOIS ARQUIVOS: {len(pares)} lançamentos com o mesmo valor e até {a.dias} dias de diferença, somando {moeda(soma)} "
          f"(mostrando até 30). Cada um conta uma vez só no fechamento: fica o do extrato.")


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
    print("OBS: só vendas pagas (Aprovada e Completa). Reembolsos, chargebacks e reclamações não entram nesta conta.")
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


def projetar(pr, inicio, n, com_prazo=True):
    """Entradas e saídas por semana. Venda com "data_venda" entra no dia em que a plataforma libera o dinheiro."""
    ent, sai = [0.0] * n, [0.0] * n
    padrao = int(pr.get("libera_em_dias", 30))
    fim = inicio + timedelta(days=7 * n - 1)
    fora = [0, 0.0]

    def no_dia(alvo, d, v):
        if d < inicio:
            fora[0] += 1
            fora[1] += v
        elif semana_de(d, inicio) < n:
            alvo[semana_de(d, inicio)] += v

    def espalhar(item, alvo):
        v = float(item.get("valor") or 0)
        rec = item.get("recorrente")
        if item.get("liquido_por_dia") is not None or item.get("liquido_por_semana") is not None:
            # Venda recorrente (perpétuo): espalhada dia a dia e deslocada pelo prazo de liberação.
            v_dia = (float(item["liquido_por_dia"]) if item.get("liquido_por_dia") is not None
                     else float(item["liquido_por_semana"]) / 7)
            d = data(item.get("de")) or inicio
            d1 = data(item.get("ate")) if item.get("ate") else fim
            dias = int(item.get("libera_em_dias", padrao))
            retido = v_dia * float(item.get("retencao_pct", 0)) / 100
            while d <= d1:
                if not com_prazo and d >= inicio:
                    no_dia(alvo, d, v_dia)
                else:
                    no_dia(alvo, d + timedelta(days=dias), v_dia - retido)
                    if retido and item.get("retencao_dias") is not None:
                        no_dia(alvo, d + timedelta(days=int(item["retencao_dias"])), retido)
                d += timedelta(days=1)
        elif rec == "diario":
            d = max(data(item.get("de")) or inicio, inicio)
            d1 = min(data(item.get("ate")) or fim, fim)
            while d <= d1:
                no_dia(alvo, d, v)
                d += timedelta(days=1)
        elif rec == "semanal":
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
        elif item.get("data_venda"):
            dv = data(item["data_venda"])
            if not dv:
                return
            if not com_prazo and dv >= inicio:
                # Comparação: a venda feita a partir de hoje entrando no dia da venda, como se não houvesse prazo.
                no_dia(alvo, dv, v)
                return
            dias = int(item.get("libera_em_dias", padrao))
            retido = v * float(item.get("retencao_pct", 0)) / 100
            no_dia(alvo, dv + timedelta(days=dias), v - retido)
            if retido and item.get("retencao_dias") is not None:
                no_dia(alvo, dv + timedelta(days=int(item["retencao_dias"])), retido)
        else:
            dd = data(item["data"])
            if dd:
                no_dia(alvo, dd, v)

    for it in pr.get("entradas") or []:
        espalhar(it, ent)
    for it in pr.get("saidas") or []:
        espalhar(it, sai)
    return ent, sai, fora


def rodar_caixa(pr, inicio, n, com_prazo=True):
    ent, sai, fora = projetar(pr, inicio, n, com_prazo)
    saldo, corpo, primeira_neg, menor, sem_menor = float(pr["saldo_inicial"]), [], None, None, None
    for i in range(n):
        saldo += ent[i] - sai[i]
        ini = inicio + timedelta(days=7 * i)
        rot = f"{ini:%d/%m} a {ini + timedelta(days=6):%d/%m}"
        corpo.append([rot, moeda(ent[i]), moeda(sai[i]), moeda(saldo)])
        if saldo < 0 and primeira_neg is None:
            primeira_neg = rot
        if menor is None or saldo < menor:
            menor, sem_menor = saldo, rot
    return corpo, menor, sem_menor, primeira_neg, fora


def recorrentes(pr):
    return [it for it in pr.get("entradas") or []
            if it.get("liquido_por_dia") is not None or it.get("liquido_por_semana") is not None]


def cmd_caixa(a):
    pr = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    inicio = data(pr["inicio"])
    if pr.get("ate"):
        n = max(1, -(-((data(pr["ate"]) - inicio).days + 1) // 7))
    else:
        n = int(pr.get("semanas") or 8)
    # A janela vai até o dinheiro da última venda pontual prevista (um pico, por exemplo) ser liberado.
    # Venda recorrente (liquido_por_dia ou liquido_por_semana) não estende a janela: ela nunca acaba.
    padrao = int(pr.get("libera_em_dias", 30))
    ultima = None
    for it in pr.get("entradas") or []:
        dv = data(it.get("data_venda")) if it.get("data_venda") else None
        if dv:
            lib = dv + timedelta(days=max(int(it.get("libera_em_dias", padrao)), int(it.get("retencao_dias") or 0)))
            ultima = lib if ultima is None or lib > ultima else ultima
    if ultima and semana_de(ultima, inicio) >= n:
        novo = semana_de(ultima, inicio) + 1
        print(f"AVISO: a janela ia até {inicio + timedelta(days=7 * n - 1):%d/%m/%Y}, mas há venda que só é liberada em "
              f"{ultima:%d/%m/%Y}. Estendi para {novo} semanas, até o dinheiro entrar de fato.")
        n = novo
    corpo, menor, sem_menor, primeira_neg, fora = rodar_caixa(pr, inicio, n)
    print(f"SALDO INICIAL: {moeda(float(pr['saldo_inicial']))} em {inicio:%d/%m/%Y} (a projeção começa no dia do saldo)")
    print(f"PRAZO DE LIBERAÇÃO PADRÃO: {padrao} dias corridos depois da venda")
    for it in recorrentes(pr):
        v_dia = (float(it["liquido_por_dia"]) if it.get("liquido_por_dia") is not None
                 else float(it["liquido_por_semana"]) / 7)
        de = data(it.get("de")) or inicio
        ate = f"{data(it['ate']):%d/%m/%Y}" if it.get("ate") else "o fim da janela"
        print(f"VENDA RECORRENTE: {it.get('descricao', 'sem descrição')}, {moeda(v_dia)} líquidos por dia de {de:%d/%m/%Y} "
              f"até {ate}, liberados {int(it.get('libera_em_dias', padrao))} dias depois de cada venda (não estende a janela)")
    tabela(["semana", "entra", "sai", "saldo no fim"], corpo)
    print(f"MENOR SALDO: {moeda(menor)} na semana {sem_menor}")
    print(f"PRIMEIRA SEMANA NEGATIVA: {primeira_neg}" if primeira_neg else "PRIMEIRA SEMANA NEGATIVA: nenhuma no período")
    if any(it.get("data_venda") for it in pr.get("entradas") or []) or recorrentes(pr):
        _, menor0, sem0, _, _ = rodar_caixa(pr, inicio, n, com_prazo=False)
        if round(menor0, 2) > round(menor, 2):
            print(f"EFEITO DO PRAZO: com o prazo de liberação, o menor saldo cai de {moeda(menor0)} para {moeda(menor)} "
                  f"na semana {sem_menor}.")
        elif round(menor0, 2) < round(menor, 2):
            print(f"EFEITO DO PRAZO: com o prazo de liberação, o menor saldo vai de {moeda(menor0)} para {moeda(menor)} "
                  f"na semana {sem_menor} (o aperto acontece antes da venda, não depois).")
        else:
            print(f"EFEITO DO PRAZO: o prazo de liberação não muda o menor saldo ({moeda(menor)}).")
    if fora[0]:
        print(f"AVISO: {fora[0]} lançamentos com data antes de {inicio:%d/%m/%Y} ({moeda(fora[1])}) ficaram fora: "
              f"o que já entrou ou saiu está no saldo informado.")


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


AJUDA_FILTRO = ('COL=texto (contém), COL=texto1|texto2 (contém qualquer um), COL!=texto1|texto2 (não contém nenhum). '
                'Ex.: "Status=aprovad|complet" ou "Status!=cancel"')


def main():
    ap = argparse.ArgumentParser(description="Contas da gestão do dono, sem expor dado pessoal", epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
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
    s.add_argument("--situacao", help="coluna de status: agrupa pela tabela de situacao-das-vendas.md e mostra a receita bruta")
    s.add_argument("--filtro", action="append", help=AJUDA_FILTRO)
    s.add_argument("--so-percentual", action="store_true")
    s = base("linhas", "até 30 linhas de um filtro, para conferir lançamentos")
    s.add_argument("--filtro", action="append", help=AJUDA_FILTRO)
    s.add_argument("--data")
    s.add_argument("--de")
    s.add_argument("--ate")
    s.add_argument("--valor")
    s.add_argument("--acima", type=float, help="só lançamentos com valor absoluto a partir deste")
    s.add_argument("--limite", type=int, default=20)
    s = base("duplicados", "mesmo valor e data no arquivo, ou o mesmo lançamento em dois arquivos")
    s.add_argument("--data", required=True)
    s.add_argument("--valor", required=True)
    s.add_argument("--outro", help="segundo arquivo (ex.: a planilha de gastos, para comparar com o extrato)")
    s.add_argument("--outro-data")
    s.add_argument("--outro-valor")
    s.add_argument("--outro-pular", type=int, default=0)
    s.add_argument("--dias", type=int, default=3, help="diferença máxima de dias entre os dois arquivos (padrão 3)")
    s.add_argument("--filtro", action="append", help=AJUDA_FILTRO)
    s = base("clientes", "clientes, recompra e safra da primeira compra")
    s.add_argument("--id", required=True)
    s.add_argument("--data", required=True)
    s.add_argument("--valor")
    s.add_argument("--filtro", action="append", help=AJUDA_FILTRO)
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
    {"perfil": cmd_perfil, "somar": cmd_somar, "linhas": cmd_linhas, "duplicados": cmd_duplicados,
     "clientes": cmd_clientes, "safras": cmd_safras,
     "vendas": cmd_vendas, "caixa": cmd_caixa, "alavancas": cmd_alavancas}[a.cmd](a)


if __name__ == "__main__":
    main()
