#!/usr/bin/env python3
"""
Envio seguro no WhatsApp, comum às skills do Fluxo Copia e Cola 2026.

Serve de duas formas:
  - como módulo, importado pelos scripts das skills (pós-live do YouTube, comunidade
    que renova, lembretes do SDR), que montam a lista do jeito delas e entregam o
    envio para cá;
  - como linha de comando, para qualquer lista (coprodução e qualquer outra skill que
    precise mandar a mesma mensagem, ou uma mensagem por grupo, para várias pessoas).

Regras que valem em todo envio, em qualquer skill:
  1. Só para quem autorizou e não está na lista única de "não enviar" do produto,
     meus-produtos/{ativo}/nao-enviar-whatsapp.csv. Quem pede para parar em qualquer
     skill entra nela e nunca mais recebe de nenhuma.
  2. Levas de até 20 pessoas.
  3. 2 minutos entre uma pessoa e outra, só entre 9h e 20h.
  4. Antes de cada envio, lê as últimas 15 mensagens da conversa e pula quem falou de
     luto, doença, pagamento ou cancelamento, quem pediu para parar e com quem já
     houve conversa hoje.
  5. Com --simular, só confere a leva e grava a lista para o aluno aprovar. Nada sai.
  6. Para no primeiro aviso de bloqueio ou desconexão do WhatsApp e depois de 3 erros
     seguidos no envio.

Nada de nome ou telefone é impresso na tela: tudo vai para os arquivos da pasta.
As credenciais da Z-API são lidas do .env e nunca aparecem na saída.

Comandos:

  preparar          Limpa qualquer lista (CSV com nome e telefone; colunas grupo e
                    mensagem são opcionais): tira telefone inválido, repetido, quem
                    não autorizou e quem está na lista de não enviar.

  enviar            Manda uma leva da lista pronta. A mensagem vem de --mensagem (a
                    mesma para todos), de --mensagens grupo=arquivo (uma por grupo) ou
                    da coluna mensagem da própria lista. Campos {coluna} são trocados
                    pelo valor da linha (ex.: {primeiro_nome}).

  conferir-conversa Aplica os mesmos filtros a um texto de conversa salvo num arquivo
                    (caminho do WhatsApp Web, em que o Claude lê a conversa na tela).

  registrar         Anota no registro um envio feito pelo WhatsApp Web. Quem pediu
                    para parar entra na lista de não enviar.

  nao-enviar        Mostra o tamanho da lista única, confere se um telefone está nela
                    ou acrescenta um telefone.

Exemplos:
  python3 envio_seguro.py preparar --lista "<pasta>/lista.csv" --saida "<pasta>/lista-pronta.csv"
  python3 envio_seguro.py enviar --lista "<pasta>/lista-pronta.csv" \
      --mensagem "<pasta>/mensagem.txt" --leva 20 --simular
  python3 envio_seguro.py enviar --lista "<pasta>/lista-pronta.csv" \
      --mensagens comprou="<pasta>/m-comprou.txt" convite="<pasta>/m-convite.txt" --leva 20

Códigos de saída: 0 ok, 1 erro de uso ou de arquivo, 2 Z-API não configurada,
3 fora do horário de envio, 4 envio interrompido por erros seguidos,
5 autorização não confirmada, 7 aviso de bloqueio ou WhatsApp desconectado.
"""

import argparse
import csv
import datetime as dt
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Regras
# ---------------------------------------------------------------------------

LEVA_MAXIMA = 20
INTERVALO_MINIMO = 120          # segundos entre uma pessoa e outra
HORARIO_PERMITIDO = (9, 20)     # das 9h às 20h; o aluno só pode estreitar
MENSAGENS_LIDAS = 15            # mensagens da conversa lidas antes de cada envio
ERROS_SEGUIDOS_MAXIMO = 3

NOME_NAO_ENVIAR = "nao-enviar-whatsapp.csv"
# Listas antigas, uma por skill, juntadas na lista única na primeira execução.
LISTAS_ANTIGAS = (
    "entregas/youtube/nao-enviar.csv",
    "entregas/comunidade/nao-enviar.csv",
    "entregas/comercial/nao-enviar.csv",
    "entregas/coproducao/nao-enviar.csv",
)

# Palavras que tiram a pessoa da leva. Comparação sem acento e em minúsculas.
ASSUNTOS_SENSIVEIS = {
    "luto": ["falec", "morreu", "morte", "luto", "velorio", "enterro", "sepult",
             "perdi meu", "perdi minha"],
    "doença": ["doenc", "doente", "adoec", "hospital", "internad", " uti ", "cancer", "quimio",
               "cirurgia", "diagnost", "tratamento medico", "atestado"],
    "pagamento": ["boleto", "pagamento", "cobranca", "cobrado", "pix", "cartao recusad", "parcela",
                  "estorno", "reembolso", "chargeback", "devoluc", "divida", "nao consigo pagar",
                  "desempreg", "apertad"],
    "cancelamento": ["cancel", "desist", "nao quero mais", "nao vou renovar", "nao vou continuar"],
}
PEDIU_PARA_PARAR = ["parar de receber", "pare de", "para de mandar", "sair da lista", "me tira",
                    "me remove", "remover meu", "descadastr", "nao me mande", "nao quero receber",
                    "bloquear", "spam", " stop ", " sair "]
# Palavras que, na resposta do WhatsApp, indicam bloqueio, restrição ou desconexão.
SINAIS_DE_BLOQUEIO = ["bloque", "banid", "banned", "blocked", "restrict", "restring", "desconect",
                      "disconnected", "not connected", "nao conectad", "spam", "verific",
                      "logged out", "logout"]

