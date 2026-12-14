#!/usr/bin/env python3
"""
Comunidade que renova: listas, medidor do grupo e envio seguro no WhatsApp.

Comandos:

  membros    Grava num CSV só os telefones dos participantes de um grupo do WhatsApp.
             Pela Z-API: --grupo "nome exato" (com --listar, mostra os nomes dos grupos).
             Pelo WhatsApp Web (Claude no Chrome) ou por planilha: --importar com o
             arquivo em que os números foram anotados; o script limpa, tira repetidos
             e grava no mesmo formato.

  cruzar     Cruza a lista de clientes com os participantes dos grupos e grava a
             lista de quem está fora (para o convite), já sem quem cancelou, quem
             está na lista de não enviar, quem não autorizou e telefone inválido.

  renovacao  Monta a lista do dia da sequência de renovação:
               d7  vence nos próximos dias (2 a 7) e ainda não recebeu o aviso
               d1  vence amanhã e ainda não pagou
               d0  recebeu a véspera, não pagou e vence hoje ou amanhã
                   (lista para o aluno decidir, nada é enviado)

  enviar     Para uma lista e uma leva pequena, entrega o envio ao script comum
             (_comum/whatsapp/envio_seguro.py): lê as últimas 15 mensagens de cada
             conversa, pula quem falou de luto, doença, pagamento ou cancelamento,
             quem pediu para parar e com quem já houve conversa hoje, manda a
             mensagem aprovada e espera 2 minutos entre uma pessoa e outra.
             Com --simular, só confere e grava a lista da leva para aprovação.

  pedidos    Separa, da conversa exportada do grupo, as mensagens de um período
             (a chamada de pedidos do mês), sem autor, telefone ou e-mail.

  medir      Conta, na conversa exportada do grupo, quanto da conversa é do dono
             por trimestre e quem responde primeiro as perguntas. Com as listas de
             quem venceu e de quem renovou, compara a renovação de quem está no
             grupo com a de quem está fora. Acrescenta uma linha ao histórico.

A lista de quem não recebe é uma só por produto: meus-produtos/{ativo}/nao-enviar-whatsapp.csv.
A opção --nao-enviar continua aceita para uma lista antiga, que é juntada à única.

Nada de nome ou telefone é impresso na tela: tudo vai para os arquivos da pasta.
As credenciais da Z-API são lidas do .env e nunca aparecem na saída.

Códigos de saída: 0 ok, 1 erro de uso ou de arquivo, 2 Z-API não configurada,
3 fora do horário de envio, 4 envio interrompido por erros seguidos,
5 autorização não confirmada, 6 nome do dono não encontrado na conversa,
7 aviso de bloqueio ou WhatsApp desconectado.
"""

import argparse
import csv
import datetime as dt
import re
import sys
import urllib.error
from pathlib import Path


def _importar_envio_seguro():
    """Acha o script comum pelo caminho dele no projeto."""
    final = Path(".claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp")
    inicios = [Path(__file__).resolve().parent, Path.cwd().resolve()]
    for relativo in (final,):
        for inicio in inicios:
            for pasta in (inicio, *inicio.parents):
                if (pasta / relativo / "envio_seguro.py").is_file():
                    sys.path.insert(0, str(pasta / relativo))
                    import envio_seguro
                    return envio_seguro
    sys.exit("Não encontrei o envio_seguro.py em .claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/.")


es = _importar_envio_seguro()

# Utilidades do script comum usadas aqui
sem_acento = es.sem_acento
normalizar_telefone = es.normalizar_telefone
achar_coluna = es.achar_coluna
ler_csv = es.ler_csv
gravar_csv = es.gravar_csv
chaves_da_linha = es.chaves_da_linha
chaves_das_listas = es.chaves_das_listas
contar = es.contar
COLS_TEL = es.COLS_TEL
COLS_EMAIL = es.COLS_EMAIL
COLS_AUT = es.COLS_AUT

COLS_NOME = ["nome", "name", "cliente", "assinante", "comprador", "primeiro nome"]
COLS_STATUS = ["status", "situacao", "estado da assinatura"]
COLS_VENC = ["proxima cobranca", "data da proxima cobranca", "proximo pagamento", "proxima renovacao",
             "data de renovacao", "renovacao", "vencimento", "data de vencimento", "next charge",
             "next_charge", "next payment", "expira", "data de expiracao", "fim do ciclo", "fim do plano"]
