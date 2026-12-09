#!/usr/bin/env python3
"""
Pós-live no WhatsApp com envio seguro.

Dois comandos:

  preparar  Junta as listas (inscritos, presentes, compradores), separa os 3 grupos
            (assistiu e não comprou, comprou, faltou), tira quem não autorizou,
            quem pediu para não receber, telefone inválido e repetido.
            Grava a lista pronta em CSV e mostra só a contagem.

  enviar    Para um grupo e uma leva pequena: lê as últimas mensagens de cada
            conversa, pula quem falou de luto, doença, pagamento ou cancelamento
            (e quem pediu para parar), manda a mensagem aprovada e espera o
            intervalo entre uma pessoa e outra. Com --simular, só confere e grava
            a lista da leva para o aluno aprovar, sem mandar nada.

Nada de nome ou telefone é impresso na tela: tudo vai para os arquivos da pasta.
As credenciais da Z-API são lidas do .env e nunca aparecem na saída.

Exemplos:
  python3 pos-live-whatsapp.py preparar --inscritos inscritos.csv \
      --presentes presentes.csv --compradores compradores.csv \
      --pasta "meus-produtos/x/entregas/youtube/pos-live/live-2026-12-10" \
      --nao-enviar "meus-produtos/x/entregas/youtube/nao-enviar.csv"

  python3 pos-live-whatsapp.py enviar --pasta "<mesma pasta>" --grupo assistiu \
      --mensagem "<pasta>/mensagem-assistiu-1.txt" --leva 20 --simular

  python3 pos-live-whatsapp.py enviar --pasta "<mesma pasta>" --grupo assistiu \
      --mensagem "<pasta>/mensagem-assistiu-1.txt" --leva 20

Códigos de saída: 0 ok, 1 erro de uso ou de arquivo, 2 Z-API não configurada,
3 fora do horário de envio, 4 envio interrompido por erros seguidos.
"""

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

GRUPOS = ("assistiu", "comprou", "faltou")

# Palavras que tiram a pessoa da leva. Comparação sem acento e em minúsculas.
ASSUNTOS_SENSIVEIS = {
    "luto": ["falec", "faleceu", "morreu", "morte", "luto", "velorio", "enterro", "sepult"],
    "doença": ["doenc", "doente", "adoec", "hospital", "internad", " uti ", "cancer",
               "quimio", "cirurgia", "diagnost", "tratamento medico", "atestado"],
    "pagamento": ["boleto", "pagamento", "cobranca", "cobrado", "pix", "cartao recusad",
                  "parcela", "estorno", "reembolso", "chargeback", "devoluc", "divida",
                  "nao consigo pagar"],
    "cancelamento": ["cancel", "desist", "nao quero mais"],
}
PEDIU_PARA_PARAR = ["parar de receber", "pare de", "para de mandar", "sair da lista",
                    "me tira", "me remove", "remover meu", "descadastr", "nao me mande",
                    "nao quero receber", "bloquear", "spam", " stop "]

VERDADEIRO = {"sim", "s", "yes", "y", "true", "1", "x", "autorizo", "aceito", "ok"}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def sem_acento(texto):
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def normalizar_telefone(bruto):
    """Devolve o telefone no formato 55DDDNUMERO ou '' quando não dá para usar."""
    digitos = re.sub(r"\D", "", str(bruto or ""))
    digitos = digitos.lstrip("0")
    if len(digitos) in (10, 11):
        digitos = "55" + digitos
    if len(digitos) in (12, 13) and digitos.startswith("55"):
        return digitos
    return ""


def achar_coluna(cabecalho, nomes):
    normal = {sem_acento(c).strip(): c for c in cabecalho}
    for nome in nomes:
        for chave, original in normal.items():
            if chave == nome or chave.startswith(nome):
                return original
    return None


def ler_csv(caminho):
    caminho = Path(caminho)
    if not caminho.exists():
        sys.exit(f"Arquivo não encontrado: {caminho.name}")
    texto = caminho.read_bytes()
    for codificacao in ("utf-8-sig", "latin-1"):
        try:
            conteudo = texto.decode(codificacao)
            break
        except UnicodeDecodeError:
            continue
    amostra = conteudo[:2000]
    separador = ";" if amostra.count(";") > amostra.count(",") else ","
    linhas = list(csv.DictReader(conteudo.splitlines(), delimiter=separador))
    return linhas, (linhas[0].keys() if linhas else [])