VERDADEIRO = {"sim", "s", "yes", "y", "true", "1", "x", "autorizo", "aceito", "ok"}

COLS_NOME = ["nome", "name", "cliente", "assinante", "comprador", "primeiro nome"]
COLS_TEL = ["telefone", "whatsapp", "celular", "phone", "fone", "numero", "contato"]
COLS_EMAIL = ["email", "e-mail", "e mail"]
COLS_AUT = ["autoriz", "optin", "opt-in", "opt in", "consentimento", "aceita", "aceite", "lgpd"]
COLS_GRUPO = ["grupo", "perfil", "segmento", "lista"]
COLS_MENSAGEM = ["mensagem", "texto", "message"]

# Saída do comando enviar
OK, ERRO, SEM_ZAPI, FORA_DO_HORARIO, INTERROMPIDO, SEM_AUTORIZACAO, BLOQUEIO = 0, 1, 2, 3, 4, 5, 7


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def sem_acento(texto):
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def slug_coluna(nome):
    return re.sub(r"[^a-z0-9]+", "_", sem_acento(nome)).strip("_")


def normalizar_telefone(bruto):
    """Devolve o telefone no formato 55DDDNUMERO ou '' quando não dá para usar."""
    texto = str(bruto or "").strip()
    digitos = re.sub(r"\D", "", texto).lstrip("0")
    if texto.startswith("+") and not digitos.startswith("55"):
        return ""  # número de outro país, escrito com o código do país
    if len(digitos) in (10, 11):
        digitos = "55" + digitos
    if len(digitos) in (12, 13) and digitos.startswith("55"):
        return digitos
    return ""


def primeiro_nome(nome):
    nome = str(nome or "").strip()
    return nome.split(" ")[0].capitalize() if nome else ""


def autorizou(valor):
    return sem_acento(valor).strip() in VERDADEIRO


def achar_coluna(cabecalho, nomes):
    """Acha a coluna pelo nome exato ou pelo começo; se não achar, por um trecho do nome."""
    normal = {sem_acento(c).strip(): c for c in cabecalho if c is not None}
    for nome in nomes:
        for chave, original in normal.items():
            if chave == nome or chave.startswith(nome):
                return original
    for nome in nomes:
        for chave, original in normal.items():
            if nome in chave:
                return original
    return None


def ler_csv(caminho):
    """Lê CSV com vírgula ou ponto e vírgula, em UTF-8 ou Latin-1. Devolve (linhas, cabeçalho)."""
    caminho = Path(caminho)
    if not caminho.exists():
        sys.exit(f"Arquivo não encontrado: {caminho.name}")
    bruto = caminho.read_bytes()
    conteudo = ""
    for codificacao in ("utf-8-sig", "latin-1"):
        try:
            conteudo = bruto.decode(codificacao)
            break
        except UnicodeDecodeError:
            continue
    amostra = conteudo[:2000]
    separador = ";" if amostra.count(";") > amostra.count(",") else ","
    leitor = csv.DictReader(conteudo.splitlines(), delimiter=separador)
    linhas = list(leitor)
    return linhas, list(leitor.fieldnames or [])


def gravar_csv(destino, linhas, campos):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(linhas)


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


def chaves_das_listas(caminhos):
    """Junta telefones e e-mails de uma ou mais listas. None quando nenhuma lista foi dada."""
    if not caminhos:
        return None
    if isinstance(caminhos, (str, Path)):
        caminhos = [caminhos]
    todas = set()
    for caminho in caminhos:
        linhas, cab = ler_csv(caminho)
        col_tel = achar_coluna(cab, COLS_TEL)
        col_email = achar_coluna(cab, COLS_EMAIL)
        if not col_tel and not col_email:
            sys.exit(f"A lista {Path(caminho).name} precisa ter coluna de telefone ou de e-mail.")
        for linha in linhas:
            todas |= chaves_da_linha(linha, col_tel, col_email)
    return todas


def aviso_sem_autorizacao(onde="cadastro", opcao="--cadastro-autorizou"):
    print("SEM_COLUNA_AUTORIZACAO")
    print(f"A lista não tem coluna de autorização. Confirme com o aluno se o {onde} avisava que a "
          f"pessoa receberia mensagens no WhatsApp e rode de novo com {opcao}, ou peça uma lista "
          "com essa coluna.")


def contar(contagem, motivo):
    contagem[motivo] = contagem.get(motivo, 0) + 1


# ---------------------------------------------------------------------------
# Raiz do projeto, produto ativo e .env
# ---------------------------------------------------------------------------

def _pastas_de_busca():
    """Pasta atual primeiro (de onde o aluno roda), depois a pasta deste arquivo."""
    vistas = []
    for inicio in (Path.cwd(), Path(__file__).resolve().parent):
        inicio = inicio.resolve()
        for pasta in (inicio, *inicio.parents):
            if pasta not in vistas:
                vistas.append(pasta)
    return vistas


def achar_raiz():
    """Raiz do projeto: a primeira pasta, subindo, que tem meus-produtos/.ativo."""
    for pasta in _pastas_de_busca():
        if (pasta / "meus-produtos" / ".ativo").is_file():
            return pasta
    return None


def produto_ativo(raiz):
    arquivo = Path(raiz) / "meus-produtos" / ".ativo"
    return arquivo.read_text(encoding="utf-8").strip() if arquivo.is_file() else ""


def ler_credenciais_zapi():
    """Lê só as 3 chaves da Z-API do .env, sem imprimir nada."""
    chaves = ("ZAPI_INSTANCE_ID", "ZAPI_TOKEN", "ZAPI_CLIENT_TOKEN")
    for pasta in _pastas_de_busca():
        candidato = pasta / ".env"
        if candidato.is_file():
            valores = {}
            for linha in candidato.read_text(encoding="utf-8").splitlines():
                if "=" not in linha or linha.lstrip().startswith("#"):
                    continue
                k, v = linha.split("=", 1)
                if k.strip() in chaves:
                    valores[k.strip()] = v.strip().strip('"').strip("'")
            return valores
    return {}