CAMPOS_LOG = ["data", "etapa", "mensagem", "nome", "telefone", "resultado"]


def ler_data(texto):
    texto = str(texto or "").strip()
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", texto)
    if m:
        a, mes, d = (int(x) for x in m.groups())
    else:
        m = re.search(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})", texto)
        if not m:
            return None
        d, mes, a = (int(x) for x in m.groups())
        if a < 100:
            a += 2000
    try:
        return dt.date(a, mes, d)
    except ValueError:
        return None


def situacao_da_assinatura(valor):
    s = sem_acento(valor)
    if not s.strip():
        return "ativa"
    if any(p in s for p in ("reembols", "chargeback", "estorn", "devolv")):
        return "reembolso"
    if "cancel" in s:
        return "cancelou"
    if any(p in s for p in ("atras", "inadimpl", "negoci", "suspens", "past_due", "late", "overdue",
                            "unpaid", "recusad", "pendente", "waiting")):
        return "pagamento pendente ou em negociação"
    return "ativa"


def exigir_autorizacao(col_aut, confirmada):
    if col_aut or confirmada:
        return True
    es.aviso_sem_autorizacao("cadastro, a compra ou as boas-vindas", "--compra-autorizou")
    return False


# ---------------------------------------------------------------------------
# membros
# ---------------------------------------------------------------------------

def membros(args):
    if args.importar:
        # Caminho do WhatsApp Web ou da planilha: números anotados em qualquer formato.
        texto = Path(args.importar).read_text(encoding="utf-8-sig", errors="replace")
        brutos = re.findall(r"\+?\d[\d\s().-]{7,}\d", texto)
        telefones = sorted({normalizar_telefone(t) for t in brutos} - {""})
        ignorados = len(brutos) - len([t for t in brutos if normalizar_telefone(t)])
        gravar_csv(args.saida, [{"telefone": t} for t in telefones], ["telefone"])
        print(f"Participantes gravados: {len(telefones)}")
        if ignorados:
            print(f"Números que não parecem celular do Brasil (fora do arquivo): {ignorados}")
        print(f"Arquivo: {Path(args.saida).resolve()}")
        return 0

    zapi = es.ZApi()
    if not zapi.configurada():
        print("ZAPI_NAO_CONFIGURADA")
        return 2
    try:
        grupos = zapi.grupos()
    except (urllib.error.URLError, ValueError, TimeoutError):
        print("Não foi possível ler os grupos pela Z-API. Confira a conexão no /configurar-zapi.")
        return 1
    if args.listar:
        print(f"Grupos encontrados: {len(grupos)}")
        for g in grupos:
            print(f"- {g['nome']}")
        return 0
    alvo = [g for g in grupos if sem_acento(g["nome"]).strip() == sem_acento(args.grupo).strip()]
    if not alvo:
        print("GRUPO_NAO_ENCONTRADO: rode com --listar e confira o nome exato do grupo.")
        return 1
    telefones = sorted({normalizar_telefone(t) for t in zapi.participantes(alvo[0]["id"])} - {""})
    gravar_csv(args.saida, [{"telefone": t} for t in telefones], ["telefone"])
    print(f"Participantes gravados: {len(telefones)}")
    print(f"Arquivo: {Path(args.saida).resolve()}")
    return 0


# ---------------------------------------------------------------------------
# cruzar (convite para quem está fora)
# ---------------------------------------------------------------------------

