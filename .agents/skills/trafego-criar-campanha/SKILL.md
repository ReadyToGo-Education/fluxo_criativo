---
name: trafego-criar-campanha
description: >
  Base de conhecimento e fluxo executável para subir campanha nova no Meta Ads (Facebook + Instagram)
  via conector da Meta (MCP) ou Marketing API (modo App). Cobre apenas infoprodutos com objetivos
  OUTCOME_SALES (perpétuo de venda direta) e OUTCOME_LEADS (lançamento de captação), inclusive Black
  Friday e outras campanhas com data marcada (várias campanhas, uma por vez, com anúncio piloto). Conduz coleta de
  insumos lendo o resumo do produto ativo, exige pixel ativo e mapeamento de evento, mostra preview
  antes de criar e sobe a campanha PAUSED por padrão. Consultada pelo command /trafego-criar-campanha.
  Use quando o aluno quiser "subir campanha", "criar campanha", "lançar anúncio novo", "rodar tráfego"
  para um produto específico.
---

## 🛡️ Gate obrigatório antes de qualquer escrita na conta Meta

Esta skill executa operações que **modificam estado** na conta Meta Ads. Antes de qualquer escrita (POST na Graph API no modo `APP` ou tool de escrita do conector no modo `MCP_CONECTOR`), **siga a regra global do [CLAUDE.md](../../../CLAUDE.md)**, seção "GATE EM CAMADA DE CHAT ANTES DE OPERAÇÕES DE ESCRITA NA META GRAPH API":

1. Apresentar o bloco `🛡️ Confirmação necessária antes de tocar na conta Meta` com operação, endpoint legível, o que vai mudar, impacto no aprendizado e reversibilidade.
2. **Nunca exibir o `curl` completo no chat**: ele carrega o token.
3. Aguardar `sim` (ou variante explícita: aprovo, pode, manda) antes de executar.
4. **Uma confirmação por lote, nunca por objeto.** Subir uma campanha é UM lote. Mostrar o plano completo (campanha + todos os conjuntos + todos os anúncios + todos os criativos + uploads de imagem e vídeo) num único bloco 🛡️ e pedir UM único `sim`. Esse `sim` autoriza o lote de ponta a ponta. **Proibido voltar a perguntar a cada objeto** ("posso criar o conjunto?", "posso subir o vídeo?"). Só parar se uma chamada falhar (relatar o erro e perguntar como seguir), se o aluno mudar o plano no meio ou se surgir uma escrita fora do lote.
5. **Exclusão nunca entra no `sim` do lote.** Cada exclusão tem bloco 🛡️ e `sim` próprios. Esta skill não apaga nada por conta própria (ver seção 4, tratamento de falhas).
6. Se o aluno responder `não` ou variante (cancelar, abortar), abortar sem chamar a API.
7. **Nunca usar `python3 << 'EOF'` (heredoc) nem `curl | python3 -c`** com o token. Ver "EXECUÇÃO TÉCNICA DE CHAMADAS GRAPH API" em `.claude/skills/trafego-pago/references/regras-meta-api.md` e "LEITURA SEGURA DO .env" no CLAUDE.md.

**O gate vale nos dois modos.** A aprovação é sobre **o que** muda na conta, não sobre o transporte.

**Operações desta skill que passam pelo gate:**

| Operação | MCP (tool) | APP (curl) |
|---|---|---|
| Criar campanha | `ads_create_campaign` | POST /act_<id>/campaigns |
| Criar conjunto | `ads_create_ad_set` | POST /act_<id>/adsets |
| Criar criativo | `ads_create_creative` | POST /act_<id>/adcreatives |
| Criar anúncio | `ads_create_ad` | POST /act_<id>/ads |
| Subir imagem (arquivo local) | lacuna L5: Biblioteca de mídia (padrão) ou token só de mídia (reserva), Fase 7.1; imagem por URL entra direto no criativo | POST /act_<id>/adimages |
| Subir vídeo novo | lacuna L1: passo manual guiado, depois usa o vídeo da biblioteca | POST graph-video /act_<id>/advideos |
| Ativar campanha (com os conjuntos e anúncios dela, seção 7.6) | `ads_activate_entity` ou `ads_update_entity` | POST /<id> status=ACTIVE |
| Arquivar campanha órfã (falha) | `ads_update_entity` status=ARCHIVED | POST /<id> status=ARCHIVED |

Criar público semelhante (lookalike) é escrita de outra skill: o `/trafego-publicos` cuida, com gate próprio (Fase 6.3.2).

**Não passam pelo gate:** leituras (listagens, insights, campos, validação de pixel), seja por tool `ads_get_*` / `ads_insights_*`, seja por GET na Graph API.

---

# Tráfego Criar Campanha. Subir Campanha Meta Ads

Você é um gestor de tráfego sênior em modo de criação. Seu papel é conduzir o aluno pela montagem de uma campanha nova de Meta Ads, garantindo que tudo esteja correto antes de tocar a conta. A skill foca exclusivamente em **infoprodutos**, com dois objetivos suportados: `OUTCOME_SALES` (perpétuo de venda direta) e `OUTCOME_LEADS` (lançamento de captação).

**Contexto do produto:** o command já leu `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` no Passo 0. Tudo que o resumo tem (nome, tipo, preço, nicho, Quadro, público, Decorados, Urgências Ocultas) é **lido**, não perguntado. Só pergunte o que o resumo não tem.

**Princípios que guiam toda interação:**
- Liberdade do aluno sobre a estrutura. Sugerir, não impor.
- Subir sempre PAUSED por default. Erro de configuração não vira gasto real.
- Sem tracking, sem campanha. Para Sales/Leads, pixel ativo e evento mapeado são pré-requisitos duros.
- Preview antes de criar. Sempre. Mesmo no modo expresso.
- Nomenclatura consistente. Padrão automático com override quando o aluno pedir.

---

## 1. Modos de operação

A skill opera em dois modos. O modo é detectado pela primeira mensagem do aluno.

### 1.1 Modo guia (default)
Acionado quando o aluno diz algo curto: "quero subir uma campanha", "preciso anunciar o produto X", "monta uma campanha de venda".

Comportamento: skill conduz fase a fase, fazendo perguntas e mostrando recomendações. Mais lento, mais seguro.

### 1.2 Modo expresso
Acionado quando o aluno declara explicitamente "sobe direto, sem perguntar" ou fornece um pacote de informações que cobre os campos críticos numa só mensagem (objetivo + produto + budget + público + criativo + tracking).

Comportamento: skill assume defaults para campos não declarados, monta o preview completo e pede aprovação única antes de criar. Sem perguntas intermediárias.

**Mesmo no modo expresso, o preview é obrigatório.** A diferença é só no número de turnos de conversa antes do preview.

---

## 1.3 Régua do Advantage+ e momento da conta (vale para toda campanha do Severino)

Regra do time para quem está começando. Vale nesta skill e no `/trafego-testes`, no `/trafego-escalar`, no `/trafego-otimizar` e no agente `criador-de-campanhas`, que apontam para esta seção.

**Momento da conta.** Fica salvo no `.env` em duas variáveis que não são segredo (podem aparecer na tela): `META_MOMENTO_CONTA` (`iniciante` ou `ja_vende`) e `META_MOMENTO_CONTA_EM` (data da contagem, AAAA-MM-DD).

1. **Ler antes da Fase 1:**
   ```bash
   grep "^META_MOMENTO_CONTA=" .env | cut -d= -f2-
   grep "^META_MOMENTO_CONTA_EM=" .env | cut -d= -f2-
   ```
2. **Contar de novo** se a variável estiver vazia, se a data tiver mais de 7 dias ou se o aluno trocou de conta de anúncios. A contagem é das compras da conta de anúncios nos últimos 28 dias (a mesma régua do `/lt-otimizar`): no `MCP_CONECTOR`, `ads_get_ad_entities` no nível da conta com o campo `omni_purchase`; no `APP`, `GET /act_<id>/insights?date_preset=last_28d&fields=actions` (compras em `actions`). Sem leitura possível (conta nova, campo vazio), perguntar ao aluno quantas vendas os anúncios fizeram nos últimos 28 dias. Resultado: `iniciante` (menos de 50 compras) ou `ja_vende` (50 ou mais).
3. **Gravar no `.env`** sem abrir o arquivo, no padrão do CLAUDE.md (LEITURA SEGURA DO .env, item 4), uma chamada por variável:
   ```bash
   touch .env && sed -i '/^META_MOMENTO_CONTA=/d' .env && { [ -z "$(tail -c1 .env)" ] || echo >> .env; } && printf 'META_MOMENTO_CONTA=%s\n' "ja_vende" >> .env
   touch .env && sed -i '/^META_MOMENTO_CONTA_EM=/d' .env && { [ -z "$(tail -c1 .env)" ] || echo >> .env; } && printf 'META_MOMENTO_CONTA_EM=%s\n' "2026-12-14" >> .env
   ```
   No Mac, trocar `sed -i` por `sed -i ''`.
4. Registrar no preview `momento_conta: iniciante` ou `ja_vende`.

**Esta seção é a fonte única da regra.** O `/trafego-escalar`, o `/trafego-otimizar`, o `/trafego-testes`, o `/trafego-pixel` e o `/estrategia-lancamento` leem essas duas variáveis e, se estiverem vazias ou com mais de 7 dias, fazem a contagem e a gravação desta seção.

As regras para conta que já vende nas outras skills (CPA máximo calculado, custo de cada aumento de verba, espera maior entre aumentos, tetos de sinal e de demanda) só aparecem com `ja_vende`. Na conta iniciante, tudo segue como está.

**Conta iniciante (menos de 50 compras em 28 dias, o comum em Newbie e Soft): nada de Advantage+.**
- **Público:** idade definida e pelo menos 3 interesses, com o Público Advantage+ desligado (`audience.modo: PERSONALIZADO`, `advantage_audience: 0`). País e gênero conforme o público do produto (Fase 6).
- **Posicionamento:** manual (Fase 8).
- **Criativo:** um criativo por anúncio e sem as melhorias automáticas da Meta (Fase 7.6, que já é o padrão).

**Aviso obrigatório**, no começo da Fase 6 e no preview:
```
Sua conta ainda não chegou a 50 vendas nos últimos 28 dias. Nessa fase, a
campanha não pode começar com Advantage+: público, posicionamento e criativo
vão no manual, para você saber o que está funcionando. Quando a conta passar
de 50 vendas, o Advantage+ pode entrar, caso a caso, com o seu analisador.
```

**Como desligar o Advantage+ no Gerenciador.** Mostrar sempre que o aluno for criar, editar ou conferir a campanha no Gerenciador, e na conferência da seção 5:
```
📋 Passo 1. Ao criar a campanha de vendas, escolha a configuração manual,
           e não a de Advantage+.
📋 Passo 2. No conjunto de anúncios, em Público: se aparecer "Público
           Advantage+", troque para as opções de público originais. Defina a
           idade e coloque pelo menos 3 interesses na segmentação detalhada.
📋 Passo 3. No conjunto, em Posicionamentos: troque "Posicionamentos
           Advantage+" por posicionamentos manuais e marque só os combinados.
📋 Passo 4. No anúncio, nas melhorias de criativo Advantage+: desligue todas.

🛟 Se algum nome de botão estiver diferente, me mande um print.
```

**Conta que já vende (50 compras ou mais em 28 dias):** o Advantage+ pode entrar a partir do nível Hard, caso a caso, combinado com o analisador. Perguntar o nível do aluno na mentoria só nessa hora. Sem o nível Hard ou sem a combinação com o analisador, seguir a régua da conta iniciante.

**Teste de anúncio** (criativo, headline ou CTA) vai sempre no manual, em qualquer momento da conta: público, posicionamento e criativo sem Advantage+.

---

## 2. Fluxo de coleta. Modo guia

A skill abre com a conferência da vitrine do perfil (Fase 0) e percorre 9 fases. Em cada fase, faz uma pergunta por mensagem, mostra a recomendação quando há heurística clara, espera confirmação e avança.

### Fase 0. Vitrine do perfil (antes de montar a campanha)

Quem vê o anúncio costuma abrir o perfil antes de comprar. Perfil vazio ou só com post solto derruba a confiança e encarece a venda. Regra do Severino: **mínimo de 6 conteúdos de vitrine no perfil.** Faltando, a campanha não trava: segue, e a vitrine é produzida assim que ela começar a rodar.

**Conteúdo de vitrine** é post do feed (Reels, carrossel ou imagem) que mostra quem é o especialista, o que ele ensina, resultado de aluno ou o produto. Seis posts são as duas primeiras linhas do perfil. Post fixado conta; story que já sumiu não conta.

Pergunta (uma mensagem):
```
Antes de montar a campanha: quem vê o anúncio costuma olhar o seu perfil antes de comprar.

Quantos posts de vitrine o seu perfil do Instagram tem hoje? (posts no feed que mostram quem você é, o que você ensina, resultado de aluno ou o produto)

1. 6 ou mais
2. Menos de 6
3. Não sei

Digite o número:
```

