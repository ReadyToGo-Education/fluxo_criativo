---
name: trafego-pago
description: >
  Base de conhecimento para tráfego pago. estrutura de campanhas Meta Ads e Google Ads,
  métricas, métricas derivadas de criativo, pixel, API de conversão, otimização e mapa das skills
  de tráfego do projeto. Usado pelos commands /copy-anuncio e /estrategia-lancamento e consultado
  pelas skills /trafego-* quando precisam de referência de estrutura, métricas e boas práticas.
  Inclui segurança e boas práticas de investimento em mídia paga.
user-invocable: false
---

# Tráfego Pago. Base de Conhecimento

## Estrutura de Campanhas (VTSD)

### Meta Ads. 3 Campanhas Base

**Campanha 1. Descoberta (Topo de Funil):**
- Objetivo: Alcance ou Engajamento
- Público: Interesses amplos do nicho
- Criativos: Conteúdo de valor (educar, entreter)
- Orçamento: 20-30% do total
- Métrica principal: CPM e alcance

**Campanha 2. Conversão (Meio de Funil):**
- Objetivo: Conversões (cadastro ou venda)
- Público: Engajados (7-30 dias) + Lookalike de compradores
- Criativos: Anúncios focados em resultado
- Orçamento: 50-60% do total
- Métrica principal: CPA e taxa de conversão

**Campanha 3. Remarketing (Fundo de Funil):**
- Objetivo: Conversões
- Público: Visitantes do site (30-90 dias) + Carrinho abandonado
- Criativos: Urgência, prova social, objeções
- Orçamento: 10-20% do total
- Métrica principal: ROAS

### Régua do time para quem está começando

- **Low ticket de conta iniciante** (menos de 50 compras nos últimos 28 dias, o comum em Newbie e Soft): 3 anúncios, cada um na própria campanha 1-1-1 (1 campanha, 1 conjunto, 1 anúncio), com otimização a cada 3 dias. Orçamento de no mínimo R$ 20 por dia por campanha (os analisadores trabalham entre R$ 20 e R$ 30); sem isso, o mínimo que o Gerenciador aceitar na conta. Quem já vende não tem estrutura fixa: o analisador define.
- **Nada de Advantage+ abaixo de 50 compras em 28 dias:** público com idade definida e pelo menos 3 interesses, posicionamento manual e criativo sem melhorias automáticas. Advantage+ só a partir de 50 compras e do nível Hard, caso a caso com o analisador. Teste de anúncio vai sempre no manual.
- Detalhe e passo a passo para desligar o Advantage+ no Gerenciador: seção 1.3 e Fases 3, 4, 6 e 8 do `.claude/skills/trafego-criar-campanha/SKILL.md`.

### Google Ads. Rede de Pesquisa

- Campanhas por intenção de busca
- Palavras-chave: exata > frase > ampla
- Negativas obrigatórias: grátis, download, torrent, emprego

## Métricas e KPIs

| Métrica | O que é | Meta |
| --- | --- | --- |
| CPM | Custo por mil impressões | Quanto menor, melhor |
| CTR | Taxa de clique | > 5% |
| CPC | Custo por clique | R$1-5 (infoprodutos) |
| CPA | Custo por aquisição | Depende do ticket |
| ROAS | Retorno sobre investimento | > 3x |
| Taxa de Conversão (LP) | Cadastros/visitantes | 25-45% (captura) |
| Taxa de Conversão (Vendas) | Vendas/visitantes | 1-3% |

## Projeção antes do primeiro anúncio

Antes de subir a primeira campanha, dá para estimar se a conta fecha. A projeção usa premissas (CPC e taxa de conversão que ainda não foram medidos), então serve para decidir orçamento e preço, nunca para prometer resultado.

**Conta em 4 passos:**

1. **Cliques** = investimento ÷ CPC
2. **Vendas** = cliques × taxa de conversão da página
3. **CPA projetado** = investimento ÷ vendas
4. **CPA de ponto de equilíbrio** = ticket × margem de contribuição

A **margem de contribuição** é a mesma da §3.6 de `.claude/skills/trafego-otimizar/SKILL.md`: `1 - (taxa da plataforma + reembolso médio + imposto sobre faturamento)`. Custos fixos (aluguel, salário, sala) não entram. Se o aluno não souber os três pedaços, usar a faixa de 60% a 80% e mostrar o resultado como intervalo, com a premissa escrita ao lado.

**Leitura:** CPA projetado abaixo do CPA de ponto de equilíbrio quer dizer que cada venda paga o próprio anúncio e ainda sobra dinheiro. Acima dele, cada venda dá prejuízo e o plano precisa mudar antes de rodar (preço, oferta, página ou orçamento).

