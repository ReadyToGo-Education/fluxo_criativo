#!/usr/bin/env python3
"""Gera as pastas .agents/ e .codex/ a partir de .claude/.

Skills, commands, agentes e hooks do projeto são escritos uma vez só, em
.claude/. Este script monta a partir deles a versão que o Codex (e outros
agentes que seguem o padrão aberto .agents/skills) consegue ler:

    .claude/skills/{nome}/            -> .agents/skills/{nome}/  (cópia fiel)
    .claude/commands/**/{nome}/SKILL.md -> .agents/skills/{nome}/  (cópia fiel da pasta)
    .claude/commands/{nome}.md        -> .agents/skills/source-command-{nome}/SKILL.md
    .claude/commands/{pasta}/{nome}.md -> .agents/skills/source-command-{pasta}-{nome}/SKILL.md
                                         (só as pastas de PASTAS_DE_COMMANDS, ex.: as skills de um evento)
    .claude/agents/{nome}.md          -> .codex/agents/{nome}.toml
    hooks de .claude/settings.json    -> .codex/hooks.json  (aponta para .claude/hooks/)

O que vale só no Codex fica em codex-extras/, fora de .claude/:

    codex-extras/skills/{nome}/          -> .agents/skills/{nome}/  (skills que só existem no Codex)
    codex-extras/acrescimos/{caminho}    -> colado no começo de .agents/skills/{caminho}

O texto de .claude/ não é alterado. A única exceção são os acréscimos: trechos
curtos que só valem no Codex (ex.: gerar a imagem com a ferramenta do próprio
Codex no lugar do prompt para colar no ChatGPT), colados logo depois do
cabeçalho do arquivo exportado. As referências a CLAUDE.md e a .claude/
continuam valendo no Codex, porque o AGENTS.md manda consultar esses arquivos,
e é no CLAUDE.md que estão as regras globais (gate da Meta, abertura de sessão etc.).

As demais subpastas de .claude/commands (criativo-estatico/, references/ etc.)
não viram skills: os commands leem esses arquivos pelo caminho em .claude/.
Os arquivos de apoio dos commands de PASTAS_DE_COMMANDS ficam em
.claude/skills/{pasta}/{nome}/ e seguem pela cópia fiel de .claude/skills.

Uso:
    python3 scripts/exportar-para-codex.py              gera ou atualiza as pastas
    python3 scripts/exportar-para-codex.py --verificar  só confere; sai com código 1
                                                         se algo estiver desatualizado

Arquivo gerado que já existe com o nome diferente só na maiúscula (skill.md no
lugar de SKILL.md) é renomeado com git mv, e a troca entra no próximo commit. No
Mac e no Windows o disco não diferencia maiúsculas: o git não perceberia a troca
feita direto no disco, e gravar o nome novo e apagar o antigo apagaria o arquivo.

Nunca edite .agents/ nem .codex/ à mão: edite .claude/ (ou codex-extras/, para o
que vale só no Codex) e rode o script de novo.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = "scripts/exportar-para-codex.py"

ORIGEM_SKILLS = RAIZ / ".claude" / "skills"
ORIGEM_COMMANDS = RAIZ / ".claude" / "commands"
ORIGEM_AGENTES = RAIZ / ".claude" / "agents"
ORIGEM_SETTINGS = RAIZ / ".claude" / "settings.json"
ORIGEM_EXTRAS_SKILLS = RAIZ / "codex-extras" / "skills"
ORIGEM_ACRESCIMOS = RAIZ / "codex-extras" / "acrescimos"

DESTINO_SKILLS = RAIZ / ".agents" / "skills"
DESTINO_AGENTES = RAIZ / ".codex" / "agents"
DESTINO_HOOKS = RAIZ / ".codex" / "hooks.json"

PREFIXO_COMMAND = "source-command-"
# Subpastas de .claude/commands cujos .md são commands de verdade (/pasta:nome).
PASTAS_DE_COMMANDS = ("fluxo-copia-e-cola-2026",)

# Lixo local que nunca entra na exportação.
IGNORAR_PASTAS = {"__pycache__"}
IGNORAR_ARQUIVOS = {".DS_Store", "Thumbs.db", "desktop.ini"}
IGNORAR_EXTENSOES = {".pyc"}

# Eventos de hook que o Codex reconhece. Os demais eventos do Claude Code ficam de fora.
EVENTOS_CODEX = {
    "SessionStart", "SessionEnd", "UserPromptSubmit", "PreToolUse",
    "PermissionRequest", "PostToolUse", "PreCompact", "PostCompact",
    "SubagentStart", "SubagentStop", "Stop", "Interrupt",
}

# "node .claude/hooks/x.js" ou "bash .claude/hooks/x.sh"
PADRAO_HOOK = re.compile(r"^(?P<programa>\S+)\s+(?P<caminho>\.claude/hooks/\S+)$")


# ─── leitura ─────────────────────────────────────────────────────────────────

def ler_texto(arquivo: Path) -> str:
    """Lê como UTF-8 (tolera BOM) e padroniza a quebra de linha em LF."""
    return arquivo.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def eh_lixo(relativo: Path) -> bool:
    return (
        any(parte in IGNORAR_PASTAS for parte in relativo.parts)
        or relativo.name in IGNORAR_ARQUIVOS
        or relativo.suffix in IGNORAR_EXTENSOES
    )


def listar_arquivos(pasta: Path) -> list[Path]:
    """Lista os arquivos de uma pasta de origem, sem o lixo local.

    Com o git disponível, entram os arquivos versionados e os novos ainda não
    adicionados, e ficam de fora os que o .gitignore ignora. Sem o git, a
    pasta é varrida inteira.
    """
    relativo_raiz = pasta.relative_to(RAIZ).as_posix()
    try:
        saida = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", relativo_raiz],
            cwd=RAIZ, capture_output=True, check=True,
        ).stdout
        candidatos = [RAIZ / p for p in saida.decode("utf-8").split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        candidatos = list(pasta.rglob("*"))

    # Arquivos apagados do disco, mas ainda no índice do git, ficam de fora no is_file().
    return sorted({c for c in candidatos if c.is_file() and not eh_lixo(c.relative_to(pasta))})


def tirar_aspas(valor: str) -> str:
    if len(valor) >= 2 and valor[0] == valor[-1] == '"':
        try:
            return json.loads(valor)
        except ValueError:
            return valor[1:-1]
    if len(valor) >= 2 and valor[0] == valor[-1] == "'":
        return valor[1:-1].replace("''", "'")
    return valor


def fim_do_frontmatter(linhas: list[str]) -> int | None:
    """Índice da linha --- que fecha o cabeçalho YAML, ou None se não houver cabeçalho."""
    if not linhas or linhas[0].strip() != "---":
        return None
    return next((i for i in range(1, len(linhas)) if linhas[i].strip() == "---"), None)


def separar_frontmatter(texto: str) -> tuple[dict[str, str], str]:
    """Separa o cabeçalho YAML (entre as linhas ---) do corpo do arquivo.

    Cobre o que o projeto usa: "chave: valor", valores entre aspas e blocos
    "chave: >" com as linhas seguintes recuadas.
    """
    linhas = texto.split("\n")
    fim = fim_do_frontmatter(linhas)
    if fim is None:
        return {}, texto

    campos: dict[str, str] = {}
    atual = None
    for linha in linhas[1:fim]:
        par = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", linha)
        if par and not linha[:1].isspace():
            atual, valor = par.group(1), par.group(2).strip()
            campos[atual] = "" if valor in {">", "|", ">-", "|-", ">+", "|+"} else tirar_aspas(valor)
        elif atual and linha.strip():
            campos[atual] = (campos[atual] + " " + linha.strip()).strip()
    return campos, "\n".join(linhas[fim + 1:])


# ─── conversões ──────────────────────────────────────────────────────────────

def skill_de_command(arquivo: Path, pasta: str | None = None) -> bytes:
    """pasta: subpasta de PASTAS_DE_COMMANDS; o comando vira /pasta:nome."""
    nome = f"{pasta}:{arquivo.stem}" if pasta else arquivo.stem
    nome_pasta = f"{pasta}-{arquivo.stem}" if pasta else arquivo.stem
    caminho = f"{pasta}/{arquivo.stem}" if pasta else arquivo.stem
    campos, corpo = separar_frontmatter(ler_texto(arquivo))
    descricao = campos.get("description") or f"Roteiro do comando /{nome} do workshop."
    linhas = [
        "---",
        f"name: {json.dumps(PREFIXO_COMMAND + nome_pasta, ensure_ascii=False)}",
        f"description: {json.dumps(descricao, ensure_ascii=False)}",
        "---",
        "",
        f"# {PREFIXO_COMMAND}{nome_pasta}",
        "",
        f"Use esta skill quando o usuário pedir o comando `/{nome}` do workshop (ou `{nome}`, sem a barra).",
        "",
        f"<!-- Gerado por {SCRIPT} a partir de .claude/commands/{caminho}.md."
        " Não edite aqui: edite o original e rode o script de novo. -->",
        "",
        "## Roteiro do comando",
        "",
        corpo.strip("\n"),
        "",
    ]
    return "\n".join(linhas).encode("utf-8")


def acrescentar(conteudo: bytes, arquivo_acrescimo: Path) -> bytes:
    """Cola um trecho que só vale no Codex logo depois do cabeçalho YAML do arquivo exportado.

    Sem cabeçalho, o trecho entra no começo do arquivo.
    """
    origem = arquivo_acrescimo.relative_to(RAIZ).as_posix()
    trecho = [
        f"<!-- Acréscimo só do Codex, gerado por {SCRIPT} a partir de {origem}. -->",
        *ler_texto(arquivo_acrescimo).strip("\n").split("\n"),
        "",
    ]
    linhas = conteudo.decode("utf-8-sig").replace("\r\n", "\n").split("\n")
    fim = fim_do_frontmatter(linhas)
    if fim is None:
        linhas = trecho + linhas
    else:
        resto = linhas[fim + 1:]
        while resto and not resto[0].strip():
            resto.pop(0)
        linhas = linhas[:fim + 1] + [""] + trecho + resto
    return "\n".join(linhas).encode("utf-8")


def toml_texto(valor: str) -> str:
    # As escapes que o json gera são todas válidas numa string básica de TOML; falta só o DEL.
    return json.dumps(valor, ensure_ascii=False).replace("\x7f", "\\u007F")


def toml_texto_multilinha(valor: str) -> str:
    escapado = valor.replace("\\", "\\\\").replace('"""', '""\\"')
    # Caracteres de controle (menos tab e quebra de linha) precisam de escape em TOML.
    escapado = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", lambda m: "\\u%04X" % ord(m.group()), escapado)
    return '"""\n' + escapado + '\n"""'


