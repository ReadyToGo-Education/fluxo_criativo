---
name: instagram-robo
description: >
  Robô próprio de respostas no Instagram, parecido com o ManyChat: quem comenta uma palavra-chave
  num post recebe uma resposta pública no comentário e o link no direct, e mensagens no direct com
  palavra-chave recebem resposta automática (com botão de link). Roda como função na Vercel do aluno,
  ligada à API oficial do Instagram (login unificado, com token que não vence). Especificação técnica usada pelo
  /instagram-robo: código da função, formato das regras, scripts de montagem, publicação,
  conexão com a Meta e mapa de erros. Use quando o aluno pedir automação de direct, resposta
  automática a comentário, "comenta EU QUERO que eu mando no direct" ou algo como o ManyChat.
---

# Robô do Instagram (comentário e direct)

**Este arquivo é a especificação.** O roteiro com o aluno está em `.claude/commands/instagram-robo.md`.

## 1. Como funciona

1. A pessoa comenta num post ou manda mensagem no direct.
2. A Meta avisa o endereço do robô (o webhook) na Vercel do aluno.
3. O robô confere a assinatura da Meta, procura uma regra que bata com o texto e responde pela API do Instagram.

Regras da Meta que valem para qualquer ferramenta (inclusive o ManyChat):

- Só responde a quem interagiu primeiro. Não existe primeira mensagem "a frio".
- Resposta privada a comentário: **uma por comentário, em até 7 dias**. Depois dela, só dá para mandar outra mensagem quando a pessoa responder.
- Direct: janela de **24 horas** desde a última mensagem da pessoa.
- A conta precisa ser **profissional** (Comercial ou Criador de Conteúdo) e **pública**. Conta privada não gera aviso de comentário.
- Texto de cada mensagem: até 1000 bytes.

## 2. Arquivos

| Arquivo | O que é |
|---|---|
| `assets/api/instagram.mjs` | A função da Vercel (GET confere o webhook, POST recebe os avisos). Sem dependências. |
| `assets/regras.exemplo.json` | Modelo das regras. Copiado para `meus-produtos/instagram-robo/regras.json` na primeira vez. |
| `scripts/montar_robo.py` | Confere as regras e gera os arquivos da publicação (`api/instagram.mjs` + `api/_regras.mjs`). |
| `scripts/robo.py` | Status, conferência da conta, lista de posts, frase do webhook, ligar avisos, publicar, cadastrar variáveis na Vercel e renovar o token. Lê o `.env` sozinho e nunca imprime segredo. |
| `scripts/testar-robo.mjs` | Teste local com eventos simulados (precisa de Node). |

Dados do aluno (fora do git): `meus-produtos/instagram-robo/regras.json`, as imagens em `meus-produtos/instagram-robo/imagens/` e `meus-produtos/instagram-robo/publicacao.json` (projeto, endereço do webhook, data da última publicação).

## 3. Regras (`regras.json`)

```json
{
  "conta": "@perfil",
  "ignorar_respostas_de_comentario": true,
  "comentarios": [{
    "nome": "Material gratuito",
    "ativa": true,
    "palavras_chave": ["eu quero", "quero"],
    "modo": "contem",
    "posts": [],
    "respostas_publicas": ["{usuario} te mandei no direct", "..."],
    "mensagem_direct": "Oi, {nome}. Aqui está o link: https://..."
  }],
  "direct": [{
    "nome": "Preço",
    "ativa": true,
    "palavras_chave": ["preco", "valor"],
    "modo": "contem",
    "resposta": "Texto da resposta",
    "botao": { "cartao": "Título do cartão (até 80)", "titulo": "Texto do botão (até 20)", "url": "https://..." }
  }]
}
```