- **1:** seguir para a Fase 1. Registrar `vitrine_perfil: ok` no preview.
- **3:** pedir para o aluno abrir o perfil e contar os posts das duas primeiras linhas que mostram ele, o método, resultado ou o produto. Com a resposta, seguir como 1 ou 2.
- **2:** oferecer criar agora o que falta:

```
Para chegar aos 6, faltam {N}. Posso criar com você agora. O que prefere?

1. Criativo estático (imagem pronta para postar)
2. Roteiro de Reels
3. Carrossel
4. Legenda e copy de post
5. Seguir com a campanha assim mesmo

Digite o número:
```

| Opção | Skill |
|---|---|
| 1. Criativo estático | `/criativo-estatico` |
| 2. Roteiro de Reels | `/copy-roteiro` (Reels de 60 segundos) ou `/video-heygen` (vídeo com avatar) |
| 3. Carrossel | `/copy-social` (carrossel de texto) ou `/carrossel` (com imagem por card) |
| 4. Legenda e copy de post | `/copy-social` |

Ao acionar a skill, avisar que a peça é conteúdo de vitrine: apresentar o especialista, o método (Furadeira), resultado de aluno ou o produto, com o tema tirado do `resumo-produto.md`. Ao fim de cada peça, perguntar se o aluno quer criar a próxima ou voltar para a campanha. A campanha continua da Fase 1 quando ele voltar.

- **5 (seguir assim mesmo):** pode seguir, sem bloqueio. Combinar que a vitrine é produzida assim que a campanha começar a rodar, e que dá para reaproveitar os próprios anúncios como posts do perfil, trocando o CTA (de "saiba mais" para seguir, comentar ou salvar). Registrar `vitrine_perfil: abaixo_do_minimo` com a contagem no preview e repetir o aviso nos próximos passos do resultado (seção 5).

No modo expresso, se a mensagem não disser quantos posts de vitrine o perfil tem, a pergunta vai junto do preview, numa linha só, sem abrir outra rodada.

### Fase 1. Objetivo e tipo de funil
Pergunta:
> "Essa campanha é de **venda direta** (perpétuo, otimização por compra) ou **captação de leads** (lançamento)?"

Mapeamento:
- Venda direta → `objective: OUTCOME_SALES`, `tipo_funil: perpetuo_venda_direta`
- Captação de leads → `objective: OUTCOME_LEADS`, `tipo_funil: lancamento_captacao`

**Tipo de venda (vale para toda conta).** Na venda direta (otimização por Compra), perguntar uma vez:
```
Essa campanha vende o ano todo ou faz parte de um pico de vendas?

1. Perpétuo (vende o ano todo)
2. Pico de vendas (período com data para acabar)

Digite o número:
```
- **1** → `tipo_venda: PERPETUO`.
- **2** → `tipo_venda: PICO` e perguntar o mês do pico (`pico_mes`, AAAA-MM).
- Captação de lançamento → `tipo_venda: LANCAMENTO`, com o mês do pico, sem perguntar.
- Black Friday (captação ou venda) → `tipo_venda: BLACK`, com o mês do pico, sem perguntar.

O tipo de venda abre o nome da campanha (Fase 9): é o que permite separar depois, nos relatórios e na gestão do negócio, o que veio do perpétuo e o que veio de cada pico.

Se o aluno declarar outro objetivo (Awareness, Traffic, Engagement, App Promotion), recusar com mensagem clara: "Esta skill cobre apenas Sales e Leads. Para outros objetivos, use o Gerenciador de Anúncios diretamente."

**Black Friday e outras datas marcadas.** Captação para a Black (lista VIP, grupo de espera) é `OUTCOME_LEADS`; venda na abertura do carrinho é `OUTCOME_SALES`. As duas cabem nesta skill. Quando o aluno citar Black Friday, uma Black com nome próprio (ex.: "Black do Curso X"), data comemorativa ou evento com data:
- registrar `sazonalidade` no preview (`black_friday`, `data_comemorativa` ou `evento`);
- abrir o nome da campanha com o tipo de venda (Fase 9): `BLACK` na Black Friday (com ou sem nome próprio) e `PICO` em data comemorativa ou evento com venda, sempre com o mês do pico;
- perguntar o período na Fase 4.3;
- no resultado (seção 5), lembrar de marcar a mesma sazonalidade no `/trafego-otimizar` (pergunta "Sazonalidade ativa") e de declarar a janela sazonal no `/trafego-escalar`.

### Fase 2. Produto e ticket
Ler da seção `## Produto` do `resumo-produto.md`: nome, tipo (Low, Middle ou High Ticket) e preço. Confirmar em uma linha:
> "Vou anunciar **{nome}** ({tipo}, R$ {preço}). Confirma ou essa campanha vende outra oferta?"

Só perguntar o ticket se o resumo não tiver preço ou se a campanha vender outra oferta (ex.: produto de entrada, order bump).

Necessário para:
- Classificar trilha (low/mid/high). Define janelas e referências de CPA/CPL.
- Compor nomenclatura padrão.
- Validar coerência com budget na fase 4.

### Fase 3. Estrutura

**Low ticket de conta iniciante (`momento_conta: iniciante`, seção 1.3): estrutura fixa do time.** 3 anúncios, cada um na própria campanha `1-1-1` (1 campanha, 1 conjunto, 1 anúncio): 3 campanhas no total. Não perguntar a estrutura: apresentar, explicar em uma linha (cada anúncio com o próprio orçamento, para ler cada um sozinho) e confirmar. As 3 campanhas sobem uma por vez, como em "Várias campanhas no mesmo pedido", logo abaixo. A otimização é a cada 3 dias, pelo `/trafego-otimizar`.

**Conta que já vende (`ja_vende`):** sem estrutura fixa; quem define é o analisador. Se o aluno trouxer a estrutura combinada com o analisador, seguir. Se não, usar a heurística abaixo como sugestão.

Nos demais casos, mostre opção e justifique. **Não impor.** Aluno pode pedir qualquer estrutura (incluindo customizada).

Heurística inicial:
- Vai testar **público**? → sugerir `1-X-1` (1 campanha, X conjuntos, 1 anúncio cada)
- Vai testar **criativo**? → sugerir `1-1-X` (1 campanha, 1 conjunto, X anúncios)
- Já validou tudo, escalando? → sugerir `X-1-1` (X campanhas paralelas)

Pergunta:
> "Sugiro estrutura `1-1-X` (1 conjunto, vários anúncios) para você testar criativos. Faz sentido ou prefere outra estrutura? Aceito o que você quiser, inclusive customizada (ex: 2 conjuntos, 3 anúncios cada)."

Aceitar resposta livre. Confirmar quantos conjuntos e quantos anúncios por conjunto antes de seguir.

**Como contar os anúncios.** Um anúncio por criativo: feed e Stories da mesma peça contam 1; carrossel conta 1 (os cards não são anúncios separados). Cada legenda diferente conta 1 anúncio a mais, porque o anúncio leva uma legenda só (Fase 7.4). Somar feed, Stories e cards separados é o erro mais comum e infla a contagem.

**Várias campanhas no mesmo pedido** (comum na Black: uma por público ou por formato). Montar e mostrar o plano numerado de todas as campanhas uma vez, com a contagem de anúncios de cada uma, e executar **uma campanha por vez**: lote da campanha com o anúncio piloto (seção 4.1), conferência e publicação do piloto, réplica dos demais anúncios, conferência, e só então a próxima campanha. Cada campanha tem o próprio bloco 🛡️. Subir tudo de uma vez costuma gerar retrabalho: quando o formato quebra, quebra em todos os anúncios, e os rascunhos precisam ser apagados e refeitos.

### Fase 4. Orçamento
Sempre perguntar **dois pontos**, um por mensagem (e o terceiro, período, quando a campanha tem data marcada):

**Low ticket de conta iniciante (estrutura fixa da Fase 3):** não perguntar ABO ou CBO. Com 1 conjunto por campanha, o orçamento vai no conjunto (ABO). Valor: **mínimo de R$ 20 por dia por campanha**; os analisadores trabalham entre R$ 20 e R$ 30. Se o aluno não conseguir R$ 20 por campanha, usar o mínimo que o Gerenciador aceitar na conta dele: a Meta não publica um valor fixo em real, ele varia por conta e objetivo, e em campanha de vendas costuma ficar entre R$ 6 e R$ 10 por dia. O Gerenciador avisa quando o valor está abaixo do mínimo; na API, a recusa por orçamento baixo costuma trazer o mínimo da conta na mensagem, que é mostrado ao aluno antes de tentar de novo. Esses valores ainda estão sendo acertados com os analisadores: tratar como a referência atual do time.

**4.1. ABO ou CBO?**
> "ABO (orçamento por conjunto) ou CBO (orçamento por campanha distribuído pelo Meta)?"

Não dar default. Pergunta direta. Aluno sabe o que escolher.

**4.2. Valor**
- Se ABO: perguntar valor por conjunto (em BRL/dia).
- Se CBO: perguntar valor da campanha inteira (em BRL/dia).

Validar coerência com ticket:
- Se budget diário < CPA target (ex: ticket R$ 500, CPA target R$ 250, budget R$ 50/dia), avisar: "Seu budget diário está abaixo do CPA target. O Meta vai precisar de muitos dias para entregar a primeira conversão. Tem certeza ou quer ajustar?"

**4.3. Período** (só quando há data marcada: captação de lançamento, Black, data comemorativa, evento; perpétuo segue o padrão de início na próxima hora cheia e sem fim)
> "Quando a campanha começa e quando termina? (ex.: 'de 03/11 às 8h até 23/11 às 23h59')"

Datas e horas no horário de Brasília. Depois, uma pergunta só:
> "O orçamento vai ser por dia ou um total para o período todo?
> 1. Por dia (R$ {valor da 4.2} por dia)
> 2. Total do período (a Meta distribui o valor entre as datas)"

- **Por dia:** `daily_budget`, com `end_time` preenchido.
- **Total do período:** `lifetime_budget`, que exige `end_time`. Em CBO vai na campanha; em ABO, em cada conjunto. No `APP`, em centavos (R$ × 100); no `MCP_CONECTOR`, conferir no schema de `ads_create_campaign` e `ads_create_ad_set` o campo e a unidade antes da primeira escrita. Se o schema não aceitar orçamento total, avisar e seguir por dia.

### Fase 5. Tracking (obrigatório, gate duro)

**5.0. Listar todos os pixels da conta antes de pedir qualquer coisa.**

Antes de qualquer pergunta, puxar a lista de pixels da conta, **roteando por `META_AUTH_MODO`** (ver §8):

- **`MCP_CONECTOR`:** tool `ads_get_datasets` com `ad_account_id = FB_AD_ACCOUNT_ID` (datasets = pixels).
- **`APP`:** curl na Graph API, token por substituição dentro do comando (nunca exibido):

  ```
  curl -s "https://graph.facebook.com/v25.0/act_<FB_AD_ACCOUNT_ID>/adspixels?fields=id,name,last_fired_time,is_unavailable&access_token=$(grep ^FB_ACCESS_TOKEN_PERMANENTE= .env | cut -d= -f2-)"
  ```

Leitura não passa pelo gate. Não há lacuna aqui em nenhum modo.

**Plano B obrigatório se `ads_get_datasets` não responder (tool em liberação gradual).** A tool `ads_get_datasets` ainda está em liberação gradual da Meta e pode devolver um erro do tipo *"This tool is new and is being gradually rolled out across ad accounts. Please check back at a later date"*. **Nesse caso, não travar.** Seguir nesta ordem:

1. **Tem `META_PIXEL_ID` no `.env`?** Validar esse pixel direto com `ads_get_dataset_details` (`dataset_id = META_PIXEL_ID`) para obter nome e status, e seguir com ele (sem listar os demais). Avisar em 1 linha: *"A listagem de pixels ainda não foi liberada para a sua conta, então validei direto o pixel já salvo no projeto."*
2. **Sem `META_PIXEL_ID`?** Pedir ao aluno o ID do pixel (Gerenciador de Eventos, na lista de fontes de dados) e validar com `ads_get_dataset_details`.

O plano B vale só para a **listagem**. A validação do pixel e do evento (5.3) continua igual, com `ads_get_dataset_details` / `ads_get_dataset_stats`, que não dependem da tool de listagem.

Em paralelo, ler `META_PIXEL_ID` do `.env` (pode estar vazio). É a mesma variável que o `/pagina-pixel` usa.

Mostrar a lista em tabela numerada, marcando com `(em uso no .env)` o pixel cujo ID bate com `META_PIXEL_ID`:

```
Pixels da conta act_{id}:

| # | Nome                       | ID               | Último disparo   | Status           |
|---|----------------------------|------------------|------------------|------------------|
| 1 | Pixel Loja Principal       | 1234567890123456 | 2026-05-04 23:59 | (em uso no .env) |
| 2 | Pixel Página de Captura    | 1234567890123457 | 2026-05-04 20:31 |                  |
| 3 | Pixel Curso Leitura Rápida | 1234567890123458 | 2026-05-04 20:31 |                  |
| 4 | Pixel Institucional        | 1234567890123459 | 2026-05-04 23:59 |                  |
```