# ---------------------------------------------------------------------------
# Lista única de "não enviar"
# ---------------------------------------------------------------------------

class SemProdutoAtivo(Exception):
    pass


class ListaNaoEnviar:
    """meus-produtos/{ativo}/nao-enviar-whatsapp.csv: telefone, motivo, data, origem."""

    CAMPOS = ["telefone", "motivo", "data", "origem"]

    def __init__(self, caminho, extras=()):
        self.caminho = Path(caminho)
        self.extras = [Path(e) for e in extras if e]
        self.juntadas = 0
        self._telefones = None

    @classmethod
    def do_produto(cls, produto=None, legado=None, raiz=None):
        """Abre a lista única do produto. `legado` é uma lista antiga passada pela skill:
        os telefones dela continuam valendo, mas tudo que é novo vai para a lista única."""
        raiz = Path(raiz) if raiz else achar_raiz()
        slug = produto or (produto_ativo(raiz) if raiz else "")
        if raiz and slug and (raiz / "meus-produtos" / slug).is_dir():
            pasta = raiz / "meus-produtos" / slug
            lista = cls(pasta / NOME_NAO_ENVIAR, extras=[legado] if legado else [])
            lista._juntar_antigas(pasta, legado)
            return lista
        if legado:
            return cls(legado)
        raise SemProdutoAtivo("Não encontrei o produto ativo em meus-produtos/.ativo.")

    @staticmethod
    def _ler(caminho):
        """Devolve {telefone: linha} de uma lista nova (com cabeçalho) ou antiga (sem)."""
        caminho = Path(caminho)
        if not caminho.is_file():
            return {}
        saida = {}
        texto = caminho.read_text(encoding="utf-8-sig", errors="replace")
        for bruta in texto.splitlines():
            if not bruta.strip():
                continue
            partes = [p.strip() for p in re.split(r"[;,]", bruta)]
            tel = normalizar_telefone(partes[0])
            if not tel:
                continue  # cabeçalho ou linha sem telefone
            saida.setdefault(tel, {"telefone": tel,
                                   "motivo": partes[1] if len(partes) > 1 else "",
                                   "data": partes[2] if len(partes) > 2 else "",
                                   "origem": partes[3] if len(partes) > 3 else ""})
        return saida

    def _juntar_antigas(self, pasta, legado):
        """Na primeira execução (lista única ainda não existe), junta as listas antigas."""
        if self.caminho.exists():
            return
        candidatas = [pasta / rel for rel in LISTAS_ANTIGAS]
        entregas = pasta / "entregas"
        if entregas.is_dir():
            candidatas += sorted(entregas.rglob("nao-enviar*.csv"))
        if legado:
            candidatas.append(Path(legado))
        juntas, vistas = {}, set()
        for arquivo in candidatas:
            arquivo = Path(arquivo)
            chave = str(arquivo.resolve()).lower()
            if chave in vistas or not arquivo.is_file():
                continue
            vistas.add(chave)
            try:
                origem = arquivo.resolve().relative_to(pasta.resolve()).as_posix()
            except ValueError:
                origem = arquivo.name
            for tel, linha in self._ler(arquivo).items():
                if tel not in juntas:
                    linha["origem"] = linha["origem"] or f"lista antiga: {origem}"
                    juntas[tel] = linha
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        with open(self.caminho, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=self.CAMPOS)
            w.writeheader()
            w.writerows(juntas.values())
        self.juntadas = len(juntas)

    @property
    def telefones(self):
        if self._telefones is None:
            todos = set(self._ler(self.caminho))
            for extra in self.extras:
                todos |= set(self._ler(extra))
            self._telefones = todos
        return self._telefones

    def __contains__(self, telefone):
        return normalizar_telefone(telefone) in self.telefones

    def __len__(self):
        return len(self.telefones)

    def adicionar(self, telefone, motivo, origem=""):
        tel = normalizar_telefone(telefone)
        if not tel or tel in self.telefones:
            return False
        novo = not self.caminho.exists()
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        with open(self.caminho, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=self.CAMPOS)
            if novo:
                w.writeheader()
            w.writerow({"telefone": tel, "motivo": motivo, "data": dt.date.today().isoformat(),
                        "origem": origem})
        self.telefones.add(tel)
        return True


def abrir_nao_enviar(args, origem_aviso=True):
    """Abre a lista única a partir das opções --produto e --nao-enviar. Sai com erro se não der."""
    try:
        lista = ListaNaoEnviar.do_produto(getattr(args, "produto", None),
                                          getattr(args, "nao_enviar", None))
    except SemProdutoAtivo as erro:
        sys.exit(f"{erro} Rode a partir da pasta do projeto ou informe --produto.")
    if origem_aviso and lista.juntadas:
        print(f"Lista de não enviar unificada: {lista.juntadas} telefones das listas antigas "
              f"foram juntados em {lista.caminho.name}.")
    return lista


# ---------------------------------------------------------------------------
# Leitura das conversas e filtros
# ---------------------------------------------------------------------------

class Conversa:
    """Últimas mensagens de uma conversa: textos do contato, se houve conversa hoje
    (de qualquer lado) e os momentos das mensagens do contato."""

    def __init__(self, textos, conversou_hoje, momentos):
        self.textos = textos
        self.conversou_hoje = conversou_hoje
        self.momentos = momentos


