# -*- coding: utf-8 -*-
"""Cruza a lista de compradores com as respostas do formulário de feedback (caminho manual).

Serve para quem usa o Google Forms (sem o aplicativo no Lovable). Lê os compradores de uma
planilha exportada da plataforma (Hotmart, Kiwify, Eduzz ou outra, em .csv) ou direto da API
da Hotmart ou da Kiwify, com as credenciais do .env. Grava as listas na pasta dados/ e mostra
na tela só as contagens: nome, e-mail e telefone de comprador nunca saem no terminal.

Listas gravadas em {pasta}/dados/:
  compradores.csv          todos os compradores do produto, com a situação (ativa ou cancelada)
  presente-a-enviar.csv    responderam o formulário, compra ativa e prazo de garantia vencido
  lembrete-a-enviar.csv    compra ativa, prazo vencido há até 7 dias e ainda sem resposta
  respostas-novas.json     respostas depois da última leitura, para o relatório

Uso:
  python cruzar-compradores.py --pasta {pasta} --garantia 7 --ligado-em 2026-12-01 \
      (--compradores vendas.csv | --fonte hotmart|kiwify --produto-id 123) [--respostas forms.csv]
  python cruzar-compradores.py --pasta {pasta} --marcar-enviados presente|lembrete
  python cruzar-compradores.py --pasta {pasta} --garantia 7 --reembolso 2026-12-01 (--compradores ... | --fonte ...)
"""
import argparse
import base64
import csv
import io
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

FUSO = timezone(timedelta(hours=-3))  # Brasília
ATIVA = {"aprovado", "aprovada", "completo", "completa", "approved", "complete", "paid", "pago", "paga", "concluido", "concluida"}
CANCELADA = {"reembolsado", "reembolsada", "cancelado", "cancelada", "chargeback", "devolvido", "devolvida", "disputa",
             "protestado", "protestada", "reembolso", "refunded", "chargedback", "cancelled", "canceled", "protested", "estornado", "estornada"}
CAMPOS_PESSOAIS = ("email", "nome", "telefone")


# ---------- utilidades ----------

def simples(texto):
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", t).strip()


def ler_env():
    cur = Path.cwd()
    while True:
        cand = cur / ".env"
        if cand.exists():
            vals = {}
            for linha in cand.read_text(encoding="utf-8").splitlines():
                if "=" in linha and not linha.lstrip().startswith("#"):
                    k, v = linha.split("=", 1)
                    vals[k.strip()] = v.strip().strip('"').strip("'")
            return vals
        if cur.parent == cur:
            return {}
        cur = cur.parent


def variavel(nome, env):
    return os.environ.get(nome) or env.get(nome)


def ler_data(texto):
    t = str(texto or "").strip()
    if not t:
        return None
    if re.fullmatch(r"\d{12,13}", t):  # milissegundos
        return datetime.fromtimestamp(int(t) / 1000, FUSO)
    t = t.replace("Z", "+00:00")
    if "T" in t:
        try:
            d = datetime.fromisoformat(t)
            return (d if d.tzinfo else d.replace(tzinfo=FUSO)).astimezone(FUSO)
        except ValueError:
            pass
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(t[:len(datetime(2000, 1, 1).strftime(fmt))], fmt).replace(tzinfo=FUSO)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(t)
        return d if d.tzinfo else d.replace(tzinfo=FUSO)
    except ValueError:
        return None


def situacao(texto):
    palavras = set(re.split(r"[^a-z]+", simples(texto))) - {""}
    if palavras & CANCELADA:
        return "cancelada"
    if palavras & ATIVA or not palavras:
        return "ativa"
    return None  # aguardando pagamento, boleto impresso, recusado, expirado: não é compra


