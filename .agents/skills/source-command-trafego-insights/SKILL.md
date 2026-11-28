---
name: "source-command-trafego-insights"
description: "Lê métricas de campanhas Meta Ads (Facebook + Instagram) com cálculo automático de métricas derivadas (connect rate, taxa de conversão por etapa, custo por etapa, hook rate). Modo campanha única ou conta completa com ranking de urgência. É a fonte única de leitura que /trafego-otimizar, /trafego-escalar, /trafego-analise e /trafego-diagnostico consomem. Use quando o aluno pedir \"como está performando\", \"me mostra os números\", \"qual o CPA\", \"quanto gastei\", \"puxar relatório\", \"quais campanhas estão ativas\"."
---

# source-command-trafego-insights

Use esta skill quando o usuário pedir o comando `/trafego-insights` do workshop (ou `trafego-insights`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/trafego-insights.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Tráfego Insights. Leitura de Métricas Meta Ads

Lê dados de campanhas, conjuntos e anúncios do Meta Ads e calcula métricas derivadas que diferenciam diagnóstico raso de diagnóstico sênior. Não toma decisão. Apenas entrega dado bem formatado para o aluno olhar ou para outras skills (`/trafego-otimizar`, `/trafego-escalar`, `/trafego-analise`, `/trafego-diagnostico`) consumirem.

A especificação técnica completa está em `.claude/skills/trafego-insights/SKILL.md`. Este command é o orquestrador que pede o contexto necessário, valida a conexão e invoca a skill.

---

## Passo 0. Contexto e validação

### 0.1 Produto ativo
Leia `meus-produtos/.ativo`. Se existir, leia também `meus-produtos/{ativo}/resumo-produto.md` (se o resumo não existir, gere conforme a seção "Contexto Persistente do Negócio" do CLAUDE.md) para inferir `ticket_brl` (preço, seção Produto) e `tipo_funil` (tipo do produto) quando o aluno não declarar.

### 0.2 Conexão Meta (gate duro, passo zero obrigatório)
Leia só a linha `META_AUTH_MODO` do `.env` (`grep "^META_AUTH_MODO=" .env | cut -d= -f2-`).

- **Se vazio, ausente ou com valor diferente de `MCP_CONECTOR` e `APP`** (inclusive valor legado de versão antiga): acione `/trafego-conexao` antes de prosseguir. Não tente adivinhar nem cair em fallback. Esta verificação é o passo zero de toda skill `/trafego-*`.
- **Se `MCP_CONECTOR`:** confirmar que existe tool do conector da Meta, procurando pelo final do nome (`ads_get_ad_accounts`, `ads_get_ad_entities`), como manda a seção 5.1 da skill `trafego-conexao`. Se nenhuma estiver disponível, pedir ao aluno para reabrir o Claude (conector recém-adicionado às vezes precisa de reload). Se persistir, voltar a `/trafego-conexao` para diagnosticar. Conferir também que `FB_AD_ACCOUNT_ID` tem valor (`grep -q "^FB_AD_ACCOUNT_ID=." .env`): as tools exigem a conta. Se faltar (conexão feita por uma versão antiga, que não gravava a conta no modo MCP), acionar `/trafego-conexao` na opção "Validar a conexão atual", que lista as contas pela seção 5.1.1 e grava `FB_AD_ACCOUNT_ID` e `FB_AD_ACCOUNT_IDS`; depois voltar a este command. Conta não liberada no conector (`is_ads_mcp_enabled: false` ou "Ads MCP is gradually being rolled out"): avisar e oferecer o modo App pelo `/trafego-conexao`.
- **Se `APP`:** confirmar que `FB_ACCESS_TOKEN_PERMANENTE` e `FB_AD_ACCOUNT_ID` têm valor no `.env` (`grep -q "^FB_ACCESS_TOKEN_PERMANENTE=." .env` e `grep -q "^FB_AD_ACCOUNT_ID=." .env`, com o ponto: linha vazia conta como ausente; seção "LEITURA SEGURA DO .env" do CLAUDE.md). Se faltar algum, acionar `/trafego-conexao`.

A skill nunca prossegue sem essa validação passar.

### 0.3 Seleção de conta de anúncio (multi-conta)

Após a validação da conexão, decidir qual conta usar:

1. Ler `FB_AD_ACCOUNT_IDS` no `.env`. Lista de IDs separados por vírgula.
2. Se `FB_AD_ACCOUNT_IDS` não existe ou está vazio, usar `FB_AD_ACCOUNT_ID` direto (o Passo 0.2 já garantiu que ele tem valor). Se nem `FB_AD_ACCOUNT_ID` tiver valor, nunca seguir com conta vazia nem escolher sozinho uma conta da listagem: voltar ao `/trafego-conexao` (opção "Validar a conexão atual", seção 5.1.1 no modo MCP).
3. Se `FB_AD_ACCOUNT_IDS` tem **1 conta**, usar `FB_AD_ACCOUNT_ID` direto sem perguntar.
4. Se `FB_AD_ACCOUNT_IDS` tem **2 ou mais contas**, perguntar:

   ```
   Qual conta de anúncio você quer usar?

   1. {nome_conta_1} ({id_1})  ← padrão
   2. {nome_conta_2} ({id_2})
   3. {nome_conta_3} ({id_3})

   Digite o número ou aperte Enter para usar a padrão:
   ```

   Para mostrar os nomes amigáveis das contas, fazer 1 leitura:
   - **MCP:** tool `ads_get_ad_accounts`.
   - **APP:**
     ```bash
     curl -s "https://graph.facebook.com/v25.0/me/adaccounts?fields=id,account_id,name&limit=100&access_token=$(grep ^FB_ACCESS_TOKEN_PERMANENTE= .env | cut -d= -f2-)"
     ```
   Filtrar apenas as que estão em `FB_AD_ACCOUNT_IDS`. Marcar como "padrão" a que está em `FB_AD_ACCOUNT_ID`.

5. Salvar a conta escolhida em variável local da execução (`AD_ACCOUNT_ID_ATUAL`). Não sobrescrever o `.env`.

### 0.4 Ler especificação da skill
Leia `.claude/skills/trafego-insights/SKILL.md` para carregar a lógica completa de cálculo de métricas, janelas por trilha, métricas derivadas e formato de output. Esta skill é a fonte de verdade.

---

## Passo 1. Modo de leitura

Pergunte:

```
O que você quer ver?

1. Campanha específica (eu te dou o ID ou o nome)
2. Conta inteira (todas as campanhas ativas, com ranking de urgência)
3. Comparar duas campanhas

Atalhos de leitura da conta:
4. Ontem contra a média dos últimos 7 dias (resumo do dia)
5. Semana atual contra a anterior (10 métricas e 3 ações)
6. Saúde administrativa da conta (status, limite de gasto,
   pagamento e anúncios reprovados)

Digite o número:
```

- **Opção 1:** ir para Passo 2A.
- **Opção 2:** ir para Passo 2B.
- **Opção 3:** repetir Passo 2A duas vezes e gerar comparativo no Passo 5.
- **Opções 4, 5 e 6:** aplicar a seção 12.7 da SKILL (12.7.1, 12.7.2 e 12.7.3), que tem o próprio anúncio 🔍, os passos ⏳ e o formato de saída. São só leitura, sem bloco 🛡️, e pulam os Passos 2 e 3 (o período é fixo e fecha ontem). Depois, Passo 6 e Passo 7 normalmente. Também acionam por linguagem natural: "como foi ontem", "resumo do dia" (4); "como foi a semana", "semana contra semana" (5); "minha conta está saudável", "tem anúncio reprovado", "conferir pagamento e limite" (6).

---

## Passo 2A. Identificar a campanha

```
Me passa o ID ou o nome da campanha.

(Se não souber o ID, pode colar o nome que eu busco. Se quiser ver
a lista, eu listo as campanhas ativas da conta primeiro.)
```

- **Se aluno colar ID** (numérico, cerca de 17 dígitos): seguir.
- **Se aluno colar nome:** chamar a skill em modo `escopo: conta_completa` apenas para listar campanhas e pedir confirmação do match.
- **Se aluno pedir lista:** chamar listagem rápida (fase de listagem do modo conta completa, sem drill-down) e mostrar com IDs.

---

## Passo 2B. Conta completa

Pergunte:

```
Quer drill-down nas campanhas críticas?

1. Sim (puxa as 3 janelas e detalha conjuntos e anúncios das top 5
   piores. Mais demorado, mas mais útil)
2. Não (só ranking de urgência, mais rápido)

Digite o número:
```

---

## Passo 3. Inputs derivados

Antes de chamar a skill, preencha os inputs:

### 3.1 `ticket_brl`
1. Se o aluno declarou explicitamente, usar.
2. Se não, inferir do preço na seção Produto do `resumo-produto.md`.
3. Se não conseguir inferir (ou a campanha vende outra oferta), perguntar:
   ```
   Qual o ticket do produto que essa campanha vende?
   (ex: R$47, R$497, R$1.997)
   ```

### 3.2 `tipo_funil`
1. Se o aluno declarou (perpétuo, lançamento), usar.
2. Se não, tentar inferir do `objective` da campanha (`OUTCOME_SALES` → `perpetuo_venda_direta`, `OUTCOME_LEADS` → `lancamento_captacao`).
3. Se ainda ambíguo, perguntar:
   ```
   Essa campanha é de:

   1. Venda direta (perpétuo, otimização por compra)
   2. Captação de leads (lançamento)

   Digite o número:
   ```

### 3.3 `janela_atribuicao`
- Tentar detectar via `attribution_spec` da ad account.
- Default `7d_click` se não encontrar.
- Aceitar override se o aluno declarar (ex: "puxa com atribuição de 1 dia").

### 3.4 Janelas
- Derivar automaticamente da trilha (low/mid/high × perpétuo/lançamento).
- Se aluno pedir janela custom (`data_inicio` + `data_fim`), respeitar.

---

## Passo 4. Execução

🔍 Próximo passo: puxar os dados da conta e calcular as métricas derivadas. Tempo estimado: cerca de 30 segundos.

Aplicar a especificação da skill `.claude/skills/trafego-insights/SKILL.md`:

1. Detectar atribuição da conta.
2. Puxar as 3 janelas da trilha (em paralelo quando possível).
3. Calcular métricas derivadas (connect rate, taxa de conversão da página, taxa de conversão do anúncio, taxas de carrinho e checkout, custo por etapa).
4. Marcar `confiabilidade` (baixa/media/alta) por janela com base no volume de eventos.
5. Tratar denominadores zero como `null`.
6. Se modo conta completa, ranquear por urgência e fazer drill-down nas top 5.

✅ Concluído: dados puxados e métricas calculadas.

---

## Passo 5. Apresentar ao aluno

Apresentar em formato legível (não YAML cru). Estrutura sugerida:

### 5.1 Modo campanha única

```
📊 [Nome da Campanha]

Trilha: [perpetuo_low | perpetuo_mid | perpetuo_high | lancamento_*]
Janela de atribuição: [7d_click | 1d_click | ...]
Status: [ACTIVE | PAUSED] (efetivo: [effective_status])
Criada em: [created_time]
Budget diário: R$ [valor]

═══════════════════════════════════════
JANELA CURTA ([1d|3d|7d])
═══════════════════════════════════════
Spend: R$ [valor]
[CPA | CPL]: R$ [valor] (target: R$ [valor], desvio: [+X% | -X%])
CTR link: [X,XX%]
Hook rate: [X,XX%]
Frequência: [X,X]
CPM: R$ [valor]

Eventos:
- Cliques no link: [N]
- LP Views: [N]
- Add to Cart: [N]
- Initiate Checkout: [N]
- Purchases: [N]

Métricas derivadas:
- Connect rate: [X,XX%]   (cliques que viram LP View)
- Conversão da página: [X,XX%]   (LP Views que viram compra/lead)
- Conversão do anúncio: [X,XX%]   (cliques que viram compra/lead)
- Início de checkout: [X,XX%]   (LP Views que viraram checkout iniciado, só perpétuo; mede a página e a oferta, não o checkout)
- Carrinho → Compra: [X,XX%]   (só perpétuo)
- Checkout → Compra: [X,XX%]   (só perpétuo)

Custo por etapa:
- Por LP View: R$ [valor]
- Por Add to Cart: R$ [valor]
- Por Initiate Checkout: R$ [valor]
- Por Purchase: R$ [valor]

Confiabilidade: [baixa | media | alta]

═══════════════════════════════════════
JANELA MÉDIA / LONGA (mesma estrutura)
═══════════════════════════════════════

Conjuntos: [N] ativos
Anúncios: [N] ativos

[Se aluno pediu drill-down: listar conjuntos e anúncios com mesma estrutura]
```

### 5.2 Modo conta completa

```
📊 Conta inteira. [N] campanhas ativas, [N] com drill-down

Janela de atribuição: [valor]
Total gasto no período: R$ [valor]

🔴 CRÍTICAS ([N]): CPA/CPL ≥ 1,7× target
1. [Nome]   CPA R$ [valor] (target R$ [valor], +[X]%)
2. ...

🟡 ATENÇÃO ([N]): CPA/CPL de 1,3 a 1,7× target
1. [Nome]   ...

🟢 SAUDÁVEIS ([N]): CPA/CPL ≤ target
1. [Nome]   ...

[Se drill-down: detalhar top 5 piores em sequência]
```

### 5.3 Modo comparativo

```
📊 [Campanha A] × [Campanha B]

                          A             B
Spend (7d)                R$ [valor]    R$ [valor]
CPA / CPL                 R$ [valor]    R$ [valor]
CTR link                  [X,XX%]       [X,XX%]
Hook rate                 [X,XX%]       [X,XX%]
Frequência                [X,X]         [X,X]
Connect rate              [X,XX%]       [X,XX%]
Conversão da página       [X,XX%]       [X,XX%]
Conversão do anúncio      [X,XX%]       [X,XX%]

Vencedora na métrica-norte: [A | B]
Diferença: [X% | X reais]
```

---

## Passo 6. Próximos passos

Após mostrar os dados, sugira:

```
Próximos passos:

- Para diagnosticar e propor ajustes: /trafego-otimizar
- Para investigar a causa de um resultado (falso vencedor, hipóteses,
  auditoria da estrutura): /trafego-diagnostico
- Para escalar uma campanha que está performando: /trafego-escalar
- Para análise narrada com terminologia VTSD (Mandala, Furadeira,
  Identidades): /trafego-analise
- Para acompanhar a conta num painel: /trafego-dashboard
- Para puxar os dados em outra janela: roda /trafego-insights de novo
  com o período novo (o cache só reaproveita a leitura com o mesmo
  período e os mesmos filtros)
```

---

## Passo 7. Salvar (opcional)

Se o aluno quiser arquivar a leitura, perguntar:

```
Quer salvar essa leitura como referência?

1. Sim, salvar
2. Não, só queria ver

Digite o número:
```

Se sim, salvar em:
```
meus-produtos/{ativo}/entregas/trafego/insights/insights-{campanha-ou-conta}-{YYYY-MM-DD}.md
```

Conteúdo: a apresentação do Passo 5 em markdown puro.

Caminho absoluto a exibir: `{raiz-do-projeto}\meus-produtos\{ativo}\entregas\trafego\insights\insights-{...}.md`

---

## Cache e reexecução

A skill mantém cache de 5 minutos em memória e cache em arquivo `.md` em `meus-produtos/{ativo}/trafego/insights/` (regras em `.claude/skills/trafego-insights/sub-skills/cache.md`). Se o aluno rodar `/trafego-insights` na mesma campanha, com o mesmo período e os mesmos filtros, duas vezes em menos de 5 min, retorna do cache.

Para forçar dado fresco, o aluno pode dizer "puxa de novo sem cache" ou "atualiza dados". Se outro command `/trafego-*` editou a campanha (pausa, ajuste de budget, duplicação), o cache é invalidado automaticamente.

---

## Princípios que este command nunca viola

1. **Nunca seguir sem `META_AUTH_MODO` configurado.** Aciona `/trafego-conexao` antes.
2. **Nunca tomar decisão.** Só entrega dado. Diagnóstico mora em `/trafego-otimizar` e `/trafego-diagnostico`.
3. **Sempre declarar a janela de atribuição** no output. Sem isso, dado não tem significado.
4. **Sempre cruzar 3 janelas da trilha** quando o tipo de funil e ticket são conhecidos.
5. **Nunca chamar tool de edição.** Leitura é leitura.
6. **Nunca inventar métricas.** Se a API não retornou, marcar `null` ou `dados_disponiveis: false`.
7. **Em modo conta completa, falha parcial preserva o relatório das outras campanhas.**
8. **Nunca exibir o token nem o conteúdo do `.env`.** Presença com `grep -q`, uso por substituição dentro do `curl`.