**Lucro de contribuição projetado** = vendas × ticket × margem - investimento. Sempre chamar de "lucro de contribuição", nunca de "faturamento menos investido": essa conta ignora taxa, reembolso e imposto e faz a campanha parecer mais lucrativa do que é.

**De onde vêm as premissas:** do histórico do próprio aluno, quando existe. Sem histórico, das faixas da tabela "Métricas e KPIs" acima (CPC e conversão de vendas), sempre marcadas como "premissa, a confirmar". Para uma conta mais conservadora, lembrar que nem todo clique vira visita à página (Connect Rate, régua abaixo).

**Exemplo ilustrativo** (números inventados, só para mostrar a conta): investimento de R$ 600, CPC de R$ 2 e conversão de 2% dão 300 cliques e 6 vendas, CPA projetado de R$ 100. Com ticket de R$ 197 e margem de 77%, o CPA de ponto de equilíbrio é R$ 151,69 e o lucro de contribuição projetado é 6 × 197 × 0,77 - 600 = R$ 310,14.

**Depois que a campanha roda, o número real substitui a projeção.** CPC, conversão e CPA medidos na conta passam a valer, e a leitura de lucro segue a §3.6 do `/trafego-otimizar` (com o AOV real no lugar do ticket). Ninguém decide escalar ou pausar com base na projeção.

### As 3 alavancas do CPA

Quando o CPA está acima do esperado, uma destas três está travando. Melhorar qualquer uma faz mais vendas com o mesmo investimento:

1. **Criativo.** O anúncio que chama atenção da pessoa certa e gera o clique certo. Diagnóstico: `/trafego-criativos`.
2. **Público.** Quem vê o anúncio: alinhado à oferta, com a dor e o interesse que o produto resolve. Diagnóstico e criação: `/trafego-publicos`.
3. **Página.** O que acontece depois do clique: clareza, prova, oferta e checkout. Diagnóstico: `/trafego-oferta-funil`.

## Métricas Derivadas de Inteligência Criativa

Métricas calculadas pelas skills do projeto (não são campos nativos da API):

| Métrica | Fórmula | Skill que calcula |
|---------|---------|-------------------|
| Hook Rate | video_p25_watched_actions / impressions (aproximação dos 3 segundos; Thumbstop é a mesma conta) | `/trafego-insights`, `/trafego-criativos`, `/trafego-analise` [3] |
| Hold Rate | video_p50_watched_actions / actions[video_view] (visualizações de 3 segundos; sem elas, video_p25_watched_actions no denominador, declarado como aproximação) | `/trafego-criativos`, `/trafego-analise` [3] |
| Story Rate | video_p75_watched_actions / video_p25_watched_actions | `/trafego-criativos` |
| Completion Rate | video_p95_watched_actions / video_play_actions | `/trafego-criativos` |
| Cost per Hook | spend / video_p25_watched_actions | `/trafego-criativos` |
| Cost per Hold | spend / video_p50_watched_actions | `/trafego-criativos` |
| Intent Rate | landing_page_views / video_p25_watched_actions | `/trafego-criativos` |
| Click-to-LPV Rate | landing_page_views / inline_link_clicks (mesma conta do Connect Rate) | `/trafego-criativos` |
| Offer Rate | (leads ou initiate_checkout) / landing_page_views | `/trafego-criativos` |
| Purchase Rate | purchases / landing_page_views | `/trafego-criativos` |
| Creative Conversion Rate | purchases / video_p25_watched_actions | `/trafego-criativos` |
| Connect Rate | lp_views / link_clicks | `/trafego-insights` |

Nomes da tabela: os campos de vídeo, `spend`, `impressions`, `inline_link_clicks` e `actions[video_view]` estão como na Graph API (modo App). Os eventos estão como rótulos, com o campo real em `.claude/skills/trafego-insights/SKILL.md` §4.4: `landing_page_views` e `lp_views` são o mesmo evento (`actions[landing_page_view]`), `link_clicks` é `inline_link_clicks`, `purchases` é `actions[purchase]`, `initiate_checkout` é `actions[initiate_checkout]` e `leads` segue a contagem da §4.4. As métricas de vídeo seguem a §4.5 "Métricas de vídeo (régua única do projeto)" do mesmo arquivo. No conector da Meta (MCP), alguns nomes mudam (ex.: `spend` vira `amount_spent`, `inline_link_clicks` vira `link_click`) e os campos de vídeo são conferidos com `ads_get_field_context` antes da coleta: ver a §10.1 "Contrato do conector da Meta (MCP)".