- **Palavra-chave:** a comparação ignora maiúscula, acento, pontuação e emoji. `contem` procura a expressão como palavra inteira dentro do texto ("quero" bate em "eu quero muito", não bate em "quermesse"). `exata` exige o texto igual.
- **posts:** lista de ids de post (saem do `robo.py listar-posts`). Vazia vale para todos os posts.
- **qualquer_comentario: true** responde a todo comentário (usar só com `posts` preenchido).
- **Variáveis de texto:** `{nome}` vira o primeiro nome do perfil (no direct, o robô busca o nome na Meta; no comentário, usa o @ sem o símbolo) e `{usuario}` vira `@fulano`. Quando o perfil não tem nome, a variável some junto com a vírgula: "Aqui está a sua carta, {nome}." vira "Aqui está a sua carta.".
- **respostas_publicas:** sorteia uma por comentário. Usar 3 ou mais, porque resposta sempre igual é tratada como spam.
- O cartão com botão aparece no celular. No computador o Instagram não mostra cartões.
- **ativa_de / ativa_ate** (comentário e direct): período da regra no horário de Brasília, `"AAAA-MM-DD"` ou `"AAAA-MM-DD HH:MM"`. Sem hora, começa à 00:00 e termina às 23:59. Serve para deixar várias semanas programadas de uma vez: cada regra entra e sai do ar sozinha, sem publicar de novo.
- **origem** (só direct): `"story"` responde só a resposta de story, `"direct"` só a mensagem comum, `"qualquer"` (padrão) as duas. Use `"story"` com palavras curtas como "1", "2", "3" para não disparar em conversa comum.
- **abertura** (só direct): texto curto que vai antes de tudo, antes da imagem (ex: "Aqui está a sua carta da semana.").
- **imagem** (só direct): nome de um arquivo .jpg ou .png guardado em `meus-produtos/instagram-robo/imagens/` (ou um link https). A imagem é publicada junto com o robô, em `https://{projeto}.vercel.app/imagens/{arquivo}`, e vai como a primeira mensagem. Até 8 MB; acima de 1,5 MB vale comprimir.
- **resposta** (direct) aceita um texto ou uma lista de textos, enviados em sequência (texto longo, como uma carta, em 2 ou 3 partes). Respostas rápidas vão no último texto.
- **botao** (só direct): vai como um cartão separado, depois dos textos, com o título `cartao` (até 80 caracteres) e o botão `titulo` (até 20) levando para `url`. Ordem final de uma resposta: abertura, imagem, textos, cartão.
- **respostas_rapidas** (direct): botões de resposta na última mensagem, `[{"titulo": "Quero o convite", "envia": "CONVITE"}]` (título até 20 caracteres). O toque chega como mensagem com o texto de `envia`, que dispara a regra seguinte. Não combinar com `botao` na mesma regra.
- **Fluxo em etapas (carta e convite):** depois de uma mensagem do robô, a Meta só deixa mandar outra quando a pessoa responder. A etapa seguinte sempre depende de uma resposta dela: a última mensagem termina com resposta rápida, e o toque dispara a próxima regra.
- Comentário: `mensagem_direct` é um texto só (a resposta privada é uma por comentário).
- A primeira regra que bater ganha. Comentários da própria conta e mensagens enviadas pela conta são ignorados (evita loop).

A resposta privada ao comentário sai sempre como texto com o link (a Meta só documenta texto para ela).

## 4. Conexão com a Meta

**Apps novos da Meta só têm a API do Instagram com login unificado** (aviso no painel: "A configuração da API com login do Instagram não está disponível para apps mais recentes"). Esse é o padrão do robô:

- Token: **token do usuário do sistema (SUAT)**, gerado em "1. Configure seu app" > **Criar nova configuração**, com a conta do Instagram como ativo. **Não vence.**
- Permissões da configuração: `instagram_basic`, `instagram_manage_messages`, `instagram_manage_comments` (a Meta também lista `ads_management`, `ads_read` e `instagram_content_publish`; podem ficar).
- Host: `graph.facebook.com`.

Apps antigos que ainda têm o login do Instagram funcionam com `INSTAGRAM_API_HOST=graph.instagram.com` no `.env` (token de 60 dias, renovado pelo `robo.py renovar-token`).

Variáveis no `.env` (nomes fixos):

| Variável | Segredo? | De onde vem |
|---|---|---|
| `INSTAGRAM_ACCESS_TOKEN` | sim | Token do usuário do sistema gerado pela configuração do login unificado |
| `INSTAGRAM_APP_SECRET` | sim | Painel do app, Configurações do app, Básico, **Chave secreta do app** |
| `INSTAGRAM_VERIFY_TOKEN` | não | Criada pelo `robo.py gerar-frase` |
| `INSTAGRAM_USER_ID` | não | Gravada pelo `robo.py conferir-conta` (id da conta do Instagram) |
| `INSTAGRAM_API_HOST` | não | Só em app antigo com login do Instagram |
| `VERCEL_API_TOKEN` | sim | vercel.com, Account Settings, Tokens (o mesmo do `/pagina-vercel`) |
| `VERCEL_TEAM_ID` | não | Só quando o projeto fica num time da Vercel |
| `INSTAGRAM_ROBO_PROJETO` | não | Gravada pelo `robo.py publicar` |

Segredo colado pelo aluno é gravado no `.env` pelo padrão de duas chamadas do CLAUDE.md (seção "LEITURA SEGURA DO .env", item 4) e confirmado só com "salvo".

Endpoints usados (versão `v25.0`, `{conta}` é o id da conta do Instagram):

