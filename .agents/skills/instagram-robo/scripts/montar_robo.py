"""Monta o robô do Instagram para publicar na Vercel.

Lê as regras do aluno (meus-produtos/instagram-robo/regras.json), confere se estão certas
e gera o pacote de publicação: a função api/instagram.mjs e o arquivo api/_regras.mjs com as regras.

Uso:
    py -3 montar_robo.py --regras meus-produtos/instagram-robo/regras.json --conferir
    py -3 montar_robo.py --regras ... --projeto robo-instagram --payload saida.json
    py -3 montar_robo.py --regras ... --pasta pasta-de-teste

Nenhum token passa por este script. As chaves ficam nas variáveis de ambiente da Vercel.
"""

import argparse
import base64
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FUNCAO = AQUI.parent / "assets" / "api" / "instagram.mjs"
LIMITE_BYTES = 1000
MODOS = {"contem", "exata"}
ORIGENS = {"qualquer", "story", "direct"}
EXTENSOES_IMAGEM = {".jpg", ".jpeg", ".png"}
LIMITE_IMAGEM = 8 * 1024 * 1024  # limite da Meta para imagem no direct
IMAGEM_PESADA = 1536 * 1024  # acima disso a publicação fica lenta; melhor comprimir
DATA = re.compile(r"^\d{4}-\d{2}-\d{2}( \d{2}:\d{2})?$")


def problemas_das_regras(regras, pasta_imagens=None):
    erros, avisos = [], []
    if not isinstance(regras, dict):
        return ["O arquivo de regras precisa ser um objeto JSON."], []

    comentarios = regras.get("comentarios", [])
    direct = regras.get("direct", [])
    if not isinstance(comentarios, list) or not isinstance(direct, list):
        erros.append('"comentarios" e "direct" precisam ser listas.')
        return erros, avisos
    if not comentarios and not direct:
        erros.append("Nenhuma regra cadastrada. Crie ao menos uma regra de comentário ou de direct.")

    def periodo_ok(rotulo, r):
        for campo in ("ativa_de", "ativa_ate"):
            v = r.get(campo)
            if v and not DATA.match(str(v)):
                erros.append(f'{rotulo}: "{campo}" precisa ser "AAAA-MM-DD" ou "AAAA-MM-DD HH:MM" (horário de Brasília).')
        de, ate = r.get("ativa_de"), r.get("ativa_ate")
        if de and ate and DATA.match(str(de)) and DATA.match(str(ate)) and str(ate)[:10] < str(de)[:10]:
            erros.append(f"{rotulo}: a data de fim vem antes da data de início.")

    def texto_ok(rotulo, texto):
        if texto and len(str(texto).encode("utf-8")) > LIMITE_BYTES:
            erros.append(f"{rotulo}: passa do limite de {LIMITE_BYTES} bytes da Meta. Encurte o texto.")

    for i, r in enumerate(comentarios, 1):
        nome = f'Comentário {i} ("{r.get("nome", "sem nome")}")'
        if r.get("modo", "contem") not in MODOS:
            erros.append(f'{nome}: "modo" precisa ser "contem" ou "exata".')
        periodo_ok(nome, r)
        if isinstance(r.get("mensagem_direct"), list):
            erros.append(f"{nome}: a mensagem do direct de um comentário precisa ser um texto só. A Meta permite uma única mensagem até a pessoa responder.")
        if not r.get("palavras_chave") and not r.get("qualquer_comentario"):
            erros.append(f"{nome}: sem palavra-chave. Para responder a qualquer comentário, use \"qualquer_comentario\": true.")
        if r.get("qualquer_comentario") and not r.get("posts"):
            avisos.append(f"{nome}: responde a qualquer comentário em todos os posts. Confirme se é isso mesmo.")
        if not r.get("mensagem_direct") and not r.get("respostas_publicas"):
            erros.append(f"{nome}: sem mensagem no direct e sem resposta pública.")
        texto_ok(f"{nome}, mensagem do direct", r.get("mensagem_direct"))
        for t in r.get("respostas_publicas") or []:
            texto_ok(f"{nome}, resposta pública", t)
        if r.get("respostas_publicas") and len(r["respostas_publicas"]) < 3:
            avisos.append(f"{nome}: use 3 ou mais respostas públicas diferentes. Resposta sempre igual parece spam para o Instagram.")

    for i, r in enumerate(direct, 1):
        nome = f'Direct {i} ("{r.get("nome", "sem nome")}")'
        if r.get("modo", "contem") not in MODOS:
            erros.append(f'{nome}: "modo" precisa ser "contem" ou "exata".')
        if not r.get("palavras_chave"):
            erros.append(f"{nome}: sem palavra-chave.")
        periodo_ok(nome, r)
        if r.get("origem", "qualquer") not in ORIGENS:
            erros.append(f'{nome}: "origem" precisa ser "qualquer", "story" ou "direct".')
        respostas = r.get("resposta")
        respostas = respostas if isinstance(respostas, list) else [respostas]
        respostas = [t for t in respostas if t]
        if not respostas:
            erros.append(f"{nome}: sem resposta.")
        texto_ok(f"{nome}, abertura", r.get("abertura"))
        for n, t in enumerate(respostas, 1):
            texto_ok(f"{nome}, mensagem {n}", t)
        if len(respostas) > 5:
            avisos.append(f"{nome}: {len(respostas)} mensagens seguidas é muito. Considere mandar o texto longo como link.")
        imagem = str(r.get("imagem") or "").strip()
        if imagem and not imagem.startswith("https://"):
            arq = Path(pasta_imagens or ".") / imagem
            if Path(imagem).suffix.lower() not in EXTENSOES_IMAGEM:
                erros.append(f"{nome}: a imagem precisa ser .jpg ou .png ({imagem}).")
            elif not arq.exists():
                erros.append(f"{nome}: não encontrei a imagem {imagem} em {pasta_imagens}.")
            elif arq.stat().st_size > LIMITE_IMAGEM:
                erros.append(f"{nome}: a imagem {imagem} passa de 8 MB. Reduza o tamanho.")
            elif arq.stat().st_size > IMAGEM_PESADA:
                avisos.append(f"{nome}: a imagem {imagem} tem mais de 1,5 MB. Comprimir deixa a publicação mais rápida.")
        rapidas = r.get("respostas_rapidas") or []
        if rapidas and r.get("botao"):
            erros.append(f"{nome}: use botão de link ou respostas rápidas na última mensagem, não os dois.")
        for op in rapidas:
            titulo = op if isinstance(op, str) else (op or {}).get("titulo", "")
            if len(str(titulo)) > 20:
                avisos.append(f'{nome}: a resposta rápida "{titulo}" passa de 20 caracteres e vai ser cortada.')
        botao = r.get("botao")
        if botao:
            if not botao.get("url", "").startswith("https://"):
                erros.append(f"{nome}: o botão precisa de um link começando com https://.")
            if len(botao.get("titulo", "")) > 20:
                avisos.append(f"{nome}: o texto do botão passa de 20 caracteres e vai ser cortado.")

    return erros, avisos