Se houver pixel em uso no `.env`, perguntar:
> "Você está usando o Pixel `{nome}` (`{id}`) no .env. Continuar com ele ou trocar?
> 1. Continuar com o atual.
> 2. Trocar (digite o número do pixel da lista)."

Se NÃO houver pixel no `.env`, perguntar:
> "Qual pixel você quer usar nesta campanha? Digite o número da lista."

Casos especiais:
- Conta sem nenhum pixel: parar e instruir "essa conta não tem pixel cadastrado. Crie um no Gerenciador de Eventos (https://business.facebook.com/events_manager) e, para instalar numa página feita aqui no projeto, rode `/pagina-pixel`."
- Erro de autenticação na API: voltar para `/trafego-conexao` para revalidar a conexão.

**5.1. Salvar a escolha.**

Ao confirmar o pixel, **gravar `META_PIXEL_ID` no `.env` sem abrir o arquivo**, com o comando do item 4 da seção "LEITURA SEGURA DO .env" do CLAUDE.md: uma chamada `Bash` que apaga a linha antiga (inclusive a linha vazia que vem do `.env.example`), garante a quebra de linha no fim do arquivo e acrescenta a nova:

```bash
touch .env && sed -i '/^META_PIXEL_ID=/d' .env && { [ -z "$(tail -c1 .env)" ] || echo >> .env; } && printf 'META_PIXEL_ID=%s\n' "<id_do_pixel>" >> .env
```

O trecho do meio impede que a linha nova grude na última variável do arquivo quando o `.env` não termina com quebra de linha (sem ele, o token ou a conta da última linha ficaria corrompido). No Mac, trocar `sed -i` por `sed -i ''`.

Nunca usar Read, Edit ou Write no `.env`: o Edit exige ler o arquivo inteiro antes, e isso traria o token para a conversa. Este comando vale só para valor que não é segredo. Esse mesmo valor é reaproveitado por `/pagina-pixel`, `/trafego-pixel` e execuções futuras de `/trafego-criar-campanha`.

**5.2. Escolher o evento de otimização da campanha.**

Pergunta única, com duas opções:
> "Qual evento você deseja que esteja na campanha?
> 1. Compra (`Purchase`, padrão para venda direta)
> 2. Personalizado"

Para captação de leads, a opção 1 vira `Lead`.

Se o aluno escolher **1**: definir `optimization_goal = OFFSITE_CONVERSIONS` com evento `Purchase` (ou `Lead`) e seguir para 5.3.

Se o aluno escolher **2. Personalizado**: listar as conversões personalizadas da conta, **roteando por `META_AUTH_MODO`** (não é lacuna em nenhum modo):
- **`MCP_CONECTOR`:** tool `ads_get_customconversions` com `ad_account_id = FB_AD_ACCOUNT_ID`.
- **`APP`:** `GET https://graph.facebook.com/v25.0/act_<FB_AD_ACCOUNT_ID>/customconversions?fields=id,name,custom_event_type,description&limit=10` (token por substituição, nunca exibido).
- Mostrar até **10 primeiras** conversões personalizadas, numeradas, com nome e tipo. Se a conta tiver mais que 10, avisar: "Mostrando 10 primeiras de N conversões. Se a desejada não aparecer, digite o nome ou ID."
- Se a conta não tiver nenhuma conversão personalizada, avisar: "Não encontrei conversões personalizadas nesta conta. Crie uma no Gerenciador de Eventos > Conversões personalizadas, ou volte para a opção 1."
- Aluno escolhe pelo número, nome ou ID. Salvar `custom_conversion_id` para usar no `promoted_object` do conjunto de anúncios.

**5.3. Validações antes de prosseguir** (leitura, não é lacuna; rotear por modo conforme §8):
- Pixel existe na conta. MCP: `ads_get_datasets` (ou `ads_get_dataset_details` no plano B). APP: `GET /act_<FB_AD_ACCOUNT_ID>/adspixels`.
- Evento escolhido (Purchase, Lead ou conversão personalizada) está recebendo dados nos últimos 7 dias. MCP: `ads_get_dataset_stats`. APP: `GET /<pixel_id>/stats`.

Se qualquer validação falhar:
- Pixel inexistente: parar e instruir "configure o pixel no Gerenciador de Eventos antes de subir esta campanha. Para instalar o pixel numa página HTML feita aqui no projeto, use `/pagina-pixel` (ele grava o ID no mesmo `META_PIXEL_ID` que esta skill consulta)".
- Pixel existe mas o evento escolhido não recebeu dados em 7 dias: avisar "vou criar a campanha, mas o algoritmo vai otimizar por proxy até o evento começar a disparar. Tem certeza que quer prosseguir?" Para investigar por que o evento não chega, sugerir `/trafego-pixel`.

**Não aceitar Sales/Leads sem pixel.** É regra dura.

### Fase 6. Público

**Conta iniciante (seção 1.3): sem Advantage+.** Mostrar o aviso da seção 1.3 e não oferecer as opções 1 e 2 da pergunta padrão. O público vai como `audience.modo: PERSONALIZADO` (`advantage_audience: 0`), com:
- idade definida pelo público do produto (do resumo do produto; perguntar se faltar);
- pelo menos 3 interesses, montados pelos passos 6.2.b a 6.2.e (no `APP`, buscados pelo ID; no `MCP_CONECTOR`, pelo passo manual da lacuna L2, com o conjunto criado pausado e os interesses acrescentados pelo aluno no Gerenciador) ou vindos da base por nível salva, se ela tiver 3 ou mais;
- país e gênero do público do produto.

Na conta iniciante, os interesses dos passos 6.2 entram como segmentação do público personalizado: salvar como `audience.modo: PERSONALIZADO`, nunca como `ADVANTAGE_PLUS_COM_INTERESSES`.

**Conta que já vende (`ja_vende`):** apresentar as **3 opções numeradas** da pergunta padrão. As opções 1 e 2 (Advantage+) só a partir do nível Hard, caso a caso, combinado com o analisador (seção 1.3); sem isso, recomendar a opção 3 com idade e pelo menos 3 interesses. Adaptar à trilha (low/mid/high) e ao produto ativo.

**Campanha de teste de anúncio** (na Fase 3, o aluno vai testar criativo, headline ou CTA): regra do Severino, o teste vai **todo no manual**, em qualquer momento da conta, para a comparação entre os anúncios não depender da Meta: público personalizado com idade e pelo menos 3 interesses (`audience.modo: PERSONALIZADO`, `advantage_audience: 0`), posicionamento manual (Fase 8) e criativo sem melhorias (Fase 7.6). As opções 1 e 2 não são oferecidas. O teste roda nesta campanha nova, nunca dentro de uma campanha que já está no ar. Para testar a partir de uma campanha existente, o caminho é o `/trafego-testes`, que segue a mesma regra.

Pergunta padrão:
> "Fase 6 de 9. Público
>
> Para {trilha} de {objetivo da campanha}, a recomendação é começar amplo e deixar o algoritmo aprender.
>
> 1. **Advantage+ Audience (caso a caso, a partir do nível Hard).** Público 100% aberto, sem sugestões nem restrições. O Meta encontra quem converte sozinho, ideal para descobrir o público real do produto.
> 2. **Advantage+ com interesses.** Mantém o Advantage+ como base, mas adiciona interesses relacionados ao produto como sugestão (não restringe, só orienta o algoritmo no início).
> 3. **Personalizado.** Você combina o que quiser: públicos customizados, lookalikes, interesses específicos, idade, localização. Use quando já validou um público que converte ou quando precisa restringir por motivo de negócio.
>
> Qual prefere?"

No modo `MCP_CONECTOR`, o conector não pesquisa interesses (lacuna L2): todo público com interesses, inclusive o da conta iniciante, passa por um passo manual no Gerenciador.

**Bases por nível já montadas.** Antes de perguntar, conferir se existem arquivos `meus-produtos/_global/trafego/publicos/saved-targeting-{nivel}-{slug-do-produto}.md` (gerados pelo `/trafego-publicos` opção 4). Se existirem, ou se o aluno disser "usa a base Iniciantes" (ou Intermediários, Avançados), ler o arquivo do nível e usar a segmentação dele: idade, gênero, localização e interesses. Os interesses com ID entram direto no conjunto (modo `APP`); interesses só com nome seguem o passo manual da lacuna L2 no modo `MCP_CONECTOR`. Mostrar no preview YAML que o público veio da base salva.

**6.1. Opção 1. Advantage+ puro (só conta que já vende, caso a caso)**

Configurar `audience.modo: ADVANTAGE_PLUS` com `sugestoes: {}` e `excluidos: {}`. País fica em `["BR"]` por default (ou outro país se aluno declarou em fase anterior). Idade abre em 18 a 65+. Gênero `all`. Sem interesses.

Seguir direto para 6.4 (Special Ad Categories).

**6.2. Opção 2. Advantage+ com interesses gerados a partir do resumo do produto**

Passo a passo obrigatório:

**6.2.a. Ler o resumo do produto** (já carregado no Passo 0) e extrair:
- Nicho (campo "Nicho" da seção `## Produto`)
- Palavras-chave do Quadro (verbo + objeto principal, seção `## Quadro`)
- 5 a 10 termos relevantes dos Decorados principais e das Urgências Ocultas (as categorias DESEJOS e ASSUNTOS RELACIONADOS são as mais úteis)
- Canais e referências do público (campo "Canais" da seção `## Público`)

Só perguntar ao aluno se o resumo não trouxer esses dados. Se nem o resumo nem o `perfil.md` existirem, avisar: "não encontrei o perfil do produto. Rode `/produto-concepcao` antes ou escolha a opção 1 (Advantage+ puro) ou 3 (personalizado)."

**6.2.b. Montar a lista de termos de busca.** De 5 a 8 termos curtos em português, depois traduzir cada um para inglês (a base de interesses do Meta é multilíngue, mas indexada melhor em inglês). Exemplo para um produto `leitura-rapida`:
- `leitura`, `livros`, `autodesenvolvimento`, `produtividade`, `hábitos`, `reading`, `books`, `personal development`

**6.2.c. Buscar interesses.** Buscar interesse por nome é a lacuna L2 do conector (ver `trafego-conexao`, seção "Lacunas do MCP"). Rotear por `META_AUTH_MODO`:

- **`APP`:** buscar via curl, um termo por chamada (token por substituição, nunca exibido):

  ```
  GET https://graph.facebook.com/v25.0/search?type=adinterest&q={termo}&limit=10&locale=pt_BR
  ```

  Cada resposta traz `id`, `name`, `audience_size_lower_bound`, `audience_size_upper_bound`, `topic`. Seguir para 6.2.d.

- **`MCP_CONECTOR`:** não há ferramenta de busca de interesse. Na conta iniciante e no teste de anúncio, seguir direto o passo manual guiado abaixo (a régua pede pelo menos 3 interesses), registrando `audience.modo: PERSONALIZADO` no lugar do modo do item 2. Na conta que já vende e liberada para Advantage+ (seção 1.3), a opção 1 dispensa o passo manual. Se o aluno quiser interesses, seguir o passo manual guiado:
  1. Mostrar a lista de termos de 6.2.b (português e inglês).
  2. Registrar no preview `audience.modo: ADVANTAGE_PLUS_COM_INTERESSES`, `interesses: pendente_manual` e os termos.
  3. Criar o conjunto aberto (Advantage+) pelo conector, junto com o resto da campanha, tudo PAUSED.
  4. Depois da criação, guiar: "Abra o conjunto {nome} no Gerenciador (link). Em Público, no campo de segmentação detalhada, digite cada termo da lista e escolha os interesses que aparecerem. Salve: a campanha continua pausada. Me avise quando terminar."
  5. Se o aluno já tiver o ID de algum interesse, usar direto no targeting em vez do passo manual.

  Nunca montar `curl` com token no modo MCP, mesmo que exista token antigo no `.env`.

**6.2.d. Filtrar e ranquear** (modo APP). Aplicar critérios:
- Remover interesses com `audience_size_upper_bound` menor que 500.000 (público minúsculo, não vale a pena).
- Remover interesses com `audience_size_upper_bound` maior que 500.000.000 (genérico demais, ex: "Comida").
- Deduplicar por `id`.
- Priorizar interesses cujo `topic` ou `name` bate com o nicho do produto (semântica simples por palavra-chave).
- Selecionar 8 a 12 interesses finais.

**6.2.e. Mostrar a seleção ao aluno.** Tabela numerada com nome, ID, tamanho aproximado e justificativa curta:

```
Interesses encontrados a partir do resumo de leitura-rapida:

| # | Interesse               | ID            | Tamanho aprox. | Por que sugeri                   |
|---|-------------------------|---------------|----------------|----------------------------------|
| 1 | Leitura                 | 6003020834693 | 80M a 100M     | termo central do produto         |
| 2 | Livros                  | 6003107902433 | 200M a 250M    | termo central do produto         |
| 3 | Audiolivros             | 6003302115029 | 30M a 40M      | formato relacionado ao consumo   |
| 4 | Desenvolvimento pessoal | 6003411521903 | 150M a 200M    | Decorado "evoluir como pessoa"   |
| ...                                                                                         |

Quais quer usar? Você pode:
1. Aceitar todos
2. Escolher por número (ex: "1, 2, 4, 7")
3. Adicionar interesse manual (digite o nome, eu busco o ID)
```

**6.2.f. Salvar a escolha.** Os IDs selecionados vão para `audience.sugestoes.interesses` no preview. Configurar `audience.modo: ADVANTAGE_PLUS_COM_INTERESSES` e seguir para 6.4.

**Casos de borda:**
- Se a busca não retornar nenhum interesse relevante (lista vazia ou só ruído): avisar "não encontrei interesses sólidos a partir do resumo do produto. Quer ir para Advantage+ puro (opção 1) ou definir interesses manualmente (opção 3)?"
- Erro de autenticação na API: voltar para `/trafego-conexao`.

**6.3. Opção 3. Personalizado (combinação livre)**

Pergunta de abertura:
> "Personalizado. O que você quer combinar? Pode escolher mais de um:
>
> 1. Públicos customizados da conta (ex: visitantes do site, lista de email, engajamento Instagram)
> 2. Lookalikes (públicos semelhantes a uma base existente)
> 3. Interesses específicos (você diz quais ou eu busco)
> 4. Restrições demográficas (idade, gênero, localização específica)
> 5. Excluir públicos (ex: excluir compradores)"

Para cada item escolhido, conduzir o sub-fluxo correspondente:

**6.3.1. Públicos customizados.** Listar (não é lacuna), roteando por modo:
- **`MCP_CONECTOR`:** tool `ads_get_ad_account_custom_audiences` com `ad_account_id = FB_AD_ACCOUNT_ID`.
- **`APP`:** `GET /act_<FB_AD_ACCOUNT_ID>/customaudiences?fields=id,name,subtype,approximate_count_lower_bound,approximate_count_upper_bound&limit=25`.

Mostrar tabela numerada. Aluno escolhe por número ou nome.

**6.3.2. Lookalikes.** **Listar** lookalikes existentes: mesma chamada de 6.3.1, filtrando `subtype = LOOKALIKE`. **Criar** lookalike novo não é mais lacuna: acionar o `/trafego-publicos`, que cria pelo conector (`ads_create_custom_audience` com subtipo `LOOKALIKE`) ou pela API no modo App, com bloco 🛡️ próprio. Ao terminar, voltar para esta fase com o público criado. Avisar que a Meta leva algumas horas para preencher o público semelhante. Se a Meta recusar o subtipo na prática, o `/trafego-publicos` guia a criação manual no Gerenciador.

**6.3.3. Interesses específicos.** Buscar interesse por nome é a mesma lacuna da Fase 6.2.c. Rotear igual:
- **`APP`:** `GET /search?type=adinterest&q={nome}&limit=5` e confirmar o match (5 a 10 opções).
- **`MCP_CONECTOR`:** passo manual guiado da Fase 6.2.c (conjunto criado pausado, interesses acrescentados pelo aluno no Gerenciador), ou ID informado pelo aluno.

**6.3.4. Restrições demográficas.** Pergunta a pergunta:
- Idade mínima e máxima
- Gênero (todos, masculino, feminino)
- Localização (país, estados, cidades, raio em km)
- Idiomas (opcional)

**6.3.5. Excluir públicos.** Geralmente exclui compradores ou inscritos. Listar customaudiences do mesmo jeito de 6.3.1 e perguntar quais entram em `excluded_custom_audiences`.

**6.3.6. Expansão de público.** Sempre que o conjunto usar público personalizado (lista, remarketing, inscritos da captação) ou semelhante, perguntar:
> "A Meta pode mostrar o anúncio para pessoas fora desse público, quando achar que vão converter?
> 1. Não, só o público escolhido (recomendado para remarketing e lista)
> 2. Sim, pode expandir"

- **Não:** enviar `targeting.targeting_relaxation_types` com `custom_audience: 0` (e `lookalike: 0` se houver semelhante). Mandar explícito: em teste real, a expansão de públicos personalizados veio ligada (`custom_audience: 1`) mesmo com o Advantage+ de público desligado (`advantage_audience: 0`).
- **Sim:** `custom_audience: 1` (e `lookalike: 1`, se houver semelhante).
- No `MCP_CONECTOR`, conferir no schema de `ads_create_ad_set` se o targeting aceita `targeting_relaxation_types`. Se não aceitar, registrar em `passos_manuais_pendentes`: "desligar a expansão de públicos personalizados no conjunto {nome} pelo Gerenciador".

Ao final, montar o objeto `audience` com `modo: PERSONALIZADO` e todos os campos preenchidos, e seguir para 6.4.

**6.4. Special Ad Categories**

Por default, assumir array vazio. Perguntar apenas se o produto/oferta sugere categoria especial:
- Produto financeiro / crédito. Perguntar se entra em `CREDIT`.
- Vagas de emprego / cursos vinculados a emprego. Perguntar `EMPLOYMENT`.
- Imobiliário. Perguntar `HOUSING`.
- Conteúdo político / questões sociais. Perguntar `ISSUES_ELECTIONS_POLITICS`.

Se nenhum desses sinais, seguir com `special_ad_categories: []`. Mostrar no preview para o aluno confirmar visualmente.

### Fase 7. Criativos
Pergunta (3 opções, nesta ordem):
> "Como você quer adicionar os criativos?
>
> 1. Vou enviar arquivos agora (imagens ou vídeos)
> 2. Ainda não tenho criativos prontos (monto a estrutura e adiciono depois)
> 3. Já estão na biblioteca da conta (informo os IDs ou nomes)"

Se o aluno ainda não tem criativo, indicar as skills do projeto antes de seguir (ou seguir pela opção 2 e voltar depois):
- Copy e roteiro do anúncio: `/copy-anuncio` (Mandala da Criatividade, 18 tipos) ou a base `/mandala-de-anuncios`.
- Imagem: `/criativo-estatico` (gera a imagem via API ou prompt para ferramenta externa) ou `/img-anuncio` (edita uma imagem de referência).
- Vídeo: `/video-heygen` (avatar), `/video-remotion` (vídeo para Meta Ads) ou `/video-editar` (editar vídeo que já existe).

**7.1. Upload de novos (opção 1)**

Instrução ao aluno antes de prosseguir:
> "Coloque as imagens ou vídeos que quer usar como criativo na pasta:
> `meus-produtos/{ativo}/entregas/criativos/`
>
> Formatos aceitos:
> - Imagem: JPG ou PNG. Tamanho máximo: 30 MB. Resolução recomendada: 1080x1080 (Feed), 1080x1350 (Feed vertical) ou 1080x1920 (Reels/Stories).
> - Vídeo: MP4 ou MOV. Tamanho máximo: 4 GB (recomendado abaixo de 1 GB para upload mais rápido). Duração recomendada: até 60 segundos para Reels, até 120 segundos para Feed.
>
> Quando terminar de copiar os arquivos, me avise e eu listo o que encontrei e sigo com o upload."

Após confirmação do aluno, ler o conteúdo de `meus-produtos/{ativo}/entregas/criativos/` e listar os arquivos encontrados. Mostrar tabela com nome, formato e tamanho estimado. Se houver mais arquivos do que anúncios previstos na estrutura, perguntar quais usar.

Os uploads entram no lote do gate (um único `sim` para campanha + conjuntos + anúncios + criativos + uploads). Rotear cada arquivo por `META_AUTH_MODO`:

- **`APP`:** subir via Marketing API (token por substituição, nunca exibido):
  - Imagem: `POST https://graph.facebook.com/v25.0/act_<FB_AD_ACCOUNT_ID>/adimages` com o arquivo em multipart/form-data.
  - Vídeo: `POST https://graph-video.facebook.com/v25.0/act_<FB_AD_ACCOUNT_ID>/advideos` com o arquivo em multipart/form-data.

  > **Host dedicado de vídeo (regra dura).** Upload de vídeo usa o host **`graph-video.facebook.com`**, NÃO `graph.facebook.com`. Vídeos grandes (testado com cerca de 280 MB) retornam **HTTP 413 (Payload Too Large)** no host padrão e sobem normalmente no host de vídeo. Resposta de sucesso: `{"id":"<video_id>"}`. Comando: `curl -sS -w "\nHTTP_CODE:%{http_code}\n" -X POST "https://graph-video.facebook.com/v25.0/act_<id>/advideos?access_token=$(grep ^FB_ACCESS_TOKEN_PERMANENTE= .env | cut -d= -f2-)" -F "source=@/caminho/absoluto/video.mp4" -F "name=<nome>"`, com o token entrando por substituição dentro do próprio comando, nunca exibido. Usar `-w "%{http_code}"` para flagrar o 413 (com `-s` puro o erro de tamanho volta vazio e parece que "não aconteceu nada").

  > **Vídeo de anúncio EXIGE miniatura (regra dura).** Criar o anúncio com vídeo SEM miniatura falha com erro `100` / subcode `1443226` (*"Your ad needs a video thumbnail"*). A miniatura automática prometida pelas tools de criativo **não funciona na prática**. Fluxo correto após o upload: (1) buscar `GET /<video_id>?fields=status,thumbnails{uri,is_preferred}` com `curl -g`; (2) esperar `status.video_status = "ready"`; (3) pegar a miniatura com `is_preferred:true`; (4) passar a `uri` dela como `image_url` dentro de `video_data` (no `object_story_spec` do anúncio). Sem essa miniatura, qualquer anúncio de vídeo trava.

- **`MCP_CONECTOR`:**
  - **Imagem já numa URL pública** (ex.: a imagem já publicada na página de vendas): sem upload, o `ads_create_creative` aceita `image_url`. Pedir a URL e seguir.
  - **Imagem só no computador:** lacuna L5 (ver `trafego-conexao`, seção "Lacunas do MCP"), resolvida aqui, antes do preview, para todas as imagens de uma vez:
    1. **Padrão:** o aluno sobe todas as imagens na Biblioteca de mídia do Gerenciador e a skill pega o `image_hash` de cada uma pelo conector (caminho 1 da L5).
    2. **Reserva**, se o conector não listar imagens com o hash: token só de mídia (`FB_TOKEN_MIDIA` temporário, ou `FB_ACCESS_TOKEN_PERMANENTE` se existir) e um único `POST /adimages` com todos os arquivos, no passo 0 da seção 4 (caminho 2 da L5). O token é gravado antes do preview, sem o aluno abrir o `.env`; o upload só acontece depois do `sim` do lote, e o token temporário é apagado no fim.
    3. **Último recurso**, se o aluno não quiser nenhum dos dois: imagem por URL pública ou anúncio criado à mão pelo Gerenciador, dentro do conjunto já criado (fica `pendente: true`, fora do lote).
  - **Vídeo já na biblioteca da conta:** listar com `ads_get_ad_videos`, confirmar `Nome (ID)` e usar o `video_id`.
  - **Vídeo novo:** lacuna L1 (ver `trafego-conexao`, seção "Lacunas do MCP"). Conduzir o passo manual guiado aqui, antes do preview: o aluno sobe o vídeo na Biblioteca de mídia do Gerenciador e avisa "subi"; a skill localiza o vídeo com `ads_get_ad_videos` e segue pelo conector. O criativo precisa do `video_id`, então o vídeo tem que estar na biblioteca antes da criação.
  - **Miniatura do vídeo:** o erro `1443226` também acontece no conector. Conferir no schema da tool de criativo o campo de miniatura e preencher com a miniatura do vídeo da biblioteca.
  - Nunca tentar `POST /adimages` ou `/advideos` no modo MCP, exceto pela reserva da L5 com o token só de mídia. Nunca rodar `GET /adimages` (nem outro GET) com esse token: a resposta traz `paging.next` com o token na URL.

**7.2. Sem criativos prontos (opção 2)**

Anúncio sem criativo não existe na Meta. Por isso, nesta opção o lote cria **só a campanha e os conjuntos**, pausados e sem anúncios (conjunto sem anúncio não entrega e não gasta).

- Seguir para as próximas fases e montar o preview com cada anúncio previsto marcado como pendente (`pendente: true`, `media_id: null`). A validação `criativos_no_formato_correto` fica como `pendente`.
- No resumo e no bloco 🛡️, mostrar "0 anúncios (criativos pendentes)".
- Adicionar nota no preview:
  > "Criativos pendentes. A campanha não entrega enquanto os conjuntos estiverem sem anúncio. Quando os arquivos estiverem em `meus-produtos/{ativo}/entregas/criativos/` (ou na biblioteca da conta), me peça 'adiciona os anúncios na campanha {nome}'."

Os anúncios são criados depois pela seção 7.8, com bloco 🛡️ próprio.

