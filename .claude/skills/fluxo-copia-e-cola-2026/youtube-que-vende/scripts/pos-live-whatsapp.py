#!/usr/bin/env python3
"""
Pós-live no WhatsApp com envio seguro.

Dois comandos:

  preparar  Junta as listas (inscritos, presentes, compradores), separa os 3 grupos
            (assistiu e não comprou, comprou, faltou), tira quem não autorizou,
            quem está na lista de não enviar do produto, telefone inválido e repetido.
            Grava a lista pronta em CSV e mostra só a contagem.

  enviar    Para um grupo e uma leva pequena, entrega o envio ao script comum
            (_comum/whatsapp/envio_seguro.py): lê as últimas 15 mensagens de cada
            conversa, pula quem falou de luto, doença, pagamento ou cancelamento,
            quem pediu para parar e com quem já houve conversa hoje, manda a mensagem
            aprovada e espera 2 minutos entre uma pessoa e outra. Com --simular, só
            confere e grava a lista da leva para o aluno aprovar, sem mandar nada.

A lista de quem não recebe é uma só por produto: meus-produtos/{ativo}/nao-enviar-whatsapp.csv.
A opção --nao-enviar continua aceita: a lista antiga informada é juntada à única na
primeira execução e os telefones dela continuam valendo.

Nada de nome ou telefone é impresso na tela: tudo vai para os arquivos da pasta.
As credenciais da Z-API são lidas do .env e nunca aparecem na saída.

Exemplos:
  python3 pos-live-whatsapp.py preparar --inscritos inscritos.csv \
      --presentes presentes.csv --compradores compradores.csv \
      --pasta "meus-produtos/x/entregas/youtube/pos-live/live-2026-12-10"

  python3 pos-live-whatsapp.py enviar --pasta "<mesma pasta>" --grupo assistiu \
      --mensagem "<pasta>/mensagem-assistiu-1.txt" --leva 20 --simular

Códigos de saída: 0 ok, 1 erro de uso ou de arquivo, 2 Z-API não configurada,
3 fora do horário de envio, 4 envio interrompido por erros seguidos,
7 aviso de bloqueio ou WhatsApp desconectado.
"""

import argparse
import datetime as dt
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

GRUPOS = ("assistiu", "comprou", "faltou")
CAMPOS_LISTA = ["nome", "primeiro_nome", "telefone", "grupo", "situacao"]
CAMPOS_LOG = ["data", "grupo", "mensagem", "nome", "telefone", "resultado"]


# ---------------------------------------------------------------------------
# preparar
# ---------------------------------------------------------------------------

def preparar(args):
    linhas, cab = es.ler_csv(args.inscritos)
    col_nome = es.achar_coluna(cab, ["nome", "name", "primeiro nome"])
    col_tel = es.achar_coluna(cab, es.COLS_TEL)
    col_email = es.achar_coluna(cab, es.COLS_EMAIL)
    col_aut = es.achar_coluna(cab, es.COLS_AUT)
    col_grupo = es.achar_coluna(cab, ["grupo", "perfil", "situacao", "status"])

    if not col_tel:
        sys.exit("A lista de inscritos precisa ter uma coluna de telefone ou WhatsApp.")
    if not col_aut and not args.cadastro_autorizou:
        es.aviso_sem_autorizacao("cadastro da live")
        return 1

    presentes = es.chaves_das_listas(args.presentes)
    compradores = es.chaves_das_listas(args.compradores) or set()
    nao_enviar = es.abrir_nao_enviar(args)

    contagem = {g: 0 for g in GRUPOS}
    fora, vistos, saida = {}, set(), []

    for linha in linhas:
        nome = str(linha.get(col_nome) or "").strip() if col_nome else ""
        tel = es.normalizar_telefone(linha.get(col_tel))
        chaves = es.chaves_da_linha(linha, col_tel, col_email)

        motivo = ""
        if not tel:
            motivo = "telefone inválido"
        elif tel in vistos:
            motivo = "repetido"
        elif tel in nao_enviar:
            motivo = "pediu para não receber"
        elif col_aut and not es.autorizou(linha.get(col_aut)):
            motivo = "não autorizou"

        if chaves & compradores:
            grupo = "comprou"
        elif presentes is not None:
            grupo = "assistiu" if chaves & presentes else "faltou"
        elif col_grupo:
            g = es.sem_acento(linha.get(col_grupo))
            grupo = ("comprou" if "compr" in g else
                     "faltou" if ("falt" in g or "nao assist" in g) else
                     "assistiu" if "assist" in g else "")
            if not grupo and not motivo:
                motivo = "grupo não identificado"
        else:
            grupo = ""
            if not motivo:
                motivo = "grupo não identificado"

        if tel:
            vistos.add(tel)
        if motivo:
            es.contar(fora, motivo)
        else:
            contagem[grupo] += 1
        saida.append({"nome": nome, "primeiro_nome": es.primeiro_nome(nome), "telefone": tel,
                      "grupo": grupo, "situacao": "pronto" if not motivo else "fora: " + motivo})

    destino = Path(args.pasta) / "lista-pos-live.csv"
    es.gravar_csv(destino, saida, CAMPOS_LISTA)

    print(f"Lista pronta: {destino.resolve()}")
    print(f"Assistiu e não comprou: {contagem['assistiu']}")
    print(f"Comprou: {contagem['comprou']}")
    print(f"Se inscreveu e faltou: {contagem['faltou']}")
    if presentes is None and not col_grupo:
        print("Aviso: sem lista de presença, ninguém foi separado em assistiu e faltou.")
    for motivo, n in sorted(fora.items()):
        print(f"Fora da lista ({motivo}): {n}")
    return 0