def _momento(msg):
    for chave in ("momment", "moment", "timestamp"):
        bruto = msg.get(chave)
        if bruto in (None, ""):
            continue
        try:
            numero = float(bruto)
            return dt.datetime.fromtimestamp(numero / 1000 if numero > 1e12 else numero)
        except (TypeError, ValueError, OSError):
            try:
                return dt.datetime.fromisoformat(str(bruto))
            except ValueError:
                continue
    return None


def _texto(msg):
    for chave in ("text", "message", "body", "caption"):
        valor = msg.get(chave)
        if isinstance(valor, dict):
            valor = valor.get("message") or valor.get("body") or ""
        if isinstance(valor, str) and valor:
            return valor
    return ""


def montar_conversa(mensagens, hoje):
    """Transforma a lista de mensagens (formato da Z-API) numa Conversa."""
    textos, conversou_hoje, momentos = [], False, []
    for msg in mensagens:
        if not isinstance(msg, dict):
            continue
        quando = _momento(msg)
        if quando and quando.date() == hoje:
            conversou_hoje = True
        if msg.get("fromMe"):
            continue
        if quando:
            momentos.append(quando)
        texto = _texto(msg)
        if texto:
            textos.append(texto)
    return Conversa(textos, conversou_hoje, momentos)


def motivo_para_pular(textos):
    """'' quando pode receber; senão o motivo (pediu para parar vem primeiro)."""
    junto = " " + re.sub(r"\s+", " ", sem_acento(" ".join(textos))) + " "
    junto = re.sub(r"[^\w\s]", " ", junto)
    junto = re.sub(r"\s+", " ", junto)
    for palavra in PEDIU_PARA_PARAR:
        if palavra in junto:
            return "pediu para parar"
    for assunto, palavras in ASSUNTOS_SENSIVEIS.items():
        if any(p in junto for p in palavras):
            return assunto
    return ""


def tem_sinal_de_bloqueio(texto):
    t = sem_acento(texto)
    return any(s in t for s in SINAIS_DE_BLOQUEIO)


# ---------------------------------------------------------------------------
# Z-API e cliente de teste
# ---------------------------------------------------------------------------

class AvisoDeBloqueio(Exception):
    pass


class ErroDeEnvio(Exception):
    pass


class ZApi:
    def __init__(self, credenciais=None):
        credenciais = credenciais if credenciais is not None else ler_credenciais_zapi()
        self._inst = credenciais.get("ZAPI_INSTANCE_ID", "")
        self._token = credenciais.get("ZAPI_TOKEN", "")
        self._client = credenciais.get("ZAPI_CLIENT_TOKEN", "")

    def __repr__(self):
        return "ZApi(credenciais ocultas)"

    def configurada(self):
        return bool(self._inst and self._token and self._client)

    def _req(self, metodo, caminho, corpo=None):
        url = f"https://api.z-api.io/instances/{self._inst}/token/{self._token}/{caminho}"
        dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
        req = urllib.request.Request(url, data=dados, method=metodo, headers={
            "Content-Type": "application/json", "Client-Token": self._client})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"null")

    def situacao(self):
        """(conectado, motivo). conectado None quando não deu para ler a situação."""
        try:
            resposta = self._req("GET", "status")
        except (urllib.error.URLError, ValueError, TimeoutError):
            return None, "não deu para ler a situação"
        if not isinstance(resposta, dict):
            return None, "resposta inesperada"
        if resposta.get("connected") is False:
            return False, "WhatsApp desconectado"
        if resposta.get("smartphoneConnected") is False:
            return False, "celular sem conexão"
        return True, ""

    def ler_conversa(self, telefone, hoje, quantidade=MENSAGENS_LIDAS):
        try:
            resposta = self._req("GET", f"chat-messages/{telefone}?amount={quantidade}")
        except (urllib.error.URLError, ValueError, TimeoutError):
            return None
        if not isinstance(resposta, list):
            return None
        return montar_conversa(resposta, hoje)

    def enviar_texto(self, telefone, texto):
        try:
            resposta = self._req("POST", "send-text", {"phone": telefone, "message": texto})
        except urllib.error.HTTPError as erro:
            try:
                corpo = erro.read().decode("utf-8", errors="replace")
            except Exception:
                corpo = ""
            if tem_sinal_de_bloqueio(corpo):
                raise AvisoDeBloqueio("aviso de bloqueio na resposta do envio")
            raise ErroDeEnvio(f"erro {erro.code}")
        except (urllib.error.URLError, ValueError, TimeoutError):
            raise ErroDeEnvio("sem resposta")
        if isinstance(resposta, dict) and resposta.get("error"):
            if tem_sinal_de_bloqueio(str(resposta.get("error"))):
                raise AvisoDeBloqueio("aviso de bloqueio na resposta do envio")
            raise ErroDeEnvio("erro na resposta")
        return resposta

    # Usados pela comunidade (participantes dos grupos)
    def grupos(self):
        encontrados, pagina = [], 1
        while pagina <= 50:
            lote = self._req("GET", f"chats?page={pagina}&pageSize=100")
            if not isinstance(lote, list) or not lote:
                break
            for chat in lote:
                if isinstance(chat, dict) and (chat.get("isGroup") or
                                               str(chat.get("phone", "")).endswith("-group")):
                    encontrados.append({"id": chat.get("phone", ""), "nome": chat.get("name", "")})
            pagina += 1
        return encontrados

    def participantes(self, grupo_id):
        meta = self._req("GET", f"group-metadata/{urllib.parse.quote(grupo_id)}")
        if not isinstance(meta, dict):
            return []
        return [p.get("phone", "") for p in meta.get("participants", []) if isinstance(p, dict)]


