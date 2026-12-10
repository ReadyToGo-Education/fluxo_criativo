#!/usr/bin/env python3
"""
Lembretes do dia para quem marcou a sessão pelo WhatsApp, com envio seguro.

Dois comandos:

  preparar  Lê a agenda (CSV com quem marcou), decide qual lembrete cada pessoa
            recebe hoje (confirmar, meio, vespera, vespera-cedo, dia, falta),
            tira quem não autorizou, quem está na lista de não enviar do produto,
            telefone inválido e quem já recebeu. Grava a lista do dia e a lista
            de quem ligar, e mostra só a contagem.

  enviar    Para um tipo de lembrete e uma leva pequena, entrega o envio ao script
            comum (_comum/whatsapp/envio_seguro.py): lê as últimas 15 mensagens de
            cada conversa, pula quem falou de luto, doença, pagamento ou
            cancelamento, quem pediu para parar e com quem já houve conversa hoje
            (menos no lembrete "confirmar", que existe justamente para quem marcou
            hoje e ficou calado), manda a mensagem aprovada e espera 2 minutos entre
            uma pessoa e outra. Com --simular, só confere e grava a lista da leva
            para o aluno aprovar, sem mandar nada.

Regras de cada lembrete (uma mensagem por pessoa por dia, no máximo):
  confirmar     marcou há 4 horas ou mais, ainda não confirmou e a sessão é depois de amanhã ou mais tarde
  meio          a sessão foi marcada com 4 dias ou mais de antecedência e hoje já passou da metade do caminho
  vespera       a sessão é amanhã, às 10h ou depois
  vespera-cedo  a sessão é amanhã, antes das 10h (a véspera leva o recado do dia)
  dia           a sessão é hoje, às 10h ou depois
  falta         a pessoa faltou (situação "faltou") há no máximo 3 dias
  ligar         sessão hoje ou amanhã sem confirmação: vai para a lista de ligação, não recebe mensagem extra

A lista de quem não recebe é uma só por produto: meus-produtos/{ativo}/nao-enviar-whatsapp.csv.
A opção --nao-enviar continua aceita para uma lista antiga, que é juntada à única.

Nada de nome ou telefone é impresso na tela: tudo vai para os arquivos da pasta.
As credenciais da Z-API são lidas do .env e nunca aparecem na saída.

Exemplos:
  python3 lembretes-sdr.py preparar --agenda "<pasta>/agenda.csv" --pasta "<pasta>/lembretes"

  python3 lembretes-sdr.py enviar --pasta "<pasta>/lembretes" --tipo vespera \
      --mensagem "<pasta>/mensagens/lembrete-vespera.txt" --leva 20 --simular

Códigos de saída: 0 ok, 1 erro de uso ou de arquivo, 2 Z-API não configurada,
3 fora do horário de envio, 4 envio interrompido por erros seguidos,
7 aviso de bloqueio ou WhatsApp desconectado.
"""

import argparse
import datetime as dt
import re
import sys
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

TIPOS = ("confirmar", "meio", "vespera", "vespera-cedo", "dia", "falta")
HORA_CEDO = 10  # sessão antes desta hora não recebe o lembrete "dia" (sai antes do horário de envio)

DIAS_DA_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
                  "sexta-feira", "sábado", "domingo"]

CAMPOS_LISTA = ["nome", "primeiro_nome", "telefone", "tipo", "sessao", "dia_e_hora", "hora",
                "link", "situacao"]
CAMPOS_LOG = ["data", "tipo", "sessao", "nome", "telefone", "resultado"]
NOME_LOG = "envios-lembretes.csv"
CAMPOS_DA_MENSAGEM = {"primeiro_nome", "dia_e_hora", "hora"}


# ---------------------------------------------------------------------------
# Datas
# ---------------------------------------------------------------------------

def ler_data_hora(bruto):
    """Aceita 2026-12-15 14:30, 15/12/2026 14:30, 15/12/2026 14h30 e 15/12/26 14:30."""
    texto = str(bruto or "").strip().lower().replace("h", ":").replace("t", " ")
    texto = re.sub(r"\s+", " ", texto).rstrip(":")
    formatos = ["%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%y %H:%M",
                "%Y-%m-%d", "%d/%m/%Y"]
    for formato in formatos:
        try:
            return dt.datetime.strptime(texto, formato)
        except ValueError:
            continue
    return None


def hora_curta(momento):
    return f"{momento.hour}h" if momento.minute == 0 else f"{momento.hour}h{momento.minute:02d}"


def dia_e_hora(momento):
    return f"{DIAS_DA_SEMANA[momento.weekday()]}, {momento:%d/%m} às {hora_curta(momento)}"


# ---------------------------------------------------------------------------
# preparar
# ---------------------------------------------------------------------------

