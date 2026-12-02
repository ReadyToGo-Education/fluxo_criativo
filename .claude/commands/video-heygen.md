---
name: workshop-marketing:video-heygen
description: Criar vídeo com avatar IA usando HeyGen com múltiplas cenas, avatares rotacionados, backgrounds variados e direção visual baseada em dados reais (Apify/dashboard) ou Urgências Ocultas do perfil. Entrega vídeo pronto com cenas diferentes, não mais "avatar falando em fundo branco".
categoria: Vídeo
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, Agent, WebFetch, AskUserQuestion, Skill, mcp__Claude_in_Chrome__tabs_context_mcp, mcp__Claude_in_Chrome__tabs_create_mcp, mcp__Claude_in_Chrome__navigate, mcp__Claude_in_Chrome__read_page, mcp__Claude_in_Chrome__get_page_text, mcp__Claude_in_Chrome__find, mcp__Claude_in_Chrome__form_input, mcp__Claude_in_Chrome__computer
model: opus
---

# Video com Avatar IA (HeyGen). Multi-Cena, Multi-Avatar, Multi-Background

Cria videos com avatar IA que NAO sao "avatares falando em fundo branco". Cada video e quebrado em 3 a 5 cenas, com combinacao de avatar, voz e background por cena, alinhada ao tipo de anuncio da Mandala VTSD e a direcao visual baseada em dados reais (dashboard/Apify) ou Urgencias Ocultas do perfil.

## O que mudou em relacao a versao antiga

1. **Multiplas cenas por video** usando o array `video_inputs` da API.
2. **Background configurado por cena** (cor solida, imagem ou video de b-roll) via campo `background`.
3. **Rotacao de avatares** quando fizer sentido (2 avatares no mesmo video, tipo corte entre narrador e testemunho).
4. **Pesquisa visual previa** inspirada na skill `criativo-estatico` para descobrir referencias virais do nicho antes de montar a direcao das cenas.
5. **Mapeamento Mandala para direcao visual**: cada um dos 21 tipos da Mandala (18 principais e 3 extras, lista da skill `mandala-de-anuncios`) tem sugestão automática de cor, ritmo, tipo de background e combinacao de avatares.
6. **Variacao entre videos**: quando o usuario gera varias pecas da mesma campanha, a skill evita repetir a mesma combinacao de avatar + background.

## REGRA DE CUSTO

Este fluxo usa 1 API paga: HeyGen (~US$ 0,50/min de video). Cada cena adicional NAO gera cobranca extra, consome segundos do mesmo orcamento.

## Principios do Novo Fluxo

1. **Roteiro em cenas, nao em bloco.** O roteiro vira um array de 3 a 5 cenas antes de virar payload.
2. **Cada cena tem funcao narrativa.** Gancho, problema, virada, prova, CTA. Nao e so quebrar por tempo.
3. **Background nunca e branco liso.** Default da skill e cor solida da marca. Branco so se a direcao visual do Passo 3 mostrar que o nicho usa (ex: maternidade clean).
4. **Direcao visual vem da Mandala + pesquisa.** O tipo de anuncio define a base. A pesquisa viral ajusta ao tom atual do nicho.
5. **Produto nao aparece no lead.** Mesma regra VTSD. A Cena 1 fala da dor, desejo ou transformacao do leitor, nunca do produto.

## Regras de Copy Inegociaveis (aplicar em TODO texto do avatar)

- Nunca travessao
- Nunca ponto de exclamacao
- Nunca pergunta no gancho
- Nunca "Nao e X. E Y."
- Nunca mencionar o produto na cena 1
- Linguagem falada, frases curtas, pausas naturais
- Usar 1 a 3 elementos literarios por video (consultar skill `elementos-literarios`)

Antes de enviar qualquer texto para o payload, fazer varredura final eliminando esses itens.

---

## PASSO 0. Verificar Configuracao

Confira se `HEYGEN_API_KEY` tem valor no `.env` sem abrir o arquivo nem mostrar a chave: `grep -q "^HEYGEN_API_KEY=." .env && echo "presente" || echo "ausente"` (linha vazia conta como ausente).

**Se a chave existir**, pule para o Passo 1.
**Se NAO tiver a chave**, conduza o setup interativo (mesmo fluxo da versao antiga):

Pergunte:

```
Para criar videos com avatar IA, voce precisa de uma conta no HeyGen.

Voce ja tem conta no HeyGen?

1. Sim, tenho conta e plano Creator (ou superior)
2. Sim, mas estou no plano gratuito
3. Ainda nao tenho conta

Digite o numero:
```

Se opção 1: guie a pegar a chave em app.heygen.com > Settings > API > Create API Key (Key Name: "Workshop Marketing", tipo: "Agent"). O usuário cola a chave no chat e a skill grava no `.env` sem abrir o arquivo, na forma do item 4 da seção "LEITURA SEGURA DO .env" do CLAUDE.md para segredo colado, em duas chamadas: a primeira, sem o valor, `touch .env && sed -i '/^HEYGEN_API_KEY=/d' .env && { [ -z "$(tail -c1 .env)" ] || echo >> .env; }`; a segunda, só o acréscimo, `printf 'HEYGEN_API_KEY=%s\n' "<chave colada>" >> .env` (no Mac, `sed -i ''`). Depois, confirmar só com "salvo", sem repetir a chave. O usuário NUNCA abre o `.env` manualmente.