class ClienteTeste:
    """Cliente sem internet, só para teste. Lê conversas inventadas de um JSON e anota
    os "envios" num arquivo ao lado, sem mandar nada a ninguém.

    Formato do JSON:
      {"conversas": {"5511900000001": [{"de": "contato" | "eu", "texto": "...",
                                        "quando": "hoje" | "AAAA-MM-DDTHH:MM"}]},
       "sem_leitura": ["55..."],          conversa que não dá para ler
       "erro_no_envio": ["55..."],        envio que falha
       "bloqueio_depois_de": 3}           depois de N envios, o WhatsApp avisa bloqueio
    """

    def __init__(self, caminho, agora):
        self.caminho = Path(caminho)
        self.dados = json.loads(self.caminho.read_text(encoding="utf-8"))
        self.agora = agora
        self.saida = self.caminho.with_name(self.caminho.stem + "-enviadas.jsonl")
        self.enviadas = 0

    def configurada(self):
        return True

    def situacao(self):
        limite = self.dados.get("bloqueio_depois_de")
        if limite is not None and self.enviadas >= int(limite):
            return False, "WhatsApp desconectado"
        return True, ""

    def ler_conversa(self, telefone, hoje, quantidade=MENSAGENS_LIDAS):
        if telefone in self.dados.get("sem_leitura", []):
            return None
        mensagens = []
        for m in self.dados.get("conversas", {}).get(telefone, [])[-quantidade:]:
            quando = m.get("quando", "")
            momento = (self.agora().replace(hour=8, minute=0) if quando == "hoje"
                       else dt.datetime.fromisoformat(quando) if quando else None)
            mensagens.append({"fromMe": m.get("de") == "eu", "text": m.get("texto", ""),
                              "moment": momento.timestamp() if momento else None})
        return montar_conversa(mensagens, hoje)

    def enviar_texto(self, telefone, texto):
        if telefone in self.dados.get("erro_no_envio", []):
            raise ErroDeEnvio("erro de teste")
        self.enviadas += 1
        with open(self.saida, "a", encoding="utf-8") as f:
            f.write(json.dumps({"telefone": telefone, "texto": texto}, ensure_ascii=False) + "\n")
        return {"ok": True}


# ---------------------------------------------------------------------------
# Opções comuns de envio
# ---------------------------------------------------------------------------

def adicionar_opcoes_envio(parser, leva_padrao=LEVA_MAXIMA):
    """Opções que todo comando de envio aceita, em qualquer skill."""
    parser.add_argument("--leva", type=int, default=leva_padrao,
                        help=f"Pessoas por leva (máximo {LEVA_MAXIMA})")
    parser.add_argument("--intervalo", type=int, default=INTERVALO_MINIMO,
                        help="Segundos entre uma pessoa e outra (mínimo 120)")
    parser.add_argument("--horario", default=f"{HORARIO_PERMITIDO[0]}-{HORARIO_PERMITIDO[1]}",
                        help="Faixa de horário, dentro de 9-20 (ex.: 10-18)")
    parser.add_argument("--simular", action="store_true", help="Só confere a leva, sem enviar")
    adicionar_opcoes_lista(parser)
    parser.add_argument("--conversas-teste", help=argparse.SUPPRESS)
    parser.add_argument("--agora", help=argparse.SUPPRESS)


def adicionar_opcoes_lista(parser):
    if not any("--produto" in a.option_strings for a in parser._actions):
        parser.add_argument("--produto", help="Slug do produto (padrão: o produto ativo)")
    if not any("--nao-enviar" in a.option_strings for a in parser._actions):
        parser.add_argument("--nao-enviar",
                            help="Lista antiga de não enviar (opcional: a lista única do produto "
                                 "é usada sempre)")


def normalizar_opcoes(args):
    """Aplica os limites das regras. No modo de teste, o intervalo pode ser zero."""
    teste = bool(getattr(args, "conversas_teste", None))
    args.leva = max(1, min(args.leva, LEVA_MAXIMA))
    args.intervalo = max(args.intervalo, 0 if teste else INTERVALO_MINIMO)
    try:
        inicio, fim = (int(x) for x in str(args.horario).split("-"))
    except ValueError:
        sys.exit("Horário no formato início-fim, ex.: 9-20.")
    args.horario = (max(inicio, HORARIO_PERMITIDO[0]), min(fim, HORARIO_PERMITIDO[1]))
    if args.agora and not teste:
        sys.exit("--agora só vale no modo de teste.")
    return args


def relogio(args):
    """Função que devolve o momento atual (fixo no modo de teste com --agora)."""
    if getattr(args, "agora", None):
        fixo = dt.datetime.fromisoformat(args.agora)
        return lambda: fixo
    return dt.datetime.now


def criar_cliente(args, agora):
    """Z-API de verdade, ou o cliente de teste com --conversas-teste. None se não configurada."""
    if getattr(args, "conversas_teste", None):
        return ClienteTeste(args.conversas_teste, agora)
    zapi = ZApi()
    return zapi if zapi.configurada() else None


# ---------------------------------------------------------------------------
# Registro de envios
# ---------------------------------------------------------------------------

def ler_registro(log):
    log = Path(log)
    if not log.exists():
        return []
    with open(log, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def anotar(log, linha, campos):
    log = Path(log)
    novo = not log.exists()
    if not novo:
        with open(log, encoding="utf-8-sig") as f:
            cabecalho = next(csv.reader(f, delimiter=";"), None)
        if cabecalho:
            campos = cabecalho
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";", extrasaction="ignore")
        if novo:
            w.writeheader()
        w.writerow(linha)


# ---------------------------------------------------------------------------
# A leva
# ---------------------------------------------------------------------------