def toml_de_agente(arquivo: Path) -> bytes:
    nome = arquivo.stem
    campos, corpo = separar_frontmatter(ler_texto(arquivo))
    instrucoes = corpo.strip("\n")
    conteudo = "\n".join([
        f"# Gerado por {SCRIPT} a partir de .claude/agents/{nome}.md.",
        "# Não edite aqui: edite o original e rode o script de novo.",
        f"name = {toml_texto(campos.get('name') or nome)}",
        f"description = {toml_texto(campos.get('description', ''))}",
        f"developer_instructions = {toml_texto_multilinha(instrucoes)}",
        "",
    ])

    # Confere o escape relendo o TOML (tomllib existe a partir do Python 3.11).
    try:
        import tomllib
    except ImportError:
        tomllib = None
    if tomllib is not None and tomllib.loads(conteudo)["developer_instructions"] != instrucoes + "\n":
        raise SystemExit(f"Erro ao converter o agente {nome}: o TOML gerado não bate com o original.")
    return conteudo.encode("utf-8")


def gerar_hooks(avisos: list[str]) -> tuple[bytes, int]:
    """Traduz os hooks do .claude/settings.json para o formato do Codex.

    Os scripts continuam em .claude/hooks/. No Mac e no Linux o caminho parte da
    raiz do git, como a documentação do Codex recomenda (o Codex pode ser aberto
    numa subpasta). No Windows vale o caminho relativo, igual ao do Claude Code.
    """
    configuracao = json.loads(ler_texto(ORIGEM_SETTINGS)).get("hooks", {})
    eventos: dict[str, list] = {}
    total = 0
    for evento, grupos in configuracao.items():
        if evento not in EVENTOS_CODEX:
            avisos.append(f"o evento de hook {evento} não existe no Codex e ficou de fora")
            continue
        for grupo in grupos:
            handlers = []
            for hook in grupo.get("hooks", []):
                comando = hook.get("command", "").strip()
                caminho = PADRAO_HOOK.match(comando)
                novo = {"type": hook.get("type", "command")}
                if caminho:
                    novo["command"] = f'{caminho["programa"]} "$(git rev-parse --show-toplevel)/{caminho["caminho"]}"'
                    novo["commandWindows"] = comando
                else:
                    novo["command"] = comando
                novo.update({k: v for k, v in hook.items() if k not in {"type", "command"}})
                handlers.append(novo)
            if handlers:
                bloco = {"matcher": grupo["matcher"]} if "matcher" in grupo else {}
                bloco["hooks"] = handlers
                eventos.setdefault(evento, []).append(bloco)
                total += len(handlers)

    conteudo = {
        "description": f"Gerado por {SCRIPT} a partir dos hooks de .claude/settings.json. Não edite à mão.",
        "hooks": eventos,
    }
    return (json.dumps(conteudo, indent=2, ensure_ascii=False) + "\n").encode("utf-8"), total