Se opção 2: explique que o plano gratuito não libera API. Recomendar plano Creator (US$ 24/mês anual). Depois seguir como opção 1.

Se opção 3: guiar a criar conta em heygen.com, testar grátis, depois fazer o upgrade e gerar a chave.

**Teste de conexao:**

```bash
curl -s "https://api.heygen.com/v2/avatars" \
  -H "X-Api-Key: $(grep ^HEYGEN_API_KEY= .env | cut -d= -f2-)" \
  | head -c 500
```

Se retornar avatares: "Conexao funcionando."
Se 401: "Chave invalida. Verifique se copiou sem espacos extras."
Se 403: "Sua conta nao tem acesso a API. Precisa do plano Creator ou superior."

---

## PASSO 1. Contexto do Produto

Leia, na ordem:

1. `meus-produtos/.ativo` (identificador do produto ativo)
2. `meus-produtos/{ativo}/resumo-produto.md` (resumo do produto; se não existir, gerar conforme "Contexto Persistente do Negócio" no CLAUDE.md) → Quadro, Furadeira, Decorados principais, Urgências Ocultas, identidades e público

Se faltar produto ativo ou perfil, pare e oriente o usuario a rodar `/produto-novo` ou `/produto-concepcao` primeiro.

---

## PASSO 2. Definir o Tipo da Mandala

**Pergunta 1.** E perpetuo ou pico de vendas?

**Pergunta 2.** Qual o objetivo?

```
1. Descoberta (atrair quem nao conhece)
2. Relacionamento (engajar base)
3. Conversao (vender)
4. RMKT (reconquistar quem viu a pagina)
```

**Pergunta 3.** Qual tipo da Mandala?

```
Qual tipo de anuncio combina com a mensagem?

1. Comparação
2. Apelo Emocional
3. Certo vs Errado
4. Curiosidade
5. Demonstração
6. Oportunidade
7. Visual
8. Dilema
9. Clickbait
10. Prova
11. Contraste
12. História
13. Ultra Segmentado
14. Reflexão
15. Explicação
16. Problema-Solução
17. Sensação
18. Mito
19. Pesquisa Científica
20. Atualidades
21. Atualidades Trend

(Se não souber, digite 0 que eu sugiro 3 baseados no produto)
```

Guardar na sessao: `tipo_mandala`, `objetivo`, `momento`.

---

## PASSO 3. Direcao Visual

Antes de escrever o roteiro, defina a direcao visual do video. O fluxo tem dois caminhos: o padrao (sempre funciona) e o avancado (dados reais do Instagram, recomendado).

### Caminho padrao. Dados existentes + Urgencias Ocultas

**Primeiro, verifique se ja tem dados do nicho no produto ativo:**

1. `meus-produtos/{ativo}/entregas/instagram-dashboard/insights.json` (dashboard do Instagram)
2. `meus-produtos/{ativo}/entregas/instagram-dashboard/imagens/` (thumbnails dos posts)
3. `meus-produtos/{ativo}/entregas/dados-nicho*.md` (relatorio do /dados-nicho)

**Se `insights.json` existir e tiver menos de 30 dias:**

- Leia os posts com maior engajamento (top 6 por likes + comentarios).
- Se a pasta `imagens/` existir com as thumbnails, leia as imagens dos top 6 posts para extrair paleta, composicao e estilo visual real.
- Se so tiver o JSON sem imagens, use as legendas e tipos de post (Reel, Foto, Carrossel) para inferir o ritmo e estilo dominante do nicho.
- Extraia os 4 elementos (ver abaixo) e siga para o resumo.

**Se `dados-nicho*.md` existir:** leia o relatorio e extraia padroes visuais mencionados (tipos de conteudo, estilos, formatos que dominam no nicho).

**Se não tiver nenhum dado externo**, derive a direção visual do que já existe no `resumo-produto.md`:

1. Leia as **Urgencias Ocultas** (dores, desejos, urgencias quentes).
2. Leia as **3 Identidades** (comunicador, consumidor, produto).
3. Combine com a **tabela da Mandala** do Passo 5 (linha do tipo escolhido no Passo 2) para derivar a direcao visual.

Regras de derivacao:

- **Paleta:** use as cores da marca do resumo-produto.md. Se não tiver, use a paleta base da tabela da Mandala para o tipo escolhido.
- **Ritmo:** se o publico e jovem ou o nicho e dinamico (fitness, marketing, tech), corte rapido. Se e reflexivo ou premium (terapia, coaching executivo, investimentos), corte lento.
- **Cenario:** derive do contexto das dores. Se as dores mencionam "escritorio", "computador", "rotina", o cenario e interno profissional. Se mencionam "corpo", "espelho", "academia", o cenario e lifestyle.
- **Retencao:** use a urgencia quente mais forte como base do gancho visual (rosto + frase de impacto derivada da urgencia).