def chaves_da_linha(linha, col_tel, col_email):
    chaves = set()
    if col_tel:
        tel = normalizar_telefone(linha.get(col_tel))
        if tel:
            chaves.add("t:" + tel)
    if col_email:
        email = str(linha.get(col_email) or "").strip().lower()
        if "@" in email:
            chaves.add("e:" + email)
    return chaves


def chaves_da_lista(caminho):
    if not caminho:
        return None
    linhas, cab = ler_csv(caminho)
    col_tel = achar_coluna(cab, ["telefone", "whatsapp", "celular", "phone", "fone", "numero"])
    col_email = achar_coluna(cab, ["email", "e-mail"])
    if not col_tel and not col_email:
        sys.exit(f"A lista {Path(caminho).name} precisa ter coluna de telefone ou de e-mail.")
    todas = set()
    for linha in linhas:
        todas |= chaves_da_linha(linha, col_tel, col_email)
    return todas


def ler_nao_enviar(caminho):
    if not caminho or not Path(caminho).exists():
        return set()
    with open(caminho, encoding="utf-8") as f:
        return {normalizar_telefone(l.split(",")[0]) for l in f if l.strip()} - {""}


def acrescentar_nao_enviar(caminho, telefone, motivo):
    if not caminho:
        return
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "a", encoding="utf-8") as f:
        f.write(f"{telefone},{motivo},{dt.date.today().isoformat()}\n")


def carregar_env():
    """Procura o .env subindo as pastas a partir deste arquivo e da pasta atual."""
    valores = {}
    for inicio in (Path(__file__).resolve().parent, Path.cwd()):
        atual = inicio
        while True:
            candidato = atual / ".env"
            if candidato.exists():
                for linha in candidato.read_text(encoding="utf-8").splitlines():
                    if "=" in linha and not linha.lstrip().startswith("#"):
                        k, v = linha.split("=", 1)
                        valores.setdefault(k.strip(), v.strip().strip('"').strip("'"))
                return valores
            if atual.parent == atual:
                break
            atual = atual.parent
    return valores


# ---------------------------------------------------------------------------
# preparar
# ---------------------------------------------------------------------------

def preparar(args):
    linhas, cab = ler_csv(args.inscritos)
    col_nome = achar_coluna(cab, ["nome", "name", "primeiro nome"])
    col_tel = achar_coluna(cab, ["telefone", "whatsapp", "celular", "phone", "fone", "numero"])
    col_email = achar_coluna(cab, ["email", "e-mail"])
    col_aut = achar_coluna(cab, ["autoriz", "optin", "opt-in", "opt in", "consentimento",
                                 "aceita", "aceite", "lgpd"])
    col_grupo = achar_coluna(cab, ["grupo", "perfil", "situacao", "status"])

    if not col_tel:
        sys.exit("A lista de inscritos precisa ter uma coluna de telefone ou WhatsApp.")
    if not col_aut and not args.cadastro_autorizou:
        print("SEM_COLUNA_AUTORIZACAO")
        print("A lista não tem coluna de autorização. Confirme com o aluno se o cadastro "
              "avisava que ele receberia mensagens no WhatsApp e rode de novo com "
              "--cadastro-autorizou, ou peça uma lista com essa coluna.")
        return 1

    presentes = chaves_da_lista(args.presentes)
    compradores = chaves_da_lista(args.compradores) or set()
    bloqueados = ler_nao_enviar(args.nao_enviar)

    contagem = {g: 0 for g in GRUPOS}
    fora = {}
    vistos = set()
    saida = []

    for linha in linhas:
        nome = str(linha.get(col_nome) or "").strip() if col_nome else ""
        primeiro = nome.split(" ")[0].capitalize() if nome else ""
        tel = normalizar_telefone(linha.get(col_tel))
        chaves = chaves_da_linha(linha, col_tel, col_email)

        motivo = ""
        if not tel:
            motivo = "telefone inválido"
        elif tel in vistos:
            motivo = "repetido"
        elif tel in bloqueados:
            motivo = "pediu para não receber"
        elif col_aut and sem_acento(linha.get(col_aut)).strip() not in VERDADEIRO:
            motivo = "não autorizou"

        if chaves & compradores:
            grupo = "comprou"
        elif presentes is not None:
            grupo = "assistiu" if chaves & presentes else "faltou"
        elif col_grupo:
            g = sem_acento(linha.get(col_grupo))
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
            fora[motivo] = fora.get(motivo, 0) + 1
        else:
            contagem[grupo] += 1
        saida.append({"nome": nome, "primeiro_nome": primeiro, "telefone": tel,
                      "grupo": grupo, "situacao": "pronto" if not motivo else "fora: " + motivo})

    pasta = Path(args.pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / "lista-pos-live.csv"
    with open(destino, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["nome", "primeiro_nome", "telefone", "grupo", "situacao"],
                           delimiter=";")
        w.writeheader()
        w.writerows(saida)

    print(f"Lista pronta: {destino}")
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

class ZApi:
    def __init__(self, env):
        self.inst = env.get("ZAPI_INSTANCE_ID", "")
        self.token = env.get("ZAPI_TOKEN", "")
        self.client = env.get("ZAPI_CLIENT_TOKEN", "")

    def configurada(self):
        return bool(self.inst and self.token and self.client)

    def _req(self, metodo, caminho, corpo=None):
        url = f"https://api.z-api.io/instances/{self.inst}/token/{self.token}/{caminho}"
        dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
        req = urllib.request.Request(url, data=dados, method=metodo, headers={
            "Content-Type": "application/json", "Client-Token": self.client})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"null")

    def ultimas_mensagens(self, telefone, quantidade=10):
        """Devolve os textos que o contato mandou por último, ou None se não deu para ler."""
        try:
            resposta = self._req("GET", f"chat-messages/{telefone}?amount={quantidade}")
        except (urllib.error.URLError, ValueError, TimeoutError):
            return None
        if not isinstance(resposta, list):
            return None
        textos = []
        for msg in resposta:
            if not isinstance(msg, dict) or msg.get("fromMe"):
                continue
            for chave in ("text", "message", "body", "caption"):
                valor = msg.get(chave)
                if isinstance(valor, dict):
                    valor = valor.get("message") or valor.get("body") or ""
                if isinstance(valor, str) and valor:
                    textos.append(valor)
        return textos

    def enviar_texto(self, telefone, texto):
        return self._req("POST", "send-text", {"phone": telefone, "message": texto})