def executar_leva(fila, *, args, montar_texto, linha_registro, log, campos_log,
                  destino_conferencia, nao_enviar, origem, rotulo_fila="",
                  pular_antes=None, pular_conversa_hoje=True):
    """Manda (ou só confere, com --simular) uma leva da fila e imprime o resumo.

    fila                 pessoas já filtradas pela skill (cada uma com 'telefone')
    montar_texto(p)      texto final para a pessoa
    linha_registro(p, r) linha do registro para a pessoa com o resultado r
    pular_antes(p, now)  motivo para pular antes de ler a conversa, ou ''
    pular_conversa_hoje  bool ou função(p) -> bool
    Devolve o código de saída.
    """
    agora = relogio(args)
    inicio, fim = args.horario
    if not args.simular and not (inicio <= agora().hour < fim):
        print(f"FORA_DO_HORARIO: envio só entre {inicio}h e {fim}h.")
        return FORA_DO_HORARIO

    cliente = criar_cliente(args, agora)
    if cliente is None:
        print("ZAPI_NAO_CONFIGURADA")
        return SEM_ZAPI

    fila = [p for p in fila if p["telefone"] not in nao_enviar]
    leva = fila[: args.leva]
    resumo = {"enviada": 0, "pulada": {}, "conferir à mão": 0, "erro": 0}
    conferencia, erros_seguidos = [], 0

    if not args.simular and leva:
        conectado, motivo = cliente.situacao()
        if conectado is False:
            print(f"BLOQUEIO_OU_DESCONEXAO: {motivo}. Nada foi enviado. Confira o WhatsApp "
                  "no celular antes de qualquer nova leva.")
            return BLOQUEIO

    def fechar(codigo):
        if args.simular:
            gravar_csv(destino_conferencia, conferencia, campos_log)
            print(f"Conferência da leva: {Path(destino_conferencia).resolve()}")
            print(f"Podem receber: {sum(1 for c in conferencia if c['resultado'] == 'pode receber')}")
        else:
            print(f"Enviadas: {resumo['enviada']}")
            print(f"Erros: {resumo['erro']}")
            print(f"Registro: {Path(log).resolve()}")
        for motivo_, n in sorted(resumo["pulada"].items()):
            print(f"Puladas ({motivo_}): {n}")
        print(f"Para conferir à mão (não deu para ler a conversa): {resumo['conferir à mão']}")
        print(f"Ainda na fila{(' ' + rotulo_fila) if rotulo_fila else ''} depois desta leva: "
              f"{max(len(fila) - len(leva), 0)}")
        return codigo

    for i, p in enumerate(leva, 1):
        resultado = ""
        motivo = pular_antes(p, agora()) if pular_antes else ""
        if motivo:
            resultado = "pulada: " + motivo
            contar(resumo["pulada"], motivo)
        else:
            conversa = cliente.ler_conversa(p["telefone"], agora().date())
            if conversa is None:
                resultado = "conferir à mão"
                resumo["conferir à mão"] += 1
            else:
                checar_hoje = (pular_conversa_hoje(p) if callable(pular_conversa_hoje)
                               else pular_conversa_hoje)
                motivo = motivo_para_pular(conversa.textos) or (
                    "já conversou hoje" if checar_hoje and conversa.conversou_hoje else "")
                if motivo:
                    resultado = "pulada: " + motivo
                    contar(resumo["pulada"], motivo)
                    if motivo == "pediu para parar" and not args.simular:
                        nao_enviar.adicionar(p["telefone"], motivo, origem)
                elif args.simular:
                    resultado = "pode receber"
                else:
                    conectado, motivo_bloqueio = cliente.situacao()
                    if conectado is False:
                        anotar(log, linha_registro(p, "não enviada: " + motivo_bloqueio), campos_log)
                        print(f"BLOQUEIO_OU_DESCONEXAO: {motivo_bloqueio}. Envio parado na pessoa "
                              f"{i} de {len(leva)}.")
                        fechar(BLOQUEIO)
                        return BLOQUEIO
                    try:
                        cliente.enviar_texto(p["telefone"], montar_texto(p))
                        resultado = "enviada"
                        resumo["enviada"] += 1
                        erros_seguidos = 0
                    except AvisoDeBloqueio as aviso:
                        anotar(log, linha_registro(p, "erro: aviso de bloqueio"), campos_log)
                        print(f"BLOQUEIO_OU_DESCONEXAO: {aviso}. Envio parado na pessoa {i} de "
                              f"{len(leva)}.")
                        resumo["erro"] += 1
                        fechar(BLOQUEIO)
                        return BLOQUEIO
                    except ErroDeEnvio:
                        resultado = "erro"
                        resumo["erro"] += 1
                        erros_seguidos += 1

        linha = linha_registro(p, resultado)
        if args.simular:
            conferencia.append(linha)
            continue
        anotar(log, linha, campos_log)
        print(f"{i}/{len(leva)} {resultado.split(':')[0]}", flush=True)
        if erros_seguidos >= ERROS_SEGUIDOS_MAXIMO:
            print("INTERROMPIDO: 3 erros seguidos no envio. Confira a conexão no /configurar-zapi.")
            fechar(INTERROMPIDO)
            return INTERROMPIDO
        if resultado == "enviada" and i < len(leva):
            time.sleep(args.intervalo)
            if agora().hour >= fim:
                print(f"FORA_DO_HORARIO: passou das {fim}h. O resto da leva fica para amanhã.")
                fechar(FORA_DO_HORARIO)
                return FORA_DO_HORARIO

    return fechar(OK)


def preencher(modelo, pessoa):
    """Troca {campo} pelo valor da pessoa. Campo sem valor vira vazio."""
    def troca(m):
        return str(pessoa.get(m.group(1)) or "")
    texto = re.sub(r"\{([a-z0-9_]+)\}", troca, modelo)
    return re.sub(r"[ \t]+([,.!?])", r"\1", texto).strip()