def abrir_csv(caminho):
    bruto = Path(caminho).read_bytes()
    for cod in ("utf-8-sig", "latin-1"):
        try:
            texto = bruto.decode(cod)
            break
        except UnicodeDecodeError:
            continue
    try:
        dialeto = csv.Sniffer().sniff(texto[:5000], delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
    return list(csv.DictReader(io.StringIO(texto), dialect=dialeto))


def coluna(cabecalhos, *pedacos, evitar=()):
    for pedaco in pedacos:
        for c in cabecalhos:
            s = simples(c)
            if pedaco in s and not any(e in s for e in evitar):
                return c
    return None


def primeiro_nome(nome):
    return (str(nome or "").strip().split(" ") or [""])[0].title()


# ---------- compradores ----------

def compradores_do_csv(caminho, produto):
    linhas = abrir_csv(caminho)
    if not linhas:
        raise SystemExit("ERRO_PLANILHA: a planilha de compradores está vazia.")
    cab = list(linhas[0].keys())
    c_email = coluna(cab, "e-mail", "email")
    c_nome = coluna(cab, "nome do comprador", "comprador", "cliente", "nome", "name", evitar=("produto", "product", "afiliado"))
    c_tel = coluna(cab, "telefone", "celular", "whatsapp", "phone", "mobile")
    c_data = coluna(cab, "data de aprovacao", "data da aprovacao", "aprovacao", "approved", "data da compra", "data da transacao", "data do pedido", "data")
    c_sit = coluna(cab, "status", "situacao")
    c_prod = coluna(cab, "nome do produto", "produto", "product")
    if not c_email or not c_data:
        raise SystemExit("ERRO_PLANILHA: não achei as colunas de e-mail e de data da compra. Exporte de novo pela plataforma, com essas colunas.")
    saida = []
    for ln in linhas:
        if produto and c_prod and simples(produto) not in simples(ln.get(c_prod)):
            continue
        sit = situacao(ln.get(c_sit)) if c_sit else "ativa"
        data = ler_data(ln.get(c_data))
        email = str(ln.get(c_email) or "").strip().lower()
        if sit and data and "@" in email:
            saida.append({"email": email, "nome": str(ln.get(c_nome) or "").strip() if c_nome else "",
                          "telefone": str(ln.get(c_tel) or "").strip() if c_tel else "", "data_compra": data, "situacao": sit})
    return saida


def pedir(url, metodo="GET", cabecalhos=None, corpo=None):
    req = urllib.request.Request(url, data=corpo, method=metodo, headers=cabecalhos or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ERRO_PLATAFORMA: a plataforma respondeu {e.code}.") from None
    except urllib.error.URLError as e:
        raise SystemExit(f"ERRO_PLATAFORMA: sem conexão ({e.reason}).") from None


def compradores_hotmart(produto_id, dias):
    env = ler_env()
    cid, sec, basic = (variavel(k, env) for k in ("HOTMART_CLIENT_ID", "HOTMART_CLIENT_SECRET", "HOTMART_BASIC"))
    if not cid or not sec:
        raise SystemExit("ERRO_CREDENCIAIS: as credenciais da Hotmart não estão no .env.")
    basic = (basic or "").removeprefix("Basic ").strip() or base64.b64encode(f"{cid}:{sec}".encode()).decode()
    q = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid, "client_secret": sec})
    tok = pedir(f"https://api-sec-vlc.hotmart.com/security/oauth/token?{q}", "POST", {"Authorization": f"Basic {basic}"}).get("access_token")
    if not tok:
        raise SystemExit("ERRO_TOKEN: a Hotmart recusou as credenciais.")
    fim = datetime.now(timezone.utc)
    vendas = []
    for status in (None, "REFUNDED,CHARGEBACK,CANCELLED,PROTESTED"):
        bloco_fim = fim
        while bloco_fim > fim - timedelta(days=dias):
            bloco_ini = max(bloco_fim - timedelta(days=180), fim - timedelta(days=dias))
            pagina = None
            while True:
                p = {"product_id": produto_id, "max_results": 100, "start_date": int(bloco_ini.timestamp() * 1000), "end_date": int(bloco_fim.timestamp() * 1000)}
                if status:
                    p["transaction_status"] = status
                if pagina:
                    p["page_token"] = pagina
                r = pedir(f"https://developers.hotmart.com/payments/api/v1/sales/history?{urllib.parse.urlencode(p)}", cabecalhos={"Authorization": f"Bearer {tok}"})
                vendas += r.get("items") or []
                pagina = (r.get("page_info") or {}).get("next_page_token")
                if not pagina:
                    break
            bloco_fim = bloco_ini
    saida = []
    for v in vendas:
        pu, comp = v.get("purchase") or {}, v.get("buyer") or {}
        st = (pu.get("status") or "").upper()
        sit = "ativa" if st in ("APPROVED", "COMPLETE") else "cancelada" if st in ("REFUNDED", "CHARGEBACK", "CANCELLED", "PROTESTED", "PARTIALLY_REFUNDED") else None
        data = ler_data(str(pu.get("approved_date") or pu.get("order_date") or ""))
        if sit and data and comp.get("email"):
            saida.append({"email": comp["email"].strip().lower(), "nome": comp.get("name") or "", "telefone": comp.get("phone") or "", "data_compra": data, "situacao": sit})
    return saida