### Caminho avancado (recomendado). Apify + analise visual real

Se o caminho padrao usou apenas Urgencias Ocultas (sem dados do dashboard ou dados-nicho), verifique se `APIFY_API_TOKEN` tem valor no `.env` sem abrir o arquivo: `grep -q "^APIFY_API_TOKEN=." .env && echo "presente" || echo "ausente"`.

**Se o token existir**, oferca ao usuario:

```
Pra deixar a direcao visual mais precisa, posso analisar os posts reais de 2 a 3 perfis de referencia do seu nicho. Isso me da a paleta de cores, ritmo e estilo que ta funcionando agora no Instagram.

Quer usar essa opcao?

1. Sim, quero (vou informar os perfis)
2. Nao, segue com o que ja tem

Digite o numero:
```

Se opcao 1: pergunte os perfis e siga o fluxo abaixo.
Se opcao 2: siga para o resumo com os dados do caminho padrao.

**Se o token NAO existir**, mencione a opcao sem travar o fluxo:

```
Dica: se voce configurar o Apify (/configurar-apify), da proxima vez eu consigo analisar os posts reais dos concorrentes pra definir cores e estilo do video com mais precisao. Por enquanto, vou usar as Urgencias Ocultas do seu produto.
```

E siga para o resumo.

**Fluxo do Apify (quando o usuario aceitar):**

1. Pergunte os perfis:

```
Quais perfis do Instagram sao referencia no seu nicho?
(ex: @fulano, @ciclano, @beltrano)
```

2. Use o Apify Instagram Scraper para cada perfil:

```bash
curl -s -X POST "https://api.apify.com/v2/acts/apify~instagram-scraper/run-sync-get-dataset-items?token=$APIFY_API_TOKEN&timeout=120" \
  -H "Content-Type: application/json" \
  -d '{
    "directUrls": ["https://www.instagram.com/{perfil}/"],
    "resultsType": "posts",
    "resultsLimit": 12
  }'
```

3. Dos posts retornados, baixe as thumbnails dos 6 com mais engajamento:

```bash
curl -s -o "thumbnail_{n}.jpg" "{displayUrl}" \
  -H "User-Agent: Mozilla/5.0" \
  -H "Referer: https://www.instagram.com/"
```

4. Leia as imagens baixadas com o Read (Claude e multimodal) e analise visualmente: paleta de cores dominante, composicao, tipo de cenario, presenca de texto sobreposto, estilo de iluminacao.

5. Extraia os 4 elementos e siga para o resumo.

### Os 4 elementos que toda fonte deve extrair

Independente do caminho usado, o resultado final e sempre:

- **Paleta dominante.** 2 a 3 cores HEX que definem o tom visual do video.
- **Ritmo.** Cortes rapidos (menos de 2s por cena) ou lentos (mais de 4s por cena).
- **Tipo de cenario.** Interno neutro, ambiente real, grafico/texto em tela, ou mistura.
- **Elemento de retencao.** O que segura nos primeiros 2 segundos (rosto + texto grande, b-roll + voz off, etc).

### Resumo para o usuario

Guarde em memoria da sessao como `pesquisa_visual`. Mostre ao usuario:

```
Direcao visual definida. Resumo:

- Fonte: [insights.json do dashboard / Apify @perfil1 @perfil2 / Urgencias Ocultas do perfil]
- Paleta: [cores HEX]
- Ritmo: [corte rapido / lento]
- Cenario: [descricao]
- Gancho visual: [descricao]

Vou usar isso para montar as cenas.
```

---

## PASSO 4. Roteiro

O usuario pode fornecer o roteiro de 3 formas. O diferencial da nova versao: o roteiro SEMPRE vira cenas, nunca bloco unico.

### Opcao A. Texto colado
O usuario cola o texto. Siga para o Passo 5.

### Opcao B. Link de video
Use `tabs_context_mcp` + `navigate` + `get_page_text` para extrair legenda. Confirme com o usuario se o audio bate com a legenda. Nao mande o usuario sair do chat para transcrever. Siga para o Passo 5.

### Opcao C. Criar do zero (integrado com Mandala)
Gere roteiro VTSD do tipo escolhido no Passo 2:

```
[0-2s]   GANCHO      Premissa contra-intuitiva baseada em Urgencia Oculta do perfil.
[3-5s]   TEASE       Frase que expande o gancho.
[6-25s]  ENTREGA     Ensina/demonstra/conta a historia real.
[26-30s] REGANCHO    Sintese da ideia central.
[31-35s] CTA         Convite compativel com o objetivo.
```

Aplicar as regras de copy inegociaveis (topo deste arquivo).

**Mostrar roteiro ao usuario e pedir aprovacao:**

```
Roteiro do video:

---
[texto completo com marcacoes de tempo]
---

Duracao estimada: ~[X] segundos ([Y] palavras)

1. Aprovar roteiro
2. Quero ajustar algo
```