def campos_do_modelo(modelo):
    return set(re.findall(r"\{([a-z0-9_]+)\}", modelo))


# ---------------------------------------------------------------------------
# Comandos da linha de comando
# ---------------------------------------------------------------------------

def cmd_preparar(args):
    linhas, cab = ler_csv(args.lista)
    col_nome = achar_coluna(cab, COLS_NOME)
    col_tel = achar_coluna(cab, COLS_TEL)
    col_email = achar_coluna(cab, COLS_EMAIL)
    col_aut = achar_coluna(cab, COLS_AUT)
    col_grupo = achar_coluna(cab, COLS_GRUPO)
    col_msg = achar_coluna(cab, COLS_MENSAGEM)
    if not col_tel:
        sys.exit("A lista precisa ter uma coluna de telefone ou WhatsApp.")
    if not col_aut and not args.cadastro_autorizou:
        aviso_sem_autorizacao()
        return SEM_AUTORIZACAO

    nao_enviar = abrir_nao_enviar(args)
    usadas = {c for c in (col_nome, col_tel, col_aut, col_grupo, col_msg) if c}
    extras = []
    for c in cab:
        s = slug_coluna(c)
        if c not in usadas and s and s not in extras:
            extras.append(s)

    vistos, saida, fora, prontos = set(), [], {}, {}
    for linha in linhas:
        nome = str(linha.get(col_nome) or "").strip() if col_nome else ""
        tel = normalizar_telefone(linha.get(col_tel))
        grupo = (str(linha.get(col_grupo) or "").strip() if col_grupo else "") or (args.grupo_padrao or "")
        motivo = ""
        if not tel:
            motivo = "telefone inválido"
        elif tel in vistos:
            motivo = "repetido"
        elif tel in nao_enviar:
            motivo = "pediu para não receber"
        elif col_aut and not autorizou(linha.get(col_aut)):
            motivo = "não autorizou"
        if tel:
            vistos.add(tel)
        if motivo:
            contar(fora, motivo)
        else:
            contar(prontos, grupo or "sem grupo")
        registro = {"nome": nome, "primeiro_nome": primeiro_nome(nome), "telefone": tel,
                    "grupo": grupo, "mensagem": str(linha.get(col_msg) or "").strip() if col_msg else "",
                    "situacao": "pronto" if not motivo else "fora: " + motivo}
        for c in cab:
            s = slug_coluna(c)
            if s in extras and s not in registro:
                registro[s] = str(linha.get(c) or "").strip()
        if col_email and "email" not in registro:
            registro["email"] = str(linha.get(col_email) or "").strip()
        saida.append(registro)

    campos = ["nome", "primeiro_nome", "telefone", "grupo", "mensagem", "situacao"]
    campos += [e for e in extras + (["email"] if col_email else []) if e not in campos]
    gravar_csv(args.saida, saida, campos)
    print(f"Lista pronta: {Path(args.saida).resolve()}")
    for grupo, n in sorted(prontos.items()):
        print(f"Prontos ({grupo}): {n}")
    for motivo, n in sorted(fora.items()):
        print(f"Fora da lista ({motivo}): {n}")
    return OK


CAMPOS_LOG_GERAL = ["data", "grupo", "mensagem", "nome", "telefone", "resultado"]


def cmd_enviar(args):
    normalizar_opcoes(args)
    lista = Path(args.lista)
    linhas, cab = ler_csv(lista)
    if "telefone" not in cab:
        sys.exit("Rode o comando preparar antes: a lista pronta tem a coluna telefone.")

    modelos = {}
    for item in args.mensagens or []:
        if "=" not in item:
            sys.exit("Use --mensagens grupo=arquivo.txt")
        grupo, arquivo = item.split("=", 1)
        modelos[grupo.strip()] = Path(arquivo)
    padrao = Path(args.mensagem) if args.mensagem else None
    if not padrao and not modelos and "mensagem" not in cab:
        sys.exit("Informe --mensagem, --mensagens grupo=arquivo ou uma coluna mensagem na lista.")

    textos = {}
    for chave, arquivo in list(modelos.items()) + ([("*", padrao)] if padrao else []):
        texto = arquivo.read_text(encoding="utf-8").strip()
        if not texto:
            sys.exit(f"O arquivo da mensagem está vazio: {arquivo.name}")
        faltando = campos_do_modelo(texto) - set(cab)
        if faltando:
            sys.exit(f"A mensagem {arquivo.name} usa campos que a lista não tem: "
                     f"{', '.join(sorted(faltando))}.")
        textos[chave] = (arquivo.stem, texto)

    def modelo_de(p):
        if p.get("mensagem"):
            return ("lista-" + lista.stem, p["mensagem"])
        return textos.get(p.get("grupo", "")) or textos.get("*")

    log = Path(args.log) if args.log else lista.parent / "envios.csv"
    enviados = {(r.get("telefone"), r.get("mensagem")) for r in ler_registro(log)
                if r.get("resultado") == "enviada"}
    nao_enviar = abrir_nao_enviar(args)

    fila, sem_mensagem = [], 0
    for p in linhas:
        if p.get("situacao", "pronto") not in ("pronto", ""):
            continue
        if args.grupo and p.get("grupo", "") != args.grupo:
            continue
        p["telefone"] = normalizar_telefone(p.get("telefone"))
        if not p["telefone"]:
            continue
        modelo = modelo_de(p)
        if not modelo:
            sem_mensagem += 1
            continue
        p["_mensagem"], p["_texto"] = modelo
        if (p["telefone"], p["_mensagem"]) in enviados:
            continue
        fila.append(p)
    if sem_mensagem:
        print(f"Sem mensagem para o grupo (ficaram fora desta leva): {sem_mensagem}")

    nomes = sorted({p["_mensagem"] for p in fila}) or ["mensagem"]
    rotulo = args.grupo or "todos"
    return executar_leva(
        fila, args=args,
        montar_texto=lambda p: preencher(p["_texto"], p),
        linha_registro=lambda p, r: {"data": dt.datetime.now().isoformat(timespec="seconds"),
                                     "grupo": p.get("grupo", ""), "mensagem": p["_mensagem"],
                                     "nome": p.get("nome", ""), "telefone": p["telefone"],
                                     "resultado": r},
        log=log, campos_log=CAMPOS_LOG_GERAL,
        destino_conferencia=lista.parent / f"conferencia-{rotulo}-{'+'.join(nomes)[:60]}.csv",
        nao_enviar=nao_enviar, origem=args.origem or "envio-seguro",
        rotulo_fila=("do grupo " + args.grupo) if args.grupo else "")