| Ação | Chamada |
|---|---|
| Resposta privada ao comentário | `POST /{conta}/messages` com `{"recipient":{"comment_id":...},"message":{"text":...}}` |
| Resposta no direct | `POST /{conta}/messages` com `{"recipient":{"id":IGSID},"message":{...}}` |
| Resposta pública ao comentário | `POST /{comentario}/replies?message=...` |
| Assinar os campos do webhook do app | `POST /{app}/subscriptions` com `object=instagram`, `callback_url`, `fields=messages,comments`, `verify_token` (token do app: `{app_id}|{chave secreta}`) |
| Ligar os avisos da conta | `POST /{conta}/subscribed_apps?subscribed_fields=comments,messages` (no login do Instagram, `/me/subscribed_apps`) |
| Achar a conta | `GET /me/accounts?fields=instagram_business_account{id,username}`. Com token de usuário do sistema sem Página, isso volta vazio: o aluno informa o ID da conta (business.facebook.com, Configurações, Contas, Contas do Instagram) e o Severino grava `INSTAGRAM_USER_ID` |

A função manda o token no cabeçalho `Authorization: Bearer`, nunca no endereço. O id da conta vem de cada aviso da Meta (`entry.id`), então a função não precisa de `INSTAGRAM_USER_ID`.

**Ponto ainda não confirmado na prática:** a documentação da Meta diverge sobre o caminho do envio no login pelo Facebook (`/{conta}/messages` ou `/{pagina}/messages`). O robô usa `/{conta}/messages`, que é o da documentação atual. Se o primeiro teste real voltar erro de caminho, este é o ponto a ajustar.

**Exigências da Meta para os avisos chegarem:**
- Webhook cadastrado no produto **Webhooks** do app, objeto **Instagram**, campos `comments` e `messages`.
- O app precisa estar **publicado (Live)**, e isso pede uma URL de política de privacidade.
- Na prática (dezembro de 2026), comentários e directs na conta da própria dona do app chegaram com o app em desenvolvimento, sem a análise. Testar antes de pedir a análise. Pela documentação, avisos de **comentário** exigem **Acesso Avançado** a `instagram_manage_comments`, o que passa pela **Análise do App** da Meta (vídeo mostrando o uso e descrição). Mensagens no direct da própria conta funcionam com o Acesso Padrão.
- No app do Instagram do aluno, "Permitir acesso às mensagens" ligado, quando a opção aparece.

## 5. Publicação na Vercel

Ordem obrigatória na primeira vez (a função só enxerga variável cadastrada antes do deploy):

1. `robo.py publicar --projeto NOME` (cria o projeto e devolve o endereço do webhook)
2. `robo.py enviar-variaveis --projeto NOME`
3. `robo.py publicar --projeto NOME` de novo

Endereço do webhook: `https://{projeto}.vercel.app/api/instagram`. Abrir no navegador mostra "Robô do Instagram no ar.".

Mudou só o `regras.json`: rodar `publicar` (as variáveis já estão lá).

Os registros do que o robô fez (`[robo] comentário: regra "..." : direct enviado`) ficam nos logs da função no painel da Vercel.

## 6. Mapa de erros

| Sintoma | Causa provável | Caminho |
|---|---|---|
| Meta diz que não conseguiu validar o endereço | Variáveis não cadastradas ou deploy antigo | Rodar `enviar-variaveis` e `publicar` de novo; conferir a frase com `gerar-frase` |
| Logs mostram "assinatura inválida" | `INSTAGRAM_APP_SECRET` não é a chave do app que recebe os avisos | Login unificado: Configurações do app, Básico, Chave secreta do app. Login do Instagram: chave secreta do app do Instagram |
| Direct funciona, comentário não chega | Falta Acesso Avançado de comentários ou o app não está Live | Seção 4 |
| Nada chega e a Vercel não registra nenhum aviso | Campos do webhook do app vazios (o painel mostrou ligado, mas não salvou), `assinar-conta` não rodou ou a conta é privada | `conferir-avisos`; se faltar campo, `assinar-app`; se faltar a conta, `assinar-conta`; conferir conta pública e profissional |
| Erro 190 | Token revogado (login unificado) ou vencido (login do Instagram, 60 dias) | Login unificado: gerar outro na configuração do app. Login do Instagram: `renovar-token`. Depois `enviar-variaveis` e `publicar` |
| Erro 10 ou 200 nas respostas | Permissão faltando no token ou "Permitir acesso às mensagens" desligado | Gerar o token de novo com as permissões; ligar no app do Instagram |
| Erro de resposta privada repetida | A Meta só permite uma por comentário | Normal: o aviso foi reenviado |

A documentação oficial da Meta (`developers.facebook.com/docs/instagram-platform`) é a fonte de verdade. A Meta muda as telas sem aviso: se o painel não bater com o roteiro, pedir ao aluno que descreva o que vê.

## 7. Teste local

```bash
py -3 scripts/montar_robo.py --regras assets/regras.exemplo.json --pasta {pasta-temporaria}
node scripts/testar-robo.mjs {pasta-temporaria}
```

Simula verificação do webhook, assinatura falsa, comentário com e sem palavra-chave, loop da própria conta, direct com botão e erro da Meta. Não toca a internet.
