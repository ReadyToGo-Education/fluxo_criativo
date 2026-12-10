<!-- Acréscimo só do Codex, gerado por scripts/exportar-para-codex.py a partir de codex-extras/acrescimos/fluxo-copia-e-cola-2026/_comum/artefato.md. -->
> **No Codex, não existe artefato do Claude.** Siga sempre o caminho sem conector (seção 5): salve o HTML local e entregue o caminho absoluto, sem procurar a ferramenta e sem a linha sobre o app do Claude. As regras de dado pessoal (seção 6) continuam valendo para o HTML local.

# Publicar a entrega como artefato do Claude

Regras comuns das entregas do Fluxo Copia e Cola 2026 que viram **artefato do Claude**: uma página guardada na conta Claude do aluno, aberta por um link. Hoje são cinco:

| Entrega | Comando | Página local (sempre existe) | Nome no registro |
|---|---|---|---|
| Calendário do mês | `mandala-em-volume` | `entregas/conteudo-social/mes-{aaaa-mm}-calendario.html` | Calendário {mês por extenso} de {aaaa} |
| Quadro da Fábrica | `fabrica-de-conteudo` | `entregas/fabrica/Quadro-artefato.html` | Quadro da Fábrica |
| Apresentação e diagnóstico | `apresentacao-que-fecha` | `entregas/comercial/apresentacao-que-fecha/...` | Apresentação (base), Apresentação {cliente}, Diagnóstico {cliente} |
| Medidor da comunidade | `comunidade-que-renova` | `entregas/comunidade/medidor/painel-medidor.html` | Medidor do grupo |
| Painel da análise de MQL | `analise-mql` | `entregas/trafego/mql/painel-mql-{data}.html` | Painel de MQL |

Os caminhos partem de `meus-produtos/{ativo}/`. O mesmo padrão do dashboard de tráfego (`.claude/skills/trafego-dashboard/SKILL.md`, seções 3, 4.1 e 9) vale aqui.

## 1. A ordem é sempre a mesma

1. **Montar o HTML local**, como o comando já faz. Ele é a fonte da página e a reserva quando não há artefato.
2. **Ver se dá para publicar** (seção 2).
3. **Com o conector de artefatos:** procurar no registro (seção 3) se a página já existe. Se existe, republicar no mesmo link; se não, publicar uma nova e gravar o link no registro.
4. **Sem o conector:** entregar o caminho absoluto do HTML local, como hoje (seção 5).

Nunca publicar antes de o aluno aprovar o conteúdo, quando o comando pede aprovação.

## 2. Ver se dá para publicar

Dá para publicar quando a sessão tem uma destas ferramentas (aparecem na sessão ou com `ToolSearch`, buscando por "artifact"):

- a ferramenta **`Artifact`** do Claude Code dentro do app do Claude (Desktop);
- o **conector de artefatos do Claude**, com as ferramentas `publish_files`, `publish_version`, `get_artifact` e `declare_capabilities`.

Sem nenhuma das duas, seguir o caminho sem conector (seção 5), sem perguntar e sem travar. Antes da primeira publicação da sessão, ler o guia do conector (`guide` com o tópico `pages`, ou as skills `artifact-capabilities` e `artifact-design` com a ferramenta `Artifact`).

## 3. Registro do link

O link fica em **`meus-produtos/{ativo}/entregas/artefatos.md`**, um bloco `##` por página:

```markdown
# Páginas publicadas na sua conta Claude

Arquivo gerado pelos comandos do Fluxo Copia e Cola 2026. Guarda o link de cada
página publicada como artefato do Claude, para atualizar sempre a mesma página.
Não apague: é por ele que o Claude encontra as suas páginas.

## Calendário fevereiro de 2027
- Comando: /fluxo-copia-e-cola-2026:mandala-em-volume
- Link: https://claude.ai/...
- Identificador: {slug devolvido pela publicação, quando houver}
- Arquivo local: meus-produtos/{ativo}/entregas/conteudo-social/mes-2027-02-calendario.html
- Banco da página: status dos posts (coleção "status") | não usa
- Publicado em: 2026-12-10
- Atualizado em: 2026-12-10
```

Regras:

- O link é a URL exata devolvida pela publicação. Nunca montar URL à mão.
- Sem bloco para a página: publicar uma nova e criar o bloco.
- Com bloco: republicar no mesmo link (seção 4) e atualizar só `Atualizado em`.
- Se a republicação disser que a página não existe mais ou não é do aluno, perguntar uma vez: `1. Publicar uma página nova (o link muda)` / `2. Ficar só com o arquivo no computador`. Com 1, trocar o bloco.
- Nunca gravar o link no `CLAUDE.md`.

## 4. Publicar e republicar

