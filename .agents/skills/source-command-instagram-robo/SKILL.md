---
name: "source-command-instagram-robo"
description: "Robô próprio de respostas no Instagram, parecido com o ManyChat. Quem comenta uma palavra-chave recebe resposta no comentário e o link no direct, e mensagens no direct com palavra-chave recebem resposta automática. Configura a conexão com a Meta, as regras e publica na Vercel."
---

# source-command-instagram-robo

Use esta skill quando o usuário pedir o comando `/instagram-robo` do workshop (ou `instagram-robo`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/instagram-robo.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Robô do Instagram (comentário e direct)

Cria e mantém o robô que responde comentários e mensagens no Instagram do aluno. A especificação técnica (formato das regras, endpoints, exigências da Meta e mapa de erros) está na skill `instagram-robo`: leia `.claude/skills/instagram-robo/SKILL.md` antes de começar.

## Usage

```
/instagram-robo
```

## Regras deste command

- Todo comando dos scripts roda a partir da raiz do projeto, com o Python da sessão (`python3` ou `py -3`, conforme o CLAUDE.md). Atalho usado abaixo: `ROBO=.claude/skills/instagram-robo/scripts/robo.py`.
- Nunca ler o `.env` nem mostrar token. O `robo.py` lê o `.env` sozinho e só imprime nomes e resultados. Segredo colado pelo aluno é gravado pelo padrão de duas chamadas do CLAUDE.md (seção "LEITURA SEGURA DO .env", item 4) e confirmado só com "salvo".
- Uma pergunta por vez, opções numeradas.
- Texto que o robô vai mandar (respostas públicas, mensagem do direct, respostas de direct) é copy: aplicar o Checklist Light Copy e a rotina de auto-revisão do CLAUDE.md antes de mostrar, e pedir aprovação antes de salvar.
- Publicar na Vercel, cadastrar variáveis na Vercel e ligar os avisos na conta do Instagram mudam algo fora do computador: mostrar o que vai acontecer e pedir "sim" antes, num único bloco por etapa.

## Passo 0. Onde o aluno está

Rodar `py -3 $ROBO status` e ler `meus-produtos/instagram-robo/publicacao.json` se existir.

- **Nada configurado:** apresentar em poucas linhas o que o robô faz, as regras da Meta (seção 1 da skill: só responde a quem interagiu, uma resposta privada por comentário em até 7 dias, janela de 24 horas no direct) e o que vai ser preciso (App na Meta, conta profissional e pública, conta na Vercel). Seguir para o Passo 1.
- **Já publicado:** mostrar o menu:
  ```
  Seu robô está no ar em {webhook}.

  1. Criar ou ajustar regras (palavras-chave e respostas)
  2. Publicar de novo (depois de mudar regras)
  3. Trocar ou renovar o token do Instagram
  4. Conferir a conexão e resolver problema
  ```

## Passo 1. App da Meta e token do Instagram

🔍 Anunciar a etapa conforme a regra de "Pensar em voz alta" (tempo de "Criar o App da Meta e gerar o token do Instagram" em `.claude/rules/tempo-estimado.md`).

Guiar, uma etapa por mensagem, esperando o aluno dizer que terminou:

1. **Conta profissional e pública.** No app do Instagram: Configurações, Tipo de conta e ferramentas, Mudar para conta profissional. A conta precisa estar pública.
2. **Permitir mensagens.** No app do Instagram: Configurações, Mensagens e respostas aos stories, Ferramentas conectadas, ligar "Permitir acesso às mensagens".
3. **App na Meta.** Em developers.facebook.com, Meus apps, Criar app, caso de uso **"Gerenciar mensagens e conteúdo no Instagram"**.
4. **Configuração do login unificado.** Apps novos só têm a "API com login unificado" (o painel avisa que o login do Instagram não está disponível). Em Casos de uso, Personalizar, na etapa "1. Configure seu app", clicar em **Criar nova configuração**: variação de login Geral, token de acesso do usuário do sistema, ativo **Conta do Instagram** (a conta do robô), permissões com `instagram_basic`, `instagram_manage_messages` e `instagram_manage_comments`. A Meta pode pedir um portfólio empresarial e criar um usuário do sistema nele.
5. **Token.** Gerar o token da configuração (o token do usuário do sistema, que não vence). Pedir para colar no chat. Gravar como `INSTAGRAM_ACCESS_TOKEN` (padrão de duas chamadas). Confirmar só com "salvo".
6. **Chave secreta.** Configurações do app, Básico, **Chave secreta do app** (clicar em Mostrar). Pedir para colar. Gravar como `INSTAGRAM_APP_SECRET`. Confirmar só com "salvo".
7. Rodar `py -3 $ROBO conferir-conta`. Mostrar o @ conectado. Se der erro, consultar o mapa de erros da skill (seção 6).

App antigo que ainda mostra "Configuração da API com login do Instagram": pode usar esse caminho (Gerar token ao lado da conta, chave secreta do app do Instagram) e gravar `INSTAGRAM_API_HOST=graph.instagram.com` no `.env`.

Se a tela da Meta não bater com o roteiro, pedir ao aluno que descreva o que está vendo e adaptar.

## Passo 2. Regras

Se `meus-produtos/instagram-robo/regras.json` não existir, copiar `.claude/skills/instagram-robo/assets/regras.exemplo.json` para lá e preencher `conta` com o @ do Passo 1.

Perguntar, uma por vez:

1. O que fazer:
   ```
   1. Comentou a palavra-chave, recebe o link no direct
   2. Resposta automática no direct por palavra-chave
   3. Os dois
   ```
2. Para comentário: palavra-chave (ex: "EU QUERO", "LINK", "AULA"); se vale para todos os posts ou para um post só. Para um post só, rodar `py -3 $ROBO listar-posts`, mostrar a lista e pedir o número; gravar o id em `posts`.
3. O que a pessoa recebe no direct (o link e o que é). Ler `meus-produtos/.ativo` e o `resumo-produto.md` para escrever no tom do produto.
4. Para direct: quais palavras-chave (ex: "preço", "link", "inscrição") e o destino de cada uma.

Gerar os textos (mensagem do direct com `{nome}`, 3 a 5 respostas públicas diferentes com `{usuario}`, respostas de direct com botão quando houver link), passar pela auto-revisão de copy e mostrar para aprovação:
```
1. Aprovar e salvar
2. Quero ajustar algo
```
Ao aprovar, gravar o `regras.json` e rodar `py -3 .claude/skills/instagram-robo/scripts/montar_robo.py --regras meus-produtos/instagram-robo/regras.json --conferir`. Corrigir qualquer ERRO antes de seguir.

## Passo 3. Publicar na Vercel

1. `VERCEL_API_TOKEN` ausente: seguir o setup do token do `/pagina-vercel` (Passo 2 dele) e voltar.
2. Perguntar o nome do projeto (sugestão: `robo-instagram-{perfil}`; minúsculo, sem acento, sem espaço). Se o projeto fica num time da Vercel, gravar `VERCEL_TEAM_ID` no `.env` (não é segredo).
3. Mostrar o bloco e pedir "sim":
   ```
   Vou publicar o robô na sua Vercel:
   - Projeto: {nome}
   - Cadastrar no projeto as chaves INSTAGRAM_ACCESS_TOKEN, INSTAGRAM_APP_SECRET e INSTAGRAM_VERIFY_TOKEN (os valores saem do seu .env, ninguém vê)
   - Publicar de novo para a função enxergar as chaves

   Pode publicar?
   ```
4. Com o "sim", em chamadas separadas: `py -3 $ROBO gerar-frase`, `py -3 $ROBO publicar --projeto {nome}`, `py -3 $ROBO enviar-variaveis --projeto {nome}`, `py -3 $ROBO publicar --projeto {nome}`.
5. ✅ Mostrar o endereço do webhook e a frase de verificação.

## Passo 4. Ligar os avisos na Meta

1. No painel do app: em Casos de uso, Personalizar, etapa de **webhooks** (ou no produto **Webhooks**, objeto **Instagram**). Colar o endereço do webhook em "URL de callback" e a frase em "Verificar token". Clicar em Verificar e salvar.
2. Na lista de campos, assinar **comments** e **messages**.
3. Mostrar o bloco 🛡️ (escrita na Meta) e, com o "sim", rodar `py -3 $ROBO assinar-conta` (liga os avisos da conta do aluno para o app) e `py -3 $ROBO assinar-app` (garante os campos messages e comments no webhook do app: o painel da Meta às vezes mostra os campos ligados sem salvar).
4. Rodar `py -3 $ROBO conferir-avisos`. Os dois lados precisam aparecer assinados.
5. **Publicar o app (Live)**: exige URL de política de privacidade. Se o aluno não tem, oferecer gerar uma página simples com o `/pagina-vercel`.
6. **Comentários precisam da Análise do App.** Avisos de comentário só chegam com Acesso Avançado a `instagram_business_manage_comments`. Explicar com franqueza: é um pedido à Meta com um vídeo curto mostrando o robô respondendo e um texto explicando o uso; a resposta costuma levar alguns dias. Ajudar a escrever a descrição do pedido. O direct da própria conta funciona antes disso.

## Passo 5. Teste real

Se as regras reais só começam em data futura, criar antes uma regra temporária de teste (palavra "TESTECARTA" ou parecida, `modo` exata, `ativa_ate` na véspera do início) e publicar. Pedir ao aluno que, de **outro perfil**, mande uma mensagem com a palavra-chave do direct e comente a palavra-chave num post. O robô não responde à própria conta.

- Funcionou: ✅ confirmar e lembrar da manutenção: mudou regra, rodar este command e escolher "Publicar de novo". O token do login unificado não vence.
- Não funcionou: rodar `py -3 $ROBO conferir-avisos` primeiro (causa mais comum: campos do app vazios). Depois, ler os registros da função na Vercel (projeto, Logs, linhas `[robo]`). Nenhum registro = o aviso não saiu da Meta. Diagnosticar pelo mapa de erros da skill.

## Trocar ou renovar o token (menu 3)

- **Login unificado (padrão):** o token não vence. Se parou de funcionar (erro 190), gerar outro na configuração do app (Passo 1, item 5), gravar no `.env` e, com "sim" do aluno, rodar `enviar-variaveis` e `publicar` com o projeto gravado em `INSTAGRAM_ROBO_PROJETO`.
- **Login do Instagram (app antigo):** rodar `py -3 $ROBO renovar-token`, depois `enviar-variaveis` e `publicar`. Token já vencido não renova: gerar um novo no painel.

## Próximo passo sugerido

Com o robô no ar, o comentário com palavra-chave vira gancho de conteúdo e de anúncio: sugerir `/copy-social` ou `/copy-anuncio` com a chamada "comenta {palavra} que eu te mando".