def compradores_kiwify(produto_id, dias):
    env = ler_env()
    cid, sec, conta = (variavel(k, env) for k in ("KIWIFY_CLIENT_ID", "KIWIFY_CLIENT_SECRET", "KIWIFY_ACCOUNT_ID"))
    if not cid or not sec or not conta:
        raise SystemExit("ERRO_CREDENCIAIS: as credenciais da Kiwify não estão no .env.")
    corpo = urllib.parse.urlencode({"client_id": cid, "client_secret": sec}).encode()
    tok = pedir("https://public-api.kiwify.com/v1/oauth/token", "POST", {"Content-Type": "application/x-www-form-urlencoded"}, corpo).get("access_token")
    if not tok:
        raise SystemExit("ERRO_TOKEN: a Kiwify recusou as credenciais.")
    cab = {"Authorization": f"Bearer {tok}", "x-kiwify-account-id": conta}
    hoje = datetime.now(timezone.utc).date() + timedelta(days=1)
    bloco_fim, vendas = hoje, []
    while bloco_fim > hoje - timedelta(days=dias):
        bloco_ini = max(bloco_fim - timedelta(days=89), hoje - timedelta(days=dias))  # até 90 dias por consulta
        pagina = 1
        while True:
            q = urllib.parse.urlencode({"start_date": bloco_ini.isoformat(), "end_date": bloco_fim.isoformat(), "page_size": 100, "page_number": pagina})
            lote = pedir(f"https://public-api.kiwify.com/v1/sales?{q}", cabecalhos=cab).get("data") or []
            vendas += lote
            if len(lote) < 100 or pagina >= 500:
                break
            pagina += 1
        bloco_fim = bloco_ini
    saida = []
    for v in vendas:
        if str((v.get("product") or {}).get("id")) != str(produto_id):
            continue
        st, cli = (v.get("status") or "").lower(), v.get("customer") or {}
        sit = "ativa" if st in ("paid", "approved") else "cancelada" if st in ("refunded", "chargedback") else None
        data = ler_data(v.get("approved_date") or v.get("created_at"))
        if sit and data and cli.get("email"):
            saida.append({"email": cli["email"].strip().lower(), "nome": cli.get("name") or "", "telefone": cli.get("mobile") or "", "data_compra": data, "situacao": sit})
    return saida


def mais_recente_por_email(lista):
    """Vale a compra mais recente de cada e-mail (quem comprou duas vezes conta uma vez)."""
    por = {}
    for c in sorted(lista, key=lambda x: x["data_compra"]):
        por[c["email"]] = c
    return list(por.values())


# ---------- respostas do formulário ----------

def respostas_do_csv(caminho):
    linhas = abrir_csv(caminho)
    if not linhas:
        return []
    cab = list(linhas[0].keys())
    c_quando = coluna(cab, "carimbo", "timestamp", "data/hora", "enviado")
    c_email = coluna(cab, "e-mail", "email")
    c_nota = coluna(cab, "nota", "de 1 a 5")
    c_aut = coluna(cab, "autorizo")
    saida = []
    for ln in linhas:
        email = str(ln.get(c_email) or "").strip().lower()
        if "@" not in email:
            continue
        nota = re.search(r"[1-5]", str(ln.get(c_nota) or ""))
        saida.append({
            "email": email, "quando": ler_data(ln.get(c_quando)) if c_quando else None,
            "nota": int(nota.group()) if nota else None,
            "autorizou": bool(str(ln.get(c_aut) or "").strip()) if c_aut else False,
            "textos": {k: str(v).strip() for k, v in ln.items() if k not in (c_quando, c_email, c_nota, c_aut) and str(v or "").strip()},
        })
    return saida


# ---------- gravação ----------

def gravar_csv(caminho, linhas, campos):
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for ln in linhas:
            w.writerow({k: (ln[k].strftime("%d/%m/%Y") if isinstance(ln.get(k), datetime) else ln.get(k, "")) for k in campos})


def enviados(dados, tipo):
    arq = dados / f"enviados-{tipo}.csv"
    return {r["email"] for r in abrir_csv(arq)} if arq.exists() else set()


def marcar_enviados(dados, tipo):
    origem = dados / f"{tipo}-a-enviar.csv"
    if not origem.exists():
        raise SystemExit(f"ERRO: não há lista de {tipo} para marcar.")
    novos = abrir_csv(origem)
    arq = dados / f"enviados-{tipo}.csv"
    ja = abrir_csv(arq) if arq.exists() else []
    agora = datetime.now(FUSO).strftime("%d/%m/%Y")
    vistos = {r["email"] for r in ja}
    ja += [{"email": r["email"], "enviado_em": agora} for r in novos if r["email"] not in vistos]
    gravar_csv(arq, ja, ["email", "enviado_em"])
    print(f"OK: {len(novos)} marcado(s) como enviado(s).")