**Réguas únicas (as mesmas em todas as skills de tráfego):**
- **Hook Rate** (mesma conta e mesmas faixas da `/trafego-insights`, seção 4.3): crítico abaixo de 15%, atenção de 15% a 25%, saudável 25% ou mais.
- **Connect Rate / Click-to-LPV Rate** (visitas à página ÷ cliques no link): saudável 80% ou mais, atenção de 60% a 79%, crítico abaixo de 60%. Abaixo de 70%, a primeira hipótese é técnica (página lenta, link errado, redirecionamento): conferir com `/pagina-performance` e a congruência com `/trafego-oferta-funil` antes de mexer no anúncio.

## Pixel e API de Conversão

**Pixel do Facebook:**
- Instalar na página de captura, vendas e obrigado (páginas feitas no projeto: `/pagina-pixel`)
- Eventos: PageView, Lead, Purchase, AddToCart
- Usar domínio verificado
- Diagnóstico de pixel e eventos na conta: `/trafego-pixel`

**API de Conversão (CAPI):**
- Complementa o Pixel (dados server-side)
- Mais precisa que Pixel sozinho
- Configurar via plataforma (Hotmart, Kiwify fazem automaticamente)

## Segurança em Tráfego Pago

- Começar com orçamento baixo e escalar gradualmente
- Nunca mexer em anúncios que estão dando resultado
- Duplicar conjuntos para testar (nunca editar o original)
- Manter 3-5 criativos ativos por conjunto
- Analisar resultados após 3-5 dias (nunca antes)
- Definir CPA máximo antes de começar

## Otimização

1. **Criativo não converte?** Teste novo gancho (primeiros 3 segundos)
2. **CTR baixo?** Problema no criativo ou segmentação
3. **CTR alto mas CPA alto?** Conferir primeiro o Click-to-LPV Rate: abaixo de 70%, a primeira hipótese é técnica (página lenta, link errado, redirecionamento), a conferir com `/pagina-performance` antes de mexer no anúncio. Com a visita à página saudável e o Offer Rate baixo, pode ser curiosidade vazia: o anúncio atrai clique de quem não compra (conferir a congruência entre anúncio e página com `/trafego-oferta-funil` e refazer o começo do anúncio com filtro de copy em `/copy-anuncio`, regra em `.claude/skills/revisora/references/filtro-de-copy.md`)
4. **Pouca gente inicia o checkout?** Oferta ou página primeiro (preço, garantia, prova, headline, botão de compra), depois congruência e público. Não é o checkout: quem não iniciou nem chegou a vê-lo. O checkout só entra quando muita gente inicia e pouca conclui. Régua completa na §3.6 de `.claude/skills/trafego-oferta-funil/SKILL.md`
5. **CPA subindo?** Fadiga de criativo. Criar novos (`/copy-anuncio`, `/criativo-estatico`)
6. **CTR baixo mas CPA bom?** Criativo qualificado: filtra o público antes do clique. Não cortar por CTR baixo

## Mapa das Skills de Tráfego do Projeto

| Skill | Função |
|-------|--------|
| `/trafego-conexao` | Conectar a conta Meta ao Claude (conector MCP recomendado, App de reserva) |
| `/trafego-criar-campanha` | Subir campanha Sales/Leads, sempre pausada e com preview |
| `/trafego-insights` | Fonte única de dados e métricas derivadas |
| `/trafego-analise` | Análise narrada VTSD com menu de outputs |
| `/trafego-dashboard` | Painel da conta de anúncios, com vendas do checkout quando configurado |
| `/trafego-otimizar` | Diagnóstico operacional e ajustes da campanha |
| `/trafego-escalar` | Escala controlada (acionada pelo otimizar quando a campanha está pronta) |
| `/trafego-diagnostico` | Investigação estratégica: hipóteses, falso vencedor, auditoria estrutural, score de confiança |
| `/trafego-criativos` | Inteligência criativa: atenção, intenção e conversão, briefing de testes |
| `/trafego-oferta-funil` | Diagnóstico pós-clique: página, congruência copy e página, oferta e checkout |
| `/trafego-publicos` | Criar e gerenciar públicos (inclui lookalike) |
| `/trafego-regras` | Automações e agendamento |
| `/trafego-testes` | Testes A/B disciplinados |
| `/trafego-pixel` | Diagnóstico de pixels e eventos |

Low ticket com planilha do Gerenciador: `/lt-otimizar`. Relatório diário por WhatsApp ou Telegram: `/ads-relatorio`.