---

## PASSO 5. Quebra em Cenas (CORE DA CORRECAO)

Este e o passo que resolve o "video todo igual". Pegue o roteiro aprovado e quebre em 3 a 5 cenas narrativas, cada uma com:

- Trecho de texto (o que o avatar fala)
- Funcao narrativa (gancho, desenvolvimento, prova, virada, CTA)
- Avatar escolhido (pode rotacionar entre 2 avatares)
- Voz (normalmente uma por avatar)
- Background (cor, imagem ou video)
- Duracao estimada (segundos)

### Regra de quebra por duracao

| Duracao total | N de cenas | Duracao por cena |
|---|---|---|
| Ate 20s | 3 cenas | 5 a 7s cada |
| 20 a 40s | 4 cenas | 6 a 10s cada |
| 40 a 60s | 5 cenas | 8 a 12s cada |
| Mais de 60s | 5 cenas, a ultima mais longa | variavel |

### Regra de quebra por funcao narrativa

Toda cena tem um papel. Mapeamento padrao para 4 cenas:

- **Cena 1. GANCHO.** Premissa contra-intuitiva. Avatar A. Background: cor forte da paleta, nunca branco liso. Foco total no rosto.
- **Cena 2. PROBLEMA/CONTEXTO.** Avatar A continua OU corta para b-roll. Background: imagem ou video do contexto (planilha, pessoa cansada, estoque parado).
- **Cena 3. VIRADA/PROVA/METODO.** Se disponivel, avatar B (testemunho, autoridade, outro angulo). Background: cor diferente da Cena 1, cria contraste. Sem avatar B, mantem Avatar A com background novo.
- **Cena 4. CTA.** Avatar A volta. Background: cor forte (geralmente complementar da Cena 1 ou cor de acao).

### Mapeamento Mandala para Direcao Visual (TABELA OBRIGATORIA)

Use esta tabela para a direcao base. Combine com a direcao visual do Passo 3 para ajustar ao nicho.