def taxa(lista):
    total = len(lista)
    canc = sum(1 for c in lista if c["situacao"] == "cancelada")
    return f"{canc} de {total} ({canc / total * 100:.1f}%)" if total else "sem compras no período"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", required=True)
    ap.add_argument("--compradores")
    ap.add_argument("--fonte", choices=["hotmart", "kiwify"])
    ap.add_argument("--produto-id")
    ap.add_argument("--produto", help="nome do produto, para filtrar a planilha")
    ap.add_argument("--respostas")
    ap.add_argument("--garantia", type=int, default=7)
    ap.add_argument("--ligado-em", help="AAAA-MM-DD, dia em que o formulário começou a valer")
    ap.add_argument("--ultima-leitura", help="AAAA-MM-DD HH:MM da última leitura do relatório")
    ap.add_argument("--dias", type=int, default=400, help="quantos dias buscar na API")
    ap.add_argument("--marcar-enviados", choices=["presente", "lembrete"])
    ap.add_argument("--reembolso", help="AAAA-MM-DD: compara a taxa de reembolso antes e depois desta data")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    dados = Path(a.pasta) / "dados"
    dados.mkdir(parents=True, exist_ok=True)
    if a.marcar_enviados:
        return marcar_enviados(dados, a.marcar_enviados)

    if a.compradores:
        lista = compradores_do_csv(a.compradores, a.produto)
    elif a.fonte == "hotmart" and a.produto_id:
        lista = compradores_hotmart(a.produto_id, a.dias)
    elif a.fonte == "kiwify" and a.produto_id:
        lista = compradores_kiwify(a.produto_id, a.dias)
    else:
        raise SystemExit("ERRO: informe --compradores (planilha) ou --fonte com --produto-id.")
    lista = mais_recente_por_email(lista)
    gravar_csv(dados / "compradores.csv", sorted(lista, key=lambda c: c["data_compra"]), ["email", "nome", "telefone", "data_compra", "situacao"])
    agora = datetime.now(FUSO)
    prazo = timedelta(days=a.garantia)

    if a.reembolso:
        corte = ler_data(a.reembolso)
        vencidas = [c for c in lista if c["data_compra"] + prazo + timedelta(days=1) <= agora]
        antes = [c for c in vencidas if corte - timedelta(days=90) <= c["data_compra"] < corte]
        depois = [c for c in vencidas if c["data_compra"] >= corte]
        print(f"REEMBOLSO_ANTES (90 dias antes de {corte:%d/%m/%Y}): {taxa(antes)}")
        print(f"REEMBOLSO_DEPOIS (compras desde {corte:%d/%m/%Y} com o prazo já vencido): {taxa(depois)}")
        return

    respostas = respostas_do_csv(a.respostas) if a.respostas else []
    responderam = {r["email"] for r in respostas}
    por_email = {c["email"]: c for c in lista}
    ligado = ler_data(a.ligado_em) if a.ligado_em else agora

    presente = [c for c in lista if c["email"] in responderam and c["situacao"] == "ativa"
                and c["data_compra"] + prazo <= agora and c["email"] not in enviados(dados, "presente")]
    lembrete = [c for c in lista if c["situacao"] == "ativa" and c["email"] not in responderam
                and agora - timedelta(days=a.garantia + 7) <= c["data_compra"] <= agora - prazo
                and c["data_compra"] >= ligado - prazo and c["email"] not in enviados(dados, "lembrete")]
    for c in presente + lembrete:
        c["primeiro_nome"] = primeiro_nome(c["nome"])
    gravar_csv(dados / "presente-a-enviar.csv", presente, ["email", "primeiro_nome", "telefone", "data_compra"])
    gravar_csv(dados / "lembrete-a-enviar.csv", lembrete, ["email", "primeiro_nome", "telefone", "data_compra"])

    desde = ler_data(a.ultima_leitura) if a.ultima_leitura else None
    novas = []
    for r in respostas:
        if desde and r["quando"] and r["quando"] <= desde:
            continue
        comp = por_email.get(r["email"])
        novas.append({"nome": (comp or {}).get("nome", ""), "comprador_encontrado": bool(comp),
                      "situacao": (comp or {}).get("situacao", ""), "nota": r["nota"], "autorizou": r["autorizou"],
                      "enviada_em": r["quando"].strftime("%d/%m/%Y %H:%M") if r["quando"] else "", "textos": r["textos"],
                      "email": r["email"]})
    (dados / "respostas-novas.json").write_text(json.dumps(novas, ensure_ascii=False, indent=2), encoding="utf-8")

    notas = [r["nota"] for r in novas if r["nota"]]
    print(f"COMPRADORES: {len(lista)} ({sum(1 for c in lista if c['situacao'] == 'ativa')} ativos)")
    print(f"PRESENTE_A_ENVIAR: {len(presente)}")
    print(f"LEMBRETE_A_ENVIAR: {len(lembrete)}")
    print(f"RESPOSTAS_NOVAS: {len(novas)} | nota média {sum(notas) / len(notas):.1f}" if notas else f"RESPOSTAS_NOVAS: {len(novas)}")
    print(f"RESPOSTAS_SEM_COMPRA: {sum(1 for r in novas if not r['comprador_encontrado'])}")


if __name__ == "__main__":
    main()