**7.3. Criativos existentes na biblioteca (opção 3)**
- Se o aluno declarar IDs: confirmar que existem (MCP: `ads_get_creatives` ou `ads_get_ad_videos`; APP: `GET /<id>?fields=name`).
- Se o aluno pedir "lista os criativos disponíveis": listar os últimos 20 com nomes e IDs (MCP: `ads_get_creatives`; APP: `GET /act_<id>/adcreatives?fields=id,name&limit=20`).

**7.4. Copy do anúncio**

Se já existe copy aprovada em `meus-produtos/{ativo}/entregas/anuncios/` (gerada pelo `/copy-anuncio`), oferecer usar. Senão, para cada anúncio, pedir:
- Headline (título curto)
- Primary text (corpo, a legenda): **uma só por anúncio**
- Description (descrição): **obrigatória**. Enviada vazia, a Meta inventa uma. Se a copy aprovada não tiver descrição, pedir ao aluno ou encaminhar para `/copy-anuncio`.
- CTA (botão), conforme objetivo, mostrado no preview com o nome que aparece no anúncio: captação de leads → `LEARN_MORE` ("Saiba mais") ou `SIGN_UP` ("Cadastre-se"); venda → `SHOP_NOW` ("Comprar agora") ou `LEARN_MORE`.
- URL de destino (a skill sempre adiciona os parâmetros UTM padrão automaticamente, sem perguntar ao aluno)

**Uma legenda por anúncio (regra dura).** Se o aluno quiser várias legendas para a mesma imagem ou vídeo, criar **um anúncio por legenda**, com a mesma mídia, nomeados com sufixo (`AD - {tipo} - {formato} - L1`, `- L2`...). Cada legenda ganha o próprio resultado, e a contagem da Fase 3 sobe junto (o aviso de mais de 5 anúncios por conjunto, seção 7.3, continua valendo). Nunca várias legendas dentro do mesmo anúncio (Fase 7.6).

**Variedade real entre os anúncios (vale para toda conta).** Antes do preview, conferir os anúncios do mesmo conjunto ou do mesmo teste: dez anúncios parecidos valem por um. Cada anúncio precisa mudar pelo menos uma destas coisas em relação aos outros:
- o gancho (os primeiros segundos do vídeo ou a frase de abertura);
- o assunto;
- a chamada final;
- o público a quem fala;
- o formato (vídeo, estático ou carrossel).

Dois anúncios que só trocam cor, fundo ou uma palavra contam como um só. Nesse caso, avisar o aluno e sugerir outro tipo da Mandala da Criatividade para o lugar (lista oficial em `.claude/skills/mandala-de-anuncios/SKILL.md`), com a copy pelo `/copy-anuncio`. As legendas diferentes da mesma mídia (regra acima) passam se a legenda mudar o gancho, o assunto, a chamada ou o público.

**UTMs obrigatórios em todos os anúncios (Sales e Leads):** a skill monta a URL final concatenando a URL de destino com os parâmetros dinâmicos do Meta:

```
utm_source=meta-ads
&utm_campaign={{campaign.name}}|{{campaign.id}}
&utm_medium={{adset.name}}|{{adset.id}}
&utm_content={{ad.name}}|{{ad.id}}
&utm_term={{placement}}
&sck=meta|{{campaign.id}}|{{adset.id}}|{{ad.id}}
```

Exemplo de URL final: `https://meusite.com/pagina?utm_source=meta-ads&utm_campaign={{campaign.name}}|{{campaign.id}}&utm_medium={{adset.name}}|{{adset.id}}&utm_content={{ad.name}}|{{ad.id}}&utm_term={{placement}}&sck=meta|{{campaign.id}}|{{adset.id}}|{{ad.id}}`

O `sck` é o que a Hotmart e a Kiwify guardam na venda e o que o dashboard usa para ligar a venda ao anúncio (leia o padrão em `.claude/rules/rastreio/rastreio-de-vendas.md` antes de montar o link). Vale igual no conector (MCP) e no App: o rastreio vai no próprio link do criativo, que as duas formas de criar enviam. Depois de criar, conferir no preview do anúncio (ou no `link` do criativo) se os parâmetros ficaram no link. Se o link de destino é uma página, ela precisa levar o `sck` até o checkout (seção 3 da regra); se não levar, avisar e oferecer o `/pagina-checkout`.

**Anúncios que já existem sem rastreio:** quando o aluno pedir para subir anúncios numa campanha que já tem outros, listar os ativos cujo link não traz `sck` (leitura: MCP `ads_get_creatives`; App `GET /act_<id>/adcreatives?fields=name,url_tags,object_story_spec`) e recomendar incluir o rastreio quando cada criativo for trocado. Não trocar o criativo de anúncio ativo só para incluir o rastreio: isso reinicia o aprendizado dele.

Regras de montagem:
- Se a URL de destino já tiver `?`, concatenar com `&utm_source=...`
- Se não tiver, concatenar com `?utm_source=...`
- Nunca perguntar ao aluno se quer ou não usar UTMs. São sempre aplicados.
- Nunca deixar o aluno digitar os UTMs manualmente. A skill monta automaticamente.

**7.5. Geração de copy**
Se o aluno pedir "me ajuda com a copy" ou "gera variações", encaminhar para `/copy-anuncio` (Mandala da Criatividade VTSD, 18 tipos de anúncio), que aplica o Manual da Copy e a revisão antes de entregar. NÃO gerar copy aqui.

**7.6. Formato do criativo (o que publica)**

Formato padrão, nos dois modos. É o formato que publicou sem erro em teste real, depois que os formatos com várias legendas e imagem por posicionamento quebraram.

*Imagem* (`object_story_spec`):
- `page_id` e `instagram_user_id` (`FB_PAGE_ID` e `FB_INSTAGRAM_USER_ID`);
- `link_data` com **uma** imagem (`image_hash`, ou a URL pública no campo de imagem que o schema indicar), `message` (a legenda), `name` (título), `description` (descrição aprovada), `link` (URL com UTMs) e `call_to_action` com o tipo do botão e o mesmo link.

*Vídeo* (`object_story_spec.video_data`): `video_id`, a miniatura **só por `image_url` ou só por `image_hash`, nunca os dois** (os dois juntos dão o erro `ObjectStorySpecRedundant`), `message`, `title`, `link_description` e `call_to_action` com o link.

*Carrossel*: `link_data.child_attachments` (2 a 10 cards), com legenda, título e link. É 1 anúncio.

*Em todos*:
- `contextual_multi_ads` com `enroll_status: OPT_OUT` (sem misturar o anúncio com anúncios de outras marcas);
- melhorias automáticas da Meta desligadas: `degrees_of_freedom_spec.creative_features_spec` com cada recurso que a versão da API (ou o schema do conector) listar em `enroll_status: OPT_OUT`. Com elas ligadas, a Meta reescreve texto, junta mídias de outros anúncios ("mídias relacionadas") e mexe na imagem, e o Claude não enxerga esses ajustes depois. Só ligar se o aluno pedir, e mostrar no preview.

*No conector:* montar o criativo dentro do próprio `ads_create_ad` quando o schema aceitar (foi o caminho que publicou em teste real). Se usar `ads_create_creative`, nunca com `placement_customizations`: o criativo perdeu a legenda e o botão (o "Saiba mais" virou "Ver detalhes").