| Tipo da Mandala | Paleta base | Ritmo | Bg cena 1 | Bg cena do meio | Bg CTA | Avatares |
|---|---|---|---|---|---|---|
| Comparação | Dividida (A vs B) | Médio | Cor A sólida | Split visual (img A vs img B) | Cor B sólida | 1 avatar, split no b-roll |
| Apelo Emocional | Tons quentes e suaves | Lento | Imagem da cena real (pessoa, família, momento) | Close de um detalhe que emociona | Cor quente da marca | 1 avatar |
| Certo vs Errado | Vermelho + verde | Médio | Vermelho (errado) | Imagem do erro | Verde (certo) | 1 avatar, 2 ângulos |
| Curiosidade | Contraste alto | Rápido | Cor inusitada (roxo, verde neon) | Imagem enigmática | Cor sólida forte | 1 avatar |
| Demonstração | Cor da marca | Rápido | Cor da marca | Vídeo ou imagem do produto em uso | Cor da marca | 1 avatar |
| Oportunidade | Dourado/amarelo | Médio | Amarelo (#f5b800) | Imagem da oportunidade | Amarelo | 1 avatar |
| Visual | Cores vibrantes | Rápido | Imagem forte | Imagem forte | Cor sólida | 1 avatar |
| Dilema | 2 cores em conflito | Médio | Cor A | Cor B | Cor resolutiva | 1 avatar |
| Clickbait | Cores chocantes | Rápido | Cor forte (vermelho, amarelo) | Imagem inesperada | Cor sólida | 1 avatar |
| Prova | Azul/verde confiança | Médio | Imagem da pessoa real | Depoimento em quote visual | Cor de confiança | **2 avatares** (narrador + testemunho) |
| Contraste | Preto + branco ou 2 cores | Médio | Cor A sólida | Cor B sólida (contraste) | Mix das duas | 1 avatar |
| História | Cinematográfico | Lento | Imagem de abertura (contexto) | Sequência de imagens | Cor sólida | 1 ou 2 avatares |
| Ultra Segmentado | Cores do universo do público (ex: tons infantis para mães, tons sóbrios para aposentados) | Médio | Imagem que identifica o público na hora | Situação típica desse público | Cor da marca | 1 avatar |
| Reflexão | Tons frios | Lento | Cor profunda (#0d1b2a) | Imagem contemplativa | Mesma cor cena 1 | 1 avatar |
| Explicação | Neutro + acento | Lento | Cor neutra | Gráfico ou diagrama em imagem | Acento da marca | 1 avatar |
| Problema-Solução | Escuro > claro | Médio | Cor escura (#1a1a1a) | Imagem do problema | Cor clara da marca | 1 avatar |
| Sensação | Cor emocional | Lento | Imagem sensorial | Imagem sensorial | Cor sólida | 1 avatar |
| Mito | Escuro > luz | Médio | Preto/escuro com a palavra "MITO" | Imagem que desmonta a crença | Cor clara | 1 avatar |
| Pesquisa Científica | Branco + azul institucional | Médio | Cor neutra clara | Dado do estudo em destaque (instituição, número) | Acento da marca | 1 avatar |
| Atualidades | Estilo manchete (preto, branco, vermelho) | Rápido | Manchete da notícia | Imagem ligada à notícia | Cor da marca | 1 avatar |
| Atualidades Trend | Cores do trend | Rápido | Referência visual do meme ou trend | Adaptação ao nicho | Cor da marca | 1 avatar |

**Como usar a tabela:** pegar a linha do tipo escolhido, ajustar as cores com a paleta que veio da direcao visual do Passo 3. Se o nicho usa pasteis, traduzir "vermelho" para rosa-coral, "verde" para verde-menta, mantendo a ideia de contraste.

### Backgrounds: como decidir entre cor, imagem ou video

| Situacao | Usar |
|---|---|
| Gancho ou CTA | Cor solida (foco no rosto e na fala) |
| Contexto/problema | Imagem (mais barata que video, contextual) |
| Demonstracao com movimento | Video de b-roll (se o plano HeyGen permitir) |
| Plano Creator (sem b-roll video) | So cor + imagem |

**Como conseguir as imagens de background:**

1. **Cor solida:** basta mandar `{"type": "color", "value": "#HEXCODE"}` no payload.
2. **Imagem:**
   - **Opcao A (recomendada).** Acionar a skill `criativo-estatico` internamente para gerar 2 a 3 imagens de background (cenarios, contextos, SEM pessoas e SEM texto) que casam com o roteiro. Salvar em `meus-produtos/{ativo}/entregas/videos/backgrounds/video-{data}/`. Fazer upload no HeyGen e usar o `image_key` retornado.
   - **Opcao B.** Stock gratuito (Unsplash, Pexels) via WebFetch + download + upload.
3. **Video b-roll:** so se o plano permitir. Mesma logica.

### Exemplo concreto de quebra em cenas

Roteiro aprovado (tipo Problema-Solução, nicho: produtividade para empreendedoras):

> "O cansaco da empreendedora nao vem do volume de trabalho. Vem da fragmentacao. Voce abre 14 abas, comeca tres tarefas, e a noite chega sem nada concluido. O problema nao e falta de tempo, e ausencia de estrutura. Quando a agenda e montada em blocos de decisao em vez de blocos de tempo, o dia termina com energia sobrando. Comenta BLOCOS que eu te mando o mapa de 20 minutos."

Saida da quebra:

```json
[
  {
    "cena": 1,
    "funcao": "gancho",
    "texto": "O cansaco da empreendedora nao vem do volume de trabalho. Vem da fragmentacao.",
    "avatar": "Selma",
    "voz": "pt-BR_Selma",
    "background": {"type": "color", "value": "#1a1a1a"},
    "duracao_est": 7
  },
  {
    "cena": 2,
    "funcao": "contexto",
    "texto": "Voce abre 14 abas, comeca tres tarefas, e a noite chega sem nada concluido.",
    "avatar": "Selma",
    "voz": "pt-BR_Selma",
    "background": {"type": "image", "image_asset_id": "ASSET_KEY_1"},
    "duracao_est": 8
  },
  {
    "cena": 3,
    "funcao": "virada",
    "texto": "O problema nao e falta de tempo, e ausencia de estrutura. Quando a agenda e montada em blocos de decisao em vez de blocos de tempo, o dia termina com energia sobrando.",
    "avatar": "Selma",
    "voz": "pt-BR_Selma",
    "background": {"type": "color", "value": "#f5b800"},
    "duracao_est": 13
  },
  {
    "cena": 4,
    "funcao": "cta",
    "texto": "Comenta BLOCOS que eu te mando o mapa de 20 minutos.",
    "avatar": "Selma",
    "voz": "pt-BR_Selma",
    "background": {"type": "color", "value": "#2b6cb0"},
    "duracao_est": 6
  }
]
```

Total: ~34 segundos, 4 cenas, 3 backgrounds diferentes, ritmo variado.

### Mostrar a quebra ao usuario antes de gerar

```
Montei o video em 4 cenas. Da uma olhada:

Cena 1 (gancho, 7s): fundo preto. Fala: "[texto]"
Cena 2 (contexto, 8s): imagem de contexto gerada por IA. Fala: "[texto]"
Cena 3 (virada, 13s): fundo amarelo. Fala: "[texto]"
Cena 4 (CTA, 6s): fundo azul. Fala: "[texto]"

Total: ~34s, avatar unico: Selma.

1. Aprovar e seguir para selecao de avatar
2. Quero trocar alguma cena
3. Quero dividir em mais cenas
4. Quero usar 2 avatares (narrador + testemunho)
```

---

## PASSO 6. Selecao de Avatares (com rotacao)

Busque avatares via API:

```bash
curl -s "https://api.heygen.com/v2/avatars" \
  -H "X-Api-Key: $(grep ^HEYGEN_API_KEY= .env | cut -d= -f2-)"
```

**Regras novas:**

1. **Historico de uso.** Leia `meus-produtos/{ativo}/entregas/videos/.avatares-usados.json` (se existir). Essa lista tem os avatares usados nos ultimos 5 videos deste produto. Na listagem ao usuario, marque com asterisco os que ja foram usados e coloque os novos no topo.
2. **Diversidade.** Liste 8 avatares variados (genero, idade, estilo). Dos 8, pelo menos 4 devem ser novos.
3. **Filtro por tipo da Mandala.** Se o tipo pede mais de 1 avatar (ex: Prova), peca duas escolhas.

Formato da listagem:

```
Quem vai aparecer no video? (novos no topo, * = ja usado antes)

1. [Nome] - feminina, executiva, 30-40
2. [Nome] - masculino, casual, 25-35
3. [Nome] - feminina, coach, 40-50
...
8. * [Nome] - feminina, executiva (usado no video anterior)

9. Enviar minha foto propria (cria avatar customizado)
10. Personagem com IA (criar um porta-voz único, passo a passo no site do HeyGen)
```

Se escolher **10**, siga a seção "PASSO 6B. Personagem com IA" logo abaixo. Nas opções 1 a 9, siga o fluxo normal.

Apos escolher, buscar vozes pt-BR compativeis com o genero e listar 5 opcoes.

**Atualizar o historico:** apos gerar o video com sucesso, adicionar o avatar (ou avatares) escolhidos em `.avatares-usados.json` com a data. Manter so os 5 ultimos.

---

## PASSO 6B. Personagem com IA (fluxo guiado, fora da API)

Use quando o aluno escolher a opção 10 do Passo 6, ou quando pedir direto "quero um personagem", "não quero aparecer nem usar avatar pronto", "quero um porta-voz pro meu produto".

**Por que é guiado e não automático:** não está confirmado que a API do HeyGen aceita Avatar IV com áudio próprio do aluno. Por isso este fluxo não chama a API nem gasta créditos pela integração: o Severino prepara tudo (prompt do personagem, texto do áudio, checklist) e o aluno faz a geração final no site do HeyGen. Não há integração com a API do ElevenLabs; se o aluno usar o ElevenLabs, ele gera o áudio no site deles.

### 6B.0. Personagem já existe?

Antes de começar, procure `meus-produtos/{ativo}/entregas/videos/personagem/personagem.md`. Se existir, mostre o resumo do personagem salvo (descrição e caminho da imagem) e pergunte:

```
Você já tem um personagem salvo para este produto.

1. Usar o mesmo personagem (pula direto para o áudio)
2. Criar um personagem novo
```

Reaproveitar o mesmo rosto em vários vídeos faz o público reconhecer o porta-voz. Só crie outro se o aluno pedir.

### 6B.1. Referência no Pinterest (só inspiração)

Oriente o aluno, em linguagem simples:

```
Passo 1/4: escolher a referência

1. Entre em pinterest.com e busque por "personagem 3D", "mascote", "cartoon" ou "avatar", junto com o tema do seu nicho.
2. Salve de 3 a 5 imagens que combinam com o seu público.
3. Escolha UMA, com rosto de frente, nítido e bem iluminado. Essa é a que funciona melhor no HeyGen.

Atenção: essa imagem é só inspiração. No próximo passo ela vira um personagem novo, só seu. Usar a foto do jeito que está pode dar problema de direito de imagem.

Quando escolher, me diga em uma frase como ela é (ex: "mulher de uns 40 anos, cabelo curto, estilo 3D Pixar") ou cole a imagem aqui.
```

### 6B.2. Prompt do personagem único

⏳ Passo 2/4: gerar o prompt do personagem.

Leia o `resumo-produto.md` (já carregado no Passo 1) e tire de lá: nicho, público (idade, gênero predominante, estilo de vida) e tom do comunicador. Monte um personagem que o público reconheça como "alguém como eu, um passo à frente".

Regras do prompt:
- Mude o que for preciso em relação à referência: **idade, estilo e expressão; roupa, cores e cabelo; e um acessório marcante** que vire a marca do personagem (ex: óculos redondos amarelos, lenço estampado, boné de uma cor só).
- Exija **rosto de frente, olhando para a câmera, fundo neutro e boa iluminação**, enquadramento do peito para cima, formato vertical.
- Nunca peça para copiar o rosto da referência nem de pessoa real ou famosa.

Modelo (preencha os colchetes com dados do resumo, nunca deixe colchete vazio na entrega):

```
Use a imagem anexada só como referência de estilo e crie um personagem novo e único, que não seja parecido com nenhuma pessoa real.

Personagem: [gênero], [idade aproximada], [estilo visual: ex. 3D estilo animação, ilustração, realista].
Roupa e cores: [roupa coerente com o nicho], paleta em [2 ou 3 cores].
Cabelo: [corte e cor].
Expressão: [ex. simpática e confiante, sorriso leve].
Acessório marcante: [um acessório que vira a marca do personagem].

Rosto de frente, olhando para a câmera, do peito para cima, fundo neutro liso, boa iluminação suave, formato vertical 9:16, alta resolução, sem texto na imagem.
```

Mostre o prompt preenchido e oriente:

```
Cole esse prompt no ChatGPT (chatgpt.com), no Gemini (gemini.google.com) ou no Grok (grok.com), junto com a imagem de referência.
Se o resultado não ficar bom, peça ajustes no mesmo chat (ex: "deixe o fundo mais claro", "mude o acessório").
Quando gostar, baixe a imagem e me mande aqui (ou me diga onde salvou).
```

Quando o aluno enviar a imagem, salve em `meus-produtos/{ativo}/entregas/videos/personagem/personagem.png` (ou a extensão original) e grave `personagem.md` na mesma pasta com: descrição do personagem, acessório marcante, prompt usado e data. Assim o personagem é reaproveitado nos próximos vídeos.

### 6B.3. Áudio do personagem

Passe ao aluno o texto do roteiro aprovado no Passo 4 (todas as cenas em sequência, só a fala) e ofereça os dois caminhos:

```
Passo 3/4: o áudio

1. Gravar com a sua voz
   - Grave no celular, num lugar silencioso
   - Fale perto do microfone, sem pressa
   - Salve em MP3 ou WAV

2. Criar no ElevenLabs (elevenlabs.io)
   - Escolha uma voz em português na biblioteca
   - Cole o texto que o personagem vai falar
   - Gere o áudio e baixe em MP3

Os dois caminhos terminam igual: um arquivo de áudio pronto para subir no HeyGen.
```

Se o aluno gravar a voz dele, lembre que a voz combina com o personagem (gênero e idade aparente). Se não combinar, sugira o ElevenLabs.

### 6B.4. Gerar no HeyGen (o aluno faz no site)

```
Passo 4/4: fazer o personagem falar

1. Entre em heygen.com com a sua conta.
2. Na página inicial, clique em Avatar IV (foto para vídeo).
3. Suba a imagem do personagem (a que você salvou no passo 2).
4. Clique em Upload Audio e envie o áudio do passo 3.
5. Escolha o formato vertical (9:16), para Reels, Stories e TikTok.
6. Clique em Generate, espere terminar e baixe o vídeo.

O HeyGen faz a boca do personagem acompanhar o áudio (lip sync), como se ele estivesse falando de verdade.
```

Peça para o aluno salvar o vídeo em `meus-produtos/{ativo}/entregas/videos/` e confirme o caminho absoluto no chat. Depois siga para o Passo 11 (entrega e próximo passo). Os Passos 7 a 10 (backgrounds, payload e polling da API) não se aplicam a este fluxo.

---

## PASSO 7. Gerar Backgrounds de Imagem (se houver)

Para cada cena que usa `background.type == "image"`:

**Opcao A. Usar criativo-estatico (recomendado):**
Acione a skill `criativo-estatico` em modo silencioso, passando:
- Produto ativo
- Briefing da cena ("cenario de [descricao], SEM pessoas, SEM texto, proporcao 9:16")
- Paleta da direcao visual do Passo 3

A skill gera a imagem. Salve em `meus-produtos/{ativo}/entregas/videos/backgrounds/video-{data}/cena-{n}.jpg`.

**Opcao B. Stock gratuito:**
Download direto de Unsplash ou Pexels via WebFetch. Salve no mesmo local.

**Upload para HeyGen:**

```bash
curl -X POST "https://upload.heygen.com/v1/asset" \
  -H "X-Api-Key: $(grep ^HEYGEN_API_KEY= .env | cut -d= -f2-)" \
  -H "Content-Type: image/jpeg" \
  --data-binary "@meus-produtos/{ativo}/entregas/videos/backgrounds/video-{data}/cena-1.jpg"
```

Guarde o `image_key` retornado por cena. Esse e o valor que vai em `image_asset_id` no payload final.

---

## PASSO 8. Confirmacao Final

Mostre o resumo:

```
Resumo do video:

- Tipo (Mandala): [tipo]
- Cenas: 4
- Avatar(es): [nome(s)]
- Duracao estimada: ~[X]s
- Backgrounds: [descricao das combinacoes]
- Formato: 1080x1920 (9:16, Reels/Stories)
- Custo estimado: ~US$ [valor]

1. Gerar video
2. Quero ajustar algo
```

---

## PASSO 9. Payload Multi-Cena (CORE TECNICO)

Este e o payload correto da API v2 da HeyGen. O array `video_inputs` tem um objeto por cena. O campo `background` fica DENTRO de cada cena.

```bash
curl -X POST "https://api.heygen.com/v2/video/generate" \
  -H "X-Api-Key: $(grep ^HEYGEN_API_KEY= .env | cut -d= -f2-)" \
  -H "Content-Type: application/json" \
  -d '{
    "video_inputs": [
      {
        "character": {
          "type": "avatar",
          "avatar_id": "AVATAR_ID_1",
          "avatar_style": "normal"
        },
        "voice": {
          "type": "text",
          "voice_id": "VOICE_ID_1",
          "input_text": "TEXTO DA CENA 1"
        },
        "background": {
          "type": "color",
          "value": "#1a1a1a"
        }
      },
      {
        "character": {
          "type": "avatar",
          "avatar_id": "AVATAR_ID_1",
          "avatar_style": "normal"
        },
        "voice": {
          "type": "text",
          "voice_id": "VOICE_ID_1",
          "input_text": "TEXTO DA CENA 2"
        },
        "background": {
          "type": "image",
          "image_asset_id": "IMAGE_KEY_UPLOADED"
        }
      },
      {
        "character": {
          "type": "avatar",
          "avatar_id": "AVATAR_ID_1",
          "avatar_style": "normal"
        },
        "voice": {
          "type": "text",
          "voice_id": "VOICE_ID_1",
          "input_text": "TEXTO DA CENA 3"
        },
        "background": {
          "type": "color",
          "value": "#f5b800"
        }
      },
      {
        "character": {
          "type": "avatar",
          "avatar_id": "AVATAR_ID_1",
          "avatar_style": "normal"
        },
        "voice": {
          "type": "text",
          "voice_id": "VOICE_ID_1",
          "input_text": "TEXTO DA CENA 4"
        },
        "background": {
          "type": "color",
          "value": "#2b6cb0"
        }
      }
    ],
    "dimension": {
      "width": 1080,
      "height": 1920
    }
  }'
```

**Pontos criticos:**

- `video_inputs` e um ARRAY. Cada item e uma cena.
- `background` fica DENTRO de cada cena, nao no topo. Isso permite variacao entre cenas.
- `background.type` aceita `color`, `image`, `video` (b-roll, so Team/Enterprise).
- Para cor: `{"type": "color", "value": "#HEX"}`.
- Para imagem: `{"type": "image", "image_asset_id": "KEY_DO_UPLOAD"}`.
- Se o plano for Creator e der 403 em background de imagem, cair para cor solida diferente e avisar o usuario.
- Para rotacionar avatares no mesmo video, basta trocar o `avatar_id` e `voice_id` em cenas especificas.

---

## PASSO 10. Polling e Download

Polling a cada 30 segundos:

```bash
curl -s "https://api.heygen.com/v1/video_status.get?video_id=VIDEO_ID" \
  -H "X-Api-Key: $(grep ^HEYGEN_API_KEY= .env | cut -d= -f2-)"
```

Estados:
- `pending` ou `processing`: "Video sendo gerado, 2 a 5 minutos, normal."
- `completed`: baixar do `video_url`
- `failed`: mostrar erro e sugerir reducao de cenas ou troca de background

Download:

```bash
curl -o "meus-produtos/{ativo}/entregas/videos/video-heygen-{data}.mp4" "VIDEO_URL"
```

Salvar tambem:

- `meus-produtos/{ativo}/entregas/videos/roteiro-heygen-{data}.md` (roteiro aprovado + quebra em cenas + payload usado)
- Atualizar `meus-produtos/{ativo}/entregas/videos/.avatares-usados.json` com o(s) avatar(es) usados

---

## PASSO 11. Entrega e Proximo Passo

```
Video gerado.

Arquivo: meus-produtos/{ativo}/entregas/videos/video-heygen-{data}.mp4
Roteiro + direcao: meus-produtos/{ativo}/entregas/videos/roteiro-heygen-{data}.md
Duracao: [X]s
Cenas: 4 (gancho / contexto / virada / cta)
Avatar(es): [nome(s)]

Quer criar variacoes?

1. Mesmo roteiro, avatar diferente (teste A/B)
2. Mesmo avatar, outro tipo da Mandala (nova direcao visual)
3. Versao mais curta (30s) para Stories
4. Nao, esse esta bom

PROXIMO PASSO SUGERIDO:
- /copy-anuncio para montar a campanha Meta Ads com esse video
- /video-editar se quiser cortar, legendar ou comprimir
```

---

## CHECKPOINTS OBRIGATORIOS

| Etapa | Aprovacao? |
|---|---|
| Setup API (passo 0) | So na primeira vez |
| Tipo da Mandala (passo 2) | Sim |
| Pesquisa visual (passo 3) | Nao, so mostra resumo |
| Roteiro (passo 4) | Sim |
| Quebra em cenas (passo 5) | Sim, e o checkpoint mais importante |
| Avatar(es) (passo 6) | Sim |
| Confirmacao final (passo 8) | Sim |
| Gerar video (passo 9) | Consentimento implicito no passo 8 |

Nunca pule um checkpoint.

---

## DICAS DE ECONOMIA

- Videos de 30 a 45 segundos quebrados em 4 cenas sao o ponto ideal de custo/impacto.
- Backgrounds de cor solida nao consomem upload nem minutos extras. Use eles como default.
- Imagens de background custam so o tempo de geracao da `criativo-estatico`, nao somam no HeyGen.
- Um video de 35s custa ~US$ 0,30 na HeyGen. Rodar 5 variacoes por campanha sai ~US$ 1,50.
- O plano Creator (US$ 24/mes) inclui 15 minutos = ~25 videos de 35s.
- Para A/B, reaproveite o mesmo roteiro trocando so avatar ou so paleta. Evita reescrever texto.