# ─── montagem e comparação ───────────────────────────────────────────────────

def montar_esperado(avisos: list[str]) -> tuple[dict[Path, tuple[bytes, Path | None]], dict[str, int]]:
    """Calcula tudo o que deve existir em .agents/ e .codex/.

    Cada entrada guarda o conteúdo e, nas cópias fiéis, o arquivo de origem
    (para copiar também a permissão de execução).
    """
    esperado: dict[Path, tuple[bytes, Path | None]] = {}
    contagem = {"skills": 0, "commands": 0, "agentes": 0, "hooks": 0, "skills_codex": 0, "acrescimos": 0}

    skills = set()
    for arquivo in listar_arquivos(ORIGEM_SKILLS):
        relativo = arquivo.relative_to(ORIGEM_SKILLS)
        skills.add(relativo.parts[0])
        esperado[DESTINO_SKILLS / relativo] = (arquivo.read_bytes(), arquivo)
    # Skills completas guardadas dentro de .claude/commands (ex.: Skill VSL/skills/vsl-video-vendas).
    for skill_md in sorted(ORIGEM_COMMANDS.rglob("SKILL.md")):
        pasta_origem = skill_md.parent
        if pasta_origem.name in skills:
            raise SystemExit(f"Conflito de nome: a skill {pasta_origem.name} existe em .claude/skills e em .claude/commands.")
        skills.add(pasta_origem.name)
        for arquivo in listar_arquivos(pasta_origem):
            esperado[DESTINO_SKILLS / pasta_origem.name / arquivo.relative_to(pasta_origem)] = (arquivo.read_bytes(), arquivo)
    contagem["skills"] = len(skills)

    for arquivo in sorted(ORIGEM_COMMANDS.glob("*.md")):
        pasta = PREFIXO_COMMAND + arquivo.stem
        if pasta in skills:
            raise SystemExit(f"Conflito de nome: já existe a skill .claude/skills/{pasta}.")
        esperado[DESTINO_SKILLS / pasta / "SKILL.md"] = (skill_de_command(arquivo), None)
        skills.add(pasta)
        contagem["commands"] += 1
    for subpasta in PASTAS_DE_COMMANDS:
        for arquivo in sorted((ORIGEM_COMMANDS / subpasta).glob("*.md")):
            pasta = f"{PREFIXO_COMMAND}{subpasta}-{arquivo.stem}"
            if pasta in skills:
                raise SystemExit(f"Conflito de nome: já existe a skill {pasta}.")
            esperado[DESTINO_SKILLS / pasta / "SKILL.md"] = (skill_de_command(arquivo, subpasta), None)
            skills.add(pasta)
            contagem["commands"] += 1

    # Skills que só existem no Codex (codex-extras/skills).
    skills_codex = set()
    for arquivo in listar_arquivos(ORIGEM_EXTRAS_SKILLS) if ORIGEM_EXTRAS_SKILLS.exists() else []:
        dentro = arquivo.relative_to(ORIGEM_EXTRAS_SKILLS)
        nome = dentro.parts[0]
        if nome in skills:
            raise SystemExit(f"Conflito de nome: a skill {nome} de codex-extras/skills já existe na exportação de .claude/.")
        skills_codex.add(nome)
        esperado[DESTINO_SKILLS / dentro] = (arquivo.read_bytes(), arquivo)
    contagem["skills_codex"] = len(skills_codex)

    # Trechos que só valem no Codex, colados em arquivos já exportados (codex-extras/acrescimos).
    for arquivo in listar_arquivos(ORIGEM_ACRESCIMOS) if ORIGEM_ACRESCIMOS.exists() else []:
        alvo = DESTINO_SKILLS / arquivo.relative_to(ORIGEM_ACRESCIMOS)
        if alvo not in esperado:
            raise SystemExit(
                f"O acréscimo {arquivo.relative_to(RAIZ).as_posix()} não tem arquivo correspondente em "
                f"{alvo.relative_to(RAIZ).as_posix()}. O caminho dentro de codex-extras/acrescimos/ "
                "precisa repetir o caminho do arquivo exportado em .agents/skills/."
            )
        conteudo, origem = esperado[alvo]
        esperado[alvo] = (acrescentar(conteudo, arquivo), origem)
        contagem["acrescimos"] += 1

    for arquivo in sorted(ORIGEM_AGENTES.glob("*.md")):
        esperado[DESTINO_AGENTES / f"{arquivo.stem}.toml"] = (toml_de_agente(arquivo), None)
        contagem["agentes"] += 1

    hooks, contagem["hooks"] = gerar_hooks(avisos)
    esperado[DESTINO_HOOKS] = (hooks, None)
    return esperado, contagem