**Com a ferramenta `Artifact`:** `file_path` = o HTML local, `icon` = o da tabela abaixo e `description` em uma linha. Para republicar, a mesma chamada com a `url` do registro e sem `icon`. Se a ferramenta recusar porque a página ainda não foi lida nesta conversa, ler com `action: "read"` e a `url` e publicar de novo. Página com banco: `capabilities: {"db": {}}` em toda publicação.

**Com o conector de artefatos:** `publish_files` com o HTML local como `index.html`, `title` e `icon`. Para republicar, `get_artifact` com o identificador do registro para pegar a versão atual, depois `publish_files` com `slug`, `base_version` e o mesmo arquivo como `index.html` (sem `title` nem `icon`). Se o `get_artifact` disser que a página já foi compartilhada (`read` diferente de `owner`), repetir esse valor em `shared_live`. Página com banco, na primeira publicação: publicar, depois `read_declaration` e `declare_capabilities` com `{"db": {}}`. Se `publish_files` não puder anexar o arquivo, usar `publish_version` com o conteúdo do HTML.

| Entrega | `icon` | Banco da página |
|---|---|---|
| Calendário do mês | `calendar` | sim (status dos posts) |
| Quadro da Fábrica | `board` | não |
| Apresentação | `slides` | não |
| Diagnóstico | `report` | não |
| Medidor da comunidade | `chart` | não |
| Painel de MQL | `chart` | não |

A publicação vale a página inteira: o HTML local precisa estar atualizado antes. Nunca editar o artefato direto sem refletir a mudança no arquivo local.

## 5. Sem o conector

Salvar o HTML local como o comando já faz e entregar o caminho absoluto, com a frase de abrir no navegador do próprio comando. Sem aviso longo; no máximo uma linha:

```
Com o app do Claude (Desktop), esta página também pode virar um link na sua conta Claude. Por aqui, ela fica no seu computador.
```

Não oferecer outro jeito de hospedar a página.

## 6. Dado pessoal nunca vai para a página

- Nenhum nome, telefone, e-mail, CPF, endereço ou mensagem de cliente, lead ou membro de grupo na página publicada. Só contagens, percentuais e textos do próprio aluno.
- O medidor e o painel de MQL são montados por `_comum/montar_painel.py`, que confere e-mail, telefone e CPF antes de gravar. Com `ERRO_DADO_PESSOAL`, não publicar: tirar o dado do `.md` de entrada e montar de novo. Se a linha apontada não for dado pessoal (um código de criativo com 10 a 13 dígitos, por exemplo), mostrar ao aluno a linha e o motivo e só seguir com o "sim" dele.
- Listas com dado pessoal (`listas/`, `dados/`, CSVs de membros, exportações) nunca são publicadas nem lidas para montar a página.
- **Exceção da apresentação e do diagnóstico de um cliente:** o nome do cliente e os números que ele contou são o próprio conteúdo da folha. Essas duas páginas só são publicadas se o aluno escolher, uma vez por cliente (o comando pergunta). Nunca entra telefone, e-mail ou documento do cliente.

## 7. A página nasce privada

- Toda página publicada começa visível só para o aluno. O Claude não compartilha nem torna pública: quem decide é o aluno, pelo botão **Compartilhar** da própria página no claude.ai.
- Antes de o aluno compartilhar, avisar em uma linha o que a pessoa vai ver (ex.: "quem abrir o link vê os números da sua comunidade").
- Nunca colocar token, chave ou senha na página, no registro ou no chat.

## 8. O que muda no artefato

A página roda dentro do Claude, numa moldura com regras próprias:

- **Imprimir e baixar não funcionam no artefato.** O PDF (diagnóstico, apresentação) sai do arquivo local, aberto no navegador do computador.
- **O que o aluno marca na página** fica no navegador dele, a não ser que a página use o banco do artefato (hoje, só o status dos posts do calendário).
- **O quadro da Fábrica publicado é a foto das pastas:** ele não conecta nem arrasta. Arrastar continua no `Quadro.html` do computador.

## 9. Entrega

Com o conector, uma mensagem só, no lugar do caminho do HTML:

```
✅ Concluído: {entrega} publicado na sua conta Claude.

Link: {URL}

A página é privada: só você vê. Para mostrar a alguém, abra o link e use o botão Compartilhar.
{linha própria da entrega, quando houver}

O arquivo também ficou no seu computador: {caminho absoluto do HTML local}
```

Republicação: `✅ Concluído: {entrega} atualizado. O link continua o mesmo: {URL}`.

Depois da primeira publicação, perguntar uma vez: "Quer que eu fixe a página na barra lateral do Claude?" Com "sim", fixar (`Artifact` com `action: "pin"` ou `pin_artifact`). Nunca fixar sem o aluno pedir.
