---
name: "source-command-trafego-conexao"
description: "Porta única de entrada para conectar o projeto com o Meta Ads (Facebook + Instagram). Confere os pré-requisitos no Meta, conecta sempre primeiro pelo conector oficial da Meta no Claude (MCP via OAuth, sem token) e testa; só se a conta ainda não estiver liberada no conector (ou o conector não responder) configura o App via Facebook Developers (token permanente no .env). Valida a conexão e salva o modo em META_AUTH_MODO e a conta padrão em FB_AD_ACCOUNT_ID. Skill reutilizável, chamada por qualquer skill de Meta Ads quando META_AUTH_MODO ainda não está configurada ou tem valor antigo."
---

# source-command-trafego-conexao

Use esta skill quando o usuário pedir o comando `/trafego-conexao` do workshop (ou `trafego-conexao`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/trafego-conexao.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Tráfego Conexão. Conectar o Projeto com o Meta Ads

Orquestrador da conexão. Conduz sempre pelo conector da Meta, testa, e só passa para o App quando o teste mostra que o conector não serve para a conta do aluno. Valida e salva a preferência em `META_AUTH_MODO` no `.env`. As skills `/trafego-*` e os commands `/ads-relatorio` e `/enviar-relatorio-ads` leem essa variável para saber qual caminho usar.

A especificação técnica completa está em `.claude/skills/trafego-conexao/SKILL.md`. Leia esse arquivo antes do Passo 0: ele é a fonte de verdade de cada passo abaixo.

Os dois modos:

- **`MCP_CONECTOR`** (sempre o primeiro caminho). Conector oficial da Meta adicionado no Claude. Login pelo Facebook, sem token, sem App, sem instalar nada.
- **`APP`** (reserva). App no Facebook Developers com token permanente no `.env`. Só entra depois do teste do conector: conta ainda não liberada pela Meta no conector, ou conector sem resposta depois das conferências.

O aluno não escolhe o modo no início. Se ele pedir o App antes de testar, explicar em 2 linhas que o conector é mais simples e propor o teste; só seguir direto para o App se ele insistir.

---

## Pré-requisitos no Meta (antes do Passo 0)

Aplicar a seção **0. Pré-requisitos no Meta** da SKILL. Se o aluno não tiver certeza de que já tem Business Manager (com o mesmo nome da Página), Página, Conta de Anúncios, forma de pagamento já ativa (cartão e PIX no mesmo dia, boleto de 1 a 3 dias úteis) e pixel, além das conferências de acesso (verificação em duas etapas ligada, admin da BM com acesso de administrador também na conta de anúncios, ativos atribuídos ao usuário na BM e Instagram profissional vinculado, sem o qual os anúncios não entregam em Reels e Stories), perguntar. Faltando algo, mostrar o mapa de onde criar cada item, encerrar e pedir para rodar `/trafego-conexao` de novo quando terminar.

---

## Passo 0. Verificar estado atual

Aplicar a seção **1. Passo 0** da SKILL, lendo só a linha `META_AUTH_MODO` do `.env`:

- **`MCP_CONECTOR` ou `APP`:** antes do menu, conferir o que falta. No `APP`, se `FB_ACCESS_TOKEN_PERMANENTE` estiver sem valor (`grep -q "^FB_ACCESS_TOKEN_PERMANENTE=." .env`), avisar em 1 linha que o token não está salvo e acionar direto o `/gerar-token-permanente-facebook-ads` para gerar um token novo do App que já existe (o modo `APP` só é gravado depois que um token do App passa nos testes), sem o menu e sem o `/criar-aplicativo-analise-ads`. Só criar App (seção 4.2 da SKILL desde o passo 1) se o aluno disser que não tem mais o App. Nos dois modos, conferir se `FB_AD_ACCOUNT_ID` tem valor (`grep -q "^FB_AD_ACCOUNT_ID=." .env`). Se faltar, avisar em 1 linha que falta escolher a conta padrão e ir direto para a validação ("Validar a conexão atual" da SKILL), que completa a conta. Com tudo presente, mostrar o menu da SKILL: no conector, manter, validar ou trocar a conta padrão (sem opção de trocar para o App); no App, manter, passar para o conector (recomendado), validar ou trocar a conta padrão.
- **`HIBRIDO` (valor legado de versão antiga):** avisar que agora a conexão é pelo conector, testar o conector e gravar `MCP_CONECTOR` se passar; se a conta não estiver liberada, validar o token que já existe e gravar `APP`. O token salvo continua no `.env`.
- **Valor não reconhecido:** avisar e seguir para o Passo 1.
- **Ausente ou vazio:** seguir para o Passo 1 sem aviso.

---

## Passo 1. Conectar pelo conector da Meta

Aplicar a seção **2. Passo 1** da SKILL: sem perguntar o modo, explicar em poucas linhas que a conexão vai pelo conector oficial da Meta (cerca de 1 minuto, sem token) e que, depois de conectar, a conta é testada. Seguir para o Passo 2A.

---

## Passo 2A. Caminho MCP (adicionar o conector)

🔍 Próximo passo: adicionar o conector da Meta no Claude Desktop. Tempo estimado: cerca de 60 segundos.

Aplicar a seção **3.1** da SKILL: o aluno adiciona o conector personalizado (URL `https://mcp.facebook.com/ads`, nome "Meta Ads"), autoriza no Facebook e avisa "conectei". Recomendar ligar "Needs approval" nas ferramentas de escrita do conector, como reforço do bloco 🛡️ do chat (nunca no lugar dele). Depois, Passo 3.

Este passo também é usado pelo `/trafego-dashboard` quando o aluno ainda não tem o conector: nesse caso, depois do "conectei", voltar para o `/trafego-dashboard`.

---

## Passo 2B. Caminho App (só depois do teste do conector)

Só chega aqui quando o Passo 3 mostrou que a conta não foi liberada no conector (seção 5.1.2 da SKILL) ou que o conector não responde depois das conferências da seção 5.1, quando o modo `APP` já estava ativo, ou quando o aluno insistiu no App.

🔍 Próximo passo: criar o App no Facebook Developers e gerar o token permanente. Tempo estimado: 8 a 12 minutos.

Aplicar a seção **4** da SKILL:

1. **4.1. Checar se já existe token** com `grep -q`. Se existir, oferecer usar o token atual (só valida) ou gerar um novo. Nunca mostrar o passo a passo de criação para quem já tem o App.
2. **4.2. Encadeamento das skills do App**, quando não há token:
   - `/criar-aplicativo-analise-ads` (cria e publica o App)
   - `/gerar-token-permanente-facebook-ads` (Usuário do Sistema, ativos, token, 3 testes, `FB_ACCESS_TOKEN_PERMANENTE`, `META_AUTH_MODO=APP` e conta padrão pela listagem automática)
   - `/obter-id-conta-anuncios`, só se a conta padrão continuar faltando depois da listagem automática
3. **4.3. Listagem automática das contas** quando a conta padrão não estiver gravada. O ID da conta nunca é pedido ao aluno quando a listagem está disponível.

Depois, Passo 3.

---

## Passo 3. Validar a conexão

Aplicar a seção **5** da SKILL, conforme o modo:

- **MCP:** seção 5.1 (descobrir a tool pelo final do nome `ads_get_ad_accounts` e chamar) e 5.1.1 (conta padrão com a coluna do conector, por `is_ads_mcp_enabled` e `is_queryable`). Faltou uma BM ou conta na lista: marcar em facebook.com/settings/?tab=business_tools, sem refazer o login (seção 5.1). Conta não liberada no conector: seção 5.1.2, que primeiro sugere conectar por outra BM em que o aluno seja admin e só depois recomenda o App (Passo 2B). Conector com erro ou sem resposta: protocolo de erro da 5.1.2 (recarregar, reconectar, outro perfil admin, outra BM); só se falhar, oferecer o App. Nunca repetir tentativas seguidas e respeitar o ritmo de cerca de 200 chamadas por hora (seção 5.1).
- **APP:** seção 5.2 (3 testes, cada um numa chamada `Bash` própria) e, em caso de erro, o mapa de erros da seção 5.3.

Nunca salvar `META_AUTH_MODO` antes da validação passar.

✅ Concluído: conexão validada.

---

## Passo 4. Salvar no `.env`

Aplicar a seção **6** da SKILL:

- **MCP:** `META_AUTH_MODO=MCP_CONECTOR`, `FB_AD_ACCOUNT_ID` e `FB_AD_ACCOUNT_IDS` (as tools de escrita do conector exigem a conta). Nenhum token.
- **APP:** conferir com `grep -q` o que o `/gerar-token-permanente-facebook-ads` já gravou e completar o que faltar.
- **Os dois modos:** tentar descobrir e gravar `FB_PAGE_ID` e `FB_INSTAGRAM_USER_ID` (seção 6.3). Se não der, seguir sem travar.

Gravar cada variável com o comando de uma linha da seção "LEITURA SEGURA DO .env" do CLAUDE.md (item 4), sem abrir o `.env` com Read, Edit ou Write. Não sobrescrever outras variáveis. Não tocar em `RELATORIO_AUTH_MODO`.

---

## Passo 5. Saída final

Aplicar a seção **7** da SKILL: confirmar o modo e a conta padrão, lembrar do pixel (`/pagina-pixel` para instalar, `/trafego-pixel` para conferir) e recomendar `/trafego-criar-campanha` como próximo passo.

---

## Princípios que este command nunca viola

Respeitar os princípios da seção **9** da SKILL. Em especial:

1. Nunca salvar `META_AUTH_MODO` antes da validação passar, e nunca gravar valor diferente de `MCP_CONECTOR` ou `APP`.
2. Nunca exibir o token nem o conteúdo do `.env` no chat. Presença com `grep -q`, uso por substituição dentro do `curl`, exibição com `***TOKEN_MASCARADO***` ou só "salvo".
3. Cada `curl` à Graph API é uma chamada `Bash` independente. Nunca `python3 << 'EOF'` nem `curl | python3 -c` com o token.
4. Nunca tocar em `RELATORIO_AUTH_MODO`.
5. Idempotente: pode ser chamado várias vezes sem efeito colateral.