def normalizar(conteudo: bytes) -> bytes:
    """Ignora a diferença CRLF x LF nos arquivos de texto (o git converte no Windows)."""
    return conteudo if b"\0" in conteudo else conteudo.replace(b"\r\n", b"\n")


def relativo(caminho: Path) -> str:
    return caminho.relative_to(RAIZ).as_posix()


def chave(caminho: Path) -> str:
    """Compara nomes como o disco do Mac: sem diferenciar maiúscula, com a letra acentuada numa forma só (NFC)."""
    return unicodedata.normalize("NFC", relativo(caminho)).casefold()


def identidade(caminho: Path) -> tuple[int, int] | None:
    """O arquivo no disco (dispositivo e inode), seja qual for o nome usado para chegar nele."""
    try:
        info = caminho.stat()
    except OSError:
        return None
    return info.st_dev, info.st_ino


def versionados() -> dict[str, Path]:
    """Arquivos de .agents/ e .codex/ que o git guarda, pela chave de comparação. Sem o git, nenhum."""
    try:
        saida = subprocess.run(
            ["git", "ls-files", "--cached", "-z", "--",
             relativo(DESTINO_SKILLS), relativo(DESTINO_AGENTES), relativo(DESTINO_HOOKS)],
            cwd=RAIZ, capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}
    return {chave(RAIZ / p): RAIZ / p for p in saida.decode("utf-8").split("\0") if p}


