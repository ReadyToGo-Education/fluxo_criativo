---
name: gerar-imagens-gpt
description: Gera as imagens que o projeto precisa (landing page, página de obrigado, criativo, carrossel, capa de e-book, mockup, banner) chamando o Codex pelo terminal, com o plano do ChatGPT do usuário, e salva cada imagem na pasta do projeto com o nome certo. Confere se o Codex está instalado e logado, guia a instalação e o login quando falta e trata os erros comuns (PowerShell bloqueado, plano gratuito, limite do plano). Use sempre que o usuário pedir para gerar, criar ou fazer imagens, fotos, ilustrações ou artes dentro do Claude, disser "gera as imagens da página", "faltam as imagens da landing page", "faz a imagem com o Codex", ou quando um fluxo terminar num prompt de imagem para colar no ChatGPT.
---

# Gerar imagens pelo GPT (Codex)

O Claude Code não gera imagem. O Codex gera, usando o plano do ChatGPT da pessoa. Esta skill faz o Claude pedir as imagens ao Codex pelo terminal, na mesma pasta do projeto, e depois conferir e encaixar o resultado.

## No Severino

- **Quem chama:** os fluxos de imagem do Severino chamam esta skill quando o `.env` tem `IMAGEM_MODO=codex` (regra `.claude/rules/imagem/modo-de-imagem.md`). O `/configurar-imagens` usa os Passos 1 a 3 para deixar o Codex pronto e gravar o modo.
- **Pasta:** `PASTA` é a pasta da entrega do produto ativo, nunca a raiz do projeto. Criativo: `meus-produtos/{ativo}/entregas/criativos/`. Carrossel: a pasta do carrossel. Furadeira: a pasta onde o `/furadeira-visual` salva a imagem. Página: `meus-produtos/{ativo}/entregas/paginas/`, com as imagens em `imagens/`.
- **Pedido:** quando o fluxo já tem o prompt aprovado (Prompt Feed, prompt de cada slide, prompt da Furadeira), ele vai inteiro como descrição da imagem, com o nome de arquivo que o fluxo já usa. Pule a lista do Passo 4 e o ok dela: a aprovação do prompt no fluxo já vale como ok. O Passo 4 completo só roda quando não há prompt pronto (ex.: imagens de uma página).
- **Design system do produto:** se `meus-produtos/{ativo}/design-system.md` tiver cores e estilo, acrescente à descrição das imagens que ainda não têm prompt pronto.

Com o usuário, fale simples: "o Codex", "gerar as imagens aqui", "usa o limite do seu plano do ChatGPT". Não fale em CLI, exec, sandbox, JSON nem flag.

## Passo 1. O Codex está instalado?

```bash
codex --version
```

- Respondeu uma versão (ex.: `codex-cli 0.145.0`): vá para o Passo 2.
- Não achou: tente nesta ordem e use, daqui pra frente, o primeiro que responder no lugar de `codex`:
  1. Windows: `codex.cmd --version`
  2. Mac: `~/.local/bin/codex --version`
  3. Windows com o app do Codex: `ls -t "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe` e rode o primeiro da lista com `--version`.
- Nenhum respondeu: o Codex não está instalado. Siga `references/instalar-codex.md` e volte aqui.

## Passo 2. Está logado?

```bash
codex login status
```

- `Logged in using ChatGPT`: siga para o Passo 4. O plano gratuito também loga, mas não gera imagem; isso só aparece no Passo 5.
- `Logged in using an API key`: funciona, mas a imagem é cobrada na conta da API da OpenAI, não no plano do ChatGPT. Avise em uma linha e siga.
- `Not logged in`: Passo 3.

## Passo 3. Login

Avise antes: "Vou abrir o login do Codex no seu navegador. Entre com a conta do ChatGPT que tem o plano pago."

**3a. O Claude dispara o login.** Rode em segundo plano, sem esperar terminar:

```bash
codex login
```

Ele abre o navegador sozinho e fica esperando a pessoa entrar. Leia a saída: se aparecer `If your browser did not open`, mande para o usuário o link da linha de baixo. Quando a pessoa disser que entrou, confira com `codex login status`.

**3b. Não abriu nem pelo link, ou deu erro.** Mande exatamente esta mensagem, com o trecho do sistema da pessoa:

> Abra o terminal e cole este comando:
>
> `codex login`
>
> No Windows: aperte a tecla Windows, digite **cmd** e aperte Enter. Cole o comando e aperte Enter.
> No Mac: aperte Command + Espaço, digite **Terminal** e aperte Enter. Cole o comando e aperte Enter.
>
> Vai abrir a tela de login no navegador. Entre com a sua conta do ChatGPT e, quando aparecer que deu certo, volte aqui e me diga "pronto".

No Windows a mensagem manda para o Prompt de Comando (cmd) de propósito: o PowerShell costuma bloquear o `codex`. Depois do "pronto", confira com `codex login status`.

**3c. Último recurso: login por código.** Só funciona se a pessoa ligou o login por código de dispositivo nas configurações de segurança do ChatGPT (recurso beta). Rode `codex login --device-auth` em segundo plano, leia o link e o código da saída e mande: "Abra https://auth.openai.com/codex/device, entre com a sua conta e digite o código XXXX-XXXX. Ele vale 15 minutos."

Erro no login: `references/erros.md`, seção Login.

## Passo 4. Lista das imagens

Leia o que está sendo feito (a página, a copy, o arquivo do criativo) e liste cada imagem que falta. Para cada uma:

- **arquivo:** `imagens/<nome-curto>.png` dentro da pasta do projeto, sem acento e sem espaço;
- **proporção e uso:** 16:9 para a primeira dobra no computador, 4:5 para a versão de celular ou feed, 1:1 para card, 9:16 para stories;
- **descrição:** cena, estilo, cores da marca, luz. Prefira imagem sem texto: o texto fica no HTML. Se precisar de texto na arte, escreva o texto exato entre aspas.

Não gere, e marque no lugar "foto real sua" ou "print real":

- depoimento, print de resultado, conversa, avaliação ou antes e depois;
- o rosto do especialista ou de qualquer pessoa real;
- logo de outra marca.

Mostre a lista numerada e peça ok antes de gerar: cada imagem gasta o limite do plano do ChatGPT da pessoa.

## Passo 5. Pedir ao Codex

1. Crie a pasta `imagens/.codex/` no projeto e escreva o pedido em `imagens/.codex/pedido.txt`, seguindo o modelo abaixo.
2. Rode, trocando `PASTA` pelo caminho completo da pasta do projeto. Com 2 imagens ou mais, rode em segundo plano e espere terminar (cada imagem leva de 20 a 60 segundos):

```bash
cd "PASTA" && codex exec --ignore-user-config -c windows.sandbox=unelevated --skip-git-repo-check -s workspace-write -C "PASTA" --json -o imagens/.codex/resposta.txt - < imagens/.codex/pedido.txt > imagens/.codex/eventos.jsonl 2> imagens/.codex/erro.txt
```

Se o terminal do Claude for o PowerShell, rode por dentro do `cmd`, com `codex.cmd` e barras invertidas (o PowerShell estraga os acentos do pedido e costuma bloquear o `codex`):

```powershell
cmd /c "cd /d `"PASTA`" && codex.cmd exec --ignore-user-config -c windows.sandbox=unelevated --skip-git-repo-check -s workspace-write -C `"PASTA`" --json -o imagens\.codex\resposta.txt - < imagens\.codex\pedido.txt > imagens\.codex\eventos.jsonl 2> imagens\.codex\erro.txt"
```

O que cada parte faz, para quando precisar ajustar:

| Parte | Por quê |
|---|---|
| `exec` | roda o Codex sem conversa e devolve o controle ao Claude |
| `--ignore-user-config` | ignora as configurações pessoais do Codex, que podem quebrar a geração (um modelo fixo que a conta do ChatGPT não aceita, por exemplo); o login continua valendo |
| `-c windows.sandbox=unelevated` | no Windows, liga a proteção de pasta do Codex sem pedir administrador. Sem ela, o Windows bloqueia todo comando do Codex, inclusive a cópia da imagem para a pasta. No Mac e no Linux é ignorado |
| `--skip-git-repo-check` | deixa rodar numa pasta que não é repositório git |
| `-s workspace-write` | o Codex só grava dentro da pasta do projeto |
| `- < pedido.txt` | manda o pedido pela entrada: acento e aspas chegam inteiros e o Codex não fica parado esperando entrada |
| `--json`, `-o` | guardam os eventos (o `thread_id` está na primeira linha) e a resposta final, para conferir |

Modelo do pedido (troque a lista):

```
Gere as imagens abaixo com a sua ferramenta de geração de imagem, uma chamada por imagem. Não use script nem API para gerar.
Depois de gerar cada uma, copie o arquivo gerado para o caminho indicado, dentro desta pasta. Crie as pastas que faltarem.
Não crie, apague nem edite nenhum outro arquivo.
Se uma imagem não puder ser gerada, siga para a próxima e anote o motivo.
No fim, responda só com uma linha por imagem, neste formato: caminho | gerada ou não gerada | motivo

1. imagens/hero.png
Imagem horizontal 16:9. <descrição completa da cena>. Sem texto na imagem.

2. imagens/<nome>.png
<proporção>. <descrição>.
```

## Passo 6. Conferir e encaixar

1. Leia `imagens/.codex/resposta.txt` (no Windows, os acentos do `eventos.jsonl` podem vir quebrados; o `resposta.txt` vem certo) e confira se cada arquivo existe na pasta.
2. Abra cada imagem e compare com o pedido: proporção, cena e, se houver texto na arte, letra por letra, com os acentos.
3. Imagem gerada que não chegou na pasta fica em `~/.codex/generated_images/<thread_id>/`, com o `thread_id` da primeira linha de `imagens/.codex/eventos.jsonl`. Copie de lá você mesmo, para o caminho do pedido.
4. Saiu errada: faça um pedido só daquela imagem, com o ajuste, para o mesmo caminho, e rode de novo.
5. Encaixe na página: troque o espaço reservado pelo caminho relativo (`imagens/hero.png`), com `alt` em português descrevendo a imagem.
6. Feche dizendo quais imagens entraram, onde estão e o que ficou para a pessoa colocar (fotos reais, prints).

## Quando não dá para gerar

Se `imagens/.codex/erro.txt` tiver `image generation failed: http 403 Forbidden`, a conta logada não tem geração de imagem no Codex: é o plano gratuito do ChatGPT ou um workspace que não liberou. Se a mensagem for de limite de uso, o plano chegou no teto. Nos dois casos, diga em uma linha e ofereça:

1. entrar com uma conta que tenha plano pago (`codex logout` e Passo 3); ou
2. receber os prompts para colar no ChatGPT: entregue cada prompt do pedido separado, pronto para colar, e diga em qual caminho salvar cada imagem baixada.

Os outros erros, com a saída de cada um, estão em `references/erros.md`.
