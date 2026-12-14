# Erros e como resolver

Procure pelo trecho da mensagem que apareceu. As marcadas com (testado) foram reproduzidas no Windows 11 com o Codex 0.145.

## Windows e PowerShell

**`codex.ps1 não pode ser carregado porque a execução de scripts foi desabilitada neste sistema`**
(em inglês: `cannot be loaded because running scripts is disabled on this system`)

O PowerShell bloqueia o atalho `codex.ps1` que o npm cria. O programa é o mesmo, só o atalho é barrado. Resolva sem mexer na segurança do Windows:

- use `codex.cmd` no lugar de `codex` em todos os comandos; ou
- rode pelo Prompt de Comando: tecla Windows, digite **cmd**, Enter.

Só mude a política de execução se a pessoa pedir, explicando que é uma configuração de segurança do usuário dela: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

**O instalador (`irm ... | iex`) foi bloqueado**

Rode exatamente como está no guia de instalação, com `powershell -ExecutionPolicy ByPass -c "..."`. O ByPass vale só para aquele comando.

**Acentos estragados no pedido ou na resposta (ex.: `gera��o`)**

O PowerShell 5 troca a codificação do texto que passa para outros programas. Rode o comando do Passo 5 dentro de `cmd /c "..."` (a versão PowerShell que está na skill), que entrega o arquivo `pedido.txt` como ele está (testado: os acentos chegam inteiros). Acento quebrado na tela do terminal ou no `eventos.jsonl` é só exibição (testado): os arquivos gravados e o `resposta.txt` saem certos.

**`'codex' não é reconhecido como um comando interno` logo depois de instalar**

O Windows só atualiza a lista de programas para janelas abertas depois da instalação. Feche o app do Claude por completo e abra de novo. Se seguir, teste `codex.cmd --version` e, com o app do Codex instalado, o `codex.exe` dentro de `%LOCALAPPDATA%\OpenAI\Codex\bin\`.

**Antivírus barrou o `codex.exe`**

Libere o arquivo na Segurança do Windows (Proteção contra vírus e ameaças, Histórico de proteção) e rode de novo.

## Instalação

**`npm: command not found` ou `'npm' não é reconhecido`**

O Node não está instalado. Use o instalador oficial, que não precisa de Node (guia de instalação, opção 2 no Windows e 1 no Mac).

**`EACCES: permission denied` no Mac ao usar o npm**

Não use `sudo`. Use o instalador oficial: `curl -fsSL https://chatgpt.com/codex/install.sh | sh`.

**O Homebrew falhou no Mac (`no bottle available`, `Tier 3` ou `We do not provide support for this platform`)**

É um Mac com chip Intel, que o Homebrew parou de suportar em setembro de 2026. Não insista e não mande a pessoa trocar o Homebrew. Use o instalador oficial: `curl -fsSL https://chatgpt.com/codex/install.sh | sh`. Ele funciona nos dois chips.

**`codex: command not found` no Mac logo depois de instalar**

O instalador coloca o Codex em `~/.local/bin`. Use `~/.local/bin/codex` no lugar de `codex` nos comandos, ou peça para a pessoa fechar o app do Claude e o Terminal e abrir de novo.

**O app do Codex está instalado, mas `codex` não existe no terminal**

O app traz o Codex dentro dele. No Windows fica em `%LOCALAPPDATA%\OpenAI\Codex\bin\<pasta>\codex.exe` (testado): dá para usar esse caminho direto nos comandos, ou instalar a versão de terminal pelo guia.

## Login

**O navegador não abriu**

Copie o link que vem depois de `If your browser did not open, navigate to this URL to authenticate:` (testado) e mande para a pessoa abrir.

**`address already in use` ou a porta 1455 ocupada**

Ficou um `codex login` aberto de antes. Feche os terminais com login aberto (no Windows, encerre o `codex.exe` no Gerenciador de Tarefas) e tente de novo.

**A pessoa entrou no navegador, mas o terminal não termina**

Rede, VPN ou antivírus está bloqueando o retorno do navegador para o computador (`localhost`). Use o login por código (Passo 3c da skill). Ele precisa ser ligado antes nas configurações de segurança do ChatGPT (login por código de dispositivo para o Codex, recurso beta).

**Rede da empresa com certificado próprio (erro de SSL ou certificado)**

Aponte o certificado da empresa antes do login: `CODEX_CA_CERTIFICATE=/caminho/certificado.pem codex login`. Quem passa o arquivo é o TI da empresa.

**Logou na conta errada**

`codex logout` e faça o login de novo com a conta certa.

**Precisa de detalhe do erro de login**

Cada `codex login` grava o arquivo `codex-login.log` na pasta de logs do Codex.

## Geração

**`rejected: blocked by policy`, ou o Codex responde que não consegue criar arquivos** (testado)

No Windows, sem um modo de proteção de pasta definido, o Codex fica proibido de rodar qualquer comando, inclusive a cópia da imagem. Confira se o comando tem `-c windows.sandbox=unelevated`. Se mesmo assim bloquear, troque por `-c windows.sandbox=elevated`: na primeira vez o Windows pede permissão de administrador para preparar a proteção.

**`image generation failed: http 403 Forbidden`** (testado)

A conta logada não tem geração de imagem no Codex: plano gratuito do ChatGPT ou workspace que não liberou. A resposta do Codex vem como "acesso à ferramenta negado: 403". Veja "Quando não dá para gerar" na skill.

**Mensagem de limite de uso (`usage limit`, `rate limit`, `429`)**

O plano chegou no teto. A mensagem diz quando libera. Até lá, entregue os prompts para colar no ChatGPT.

**`The '<modelo>' model is not supported when using Codex with a ChatGPT account`** (testado)

A configuração pessoal do Codex (`~/.codex/config.toml`) fixa um modelo que a conta do ChatGPT não aceita. O `--ignore-user-config` do Passo 5 resolve sem mexer no arquivo da pessoa.

**`Not inside a trusted directory and --skip-git-repo-check was not specified`**

Faltou o `--skip-git-repo-check` no comando.

**Aparece `Reading additional input from stdin...` e o Codex fica parado** (a mensagem foi vista nos testes)

Com o pedido escrito direto no comando, o Codex também tenta ler a entrada e pode ficar esperando. Mande o pedido pela entrada (`- < imagens/.codex/pedido.txt`), como na skill, ou termine o comando com `< /dev/null`.

**A imagem foi gerada mas não apareceu na pasta (`Access is denied`, `permission denied`)**

A proteção do Codex impediu a cópia. A imagem está em `~/.codex/generated_images/<thread_id>/`, com o `thread_id` da primeira linha de `imagens/.codex/eventos.jsonl`. Copie de lá pelo Claude, para o caminho do pedido.

**Texto da arte errado ou sem acento**

Peça de novo só aquela imagem, com o texto exato entre aspas. Se errar de novo, tire o texto da imagem e coloque no HTML.

**Erros de conector ou OAuth no `erro.txt` (ex.: `failed to refresh OAuth tokens for server ...`)** (testado)

São de conectores configurados no Codex da pessoa e não atrapalham a imagem. Ignore.

**Passou de 5 minutos sem resposta**

Leia `imagens/.codex/erro.txt`. Se não houver erro, encerre e rode uma imagem por vez.