def cruzar(args):
    linhas, cab = ler_csv(args.clientes)
    col_nome = achar_coluna(cab, COLS_NOME)
    col_tel = achar_coluna(cab, COLS_TEL)
    col_email = achar_coluna(cab, COLS_EMAIL)
    col_aut = achar_coluna(cab, COLS_AUT)
    col_status = achar_coluna(cab, COLS_STATUS)
    if not col_tel:
        sys.exit("A lista de clientes precisa ter uma coluna de telefone ou WhatsApp.")
    if not exigir_autorizacao(col_aut, args.compra_autorizou):
        return 5

    no_grupo = chaves_das_listas(args.membros) or set()
    nao_enviar = es.abrir_nao_enviar(args)
    vistos, saida, fora, dentro, prontos = set(), [], {}, 0, 0

    for linha in linhas:
        nome = str(linha.get(col_nome) or "").strip() if col_nome else ""
        tel = normalizar_telefone(linha.get(col_tel))
        situacao = situacao_da_assinatura(linha.get(col_status)) if col_status else "ativa"
        motivo = ""
        if not tel:
            motivo = "telefone inválido"
        elif tel in vistos:
            motivo = "repetido"
        elif chaves_da_linha(linha, col_tel, col_email) & no_grupo:
            dentro += 1
            vistos.add(tel)
            continue
        elif situacao != "ativa":
            motivo = situacao
        elif tel in nao_enviar:
            motivo = "pediu para não receber"
        elif col_aut and not es.autorizou(linha.get(col_aut)):
            motivo = "não autorizou"
        if tel:
            vistos.add(tel)
        if motivo:
            contar(fora, motivo)
        else:
            prontos += 1
        saida.append({"nome": nome, "primeiro_nome": es.primeiro_nome(nome),
                      "telefone": tel, "etapa": "convite", "vencimento": "",
                      "situacao": "pronto" if not motivo else "fora: " + motivo})

    destino = Path(args.pasta) / "lista-convite.csv"
    gravar_csv(destino, saida, ["nome", "primeiro_nome", "telefone", "etapa", "vencimento", "situacao"])
    total = dentro + prontos + sum(fora.values())
    print(f"Clientes na lista: {total}")
    print(f"Já estão nos grupos: {dentro}")
    print(f"Fora dos grupos e prontos para o convite: {prontos}")
    for motivo, n in sorted(fora.items()):
        print(f"Fora do convite ({motivo}): {n}")
    print(f"Lista: {destino.resolve()}")
    return 0


# ---------------------------------------------------------------------------
# renovacao
# ---------------------------------------------------------------------------

def ja_enviados(log, etapa=None):
    """Telefones que já receberam (de uma etapa, se informada) e o momento do envio."""
    enviados = {}
    for l in es.ler_registro(log):
        if l.get("resultado") == "enviada" and (etapa is None or l.get("etapa") == etapa):
            enviados[l["telefone"]] = l.get("data", "")
    return enviados