# ---------------------------------------------------------------------------
# enviar
# ---------------------------------------------------------------------------

def enviar(args):
    es.normalizar_opcoes(args)
    pasta = Path(args.pasta)
    lista = pasta / "lista-pos-live.csv"
    if not lista.exists():
        sys.exit("Rode o comando preparar antes.")
    modelo = Path(args.mensagem).read_text(encoding="utf-8").strip()
    if not modelo:
        sys.exit("O arquivo da mensagem está vazio.")
    faltando = es.campos_do_modelo(modelo) - {"primeiro_nome", "nome"}
    if faltando:
        sys.exit("A mensagem ainda tem campos para preencher no texto aprovado: "
                 f"{', '.join('{' + c + '}' for c in sorted(faltando))}.")

    nome_msg = Path(args.mensagem).stem
    log = pasta / "envios.csv"
    # Cada mensagem vai uma vez por pessoa; a sequência do grupo segue para a próxima.
    enviados = {r.get("telefone") for r in es.ler_registro(log)
                if r.get("resultado") == "enviada" and r.get("mensagem") == nome_msg}
    nao_enviar = es.abrir_nao_enviar(args)

    linhas, _ = es.ler_csv(lista)
    fila = [p for p in linhas
            if p["grupo"] == args.grupo and p["situacao"] == "pronto"
            and p["telefone"] not in enviados]

    return es.executar_leva(
        fila, args=args,
        montar_texto=lambda p: es.preencher(modelo, p),
        linha_registro=lambda p, r: {"data": dt.datetime.now().isoformat(timespec="seconds"),
                                     "grupo": args.grupo, "mensagem": nome_msg,
                                     "nome": p["nome"], "telefone": p["telefone"], "resultado": r},
        log=log, campos_log=CAMPOS_LOG,
        destino_conferencia=pasta / f"conferencia-{args.grupo}-{nome_msg}.csv",
        nao_enviar=nao_enviar, origem="youtube-que-vende: pós-live",
        rotulo_fila="deste grupo")


def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Pós-live no WhatsApp com envio seguro.")
    sub = ap.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("preparar")
    p.add_argument("--inscritos", required=True, help="CSV com nome, telefone e autorização")
    p.add_argument("--presentes", help="CSV de quem assistiu (telefone ou e-mail)")
    p.add_argument("--compradores", help="CSV de quem comprou (telefone ou e-mail)")
    p.add_argument("--pasta", required=True, help="Pasta da live dentro de entregas/youtube/pos-live/")
    p.add_argument("--cadastro-autorizou", action="store_true",
                   help="Só usar depois que o aluno confirmar que o cadastro pedia autorização")
    es.adicionar_opcoes_lista(p)

    e = sub.add_parser("enviar")
    e.add_argument("--pasta", required=True)
    e.add_argument("--grupo", required=True, choices=GRUPOS)
    e.add_argument("--mensagem", required=True, help="Arquivo .txt com a mensagem aprovada")
    es.adicionar_opcoes_envio(e)

    args = ap.parse_args()
    return preparar(args) if args.comando == "preparar" else enviar(args)


if __name__ == "__main__":
    sys.exit(main())