def cmd_conferir_conversa(args):
    texto = Path(args.arquivo).read_text(encoding="utf-8", errors="replace")
    motivo = motivo_para_pular([texto]) or ("já conversou hoje" if args.conversou_hoje else "")
    print(f"pular: {motivo}" if motivo else "pode receber")
    return OK


def cmd_registrar(args):
    if not normalizar_telefone(args.telefone):
        sys.exit("Telefone inválido.")
    linha = {"data": dt.datetime.now().isoformat(timespec="seconds"),
             "telefone": normalizar_telefone(args.telefone), "resultado": args.resultado,
             "nome": args.nome or "", "grupo": args.grupo or "", "mensagem": args.mensagem or ""}
    for item in args.campo or []:
        if "=" in item:
            k, v = item.split("=", 1)
            linha[k.strip()] = v.strip()
    campos = list(dict.fromkeys(CAMPOS_LOG_GERAL + list(linha.keys())))
    anotar(args.log, linha, campos)
    if "pediu para parar" in sem_acento(args.resultado):
        nao_enviar = abrir_nao_enviar(args)
        nao_enviar.adicionar(args.telefone, "pediu para parar", args.origem or "whatsapp-web")
        print("Anotado. O telefone entrou na lista de não enviar.")
    else:
        print("Anotado.")
    return OK


def cmd_nao_enviar(args):
    lista = abrir_nao_enviar(args)
    if args.adicionar:
        novo = lista.adicionar(args.adicionar, args.motivo or "pediu para parar",
                               args.origem or "manual")
        print("Acrescentado." if novo else "Já estava na lista (ou telefone inválido).")
    if args.contem:
        print("sim, está na lista" if args.contem in lista else "não está na lista")
    print(f"Telefones na lista de não enviar: {len(lista)}")
    print(f"Arquivo: {lista.caminho.resolve()}")
    return OK


def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Envio seguro no WhatsApp para qualquer lista.")
    sub = ap.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("preparar", help="Limpa uma lista para envio")
    p.add_argument("--lista", required=True, help="CSV com nome e telefone (grupo e mensagem opcionais)")
    p.add_argument("--saida", required=True, help="CSV da lista pronta")
    p.add_argument("--grupo-padrao", help="Grupo de quem não tem a coluna grupo preenchida")
    p.add_argument("--cadastro-autorizou", action="store_true",
                   help="Só usar depois que o aluno confirmar que o cadastro pedia autorização")
    adicionar_opcoes_lista(p)

    e = sub.add_parser("enviar", help="Manda (ou confere) uma leva")
    e.add_argument("--lista", required=True, help="Lista pronta (saída do preparar)")
    e.add_argument("--mensagem", help="Arquivo .txt com a mensagem aprovada (a mesma para todos)")
    e.add_argument("--mensagens", nargs="+", help="grupo=arquivo.txt, uma mensagem por grupo")
    e.add_argument("--grupo", help="Só as pessoas deste grupo")
    e.add_argument("--log", help="Registro dos envios (padrão: envios.csv na pasta da lista)")
    e.add_argument("--origem", help="Nome da skill, anotado na lista de não enviar")
    adicionar_opcoes_envio(e)

    c = sub.add_parser("conferir-conversa", help="Aplica os filtros a um texto de conversa")
    c.add_argument("--arquivo", required=True, help="Arquivo .txt com as últimas mensagens do contato")
    c.add_argument("--conversou-hoje", action="store_true", help="Houve conversa hoje com a pessoa")

    r = sub.add_parser("registrar", help="Anota um envio feito pelo WhatsApp Web")
    r.add_argument("--log", required=True)
    r.add_argument("--telefone", required=True)
    r.add_argument("--resultado", required=True, help="enviada | pulada: motivo | erro")
    r.add_argument("--nome")
    r.add_argument("--grupo")
    r.add_argument("--mensagem")
    r.add_argument("--campo", action="append", help="Coluna extra do registro, coluna=valor")
    r.add_argument("--origem")
    adicionar_opcoes_lista(r)

    n = sub.add_parser("nao-enviar", help="Lista única de quem não recebe")
    n.add_argument("--adicionar", help="Telefone a acrescentar")
    n.add_argument("--motivo")
    n.add_argument("--contem", help="Confere se o telefone está na lista")
    n.add_argument("--origem")
    adicionar_opcoes_lista(n)

    args = ap.parse_args()
    return {"preparar": cmd_preparar, "enviar": cmd_enviar,
            "conferir-conversa": cmd_conferir_conversa, "registrar": cmd_registrar,
            "nao-enviar": cmd_nao_enviar}[args.comando](args)


if __name__ == "__main__":
    sys.exit(main())