def imagens_usadas(regras):
    nomes = set()
    for r in regras.get("direct", []):
        imagem = str(r.get("imagem") or "").strip()
        if imagem and not imagem.startswith("https://"):
            nomes.add(imagem)
    return sorted(nomes)


def arquivos(regras, pasta_imagens=None):
    """Lista de arquivos da publicação na Vercel: [{"file", "data", "encoding"?}]."""
    regras_js = "// Gerado pelo montar_robo.py. Não editar: mude o regras.json e publique de novo.\n"
    regras_js += "export default " + json.dumps(regras, ensure_ascii=False, indent=2) + ";\n"
    lista = [
        {"file": "api/instagram.mjs", "data": FUNCAO.read_text(encoding="utf-8")},
        {"file": "api/_regras.mjs", "data": regras_js},
    ]
    for nome in imagens_usadas(regras):
        dados = (Path(pasta_imagens or ".") / nome).read_bytes()
        lista.append({"file": f"imagens/{nome}", "data": base64.b64encode(dados).decode("ascii"), "encoding": "base64"})
    return lista


def pasta_das_imagens(caminho_regras):
    return Path(caminho_regras).resolve().parent / "imagens"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Monta o robô do Instagram para a Vercel.")
    p.add_argument("--regras", required=True)
    p.add_argument("--conferir", action="store_true", help="Só confere as regras.")
    p.add_argument("--payload", help="Grava o pacote de publicação da Vercel neste arquivo.")
    p.add_argument("--projeto", help="Nome do projeto na Vercel (obrigatório com --payload).")
    p.add_argument("--pasta", help="Grava os arquivos da função nesta pasta (para teste).")
    a = p.parse_args()

    caminho = Path(a.regras)
    if not caminho.exists():
        sys.exit(f"Arquivo de regras não encontrado: {caminho}")
    try:
        regras = json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"O regras.json tem um erro de formato na linha {e.lineno}: {e.msg}")

    imagens = pasta_das_imagens(caminho)
    erros, avisos = problemas_das_regras(regras, imagens)
    for av in avisos:
        print(f"AVISO: {av}")
    if erros:
        for er in erros:
            print(f"ERRO: {er}")
        sys.exit(1)

    n_com = len(regras.get("comentarios", []))
    n_dir = len(regras.get("direct", []))
    n_img = len(imagens_usadas(regras))
    print(f"Regras conferidas: {n_com} de comentário, {n_dir} de direct e {n_img} imagem(ns).")

    if a.conferir:
        return

    files = arquivos(regras, imagens)
    if a.pasta:
        destino = Path(a.pasta)
        for f in files:
            alvo = destino / f["file"]
            alvo.parent.mkdir(parents=True, exist_ok=True)
            if f.get("encoding") == "base64":
                alvo.write_bytes(base64.b64decode(f["data"]))
            else:
                alvo.write_text(f["data"], encoding="utf-8")
        print(f"Arquivos gravados em {destino}")

    if a.payload:
        if not a.projeto:
            sys.exit("Informe --projeto junto com --payload.")
        pacote = {
            "name": a.projeto,
            "files": files,
            "target": "production",
            "projectSettings": {"framework": None},
        }
        Path(a.payload).write_text(json.dumps(pacote, ensure_ascii=False), encoding="utf-8")
        print(f"Pacote de publicação gravado em {a.payload}")


if __name__ == "__main__":
    main()