def motivo_para_pular(textos):
    junto = " " + sem_acento(" ".join(textos)) + " "
    for palavra in PEDIU_PARA_PARAR:
        if palavra in junto:
            return "pediu para parar"
    for assunto, palavras in ASSUNTOS_SENSIVEIS.items():
        if any(p in junto for p in palavras):
            return assunto
    return ""


def ja_enviados(log):
    if not log.exists():
        return set()
    with open(log, encoding="utf-8-sig") as f:
        return {l["telefone"] for l in csv.DictReader(f, delimiter=";") if l.get("resultado") == "enviada"}


def registrar(log, linha):
    novo = not log.exists()
    with open(log, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["data", "grupo", "mensagem", "nome", "telefone", "resultado"],
                           delimiter=";")
        if novo:
            w.writeheader()
        w.writerow(linha)


def enviar(args):
    if args.grupo not in GRUPOS:
        sys.exit("Grupo deve ser assistiu, comprou ou faltou.")
    pasta = Path(args.pasta)
    lista = pasta / "lista-pos-live.csv"
    if not lista.exists():
        sys.exit("Rode o comando preparar antes.")
    mensagem_modelo = Path(args.mensagem).read_text(encoding="utf-8").strip()
    if not mensagem_modelo:
        sys.exit("O arquivo da mensagem está vazio.")

    agora = dt.datetime.now()
    inicio, fim = (int(x) for x in args.horario.split("-"))
    if not args.simular and not (inicio <= agora.hour < fim):
        print(f"FORA_DO_HORARIO: envio só entre {inicio}h e {fim}h.")
        return 3

    zapi = ZApi(carregar_env())
    if not zapi.configurada():
        print("ZAPI_NAO_CONFIGURADA")
        return 2

    log = pasta / "envios.csv"
    enviados = ja_enviados(log)
    bloqueados = ler_nao_enviar(args.nao_enviar)
    with open(lista, encoding="utf-8-sig") as f:
        pessoas = [p for p in csv.DictReader(f, delimiter=";")
                   if p["grupo"] == args.grupo and p["situacao"] == "pronto"
                   and p["telefone"] not in enviados and p["telefone"] not in bloqueados]

    leva = pessoas[: args.leva]
    nome_msg = Path(args.mensagem).stem
    resumo = {"enviada": 0, "pulada": {}, "conferir à mão": 0, "erro": 0}
    conferencia = []
    erros_seguidos = 0

    for i, p in enumerate(leva, 1):
        textos = zapi.ultimas_mensagens(p["telefone"])
        if textos is None:
            resultado = "conferir à mão"
            resumo["conferir à mão"] += 1
        else:
            motivo = motivo_para_pular(textos)
            if motivo:
                resultado = "pulada: " + motivo
                resumo["pulada"][motivo] = resumo["pulada"].get(motivo, 0) + 1
                if motivo == "pediu para parar" and not args.simular:
                    acrescentar_nao_enviar(args.nao_enviar, p["telefone"], motivo)
            elif args.simular:
                resultado = "pode receber"
            else:
                texto = mensagem_modelo.replace("{primeiro_nome}", p["primeiro_nome"] or "").replace(" ,", ",")
                try:
                    zapi.enviar_texto(p["telefone"], texto)
                    resultado = "enviada"
                    resumo["enviada"] += 1
                    erros_seguidos = 0
                except (urllib.error.URLError, ValueError, TimeoutError):
                    resultado = "erro"
                    resumo["erro"] += 1
                    erros_seguidos += 1

        linha = {"data": dt.datetime.now().isoformat(timespec="seconds"), "grupo": args.grupo,
                 "mensagem": nome_msg, "nome": p["nome"], "telefone": p["telefone"],
                 "resultado": resultado}
        if args.simular:
            conferencia.append(linha)
        else:
            registrar(log, linha)
            print(f"{i}/{len(leva)} {resultado.split(':')[0]}", flush=True)
            if erros_seguidos >= 3:
                print("INTERROMPIDO: 3 erros seguidos no envio. Confira a conexão da Z-API.")
                return 4
            if resultado == "enviada" and i < len(leva):
                time.sleep(args.intervalo)

    if args.simular:
        destino = pasta / f"conferencia-{args.grupo}-{nome_msg}.csv"
        with open(destino, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(conferencia[0].keys()) if conferencia else
                               ["data", "grupo", "mensagem", "nome", "telefone", "resultado"], delimiter=";")
            w.writeheader()
            w.writerows(conferencia)
        print(f"Conferência da leva: {destino}")
        print(f"Podem receber: {sum(1 for c in conferencia if c['resultado'] == 'pode receber')}")
    else:
        print(f"Enviadas: {resumo['enviada']}")
        print(f"Erros: {resumo['erro']}")
    for motivo, n in sorted(resumo["pulada"].items()):
        print(f"Puladas ({motivo}): {n}")
    print(f"Para conferir à mão (não deu para ler a conversa): {resumo['conferir à mão']}")
    print(f"Ainda na fila deste grupo depois desta leva: {max(len(pessoas) - len(leva), 0)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Pós-live no WhatsApp com envio seguro.")
    sub = ap.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("preparar")
    p.add_argument("--inscritos", required=True, help="CSV com nome, telefone e autorização")
    p.add_argument("--presentes", help="CSV de quem assistiu (telefone ou e-mail)")
    p.add_argument("--compradores", help="CSV de quem comprou (telefone ou e-mail)")
    p.add_argument("--pasta", required=True, help="Pasta da live dentro de entregas/youtube/pos-live/")
    p.add_argument("--nao-enviar", help="CSV com os telefones que pediram para não receber")
    p.add_argument("--cadastro-autorizou", action="store_true",
                   help="Só usar depois que o aluno confirmar que o cadastro pedia autorização")

    e = sub.add_parser("enviar")
    e.add_argument("--pasta", required=True)
    e.add_argument("--grupo", required=True, choices=GRUPOS)
    e.add_argument("--mensagem", required=True, help="Arquivo .txt com a mensagem aprovada")
    e.add_argument("--leva", type=int, default=20)
    e.add_argument("--intervalo", type=int, default=120, help="Segundos entre uma pessoa e outra")
    e.add_argument("--horario", default="9-20", help="Faixa de horário permitida, ex.: 9-20")
    e.add_argument("--nao-enviar")
    e.add_argument("--simular", action="store_true", help="Só confere a leva, sem enviar")

    args = ap.parse_args()
    if args.comando == "enviar":
        args.leva = max(1, min(args.leva, 30))
        args.intervalo = max(args.intervalo, 120)
    return preparar(args) if args.comando == "preparar" else enviar(args)


if __name__ == "__main__":
    sys.exit(main())