def renovacao(args):
    hoje = dt.date.fromisoformat(args.hoje) if args.hoje else dt.date.today()
    linhas, cab = ler_csv(args.assinaturas)
    col_nome = achar_coluna(cab, COLS_NOME)
    col_tel = achar_coluna(cab, COLS_TEL)
    col_email = achar_coluna(cab, COLS_EMAIL)
    col_aut = achar_coluna(cab, COLS_AUT)
    col_status = achar_coluna(cab, COLS_STATUS)
    col_venc = achar_coluna(cab, COLS_VENC)
    if not col_tel:
        sys.exit("A lista de assinaturas precisa ter uma coluna de telefone ou WhatsApp.")
    if not col_venc:
        sys.exit("A lista de assinaturas precisa ter a data da próxima cobrança ou do vencimento.")
    if args.etapa != "d0" and not exigir_autorizacao(col_aut, args.compra_autorizou):
        return 5

    pagos = chaves_das_listas(args.pagos) or set()
    nao_enviar = es.abrir_nao_enviar(args)
    pasta = Path(args.pasta)
    log = pasta / "envios.csv"
    recebeu_etapa = ja_enviados(log, args.etapa if args.etapa != "d0" else "d1")
    cliente = None
    if args.etapa == "d0":
        cliente = (es.ClienteTeste(args.conversas_teste, dt.datetime.now) if args.conversas_teste
                   else es.ZApi())

    if args.etapa == "d7":
        inicio, fim = hoje + dt.timedelta(days=2), hoje + dt.timedelta(days=args.janela)
    elif args.etapa == "d1":
        inicio = fim = hoje + dt.timedelta(days=1)
    else:
        inicio, fim = hoje, hoje + dt.timedelta(days=1)

    vistos, saida, fora, prontos, sem_data = set(), [], {}, 0, 0
    for linha in linhas:
        venc = ler_data(linha.get(col_venc))
        if not venc:
            sem_data += 1
            continue
        if not (inicio <= venc <= fim):
            continue
        nome = str(linha.get(col_nome) or "").strip() if col_nome else ""
        tel = normalizar_telefone(linha.get(col_tel))
        situacao = situacao_da_assinatura(linha.get(col_status)) if col_status else "ativa"
        motivo = ""
        if not tel:
            motivo = "telefone inválido"
        elif tel in vistos:
            motivo = "repetido"
        elif chaves_da_linha(linha, col_tel, col_email) & pagos:
            motivo = "já renovou"
        elif situacao != "ativa":
            motivo = situacao
        elif tel in nao_enviar:
            motivo = "pediu para não receber"
        elif args.etapa != "d0" and col_aut and not es.autorizou(linha.get(col_aut)):
            motivo = "não autorizou"
        elif args.etapa != "d0" and tel in recebeu_etapa:
            motivo = "já recebeu esta mensagem"
        elif args.etapa == "d0" and tel not in recebeu_etapa:
            motivo = "não recebeu a véspera"
        if tel:
            vistos.add(tel)

        resposta = ""
        if args.etapa == "d0" and not motivo:
            resposta = "conferir à mão"
            if cliente and cliente.configurada():
                conversa = cliente.ler_conversa(tel, dt.date.today())
                if conversa is not None:
                    try:
                        enviado = dt.datetime.fromisoformat(recebeu_etapa[tel])
                        resposta = ("respondeu (ler a conversa)"
                                    if any(q > enviado for q in conversa.momentos) else "sem resposta")
                    except ValueError:
                        resposta = "conferir à mão"

        if motivo:
            contar(fora, motivo)
        else:
            prontos += 1
        saida.append({"nome": nome, "primeiro_nome": es.primeiro_nome(nome),
                      "telefone": tel, "etapa": args.etapa, "vencimento": venc.strftime("%d/%m/%Y"),
                      "resposta": resposta,
                      "situacao": "pronto" if not motivo else "fora: " + motivo})

    nome_arquivo = (f"decidir-{hoje.isoformat()}.csv" if args.etapa == "d0"
                    else f"lista-{args.etapa}-{hoje.isoformat()}.csv")
    destino = pasta / nome_arquivo
    gravar_csv(destino, saida, ["nome", "primeiro_nome", "telefone", "etapa", "vencimento", "resposta", "situacao"])

    rotulo = {"d7": "Prontos para o aviso de uma semana antes",
              "d1": "Prontos para a mensagem de véspera",
              "d0": "Receberam a véspera e ainda não pagaram (para você decidir)"}[args.etapa]
    print(f"Período de vencimento: {inicio.strftime('%d/%m')} a {fim.strftime('%d/%m')}")
    print(f"{rotulo}: {prontos}")
    if args.etapa == "d0":
        for r in ("sem resposta", "respondeu (ler a conversa)", "conferir à mão"):
            n = sum(1 for s in saida if s["resposta"] == r)
            if n:
                print(f"  {r}: {n}")
    for motivo, n in sorted(fora.items()):
        print(f"Fora da lista ({motivo}): {n}")
    if sem_data:
        print(f"Linhas sem data de vencimento legível: {sem_data}")
    print(f"Lista: {destino.resolve()}")
    return 0


# ---------------------------------------------------------------------------
# enviar (o envio em si fica no script comum)
# ---------------------------------------------------------------------------