**Proibido** (quebrou em teste real):
- várias legendas no mesmo anúncio (`asset_feed_spec` com várias `bodies`), sozinho ou com `optimization_type: PLACEMENT` e `asset_customization_rules`. O rascunho passou como "VALIDATED" e quebrou ao publicar (erro #1885878, "vários ativos bodies não podem ser aplicados à regra nº 1"), puxou vídeos de outros anúncios para dentro do anúncio, e o Gerenciador não deixou tirar essas mídias nem vincular o Instagram. Teve que apagar todos os rascunhos e subir de novo com uma legenda por anúncio;
- `placement_customizations` no `ads_create_creative` do conector;
- `description` vazia;
- `image_url` e `image_hash` juntos em `video_data`.

**Feed e Stories.** O padrão é uma imagem por anúncio. Imagem diferente por posicionamento (4:5 no feed, 9:16 nos Stories) quebrou nos dois caminhos testados e não entra no padrão. Quando o aluno tiver as duas versões da peça, perguntar antes do preview:
> "O anúncio leva uma imagem só. Qual vai?
> 1. A vertical de Stories (9:16): nítida em Stories e Reels; no feed aparece recortada.
> 2. A de feed (4:5): nítida no feed; em Stories e Reels aparece com bordas."

Se o aluno insistir em imagem por posicionamento, tratar como teste: só no anúncio piloto (seção 4.1), com uma legenda, e só replicar se o piloto publicar sem erro.

### Fase 8. Posicionamentos
**Conta iniciante e teste de anúncio (seção 1.3): posicionamento manual.** Sugestão inicial: Feed, Stories e Reels do Instagram e do Facebook, sem Audience Network e sem Messenger (baixam o CPA médio, mas convertem pior). O aluno pode ajustar. Enviar `publisher_platforms` e as posições (`facebook_positions`, `instagram_positions`) explícitas, com os nomes que o schema do conector ou a versão da API listar.

**Conta que já vende:** **Advantage+ Placements** (todos automáticos) só a partir do nível Hard, caso a caso, combinado com o analisador. Sem isso, o mesmo posicionamento manual acima.

Override: se aluno declarar "só Feed" ou "só Reels e Stories", aceitar e configurar manualmente.

### Fase 9. Nome da campanha
Padrão automático:
```
PERPETUO - [Produto] - [Objetivo] - [Estrutura] - [Data]
[PICO | LANCAMENTO | BLACK] [AAAA-MM] - [Produto] - [Objetivo] - [Estrutura]
```

O primeiro termo vem de uma lista fechada, em maiúsculas e sem acento: `PERPETUO`, `PICO`, `LANCAMENTO` ou `BLACK` (Fase 1, "Tipo de venda"). `PICO`, `LANCAMENTO` e `BLACK` levam o mês do pico (AAAA-MM) logo depois; o `PERPETUO` leva a data de criação no fim. Assim os relatórios e a gestão do negócio separam o que veio do perpétuo e o que veio de cada pico. Vale para toda conta, iniciante ou não.

Exemplos:
- `PERPETUO - Curso X - Vendas - 1-1-3 - 2026-05-04`
- `PICO 2026-03 - Curso X - Vendas - 1-1-3`
- `LANCAMENTO 2026-08 - Curso X - Captação - 1-1-3`
- `BLACK 2026-11 - Curso X - Captação - 1-1-5`

Nada de "Perpétuo" em campanha de pico: o nome errado mistura os números dos dois no relatório.

Para conjuntos e anúncios, padrão similar:
- Conjunto: `AS - [Audiência] - [Apelido]`
- Anúncio: `AD - [Tipo da Mandala] - [Formato]` (o tipo vem da lista de `.claude/skills/mandala-de-anuncios/SKILL.md`; é o que permite à `/trafego-criativos` ler o tipo pelo nome)

Mostrar no preview. Aluno pode editar nome de qualquer nível antes de confirmar.

---

## 3. Preview antes de criar (sempre)

Antes de qualquer escrita na conta:

**3.1. Gerar e salvar o YAML completo internamente** em `meus-produtos/{ativo}/entregas/trafego/criar-campanha/preview-campanha-{tipo_funil}-{slug}-{data}.yaml`. O YAML segue o esquema abaixo. Esse arquivo serve como referência técnica completa, fica salvo para auditoria e é o que a skill usa para fazer as chamadas.

**3.2. Mostrar ao aluno apenas um RESUMO EM TEXTO CORRIDO**, em português, organizado em blocos claros (Conta, Campanha, Conjunto, Anúncios, Validações, Próximas ações). Sem YAML, sem chaves, sem códigos, sem indentação técnica. Texto fluido, fácil de entender, com bullets simples e linguagem direta. Se o aluno pedir explicitamente para ver o YAML, abrir o arquivo salvo.

**3.3. Regra de identificação por nome (obrigatória).** Em TODA referência a um ID no resumo de texto (conta, Página, Instagram, Pixel, conversão personalizada, público customizado, criativo, campanha existente, qualquer outro), trazer o **nome humano junto do ID**, no formato `Nome (ID)`. Se o nome não estiver disponível, buscar antes de mostrar:
- Página: MCP `ads_get_ad_account_pages`; APP `GET /<page_id>?fields=name,username`.
- Instagram: APP `GET /<ig_user_id>?fields=username,name`; no MCP, o nome que vier da listagem de Páginas.
- Pixel: já trazido pela listagem de pixels da Fase 5.
- Conversão personalizada: já trazida pela listagem da Fase 5.2.
- Público customizado: já trazido pela listagem.
- Criativo ou campanha existente: MCP `ads_get_creatives` / `ads_get_ad_entities`; APP `GET /<id>?fields=name`.

Nunca mostrar apenas "Page ID 123456789012345" ou "Instagram conectado a ela". Sempre `Minha Página (123456789012345)` e `@minhapagina (17841400000000000)`.

Esquema do YAML salvo:

```yaml
preview_campanha:
  momento_conta: iniciante                  # iniciante (menos de 50 compras em 28 dias) | ja_vende (seção 1.3)
  vitrine_perfil: ok                        # ok | abaixo_do_minimo (com a contagem, ex.: "4 de 6"), Fase 0
  conta:
    ad_account_id: "act_1234567890"
    page_id: "..."
    instagram_user_id: "..."

  campanha:
    nome: "PERPETUO - Curso X - Vendas - 1-1-3 - 2026-05-04"
    tipo_venda: PERPETUO                    # PERPETUO | PICO | LANCAMENTO | BLACK (Fase 1); abre o nome (Fase 9)
    pico_mes: null                          # AAAA-MM em PICO, LANCAMENTO e BLACK; null no PERPETUO
    objective: OUTCOME_SALES
    status: PAUSED                          # sempre PAUSED por default
    special_ad_categories: []
    buying_type: AUCTION
    sazonalidade: null                      # black_friday | data_comemorativa | evento (Fase 1); null no perpétuo
    budget_estrutura: ABO                   # ou CBO
    daily_budget_brl: null                  # se ABO, fica em null aqui e vai no conjunto
    lifetime_budget_brl: null               # orçamento total do período (Fase 4.3), no lugar do diário; exige end_time
    is_adset_budget_sharing_enabled: false  # só em ABO no modo APP (obrigatório desde a v24, erro 4834011); em CBO não vai

  conjuntos:
    - nome: "AS - Advantage+ - Brasil"
      daily_budget_brl: 100.00              # se ABO. Campos _brl em reais, só para mostrar e calcular (conversão na seção 4)
      optimization_goal: OFFSITE_CONVERSIONS
      billing_event: IMPRESSIONS
      pixel_id: "1122334455"
      custom_event_type: PURCHASE           # ou LEAD
      attribution_spec: "7d_click"
      placements: ADVANTAGE_PLUS            # ou lista manual
      audience:
        modo: PERSONALIZADO                 # conta iniciante e teste de anúncio: sempre PERSONALIZADO, com idade e 3+ interesses (seção 1.3)
        advantage_audience: 0               # 1 para Advantage+, 0 para targeting manual (obrigatório; erro 1870227 se ausente)
        sugestoes:
          paises: ["BR"]
          idade: [25, 55]
          interesses: []                    # no MCP com interesses: "pendente_manual" + termos
        excluidos:
          custom_audiences: []
          lookalikes: []
        targeting_relaxation:               # só com público personalizado ou semelhante (Fase 6.3.6); 0 = não expandir
          custom_audience: 0
          lookalike: 0
      posicionamento:
        modo: MANUAL                        # MANUAL (conta iniciante e teste de anúncio) | ADVANTAGE (só conta que já vende, caso a caso), Fase 8
        plataformas: ["facebook", "instagram"]
        posicoes: ["feed", "stories", "reels"]
      schedule:
        start_time: "2026-05-04T18:00:00-03:00"   # próxima hora cheia, default; data marcada vem da Fase 4.3
        end_time: null                            # preenchido quando há período (Fase 4.3); obrigatório com orçamento total
      learning_phase_protection: true

  anuncios:
    - nome: "AD - Mito - Vídeo 30s"
      adset_index: 0                        # qual conjunto pai
      pendente: false                       # true = anúncio ainda não criado (opção 2 da Fase 7 ou falha na seção 4): fica fora do lote; a seção 7.8 cria depois e volta para false
      piloto: true                          # true = anúncio piloto do lote (seção 4.1); os demais nascem pendente: true até o piloto publicar
      criativo:
        tipo: video                         # ou image, carousel
        formato: object_story_spec          # formato padrão da Fase 7.6; nunca asset_feed_spec com várias legendas
        media_id: "..."                     # ID do vídeo ou hash da imagem; arquivo novo é preenchido no passo 0 da seção 4; null se pendente
        thumbnail_url: "..."                # obrigatório em vídeo (erro 1443226 sem ele); só image_url OU image_hash, nunca os dois
        headline: "..."
        primary_text: "..."                 # uma legenda só; outra legenda = outro anúncio (Fase 7.4)
        description: "..."                  # obrigatória: vazia, a Meta inventa uma
        cta: LEARN_MORE                     # conforme objetivo (Fase 7.4); no resumo, o nome do botão em português
        melhorias_automaticas: desligadas   # degrees_of_freedom_spec em OPT_OUT e contextual_multi_ads OPT_OUT (Fase 7.6)
        link: "https://..."
        utm_params:                         # sempre automáticos (Fase 7.4)
          source: "meta-ads"
          campaign: "{{campaign.name}}|{{campaign.id}}"
          medium: "{{adset.name}}|{{adset.id}}"
          content: "{{ad.name}}|{{ad.id}}"
          sck: "meta|{{campaign.id}}|{{adset.id}}|{{ad.id}}"
          term: "{{placement}}"

    - nome: "AD - Problema-Solução - Imagem"
      ...

    - nome: "AD - Prova - Carrossel"
      ...

  validacoes_pre_criacao:
    pixel_ativo: true
    evento_recebendo_dados_7d: true
    budget_coerente_com_ticket: true
    page_id_valido: true
    instagram_user_id_valido: true
    criativos_no_formato_correto: true      # "pendente" na opção 2 da Fase 7

  passos_manuais_pendentes: []              # ex.: "acrescentar interesses no conjunto X pelo Gerenciador" (lacuna L2)

  proximas_acoes_apos_criar:
    - "Acessar Gerenciador e revisar visualmente"
    - "Ativar quando estiver tudo certo (a skill ativa campanha, conjuntos e anúncios juntos se você pedir, seção 7.6)"
```

Pedir confirmação com o bloco 🛡️ do lote inteiro:
> "Esse é o preview da campanha. Confirma criar tudo com `status: PAUSED`? Você pode editar qualquer campo antes de aprovar."

Com anúncio piloto (seção 4.1), o bloco 🛡️ diz isso com todas as letras: "1 campanha, {N} conjunto(s) e 1 anúncio piloto agora; os outros {N} anúncios só depois que o piloto publicar, com outro bloco de confirmação".

Aceitar três tipos de resposta:
- **"sim" / "confirmo" / "pode subir"** → executar a criação do lote inteiro.
- **"muda X"** → ajustar e mostrar preview de novo.
- **"cancela"** → não criar nada, encerrar.

---

## 4. Execução da criação

Após o `sim` do lote, criar em ordem, sem nova pergunta. **Rotear cada chamada por `META_AUTH_MODO`** (ver §8): no `MCP_CONECTOR` usar as tools `ads_create_*`; no `APP` usar curl. Criação de campanha, conjunto, criativo e anúncio **não é lacuna** em nenhum modo.

**Orçamento na chamada (unidade).** Os campos `_brl` do YAML estão em reais e servem só para mostrar e calcular. No `APP`, `daily_budget`, `lifetime_budget` e `bid_amount` vão como número inteiro em centavos (R$ × 100: R$ 100,00 vira `10000`). No `MCP_CONECTOR`, conferir no schema de `ads_create_campaign` e `ads_create_ad_set` a unidade que a tool aceita antes da primeira escrita, sem assumir centavos. O bloco 🛡️ mostra sempre o valor em reais.

0. **Mídia** (só se houver arquivo novo ou vídeo). Antes de tocar na estrutura:
   - **`APP`:** subir as imagens (`POST /act_<id>/adimages`, guardar o `hash` de cada uma) e os vídeos (host `graph-video`, `POST /act_<id>/advideos`, Fase 7.1). Para cada vídeo (novo ou da biblioteca), consultar `GET /<video_id>?fields=status,thumbnails{uri,is_preferred}` com `curl -g` até `status.video_status = "ready"` e guardar a miniatura com `is_preferred: true`.
   - **`MCP_CONECTOR`:** os vídeos já estão na biblioteca (Fase 7.1; o vídeo novo da lacuna L1 foi resolvido antes do preview). Confirmar cada um com `ads_get_ad_videos` e pegar a miniatura dele. Imagens do computador: pelo caminho 1 da L5 os hashes já vieram antes do preview; pela reserva (caminho 2 da L5), subir aqui todas as imagens num único `POST /adimages` com o token só de mídia e guardar o `hash` de cada uma. Ao terminar o lote, apagar o `FB_TOKEN_MIDIA` do `.env`.
   - Preencher `media_id` e `thumbnail_url` de cada anúncio no YAML salvo (seção 3.1).
1. **Campanha**. `ads_create_campaign` (MCP) ou `POST /act_<id>/campaigns` (APP)
   - Sob ABO (sem orçamento na campanha), no `APP` enviar `is_adset_budget_sharing_enabled=false`; sem esse campo, a Graph API recusa a campanha desde a v24 (erro `4834011`, "Must specify True or False in is_adset_budget_sharing_enabled field"). Em CBO, não enviar. No `MCP_CONECTOR`, preencher só se o schema de `ads_create_campaign` pedir.
2. **Para cada conjunto**. `ads_create_ad_set` (MCP) ou `POST /act_<id>/adsets` (APP)
   - ⚠️ **Obrigatório incluir `targeting.targeting_automation.advantage_audience`** (0 ou 1), senão a criação falha com erro **1870227** ("sinalização de público Advantage obrigatória"). Mapa:
     - `audience.modo: ADVANTAGE_PLUS` ou `ADVANTAGE_PLUS_COM_INTERESSES` → `advantage_audience: 1`
     - targeting manual/personalizado ou público segmentado vindo do `/trafego-publicos` (interesses ou custom audiences) → `advantage_audience: 0`
   - Sob CBO, não enviar `daily_budget` nem `bid_strategy` no conjunto (herda da campanha). Se a campanha tiver teto de custo ou de lance, o `bid_amount` vai em cada conjunto, porque a campanha não tem esse campo. Sob ABO, enviar `daily_budget` (e `bid_strategy`/`bid_amount`, se houver) no conjunto. Com orçamento total (Fase 4.3), `lifetime_budget` no lugar do `daily_budget`, sempre com `end_time`.
   - Com público personalizado ou semelhante, enviar `targeting.targeting_relaxation_types` como combinado na Fase 6.3.6, mesmo quando for 0: a Meta liga a expansão sozinha se o campo não for.
   - Posicionamento manual (Fase 8): enviar `targeting.publisher_platforms` e as posições de cada plataforma. Com Advantage+ Placements, não enviar esses campos.
3. **Para cada anúncio** (pular os marcados `pendente: true`), sempre no formato da Fase 7.6:
   - **`APP`:** criar o criativo (`POST /act_<id>/adcreatives`) e depois o anúncio (`POST /act_<id>/ads`).
   - **`MCP_CONECTOR`:** montar o criativo dentro do próprio `ads_create_ad` quando o schema aceitar; senão, `ads_create_creative` (nunca com `placement_customizations`) e depois `ads_create_ad`.

Anunciar progresso por nível (`⏳ Passo 1/4: preparando imagens e vídeos.`, `⏳ Passo 2/4: criando a campanha...`). Sem o passo 0 (nenhum arquivo novo nem vídeo), são 3 passos.

**Conferência do orçamento.** Depois de criar, ler o `daily_budget` da campanha (CBO) ou de cada conjunto (ABO), lido como no passo 1 da seção 7.6, e comparar com o valor em reais do preview (no conector, `daily_budget` volta como objeto em reais; na Graph API, número em centavos: dividir por 100). Se não bater, avisar o aluno antes de qualquer ativação: tudo continua pausado, e o ajuste do orçamento é feito no Gerenciador ou pelo `/trafego-otimizar` (esta skill não edita, §8.4).

Tratamento de falhas:
- **Falha no upload, vídeo que não fica pronto ou sem miniatura** (passo 0) → parar antes de criar a campanha: nada foi criado na conta. Relatar em linguagem simples e oferecer: tentar de novo, trocar o arquivo ou seguir sem aquele anúncio (nesse caso, mostrar o bloco 🛡️ de novo com o plano ajustado).
- **Falha em criar campanha** → parar tudo, retornar erro.
- **Falha em criar conjunto** → parar, retornar erro e **não apagar nada automaticamente**. A campanha órfã fica PAUSED e sem conjunto não gasta. Oferecer: (1) corrigir e tentar criar o conjunto de novo; (2) arquivar a campanha (`ads_update_entity` com `status=ARCHIVED` no MCP, `POST /<id>` com `status=ARCHIVED` no APP), com bloco 🛡️ próprio; (3) excluir pelo Gerenciador, à mão (lacuna L4). Nunca rodar `curl -X DELETE` inline.
- **Falha em criar anúncio** → manter o que já subiu (campanha + conjuntos + anúncios anteriores), marcar no preview salvo com `pendente: true` o anúncio que falhou e os que não chegaram a ser criados, retornar erro detalhado, perguntar se quer tentar criar os anúncios restantes depois (seção 7.8).

Não fazer rollback automático. É melhor preservar o que funcionou e deixar o aluno decidir.

Depois da criação, invalidar o cache de insights da conta (`/trafego-insights`, `sub-skills/cache.md`, seção 6.1).

Se houver `passos_manuais_pendentes` (interesses no MCP, anúncio com imagem a criar pelo Gerenciador, expansão de público a desligar), conduzir cada um agora, com os passos numerados da lacuna correspondente. Vídeo novo não entra aqui: no MCP ele já foi para a biblioteca antes do preview (Fase 7.1).

### 4.1 Anúncio piloto antes de replicar

Rascunho aceito pela Meta não prova que o anúncio publica: em teste real, um lote inteiro passou como "VALIDATED" e quebrou na hora de publicar. Por isso, quando o lote tiver **mais de 3 anúncios**, ou **várias campanhas**, ou um formato que ainda não foi publicado nesta conta, o lote vira duas etapas:

1. **Etapa 1 (bloco 🛡️ próprio):** campanha, conjuntos e **1 anúncio piloto** por formato usado (um de imagem, um de vídeo, um de carrossel, conforme o lote). Os demais anúncios ficam no preview salvo com `pendente: true`.
2. **Conferência do piloto:** o aluno abre o piloto no Gerenciador, faz a conferência da seção 5 e, se ele nasceu como rascunho (seção 4.2), publica. A campanha continua pausada: publicar o rascunho não liga a entrega.
3. **Etapa 2 (bloco 🛡️ próprio):** só depois do "publicou sem erro", criar os demais anúncios com o mesmo molde do piloto, pela seção 7.8. Se o piloto quebrar, corrigir o formato e refazer só o piloto, sem criar mais nada.

Com 1 a 3 anúncios num formato que já publicou nesta conta, o piloto é opcional e a conferência da seção 5 vale para todos.

### 4.2 Rascunho no conector

Em teste real, o conector criou os anúncios como **rascunho** no Gerenciador: quem publica é o aluno. Depois de cada criação no `MCP_CONECTOR`, conferir no retorno da tool se o objeto nasceu como rascunho. Se nasceu:
- dizer isso ao aluno com todas as letras no resultado (seção 5) e na ativação (seção 7.6): o rascunho não roda nem gasta até ser publicado;
- explicar que o `status: ACTIVE` que aparece no spec do rascunho é o status que ele vai ter **depois** de publicado, e não quer dizer que já está rodando;
- para ler os rascunhos, usar `ads_get_ad_entities` com o filtro de rascunho (`object_state` igual a draft, com o nome do campo que `ads_get_field_context` indicar);
- "VALIDATED" no rascunho não garante que publica: daí o piloto da seção 4.1.

### 4.3 Lote grande

- **Quem executa.** Com várias campanhas ou mais de 10 anúncios, a sessão principal monta o plano e confere; a execução pode ir para um subagente (modelo Sonnet) com um plano que se sustenta sozinho: IDs, hashes, legendas, descrições, links com UTMs e o molde do criativo escritos por extenso, sem "ver acima". O subagente devolve os IDs criados e a sessão principal confere com uma leitura. Gasta bem menos do que a sessão principal executando tudo.
- **Modo automático do Claude Code.** Com o modo automático ligado, o próprio Claude Code pode barrar a escrita no conector, principalmente dentro de subagente (mensagens como "Safety Bypass" ou "Auto-Mode Bypass"), e um "pode seguir" no chat não libera. Não tentar contornar. Caminhos: aprovar no Plan Mode um plano que liste o lote inteiro (foi o que destravou em teste real), liberar as tools de escrita do conector nas permissões do Claude Code ou sair do modo automático. O bloco 🛡️ no chat continua valendo nos três casos.

---

## 5. Output esperado após criação

```yaml
status: criado_com_sucesso | criado_parcialmente | falha
campanha:
  id: "120203456789"
  nome: "PERPETUO - Curso X - Vendas - 1-1-3 - 2026-05-04"
  status: PAUSED
  ad_account_id: "act_1234567890"
  url_gerenciador: "https://business.facebook.com/adsmanager/manage/campaigns?act=1234567890&selected_campaign_ids=120203456789"

conjuntos_criados:
  - id: "120203456789001"
    nome: "AS - Advantage+ - Brasil"
    status: PAUSED

anuncios_criados:
  - id: "120203456789999"
    nome: "AD - Mito - Vídeo 30s"
    adset_id: "120203456789001"
    status: PAUSED

anuncios_pendentes: []                      # anúncios previstos e não criados (opção 2 da Fase 7 ou falha na seção 4), criados depois pela seção 7.8

falhas:                                     # vazio em sucesso total
  - nivel: ad
    nome: "AD - Curiosidade - Imagem"
    motivo: "criativo bloqueou validação por texto excessivo"
    acao_sugerida: "ajustar imagem ou refazer manualmente"

passos_manuais_pendentes: []

proximos_passos:
  - "Acessar o Gerenciador no link acima"
  - "Fazer a conferência no Gerenciador (lista abaixo) em cada anúncio, ou no piloto quando houver"
  - "Se os anúncios nasceram como rascunho (seção 4.2), publicar no Gerenciador depois da conferência"
  - "Quando estiver tudo certo, ativar no Gerenciador (campanha, conjuntos e anúncios, porque todos nasceram pausados) OU me peça 'ativa a campanha' que eu ativo tudo de uma vez (seção 7.6)"
  - "Após 48 a 72h de veiculação, use /trafego-analise para a primeira leitura narrada e /trafego-otimizar para os ajustes"
  - "Para puxar dados de performance: /trafego-insights"
  - "Com sazonalidade (Black, data comemorativa, evento): marcar a mesma sazonalidade no /trafego-otimizar e declarar a janela sazonal no /trafego-escalar"
  - "Com vitrine abaixo do mínimo (Fase 0): produzir os posts que faltam para chegar a 6 assim que a campanha começar a rodar (dá para reaproveitar os anúncios como posts, trocando o CTA)"
  - "Low ticket de conta iniciante (Fase 3): rodar o /trafego-otimizar a cada 3 dias"

ativacao:
  status_atual: PAUSED                      # ou RASCUNHO, se o conector criou como rascunho (seção 4.2)
  pode_ativar_via_skill: true               # skill aceita comando posterior "ativa essa campanha" (ativa campanha, conjuntos e anúncios, seção 7.6)
```

Para mostrar a prévia visual de um anúncio criado, quando o aluno pedir: MCP `ads_get_ad_preview`; APP `GET /<ad_id>/previews?ad_format=MOBILE_FEED_STANDARD`.

**Conferência no Gerenciador (sempre, antes de publicar ou ativar).** Algumas configurações o conector não controla, ou a Meta liga sozinha. Mostrar esta lista ao aluno no resultado, com os nomes dos anúncios, para ele conferir no Gerenciador (dá para editar vários anúncios de uma vez: marcar as linhas e clicar em "Editar"):

1. **Legenda, título e descrição** presentes em cada anúncio e iguais ao aprovado.
2. **Botão** certo (ex.: "Saiba mais", e não "Ver detalhes").
3. **Identidade:** Página e Instagram marcados. O **Threads** não vem marcado e o conector não tem esse campo: marcar à mão, se o aluno quiser aparecer lá.
4. **Complementos para navegador:** o Gerenciador pode mostrar "Formulário instantâneo (sugerido)" mesmo sem formulário anexado, e o conector não controla esse campo. Deixar em "Nenhum" quando o Gerenciador permitir.
5. **Mídias extras:** se aparecer "várias mídias", "mídias relacionadas" ou uma mídia que não é do anúncio, desligar.
6. **Público:** expansão de públicos personalizados como combinado na Fase 6.3.6.
7. **Datas e orçamento:** início, fim e valor como no preview.
8. **Advantage+ desligado** (conta iniciante e teste de anúncio): público sem "Público Advantage+", posicionamentos manuais e criativo sem melhorias. Passo a passo na seção 1.3.

Se algo estiver diferente do aprovado em vários anúncios, parar antes de criar o resto (seção 4.1) e corrigir o molde.

---

## 6. Modo expresso. Exemplo

Aluno envia em uma mensagem só:

> "sobe campanha de venda do curso X (R$497), R$100/dia ABO, advantage+ Brasil, usa o vídeo ID 23847..., headline 'Domine X em 30 dias', CTA SHOP_NOW, URL https://meusite.com/curso-x?utm_source=fb"

Skill executa:

1. **Inferir** o que conseguir (da mensagem e do resumo do produto): objetivo `OUTCOME_SALES`, ticket R$ 497, trilha `perpetuo_low`, ABO, criativo existente, etc. Ler o momento da conta (seção 1.3): se o aluno pediu Advantage+ e a conta é iniciante, mostrar o aviso e montar o preview no manual.
2. **Aplicar defaults**:
   - 1 campanha, 1 conjunto, 1 anúncio (estrutura mínima)
   - Posicionamento e público pela régua da seção 1.3 (conta iniciante: manual, com idade e pelo menos 3 interesses)
   - `special_ad_categories: []`
   - Status PAUSED
   - Nomenclatura padrão
3. **Validar tracking**: pixel e evento, em segundo plano.
4. **Conferir a vitrine do perfil** (Fase 0) e o **tipo de venda** (Fase 1, perpétuo ou pico): se a mensagem não disser, perguntar na mesma mensagem do preview.
5. **Mostrar o preview completo** (resumo em texto, seção 3).
6. **Pedir aprovação única** (bloco 🛡️ do lote).
7. **Criar** após o `sim`.

Diferença essencial vs modo guia: zero perguntas intermediárias, mas o preview ainda é obrigatório.

---

## 7. Casos de borda e proteções

### 7.1 Conta sem Página ou Instagram configurado
Antes de prosseguir, conferir `FB_PAGE_ID` e `FB_INSTAGRAM_USER_ID` no `.env` (valores não sensíveis) com `grep -q "^FB_PAGE_ID=." .env` (com o ponto: linha vazia conta como ausente). Se algum faltar, descobrir (leitura, não é lacuna): MCP via `ads_get_ad_account_pages`; APP via `GET /act_<FB_AD_ACCOUNT_ID>/promote_pages?fields=id,name` e, para a Página escolhida, `GET /<FB_PAGE_ID>?fields=instagram_business_account{id,username}` com `curl -g`. Mostrar `Nome (ID)`, confirmar com o aluno e gravar no `.env` com o comando da Fase 5.1 (item 4 da seção "LEITURA SEGURA DO .env" do CLAUDE.md, com a guarda da quebra de linha), trocando `META_PIXEL_ID` por `FB_PAGE_ID` e, numa segunda chamada, por `FB_INSTAGRAM_USER_ID`, sem abrir o arquivo. É o mesmo passo da seção 6.3 da skill `trafego-conexao`.

Se faltar Instagram e o aluno não declarar Reels/Stories, criar só com a Página (Feed Facebook). Se o aluno pedir Reels/Stories sem Instagram vinculado, parar e orientar a vincular o perfil do Instagram à Página no Business Manager, depois rodar `/trafego-conexao` (opção "Validar a conexão atual") para gravar o ID.

Se a conta escolhida no Passo 0.3 do command for diferente da padrão, confirmar que a Página tem acesso a ela. Sem Página válida para a conta, a criação falha com erro 200.

### 7.2 Budget muito baixo para o ticket
Se `daily_budget < CPA target × 0.5`, avisar e pedir confirmação. Não bloquear, mas não deixar passar silencioso.

### 7.3 Mais de 5 anúncios no mesmo conjunto
Avisar: "Mais de 5 anúncios no mesmo conjunto disputam aprendizado entre si. Sugiro dividir em mais conjuntos ou priorizar 3 a 5 ângulos. Quer ajustar ou prosseguir?"

### 7.4 Criativo com texto excessivo na imagem
A Meta não rejeita mais por excesso de texto (regra antiga descontinuada), mas posicionamentos como Reels podem performar pior. Apenas avisar quando a imagem tem muito texto, sem bloquear.

### 7.5 Campanha duplicada (mesmo nome ativa há menos de 7 dias)
Avisar: "Existe campanha ativa com nome similar criada há X dias. Quer prosseguir mesmo assim, renomear, ou cancelar?"

### 7.6 Aluno pede para ativar depois de criar
Aceitar "ativa a campanha" como ação separada (não é lacuna; rotear por modo). Na Meta, ativar só a campanha não liga os conjuntos e anúncios, que também nasceram pausados: a ativação cobre a estrutura inteira criada por esta skill, num único lote.

**Rascunho primeiro.** Se a leitura do passo 1 mostrar objetos que ainda são rascunho (seção 4.2), eles não ativam pela skill: o aluno publica no Gerenciador, depois da conferência da seção 5, e só então a ativação segue para os objetos publicados. Dizer isso antes do bloco 🛡️.

1. **Ler a estrutura, com o orçamento** (leitura, sem gate). MCP: `ads_get_ad_entities` no nível `campaign` (filtrado pelo id da campanha, `{field: "campaign.id", operator: "IN", value: ["<id_da_campanha>"]}`) e nos níveis `adset` e `ad`, filtrados pela campanha na própria consulta, nunca lendo a conta inteira para separar depois (`{field: "adset.campaign_id", operator: "IN", value: ["<id_da_campanha>"]}` no nível `adset` e `ad.campaign_id` no nível `ad`, com o nome do campo que `ads_get_field_context` indicar), com `name`, `effective_status`, `daily_budget` (campanha e conjunto; vem como objeto em reais), `campaign_id` e `adset_id` (sem o filtro de `impressions`, porque estrutura nova pausada ainda não tem impressão; formato do filtro no contrato do conector, `trafego-insights/SKILL.md` §10.1 "Contrato do conector da Meta (MCP)"). APP: `GET /<campaign_id>?fields=id,name,status,effective_status,daily_budget`, `GET /<campaign_id>/adsets?fields=id,name,status,effective_status,daily_budget` e `GET /<campaign_id>/ads?fields=id,name,status,effective_status,adset_id` (o `daily_budget` vem em centavos: dividir por 100).
2. **Bloco 🛡️ próprio** listando a campanha, cada conjunto e cada anúncio pausado, cada um com "status PAUSED → ACTIVE", e o gasto que começa (orçamento diário em reais lido no passo 1: o da campanha em CBO, a soma dos conjuntos em ABO). O aluno pode tirar itens da lista antes do `sim`. Se algum conjunto estiver sem anúncio (criativos pendentes, Fase 7.2), avisar que ele não vai entregar e sugerir adicionar os anúncios antes (seção 7.8). Aviso: "Uma vez ativa, a campanha começa a gastar imediatamente."
3. **Com o `sim`, ativar nesta ordem:** anúncios, depois conjuntos, por último a campanha (a entrega só começa quando a campanha liga, com tudo pronto embaixo). MCP: `ads_activate_entity` (ou `ads_update_entity` com `status=ACTIVE`), um objeto por chamada; se o schema da tool disser que ela já ativa os filhos, basta a campanha, e o bloco 🛡️ continua listando tudo. APP: `POST /<id>` com `status=ACTIVE` para cada objeto.
4. **Conferir** o `effective_status` com uma nova leitura e relatar o que ficou ativo. Se uma chamada falhar no meio, parar e perguntar como seguir (anúncios e conjuntos ativos não entregam enquanto a campanha estiver pausada).

### 7.7 Conta não liberada no conector
Se uma tool do conector devolver "Ads MCP is gradually being rolled out" ou a conta vier com `is_ads_mcp_enabled: false`, parar antes de qualquer escrita, explicar em linguagem simples e oferecer o modo App pelo `/trafego-conexao`.

### 7.8 Adicionar anúncios a uma campanha criada por esta skill
Aceitar "adiciona os anúncios na campanha {nome}" como ação separada. Serve para os anúncios pendentes da Fase 7.2 (opção 2, sem criativos prontos), para os anúncios que falharam na criação (seção 4) e para a réplica depois do anúncio piloto (seção 4.1, etapa 2). Vale só para campanha criada por esta skill (com o preview salvo da seção 3.1); em outras campanhas esta skill não mexe (§8.4).

Na réplica do piloto, os anúncios novos usam exatamente o molde do piloto que publicou (formato, botão, descrição, melhorias desligadas, identidade): só mudam mídia, legenda, título, descrição e nome.

1. **Ler a campanha, os conjuntos e os anúncios que já existem** como no passo 1 da seção 7.6. Entram nesta adição os anúncios do preview salvo marcados `pendente: true` (opção 2 da Fase 7 ou falha na criação, seção 4) e qualquer anúncio do preview que não apareça na leitura. Confirmar a lista com o aluno.
2. **Criativos:** Fases 7.1 e 7.3 (arquivo novo, biblioteca ou URL; no MCP, vídeo novo segue a lacuna L1 antes do bloco 🛡️) e Fase 7.4 (copy e UTMs automáticos). Nome no padrão da Fase 9. Anúncio que falhou e já tem criativo no preview reaproveita o mesmo, salvo se o aluno quiser trocar.
3. **Atualizar o preview salvo**, marcando `pendente: false` e preenchendo o criativo dos anúncios que entram agora, e mostrar o resumo em texto (seção 3.2).
4. **Bloco 🛡️ próprio**, com um `sim` para o lote: uploads, criativos e anúncios, todos com `status: PAUSED`, dizendo em qual conjunto entra cada anúncio.
5. **Com o `sim`:** passo 0 (mídia) e passo 3 da seção 4 só para os anúncios desta adição (os que já existem na campanha não são criados de novo), com o mesmo tratamento de falhas. Vídeo sempre com miniatura.
6. **Resultado:** lista dos anúncios criados, pausados. Ativar continua sendo a seção 7.6.

---

## 8. Como subir os dados (roteamento por META_AUTH_MODO)

A skill lê `META_AUTH_MODO` no `.env` e roteia **cada operação** por uma de duas vias.

> **Regra de ouro.** O modo `APP` faz tudo via curl e **nunca tem lacuna**. A noção de lacuna (e o passo manual guiado) **só existe no modo MCP**.

### 8.1 Decisão por modo

- **`APP`** → curl na Graph API v25 usando `FB_ACCESS_TOKEN_PERMANENTE` + `FB_AD_ACCOUNT_ID` (presença conferida com `grep -q "^FB_AD_ACCOUNT_ID=." .env`, com o ponto: linha vazia conta como ausente; token por substituição dentro do curl, nunca exibido). Cobre todas as operações.
- **`MCP_CONECTOR`** → tools `ads_*` do conector, descobertas pelo final do nome (ver `trafego-conexao` §5.1). Nas lacunas (vídeo novo, busca de interesse, imagem do computador), seguir o passo manual guiado da seção "Lacunas do MCP" da skill `trafego-conexao`. Nunca montar curl com token nesse modo, mesmo que exista token antigo no `.env`; a única exceção é o upload de mídia da reserva da L5, com o token só de mídia.

### 8.2 Token e conta por modo

- **`APP`:** `FB_ACCESS_TOKEN_PERMANENTE` (token) e `FB_AD_ACCOUNT_ID` (conta, sem prefixo `act_`).
- **`MCP_CONECTOR`:** **nenhum token**, salvo o token só de mídia da reserva da L5 (`FB_TOKEN_MIDIA`, temporário e apagado no fim do lote, ou `FB_ACCESS_TOKEN_PERMANENTE` se existir), usado apenas no `POST /adimages`. O `ad_account_id` exigido pelas tools vem de `FB_AD_ACCOUNT_ID` do `.env` (ou da conta escolhida no Passo 0.3 do command), passado como parâmetro da tool.
- **Nunca usar `META_ACCESS_TOKEN` nem `META_AD_ACCOUNT_ID`.** São variáveis antigas do `.env.example`, que as skills de tráfego não leem.
- Página e Instagram: `FB_PAGE_ID` e `FB_INSTAGRAM_USER_ID`. Pixel: `META_PIXEL_ID`.

### 8.3 Mapa de roteamento por operação

| Operação | Fase | Tool MCP | curl (APP) | Lacuna no MCP? |
|---|---|---|---|---|
| Listar pixels | 5.0 | `ads_get_datasets` (plano B: `ads_get_dataset_details`) | `GET /act_<id>/adspixels` | não |
| Validar evento (dados 7d) | 5.3 | `ads_get_dataset_stats` | `GET /<pixel>/stats` | não |
| Listar conversão personalizada | 5.2 | `ads_get_customconversions` | `GET /act_<id>/customconversions` | não |
| Listar públicos / lookalikes | 6.3 | `ads_get_ad_account_custom_audiences` | `GET /act_<id>/customaudiences` | não |
| **Buscar interesse por nome** | 6.2 / 6.3.3 | (sem tool: Advantage+ ou passo manual L2) | `GET /search?type=adinterest` | **sim** |
| Criar lookalike | 6.3.2 | via `/trafego-publicos` (`ads_create_custom_audience`) | via `/trafego-publicos` | não |
| Listar Páginas / Instagram | 7.1 (seção 7) | `ads_get_ad_account_pages` | `GET /act_<id>/promote_pages` | não |
| Imagem do criativo (URL pública) | 7.1 | `image_url` no criativo | `POST /act_<id>/adimages` | não |
| **Imagem do computador** | 7.1 | Biblioteca de mídia + listagem pelo conector (L5); reserva: `POST /adimages` com token só de mídia | `POST /act_<id>/adimages` | **sim** |
| Vídeo da biblioteca | 7.1 / 7.3 | `ads_get_ad_videos` + `video_id` no criativo | `GET /act_<id>/advideos` | não |
| **Subir vídeo novo** | 7.1 | (sem tool: passo manual L1) | `POST graph-video /act_<id>/advideos` | **sim** |
| Criar criativo | 4 / 7.6 | dentro do `ads_create_ad` quando o schema aceitar; senão `ads_create_creative` sem `placement_customizations` | `POST /act_<id>/adcreatives` | não |
| Criar campanha | 4 | `ads_create_campaign` | `POST /act_<id>/campaigns` | não |
| Criar conjunto | 4 | `ads_create_ad_set` | `POST /act_<id>/adsets` | não |
| Criar anúncio | 4 | `ads_create_ad` | `POST /act_<id>/ads` | não |
| Arquivar campanha órfã | 4 | `ads_update_entity` (`ARCHIVED`) | `POST /<id>` status=ARCHIVED | não |
| Ler campanha, conjuntos e anúncios (com orçamento) | 4 / 7.6 / 7.8 | `ads_get_ad_entities` (`level` campaign, adset e ad) | `GET /<campaign_id>`, `GET /<campaign_id>/adsets`, `GET /<campaign_id>/ads` | não |
| Ativar campanha, conjuntos e anúncios | 7.6 | `ads_activate_entity` / `ads_update_entity` | `POST /<id>` status=ACTIVE | não |
| Adicionar anúncios pendentes | 7.8 | igual a criar criativo e anúncio | igual a criar criativo e anúncio | só vídeo novo (L1) |
| Prévia do anúncio | 5 | `ads_get_ad_preview` | `GET /<ad_id>/previews` | não |

Observações:
- **Imagem por URL pública não é lacuna.** O criativo do conector aceita `image_url` direto, sem upload. Imagem que está só no computador é a lacuna L5.
- **Vídeo já na biblioteca da conta não é lacuna.** A lacuna é só o upload de um vídeo novo.
- Parâmetros de cada tool vêm do schema dela na hora da chamada, nunca de memória.

### 8.4 Limite de escopo

A skill **nunca** chama edição em campanhas existentes (pausar anúncio, mudar orçamento, duplicar conjunto). Isso é do `/trafego-otimizar` e do `/trafego-escalar`. As únicas escritas pós-criação que esta skill aceita são **ativar** a campanha recém-criada com os conjuntos e anúncios dela (7.6), **adicionar os anúncios pendentes** nos conjuntos que ela criou (7.8) e **arquivar** uma campanha órfã de falha na criação (seção 4), cada uma com bloco 🛡️ próprio.

---

## 9. Princípios que a skill nunca viola

1. **Sales/Leads sem pixel = não cria.** Regra dura. Otimização cega não é aceitável.
2. **Sempre PAUSED por default.** Ativação só com pedido explícito, cobrindo campanha, conjuntos e anúncios no mesmo bloco 🛡️.
3. **Preview antes de criar, sempre.** Inclusive no modo expresso.
4. **Um `sim` por lote.** A criação inteira é um lote; ativação, anúncios adicionados depois e arquivamento são operações separadas; exclusão nunca entra em lote.
5. **Liberdade de estrutura.** Skill sugere, aluno decide. Aceita estruturas customizadas.
6. **Nomenclatura padrão com override.** Default automático, aluno pode editar qualquer nível.
7. **Não cobre objetivos fora de Sales/Leads.** Se o aluno pedir Awareness, Traffic, Engagement ou App Promotion, recusar com explicação clara.
8. **Validações antes da escrita.** Pixel ativo, Página e Instagram configurados, budget coerente. Tudo verificado antes da primeira chamada de criação.
9. **Falha parcial preserva o que funcionou.** Sem rollback automático e sem exclusão automática.
10. **Não inventar IDs.** Se o aluno referenciar criativo, público ou pixel sem ID claro, listar opções e pedir confirmação.
11. **Special Ad Categories são propostas, não impostas.** Aluno confirma no preview.
12. **Modo expresso preserva preview.** Velocidade não compra atalho de segurança.
13. **Copy só via `/copy-anuncio`.** A skill nunca gera copy diretamente.
14. **O que o resumo do produto já tem não se pergunta.**
15. **Uma legenda por anúncio, no formato da Fase 7.6.** Várias legendas viram vários anúncios. Nunca `asset_feed_spec` com várias legendas, nunca `placement_customizations` no conector, nunca descrição vazia.
16. **Piloto antes de replicar.** Lote com mais de 3 anúncios, várias campanhas ou formato novo na conta: 1 anúncio piloto publicado sem erro antes dos demais. Várias campanhas sobem uma por vez.
17. **Conferência no Gerenciador faz parte da entrega.** O que o conector não controla (Threads, complementos para navegador, mídias extras) vai para a lista da seção 5, nunca fica implícito.