def arquivos_existentes(no_git: dict[str, Path]) -> set[Path]:
    """Arquivos gerados que já existem, com o nome que o git guarda.

    No Mac e no Windows o disco não diferencia maiúsculas e mostra o nome com que
    o arquivo foi criado, que pode não ser o do repositório (skill.md no disco e
    SKILL.md no git, por exemplo). Para comparar com o esperado, vale o nome do git.
    """
    existentes = set()
    for pasta in (DESTINO_SKILLS, DESTINO_AGENTES):
        if pasta.exists():
            existentes.update(p for p in pasta.rglob("*") if p.is_file() and not eh_lixo(p.relative_to(pasta)))
    if DESTINO_HOOKS.exists():
        existentes.add(DESTINO_HOOKS)
    resultado = set()
    for caminho in existentes:
        nome_no_git = no_git.get(chave(caminho), caminho)
        # Só vale o nome do git se ele leva ao mesmo arquivo neste disco.
        if nome_no_git != caminho and identidade(nome_no_git) == identidade(caminho):
            caminho = nome_no_git
        resultado.add(caminho)
    return resultado


def pares_de_nome(novos: list[Path], sobrando: list[Path]) -> list[tuple[Path, Path]]:
    """Arquivos que já existem com o nome diferente do esperado só na maiúscula (ou na forma da letra acentuada).

    Viram troca de nome. Gravar o novo e apagar o antigo não serve: no Mac e no
    Windows os dois nomes levam ao mesmo arquivo, e o arquivo gerado seria apagado.
    """
    livres = {chave(p): p for p in novos}
    pares = []
    for antigo in sobrando:
        novo = livres.pop(chave(antigo), None)
        if novo is not None:
            pares.append((antigo, novo))
    return pares