def enviar(args):
    es.normalizar_opcoes(args)
    lista = Path(args.lista)
    if not lista.exists():
        sys.exit("Lista não encontrada. Rode antes o cruzar ou o renovacao.")
    modelo = Path(args.mensagem).read_text(encoding="utf-8").strip()
    if not modelo:
        sys.exit("O arquivo da mensagem está vazio.")

    linhas, cab = ler_csv(lista)
    faltando = es.campos_do_modelo(modelo) - {"primeiro_nome", "nome", "vencimento"}
    if faltando:
        sys.exit("A mensagem ainda tem campos para preencher no texto aprovado: "
                 f"{', '.join('{' + c + '}' for c in sorted(faltando))}.")
    pessoas = [p for p in linhas if p.get("situacao") == "pronto"]
    etapa = pessoas[0]["etapa"] if pessoas else ""
    pasta = lista.parent
    log = pasta / "envios.csv"
    enviados = ja_enviados(log, etapa)
    nao_enviar = es.abrir_nao_enviar(args)
    fila = [p for p in pessoas if p["telefone"] not in enviados]
    nome_msg = Path(args.mensagem).stem

    return es.executar_leva(
        fila, args=args,
        montar_texto=lambda p: es.preencher(modelo, p),
        linha_registro=lambda p, r: {"data": dt.datetime.now().isoformat(timespec="seconds"),
                                     "etapa": p.get("etapa", ""), "mensagem": nome_msg,
                                     "nome": p.get("nome", ""), "telefone": p["telefone"],
                                     "resultado": r},
        log=log, campos_log=CAMPOS_LOG,
        destino_conferencia=pasta / f"conferencia-{nome_msg}.csv",
        nao_enviar=nao_enviar, origem=f"comunidade-que-renova: {etapa or 'envio'}")


# ---------------------------------------------------------------------------
# conversa exportada do grupo (pedidos e medir)
# ---------------------------------------------------------------------------

PADROES = [
    re.compile(r"^\[(\d{1,2}/\d{1,2}/\d{2,4}),? (\d{1,2}:\d{2})(?::\d{2})?\] ([^:]{1,80}): (.*)$"),
    re.compile(r"^(\d{1,2}/\d{1,2}/\d{2,4}),? (\d{1,2}:\d{2})(?::\d{2})? - ([^:]{1,80}): (.*)$"),
]
SISTEMA = re.compile(r"^\[?\d{1,2}/\d{1,2}/\d{2,4},? \d{1,2}:\d{2}")


def ler_conversa(caminho):
    """Lista de mensagens (momento, autor, texto) da conversa exportada do WhatsApp."""
    caminho = Path(caminho)
    if not caminho.exists():
        sys.exit(f"Arquivo não encontrado: {caminho.name}")
    mensagens, atual = [], None
    for bruta in caminho.read_text(encoding="utf-8", errors="replace").splitlines():
        linha = bruta.replace("‎", "").replace(" ", " ").strip()
        achou = None
        for padrao in PADROES:
            achou = padrao.match(linha)
            if achou:
                break
        if achou:
            data, hora, autor, texto = achou.groups()
            d, m, a = (int(x) for x in data.split("/"))
            a = a + 2000 if a < 100 else a
            h, mi = (int(x) for x in hora.split(":"))
            try:
                momento = dt.datetime(a, m, d, h, mi)
            except ValueError:
                atual = None
                continue
            atual = {"momento": momento, "autor": autor.strip(), "texto": texto}
            mensagens.append(atual)
        elif SISTEMA.match(linha):
            atual = None
        elif atual is not None and linha:
            atual["texto"] += "\n" + linha
    return mensagens


def eh_do_dono(autor, nomes):
    a = sem_acento(autor).strip()
    return any(a == sem_acento(n).strip() for n in nomes)


def no_periodo(msgs, de, ate):
    d0 = dt.date.fromisoformat(de) if de else None
    d1 = dt.date.fromisoformat(ate) if ate else None
    return [m for m in msgs if (not d0 or m["momento"].date() >= d0) and (not d1 or m["momento"].date() <= d1)]


def mascarar(texto):
    texto = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[e-mail]", texto)
    texto = re.sub(r"@\d{6,}", "@[pessoa]", texto)
    texto = re.sub(r"\+?\d[\d\s().-]{7,}\d", "[telefone]", texto)
    return texto


