# Instalar o Codex

Fonte: guia oficial em https://learn.chatgpt.com/docs/codex/cli (conferido em 02/12/2026).

## Antes de instalar

- O Codex só gera imagem com plano pago do ChatGPT (Plus ou superior). Com o gratuito ele instala e faz login, mas a geração devolve erro 403. Confirme com a pessoa qual plano ela tem.
- Peça ok antes de rodar qualquer instalação: "Posso instalar o Codex agora? Vou rodar o instalador oficial da OpenAI."

## Windows

Tente nesta ordem. Na primeira que funcionar, pule para "Depois de instalar".

1. **Pelo npm**, se `npm --version` responder (quem instalou o Severino já tem o Node):

   ```bash
   npm install -g @openai/codex
   ```

2. **Instalador oficial**, que não precisa de Node. O Claude pode rodar daqui mesmo:

   ```bash
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```

   O `-ExecutionPolicy ByPass` vale só para esse comando. Ele não muda a configuração de segurança do Windows.

3. **Se o Claude não conseguir rodar**, mande para a pessoa:

   > Abra o PowerShell: aperte a tecla Windows, digite **PowerShell** e aperte Enter. Cole este comando e aperte Enter:
   >
   > `powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"`
   >
   > Quando terminar, feche o PowerShell e me diga "pronto".

## Mac

O Codex pede macOS 12 ou mais novo. Confira com `sw_vers -productVersion`. Os passos são os mesmos no Mac com chip Apple (M1, M2, M3...) e no Mac com chip Intel.

**Não instale pelo Homebrew**, nem se a pessoa já tiver o Homebrew no computador. Desde setembro de 2026 ele não dá mais suporte ao Mac Intel, e a instalação pode falhar. O instalador oficial não usa o Homebrew e escolhe sozinho a versão certa para o chip.

1. **Instalador oficial** (primeira opção nos dois chips):

   ```bash
   curl -fsSL https://chatgpt.com/codex/install.sh | sh
   ```

   Se perguntar `Start Codex now?`, responda não (Enter).

2. **npm**, só se a opção 1 falhar e `npm --version` responder:

   ```bash
   npm install -g @openai/codex
   ```

   Nunca com `sudo`. Se der `EACCES`, pare e mostre o erro para a pessoa. Não tente o Homebrew.

Se o Claude não conseguir rodar, mande:

> Abra o Terminal: aperte Command + Espaço, digite **Terminal** e aperte Enter. Cole este comando e aperte Enter:
>
> `curl -fsSL https://chatgpt.com/codex/install.sh | sh`
>
> Quando terminar, me diga "pronto".

## Linux

```bash
curl -fsSL https://chatgpt.com/codex/install.sh | sh
```

Ou `npm install -g @openai/codex`, sem `sudo`.

## Depois de instalar

1. Rode `codex --version` (no Windows, se não achar, `codex.cmd --version`; no Mac, se não achar, `~/.local/bin/codex --version`).
2. Não achou logo depois de instalar: o sistema ainda não atualizou a lista de programas para o app do Claude. Peça para a pessoa fechar o app do Claude por completo e abrir de novo, e rode o passo 1 outra vez.
3. Respondeu a versão: volte para o Passo 2 da skill (login).

## Atualizar

O mesmo comando que instalou atualiza. Se a pessoa já usa o Codex pelo Homebrew e ele funciona, não mexa.