def renomear_pelo_git(antigo: Path, novo: Path) -> bool:
    """Renomeia com git mv. Devolve False se o git não conseguiu.

    No Mac e no Windows é o único jeito de o git registrar uma troca só de
    maiúscula: feita direto no disco, ele não percebe.
    """
    try:
        subprocess.run(["git", "mv", "--", relativo(antigo), relativo(novo)],
                       cwd=RAIZ, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return False
    return True


def renomear_no_disco(antigo: Path, novo: Path) -> None:
    # Passa por um nome intermediário: renomear direto só para trocar a
    # maiúscula nem sempre tem efeito em disco que não diferencia maiúsculas.
    intermediario = antigo.with_name(antigo.name + ".renomeando")
    antigo.rename(intermediario)
    intermediario.rename(novo)


def remover_pastas_vazias(pasta: Path) -> None:
    if not pasta.exists():
        return
    for atual, _, _ in sorted(os.walk(pasta), key=lambda item: len(item[0]), reverse=True):
        caminho = Path(atual)
        if caminho != pasta and not any(caminho.iterdir()):
            caminho.rmdir()


def escondidos_pelo_gitignore(caminhos: list[Path]) -> list[Path]:
    """Arquivos gerados que o .gitignore deixaria fora do repositório."""
    entrada = "\0".join(relativo(c) for c in caminhos).encode("utf-8")
    try:
        saida = subprocess.run(
            ["git", "check-ignore", "--no-index", "-z", "--stdin"],
            cwd=RAIZ, input=entrada, capture_output=True,
        ).stdout
    except OSError:
        return []
    return sorted({RAIZ / p for p in saida.decode("utf-8").split("\0") if p})


def main() -> int:
    # Saída de erro também em UTF-8: as mensagens do SystemExit vão por ela.
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    parser = argparse.ArgumentParser(description="Gera .agents/ e .codex/ a partir de .claude/.")
    parser.add_argument("--verificar", action="store_true",
                        help="só confere se as pastas estão em dia, sem gravar nada")
    args = parser.parse_args()

    avisos: list[str] = []
    esperado, contagem = montar_esperado(avisos)
    no_git = versionados()
    existentes = arquivos_existentes(no_git)

    # Compara pelo texto do caminho: no Windows, o Path ignora a maiúscula e
    # trataria skill.md e SKILL.md como o mesmo nome.
    nomes_existentes = {p.as_posix() for p in existentes}
    nomes_esperados = {p.as_posix() for p in esperado}
    novos = sorted(p for p in esperado if p.as_posix() not in nomes_existentes)
    alterados = sorted(
        p for p in esperado
        if p.as_posix() in nomes_existentes and normalizar(p.read_bytes()) != normalizar(esperado[p][0])
    )
    sobrando = sorted(p for p in existentes if p.as_posix() not in nomes_esperados)
    renomeados = pares_de_nome(novos, sobrando)
    trocados = {caminho.as_posix() for par in renomeados for caminho in par}
    novos = [p for p in novos if p.as_posix() not in trocados]
    sobrando = [p for p in sobrando if p.as_posix() not in trocados]
    escondidos = escondidos_pelo_gitignore(sorted(esperado))

    for aviso in avisos:
        print(f"Aviso: {aviso}.")
    if escondidos:
        print(
            f"Aviso: o .gitignore deixa {len(escondidos)} arquivo(s) gerado(s) fora do repositório "
            f"(ex.: {relativo(escondidos[0])}). Libere .agents/ e .codex/ no .gitignore."
        )

    if args.verificar:
        pendencias = (
            [("novo", relativo(p)) for p in novos] + [("alterado", relativo(p)) for p in alterados]
            + [("renomear", f"{relativo(antigo)} -> {relativo(novo)}") for antigo, novo in renomeados]
            + [("sobrando", relativo(p)) for p in sobrando]
            + [("ignorado pelo git", relativo(p)) for p in escondidos]
        )
        if not pendencias:
            print("Tudo em dia: .agents/ e .codex/ batem com .claude/ e codex-extras/.")
            return 0
        print(f"{len(pendencias)} arquivo(s) desatualizado(s) em .agents/ ou .codex/:")
        for tipo, texto in pendencias[:20]:
            print(f"  {tipo}: {texto}")
        if len(pendencias) > 20:
            print(f"  e mais {len(pendencias) - 20}.")
        print(f"Rode: python3 {SCRIPT}")
        return 1

    no_indice = set(no_git.values())
    registrados, falta_no_git = 0, []
    for antigo, novo in renomeados:
        novo.parent.mkdir(parents=True, exist_ok=True)
        if antigo in no_indice and renomear_pelo_git(antigo, novo):
            registrados += 1
            continue
        renomear_no_disco(antigo, novo)
        if antigo in no_indice:
            falta_no_git.append((antigo, novo))
    # Com o nome certo, o conteúdo também pode precisar de atualização.
    alterados += [novo for _, novo in renomeados if normalizar(novo.read_bytes()) != normalizar(esperado[novo][0])]

    for caminho in novos + alterados:
        conteudo, origem = esperado[caminho]
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(conteudo)
        if origem is not None:
            shutil.copymode(origem, caminho)
    for caminho in sobrando:
        caminho.unlink()
    remover_pastas_vazias(DESTINO_SKILLS)
    remover_pastas_vazias(DESTINO_AGENTES)

    print(
        f"Exportação concluída: {contagem['skills']} skills, {contagem['commands']} commands, "
        f"{contagem['agentes']} agentes e {contagem['hooks']} hooks."
    )
    print(
        f"Só do Codex (codex-extras/): {contagem['skills_codex']} skill(s) e "
        f"{contagem['acrescimos']} acréscimo(s)."
    )
    print(
        f"Arquivos criados: {len(novos)}. Alterados: {len(alterados)}. Renomeados: {len(renomeados)}. "
        f"Removidos: {len(sobrando)}."
    )
    if registrados:
        print(f"Troca de nome já registrada no git (git mv) em {registrados} arquivo(s): ela entra no próximo commit.")
    for antigo, novo in falta_no_git:
        print(
            f"Aviso: não deu para registrar no git a troca de nome de {relativo(antigo)}. "
            f'Antes do commit, rode: git mv "{relativo(antigo)}" "{relativo(novo)}"'
        )
    return 0


def catalogo_de_comandos() -> int:
    """Gera (ou, com --verificar, confere) o COMANDOS.md, que também depende de .claude/commands/."""
    argumentos = ["--verificar"] if "--verificar" in sys.argv[1:] else []
    return subprocess.run(
        [sys.executable, str(RAIZ / "scripts" / "gerar-catalogo-comandos.py"), *argumentos],
        cwd=RAIZ,
    ).returncode


if __name__ == "__main__":
    codigo = main()
    sys.exit(codigo or catalogo_de_comandos())