def candidatos(situacao, sessao, marcado_em, agora):
    """Devolve (lembretes possíveis hoje, em ordem de prioridade, motivo para ligar ou '')."""
    hoje = agora.date()
    amanha = hoje + dt.timedelta(days=1)
    dia_sessao = sessao.date()

    if "falt" in situacao:
        if dia_sessao == hoje:
            return [], "faltou à sessão de hoje"
        if hoje - dt.timedelta(days=3) <= dia_sessao < hoje:
            return ["falta"], ""
        return [], ""
    if not any(p in situacao for p in ("marcad", "confirm")):
        return [], ""

    confirmou = "confirm" in situacao
    if dia_sessao == hoje:
        ligar = "" if confirmou else "não confirmou a sessão de hoje"
        if sessao.hour >= HORA_CEDO and agora < sessao - dt.timedelta(minutes=30):
            return ["dia"], ligar
        return [], ligar
    if dia_sessao == amanha:
        return [("vespera" if sessao.hour >= HORA_CEDO else "vespera-cedo")], ""
    if dia_sessao < hoje:
        return [], ""

    lista = []
    if not confirmou and marcado_em and marcado_em <= agora - dt.timedelta(hours=4):
        lista.append("confirmar")
    if marcado_em and (dia_sessao - marcado_em.date()).days >= 4:
        meio = marcado_em.date() + dt.timedelta(days=(dia_sessao - marcado_em.date()).days // 2)
        if hoje >= meio:
            lista.append("meio")
    return lista, ""


def preparar(args):
    linhas, cab = es.ler_csv(args.agenda)
    col_nome = es.achar_coluna(cab, ["nome", "name", "primeiro nome"])
    col_tel = es.achar_coluna(cab, ["whatsapp", "telefone", "celular", "phone", "fone", "numero"])
    col_aut = es.achar_coluna(cab, es.COLS_AUT)
    col_sessao = es.achar_coluna(cab, ["sessao", "data da sessao", "horario", "data e hora", "reuniao"])
    col_marcado = es.achar_coluna(cab, ["marcado", "agendado em", "data do agendamento"])
    col_link = es.achar_coluna(cab, ["link", "sala"])
    col_sit = es.achar_coluna(cab, ["situacao", "status"])

    if not col_tel or not col_sessao or not col_sit:
        sys.exit("A agenda precisa das colunas whatsapp, sessao e situacao (veja o agenda-modelo.csv).")
    if not col_aut and not args.cadastro_autorizou:
        es.aviso_sem_autorizacao("cadastro do agendamento")
        return 1

    agora = dt.datetime.now()
    if args.hoje:
        agora = dt.datetime.combine(dt.date.fromisoformat(args.hoje), dt.time(9, 0))
    hoje_iso = agora.date().isoformat()

    pasta = Path(args.pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    log = es.ler_registro(pasta / NOME_LOG)
    ja_recebeu = {(l["telefone"], l["tipo"], l["sessao"]) for l in log if l.get("resultado") == "enviada"}
    recebeu_hoje = {l["telefone"] for l in log
                    if l.get("resultado") == "enviada" and l.get("data", "").startswith(hoje_iso)}
    nao_enviar = es.abrir_nao_enviar(args)

    contagem = {t: 0 for t in TIPOS}
    fora = {}
    saida, ligar = [], []
    vistos = set()

    for linha in linhas:
        nome = str(linha.get(col_nome) or "").strip() if col_nome else ""
        tel = es.normalizar_telefone(linha.get(col_tel))
        sessao = ler_data_hora(linha.get(col_sessao))
        marcado_em = ler_data_hora(linha.get(col_marcado)) if col_marcado else None
        situacao = es.sem_acento(linha.get(col_sit)).strip()
        link = str(linha.get(col_link) or "").strip() if col_link else ""

        if not sessao:
            if tel or nome:
                es.contar(fora, "sem data da sessão")
            continue
        possiveis, motivo_ligar = candidatos(situacao, sessao, marcado_em, agora)
        chave_sessao = sessao.isoformat(timespec="minutes")

        if motivo_ligar and tel:
            ligar.append({"nome": nome, "telefone": tel, "sessao": dia_e_hora(sessao),
                          "motivo": motivo_ligar})
        # O primeiro lembrete possível que a pessoa ainda não recebeu para esta sessão.
        tipo = next((t for t in possiveis if (tel, t, chave_sessao) not in ja_recebeu), "")
        if not tipo:
            continue

        motivo = ""
        if not tel:
            motivo = "telefone inválido"
        elif tel in recebeu_hoje or (tel, chave_sessao) in vistos:
            motivo = "já recebe mensagem hoje"
        elif tel in nao_enviar:
            motivo = "pediu para não receber"
        elif col_aut and not es.autorizou(linha.get(col_aut)):
            motivo = "não autorizou"

        if tel:
            vistos.add((tel, chave_sessao))
        if motivo:
            es.contar(fora, motivo)
        else:
            contagem[tipo] += 1
        saida.append({"nome": nome, "primeiro_nome": es.primeiro_nome(nome), "telefone": tel,
                      "tipo": tipo, "sessao": chave_sessao, "dia_e_hora": dia_e_hora(sessao),
                      "hora": hora_curta(sessao), "link": link,
                      "situacao": "pronto" if not motivo else "fora: " + motivo})

    destino = pasta / f"lembretes-{hoje_iso}.csv"
    es.gravar_csv(destino, saida, CAMPOS_LISTA)
    destino_ligar = pasta / f"ligar-{hoje_iso}.csv"
    es.gravar_csv(destino_ligar, ligar, ["nome", "telefone", "sessao", "motivo"])

    print(f"Lembretes de hoje: {destino.resolve()}")
    nomes = {"confirmar": "Confirmar (marcou e ficou calado)", "meio": "Meio do caminho",
             "vespera": "Véspera", "vespera-cedo": "Véspera de sessão antes das 10h",
             "dia": "No dia", "falta": "Faltou"}
    for tipo in TIPOS:
        print(f"{nomes[tipo]}: {contagem[tipo]}")
    for motivo, n in sorted(fora.items()):
        print(f"Fora da lista ({motivo}): {n}")
    print(f"Para ligar hoje: {len(ligar)} (lista em {destino_ligar.resolve()})")
    return 0


# ---------------------------------------------------------------------------
# enviar (o envio em si fica no script comum)
# ---------------------------------------------------------------------------

def enviar(args):
    es.normalizar_opcoes(args)
    agora = es.relogio(args)
    pasta = Path(args.pasta)
    hoje_iso = agora().date().isoformat()
    lista = pasta / f"lembretes-{hoje_iso}.csv"
    if not lista.exists():
        sys.exit("Rode o comando preparar hoje antes de enviar.")
    modelo = Path(args.mensagem).read_text(encoding="utf-8").strip()
    if not modelo:
        sys.exit("O arquivo da mensagem está vazio.")
    if "{link}" in modelo:
        sys.exit("Lembretes em lote não levam o link da sala: ele vai só na mensagem de 5 minutos antes.")
    # Só estes campos são trocados pelo script; o resto (ex.: {sessao}, o nome da sessão)
    # precisa vir preenchido no texto aprovado, senão sairia com as chaves para o lead.
    faltando = es.campos_do_modelo(modelo) - CAMPOS_DA_MENSAGEM
    if faltando:
        sys.exit("A mensagem ainda tem campos para preencher no texto aprovado: "
                 f"{', '.join('{' + c + '}' for c in sorted(faltando))}.")

    log = pasta / NOME_LOG
    enviados = {(l["telefone"], l["tipo"], l["sessao"]) for l in es.ler_registro(log)
                if l.get("resultado") == "enviada"}
    nao_enviar = es.abrir_nao_enviar(args)
    linhas, _ = es.ler_csv(lista)
    fila = [p for p in linhas
            if p["tipo"] == args.tipo and p["situacao"] == "pronto"
            and (p["telefone"], p["tipo"], p["sessao"]) not in enviados]

    def sessao_proxima(p, momento):
        if args.tipo == "dia" and momento >= dt.datetime.fromisoformat(p["sessao"]) - dt.timedelta(minutes=30):
            return "sessão começa em menos de 30 minutos"
        return ""

    return es.executar_leva(
        fila, args=args,
        montar_texto=lambda p: es.preencher(modelo, p),
        linha_registro=lambda p, r: {"data": dt.datetime.now().isoformat(timespec="seconds"),
                                     "tipo": args.tipo, "sessao": p["sessao"], "nome": p["nome"],
                                     "telefone": p["telefone"], "resultado": r},
        log=log, campos_log=CAMPOS_LOG,
        destino_conferencia=pasta / f"conferencia-{args.tipo}-{hoje_iso}.csv",
        nao_enviar=nao_enviar, origem=f"sdr-agendamento-whatsapp: lembrete {args.tipo}",
        rotulo_fila="deste lembrete",
        pular_antes=sessao_proxima,
        # Quem marcou hoje e ficou calado conversou hoje por definição: o "confirmar" não pula por isso.
        pular_conversa_hoje=args.tipo != "confirmar")


def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Lembretes do dia para quem marcou a sessão.")
    sub = ap.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("preparar")
    p.add_argument("--agenda", required=True, help="CSV com quem marcou (modelo: agenda-modelo.csv)")
    p.add_argument("--pasta", required=True, help="Pasta dos lembretes dentro de entregas/comercial/sdr-agendamento/")
    p.add_argument("--cadastro-autorizou", action="store_true",
                   help="Só usar depois que o aluno confirmar que o cadastro pedia autorização")
    p.add_argument("--hoje", help="Data de referência AAAA-MM-DD, só para conferência")
    es.adicionar_opcoes_lista(p)

    e = sub.add_parser("enviar")
    e.add_argument("--pasta", required=True)
    e.add_argument("--tipo", required=True, choices=TIPOS)
    e.add_argument("--mensagem", required=True, help="Arquivo .txt com a mensagem aprovada")
    es.adicionar_opcoes_envio(e)

    args = ap.parse_args()
    return preparar(args) if args.comando == "preparar" else enviar(args)


if __name__ == "__main__":
    sys.exit(main())