def pedidos(args):
    msgs = no_periodo(ler_conversa(args.conversa), args.de, args.ate)
    nomes = args.seu_nome or []
    linhas = []
    for m in msgs:
        if nomes and eh_do_dono(m["autor"], nomes):
            continue
        texto = mascarar(m["texto"]).replace("\n", " ").strip()
        if not texto or sem_acento(texto) in ("<midia oculta>", "<media omitted>", "mensagem apagada"):
            continue
        linhas.append(f"{m['momento'].strftime('%d/%m')} | {texto}")
    destino = Path(args.saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Mensagens de membros no período: {len(linhas)}")
    print(f"Arquivo (sem autor, telefone ou e-mail): {destino.resolve()}")
    return 0


def trimestre(momento):
    return f"{momento.year}-T{(momento.month - 1) // 3 + 1}"


def medir(args):
    msgs = no_periodo(ler_conversa(args.conversa), args.de, args.ate)
    if not msgs:
        sys.exit("Nenhuma mensagem encontrada na conversa para o período.")
    nomes = args.seu_nome
    suas_total = sum(1 for m in msgs if eh_do_dono(m["autor"], nomes))
    if suas_total == 0:
        print("NOME_NAO_ENCONTRADO: nenhuma mensagem com esse nome. Pergunte ao aluno como o nome "
              "dele aparece na conversa exportada.")
        return 6

    por_tri = {}
    for m in msgs:
        t = por_tri.setdefault(trimestre(m["momento"]), {"total": 0, "suas": 0})
        t["total"] += 1
        t["suas"] += 1 if eh_do_dono(m["autor"], nomes) else 0

    perguntas = {"membro": 0, "voce": 0, "sem resposta": 0}
    for i, m in enumerate(msgs):
        if eh_do_dono(m["autor"], nomes) or "?" not in m["texto"]:
            continue
        quem = "sem resposta"
        for prox in msgs[i + 1:]:
            if prox["momento"] - m["momento"] > dt.timedelta(hours=24):
                break
            if prox["autor"] == m["autor"]:
                continue
            quem = "voce" if eh_do_dono(prox["autor"], nomes) else "membro"
            break
        perguntas[quem] += 1

    print("Mensagens do grupo por trimestre (total | suas | sua parte):")
    for tri in sorted(por_tri):
        t = por_tri[tri]
        print(f"  {tri}: {t['total']} | {t['suas']} | {round(100 * t['suas'] / t['total'])}%")
    respondidas = perguntas["membro"] + perguntas["voce"]
    pct_membro = round(100 * perguntas["membro"] / respondidas) if respondidas else 0
    print(f"Perguntas de membros: {sum(perguntas.values())}")
    print(f"  respondidas primeiro por outro membro: {perguntas['membro']} ({pct_membro}% das respondidas)")
    print(f"  respondidas primeiro por você: {perguntas['voce']}")
    print(f"  sem resposta em 24 horas: {perguntas['sem resposta']}")

    dentro_pct = fora_pct = ""
    n_dentro = n_fora = 0
    if args.venceram and args.renovaram and args.membros:
        no_grupo = chaves_das_listas(args.membros)
        renovou = chaves_das_listas(args.renovaram)
        linhas, cab = ler_csv(args.venceram)
        col_tel, col_email = achar_coluna(cab, COLS_TEL), achar_coluna(cab, COLS_EMAIL)
        cont = {"dentro": [0, 0], "fora": [0, 0]}
        sem_tel = 0
        for linha in linhas:
            chaves = chaves_da_linha(linha, col_tel, col_email)
            if not any(c.startswith("t:") for c in chaves):
                sem_tel += 1
                continue
            lado = "dentro" if chaves & no_grupo else "fora"
            cont[lado][0] += 1
            cont[lado][1] += 1 if chaves & renovou else 0
        n_dentro, n_fora = cont["dentro"][0], cont["fora"][0]
        dentro_pct = round(100 * cont["dentro"][1] / n_dentro, 1) if n_dentro else ""
        fora_pct = round(100 * cont["fora"][1] / n_fora, 1) if n_fora else ""
        print("Renovação de quem venceu no período:")
        print(f"  no grupo: {cont['dentro'][1]} de {n_dentro} ({dentro_pct}%)")
        print(f"  fora do grupo: {cont['fora'][1]} de {n_fora} ({fora_pct}%)")
        if sem_tel:
            print(f"  sem telefone para cruzar (fora da conta): {sem_tel}")

    if args.historico:
        hist = Path(args.historico)
        novo = not hist.exists()
        hist.parent.mkdir(parents=True, exist_ok=True)
        campos = ["data", "de", "ate", "mensagens", "suas", "sua_parte_pct", "perguntas",
                  "respondidas_por_membro_pct", "renovacao_no_grupo_pct", "renovacao_fora_pct",
                  "venceram_no_grupo", "venceram_fora"]
        with open(hist, "a", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
            if novo:
                w.writeheader()
            w.writerow({"data": dt.date.today().isoformat(),
                        "de": msgs[0]["momento"].date().isoformat(),
                        "ate": msgs[-1]["momento"].date().isoformat(),
                        "mensagens": len(msgs), "suas": suas_total,
                        "sua_parte_pct": round(100 * suas_total / len(msgs)),
                        "perguntas": sum(perguntas.values()), "respondidas_por_membro_pct": pct_membro,
                        "renovacao_no_grupo_pct": dentro_pct, "renovacao_fora_pct": fora_pct,
                        "venceram_no_grupo": n_dentro or "", "venceram_fora": n_fora or ""})
        print(f"Histórico: {hist.resolve()}")
    return 0



# ---------------------------------------------------------------------------

def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Comunidade que renova: listas, medidor e envio seguro.")
    sub = ap.add_subparsers(dest="comando", required=True)

    m = sub.add_parser("membros")
    m.add_argument("--grupo", help="Nome exato do grupo no WhatsApp (caminho da Z-API)")
    m.add_argument("--saida", help="CSV de saída com os telefones")
    m.add_argument("--listar", action="store_true", help="Só mostra os nomes dos grupos (Z-API)")
    m.add_argument("--importar", help="Arquivo com os números anotados do WhatsApp Web ou de uma planilha")

    c = sub.add_parser("cruzar")
    c.add_argument("--clientes", required=True, help="CSV de clientes ativos (nome, telefone)")
    c.add_argument("--membros", required=True, nargs="+", help="CSV(s) de participantes dos grupos")
    c.add_argument("--pasta", required=True)
    c.add_argument("--compra-autorizou", action="store_true")
    es.adicionar_opcoes_lista(c)

    r = sub.add_parser("renovacao")
    r.add_argument("--assinaturas", required=True, help="CSV de assinaturas com a próxima cobrança")
    r.add_argument("--pagos", nargs="*", help="CSV(s) de quem já renovou neste ciclo")
    r.add_argument("--etapa", required=True, choices=("d7", "d1", "d0"))
    r.add_argument("--pasta", required=True)
    r.add_argument("--hoje", help="Data de referência AAAA-MM-DD (padrão: hoje)")
    r.add_argument("--janela", type=int, default=7, help="Dias à frente no aviso de uma semana")
    r.add_argument("--compra-autorizou", action="store_true")
    r.add_argument("--conversas-teste", help=argparse.SUPPRESS)
    es.adicionar_opcoes_lista(r)

    e = sub.add_parser("enviar")
    e.add_argument("--lista", required=True)
    e.add_argument("--mensagem", required=True, help="Arquivo .txt com a mensagem aprovada")
    es.adicionar_opcoes_envio(e)

    p = sub.add_parser("pedidos")
    p.add_argument("--conversa", required=True, help="Conversa exportada do grupo (.txt)")
    p.add_argument("--de")
    p.add_argument("--ate")
    p.add_argument("--seu-nome", action="append", help="Nome do dono (e da equipe) na conversa")
    p.add_argument("--saida", required=True)

    d = sub.add_parser("medir")
    d.add_argument("--conversa", required=True)
    d.add_argument("--seu-nome", action="append", required=True)
    d.add_argument("--de")
    d.add_argument("--ate")
    d.add_argument("--venceram")
    d.add_argument("--renovaram", nargs="*")
    d.add_argument("--membros", nargs="*")
    d.add_argument("--historico")

    args = ap.parse_args()
    if args.comando == "membros" and not args.listar and not ((args.grupo or args.importar) and args.saida):
        ap.error("membros precisa de --listar, de --grupo e --saida ou de --importar e --saida")
    return {"membros": membros, "cruzar": cruzar, "renovacao": renovacao, "enviar": enviar,
            "pedidos": pedidos, "medir": medir}[args.comando](args)


if __name__ == "__main__":
    sys.exit(main())
