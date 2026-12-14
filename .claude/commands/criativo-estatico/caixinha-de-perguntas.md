# Caixinha de Perguntas. Sub-skill do `/criativo-estatico`

Sub-skill chamada pelo orquestrador `/criativo-estatico` quando o aluno escolhe a opção 2 (Caixinha de Perguntas). Simula a caixinha nativa do Instagram (balão de pergunta + resposta solta sobre uma foto do nicho). Gera 15 ideias de pergunta + resposta hack, o aluno escolhe uma, e a sub-skill entrega título, legenda e dois prompts prontos pra colar no ChatGPT (Feed e Stories).

**Por que esse formato funciona:**
O criativo parece conteúdo orgânico, não anúncio. A caixinha cinza é um padrão visual nativo que o usuário do Instagram já confia. A resposta hack (contra-intuitiva) gera curiosidade antes de o leitor identificar que é venda.

## O Que Fazer

### 0. Contexto

O orquestrador `/criativo-estatico` já carregou o contexto enriquecido (resumo-produto.md, tipo.md, preco.md, e inferências a partir do slug do produto).

Se a sub-skill foi chamada direto, carregue esses arquivos agora seguindo o Passo 0 do orquestrador.

Extraia (combinando dado real + inferência):

- **Produto**: nome do produto (do `resumo-produto.md` ou inferido do slug, ex: `automacoes-inteligentes` vira "Automações Inteligentes").
- **Nicho**: do `resumo-produto.md` (seção "Produto") ou inferido do nome + tipo + preço (ex: "automação com IA pra pequenos negócios").
- **Público**: do `resumo-produto.md` (seção "Público") ou inferido do nicho.

### 1. Apresentar resumo do contexto e confirmar

SEMPRE mostre o resumo, mesmo se algum campo veio de inferência. Marque o que é real e o que foi inferido:

```
Vou usar estes dados do seu produto ativo ({slug}):

Produto: [nome do produto]
Nicho: [nicho]
Público: [resumo do público]

(Marque "✓ do perfil" pros campos extraídos diretamente do resumo-produto.md.
Marque "○ inferido" pros campos que foram um chute a partir do slug, tipo ou preço.)

Está tudo certo?

1. Sim, está certo, pode seguir
2. Quero ajustar algum campo
```

**Se escolher 1**, pular pra etapa 1b (Origem das perguntas).

**Se escolher 2**, perguntar qual campo ajustar e refazer só a parte indicada.

**Pergunta de ajuste (caso aluno escolha 2)**, com exemplos do nicho do produto ativo:

```
Qual é o seu produto e nicho?
(ex: [3 exemplos do mesmo universo do produto ativo])
```

**IMPORTANTE: os exemplos NUNCA podem ser genéricos.** Antes de fazer a pergunta, construa 3 exemplos do mesmo universo do produto ativo:

- Se o produto for de automação/IA: "Mentoria de Automações com IA pra criadores de conteúdo", "Curso de Agentes GPT pra atendimento", "Treinamento de N8N pra agências"
- Se for de tarot: "Curso de Tarot online pra iniciantes", "Mentoria de Leitura de Cartas pra terapeutas", "Ebook de Tarô pra autoconhecimento"
- Se for de tráfego: "Mentoria de Tráfego Pago pra criadores", "Curso de Anúncios no Meta pra agências", "Consultoria de Performance pra ecommerce"
- Se for de cafeteria: "Consultoria de Cardápio pra donos de cafeteria", "Treinamento de Barista pra equipes", "Curso de Como Abrir uma Cafeteria"
- Se for de alimentação saudável / meal prep / nutrição: "Curso de Marmita Fitness pra quem não tem tempo de cozinhar", "Ebook de Receitas de Meal Prep pra semana toda", "Mentoria de Reeducação Alimentar pra iniciantes"
- Último recurso (se realmente não der pra inferir nicho): "Mentoria de tráfego pago pra criadores de conteúdo", "Curso de tarot online pra iniciantes", "Consultoria de cardápio pra donos de cafeteria"

Se o aluno não especificou público, assumir um plausível com base no produto/nicho e avisar antes de gerar as perguntas:

```
Você não especificou o público, então vou assumir: [público assumido]. Se quiser trocar, é só me dizer.
```

### 1b. Origem das perguntas

Pergunta que o público já fez rende mais que pergunta inventada: ela vem com as palavras de quem compra e prova que a dúvida existe. Por isso, antes de gerar, pergunte:

```
De onde vêm as perguntas da caixinha?

1. Gerar 15 ideias do zero
2. Usar perguntas reais que eu já recebi
   (comentários, direct, caixinha dos stories, lives, área de membros)

Digite o número:
```

**Se escolher 1**, seguir para a etapa 2 (Geração das 15 perguntas).

**Se escolher 2**, peça:

```
Cole as perguntas que você recebeu, uma por linha.
Se você já respondeu alguma, cole a sua resposta logo abaixo dela.
(ex: "Dá pra começar a confeitaria com forno elétrico pequeno?"
     Resposta: "Dá, desde que você asse uma forma por vez.")
```

Com as perguntas coladas, siga a etapa 2R. Se vierem menos de 5 perguntas, avise que dá para completar a lista com ideias geradas e pergunte se o aluno quer completar ou seguir só com as reais.

### 2R. Perguntas reais + respostas

Anuncie:

```
🔍 Próximo passo: organizar as suas perguntas reais e preparar as respostas hack. Tempo estimado: cerca de 60 segundos.
```

Regras desta etapa:

- **Mantenha as palavras de quem perguntou.** Corrija só ortografia e acentuação e corte o que for saudação ou repetição. Não reescreva a dúvida com palavras do aluno ou suas.
- **Tire nome, @ e qualquer dado de quem perguntou.** A arte mostra só a pergunta.
- **Nicho:** se a pergunta só faz sentido dentro da conversa original, acrescente o mínimo de contexto do nicho para ela se sustentar sozinha na arte. Se já se sustenta, deixe como está.
- **Resposta:** se o aluno já respondeu, use a resposta dele, encurtada para 1 a 2 linhas, sem mudar o conteúdo. Se não respondeu, escreva a resposta hack seguindo as regras da etapa 2 (contra-intuitiva, curta, nunca diquinha boba) e marque com `(resposta sugerida)` para o aluno conferir antes de usar.
- **Nunca invente pergunta como se fosse real.** Se o aluno pediu para completar a lista, as perguntas geradas vêm marcadas com `(ideia gerada)`.
- **Classifique** cada pergunta numa das 3 categorias da etapa 2 (Oportunidade, Aprofundamento, Quebra de Objeção). Não precisa ter 5 em cada: a quantidade segue o que o público perguntou.
- **Mais de 15 perguntas:** mostre as 15 que rendem melhor criativo (dúvida mais comum, mais específica do nicho, resposta mais surpreendente) e guarde as outras para o banco do arquivo salvo.
- **Pergunta repetida** por várias pessoas é sinal forte: junte numa só e marque `(perguntada várias vezes)`.

Apresente no mesmo formato da etapa 2, numerado, separado pelas categorias, com as marcas acima ao lado de cada item, e termine com:

```
Qual número você quer transformar em criativo?
```

Depois siga direto para a etapa 3.

### 2. Geração das 15 perguntas + respostas

Anuncie:

```
🔍 Próximo passo: gerar 15 ideias de pergunta + resposta hack do seu nicho. Tempo estimado: cerca de 60 segundos.
```

Gerar 15 perguntas em 3 categorias de 5 cada:

#### 🎯 Oportunidade (5 perguntas)

Pra quem ainda nem está pensando no produto. Atrai pela dor maior do negócio ou da vida (faturamento, ticket médio, resultado, transformação grande).

Exemplos do tom esperado:
- "Como dobrar o faturamento da cafeteria sem aumentar o movimento?"
- "Como conseguir 5 clientes novos por semana sem postar todo dia?"
- "Como vender curso de tarot sem parecer charlatão?"

#### 🍳 Aprofundamento (5 perguntas)

Pra quem já conhece o assunto mas tem dúvida prática. Como executar, qual material, qual horário, como precificar, qual ferramenta usar.

Exemplos do tom esperado:
- "Quantas cartas a leitura de tarot precisa ter no Instagram?"
- "Qual é o melhor horário pra postar carrossel pra donas de pet shop?"
- "Como cobrar uma consultoria de cardápio sem assustar o cliente?"

#### 🚫 Quebra de Objeção (5 perguntas)

Pra quem já considerou mas travou. São objeções reais. A pergunta pode vir como frase entre aspas (a objeção dita pelo próprio público).

Exemplos do tom esperado:
- "Cliente de cafeteria não paga caro." Será mesmo?
- "Não tenho tempo pra postar todo dia, então vai dar certo?"
- "Já tentei tráfego pago e queimei dinheiro, vale tentar de novo?"
- "Meu nicho é diferente, esse método não funciona pra mim, vai?"

#### Regras das perguntas e respostas


- **Nicho explícito em cada pergunta.** Não pode ser genérica. Sempre falar "cafeteria", "tarólogo", "consultoria de cardápio", "carrossel pra pet shop", etc.
- **Perguntas curtas e específicas.** Nada de pergunta longa ou abstrata.
- **Respostas contra-intuitivas.** Hack real, coisa que normalmente a pessoa não sabe. Nunca diquinha boba do tipo "poste todo dia" ou "use hashtag".
- **Respostas curtas.** 1 a 2 linhas no máximo. Direto ao ponto.
- **Em Quebra de Objeção**, formato pode ser: aspas com a objeção + frase curta de provocação ("Será mesmo?", "Tem certeza?", "Quanto seu concorrente cobra?").

#### Apresentação

Mostre todas as 15 numeradas de 1 a 15, separadas pelas 3 categorias:

```
Aqui estão 15 ideias de pergunta + resposta hack pro seu nicho.

🎯 OPORTUNIDADE

1. P: [pergunta 1]
   R: [resposta hack 1]

2. P: [pergunta 2]
   R: [resposta hack 2]

3. P: [pergunta 3]
   R: [resposta hack 3]

4. P: [pergunta 4]
   R: [resposta hack 4]

5. P: [pergunta 5]
   R: [resposta hack 5]

🍳 APROFUNDAMENTO

6. P: [pergunta 6]
   R: [resposta hack 6]

7. P: [pergunta 7]
   R: [resposta hack 7]

8. P: [pergunta 8]
   R: [resposta hack 8]

9. P: [pergunta 9]
   R: [resposta hack 9]

10. P: [pergunta 10]
    R: [resposta hack 10]

🚫 QUEBRA DE OBJEÇÃO

11. P: [pergunta 11 ou objeção entre aspas]
    R: [resposta hack 11]

12. P: [pergunta 12]
    R: [resposta hack 12]

13. P: [pergunta 13]
    R: [resposta hack 13]

14. P: [pergunta 14]
    R: [resposta hack 14]

15. P: [pergunta 15]
    R: [resposta hack 15]

---
Qual número você quer transformar em criativo?
```

Se o número for inválido, peça de novo de forma curta, sem repetir a lista inteira.

### 3. Escolha e geração do criativo

Após o aluno escolher um número de 1 a 15, anuncie:

```
🔍 Próximo passo: gerar título, legenda e prompts pro ChatGPT. Tempo estimado: cerca de 30 segundos.
```

Gere quatro coisas a partir da pergunta + resposta escolhida:

#### A) Título do anúncio

Direto, conectado à pergunta escolhida. Light Copy aplicada.

Regras obrigatórias:
- Sem travessão (—)
- Sem exclamação (!)
- Sem pergunta no título (a pergunta vai estar na arte, o título tem outro papel)
- Sem promessa vaga
- Sem "não é X. É Y."
- Produto não aparece no lead
- Linguagem que a pessoa usaria com uma amiga

#### B) Legenda pro Instagram

2 a 3 linhas. Gera curiosidade sem entregar a resposta toda. Termina com a chamada do CTA escolhido, padrão **"Saiba mais"**. Light Copy aplicada.

#### C) Prompt pro ChatGPT (formato Feed)

Substitua todos os placeholders pelos dados reais. **O texto final ao usuário não pode ter colchetes.**

Os placeholders são:
- `[público específico]`: tag de público (ex: "donos de cafeteria", "tarólogas", "criadores de conteúdo"). Sempre específica, nunca genérica como "empreendedores".
- `[pergunta escolhida]`: a pergunta exata do número escolhido (mantendo formato, se for objeção entre aspas mantém aspas).
- `[resposta hack]`: a resposta exata do número escolhido.
- `[descrição da imagem do nicho]`: 4 a 6 referências visuais concretas do universo do nicho (ex: "cartas de tarot espalhadas, mesa mística, velas, cristais, panos rendados"; "toast bonito, mesa de café da manhã, cafeteria aconchegante, xícara de cerâmica, croissant"; "notebook aberto, gráfico de tráfego na tela, café ao lado, mesa de home office organizada").

````
Cria pra mim uma arte de um anúncio no formato de caixinha de perguntas do Instagram. Tem que parecer nativo, igualzinho à caixinha que aparece nos Stories.

No topo da arte, coloca uma tag pequena e discreta indicando o público: "Pra [público específico]". Pode ser tipo um selo, etiqueta ou pílula com design bonito.

Logo abaixo, a caixinha de pergunta nativa do Instagram (balão cinza claro), com a pergunta: "[pergunta escolhida]"

A resposta vem solta sobre a imagem, sem caixa de fundo, sem balão, só o texto sobre a foto: "[resposta hack]"

Embaixo da resposta, um botão pequeno e discreto, com design elegante, escrito "Clica aqui pra aprender". Não pode ser grande nem chamativo demais, esse botão tem que ser sutil.

A imagem de fundo tem que ser nítida, bem visível, com tema do nicho ([descrição da imagem do nicho]). Sem desfoque pesado.

Fonte grande, legível em tela de celular. Nada de fonte pequena.

IMPORTANT: exact 4:5 Instagram feed aspect ratio. Do NOT create 9:16 story composition. Composition must be optimized for feed posts and carousels. Shorter vertical framing. Exact size reference: 1080x1350. SAFE ZONE: keep the bottom 12% of the image free of essential text and CTA, the Meta Ads feed overlay covers this area with the advertiser name and the "Saiba mais" button. LEGIBILITY: use as little text as possible on the art. All text must be large, bold, high contrast and easily readable on a small phone screen at arm's length. Never use small fonts, never shrink the font to fit more content, cut content instead.
````

#### D) Prompt pro ChatGPT (formato Stories)

Esse é fixo. Não precisa preencher placeholders.

````
Agora cria a exata mesma arte, mesmas cores, mesmo texto, mesmo visual, mesmos elementos, só diagramada pro formato Stories.

IMPORTANT: exact 9:16 full-screen vertical composition for Instagram Reels and Stories. Must occupy entire smartphone screen vertically. Exact size reference: 1080x1920. SAFE ZONE: the background art fills the entire canvas. LAYOUT: left-align all the text. The text block starts close to the left edge, with a small margin, and every line is short: break the headline into short lines so that no line goes past three quarters of the width. The right quarter of the canvas shows only the background scene, with no letters, logo, button or arrow, because the Instagram action icons cover that side. The top eighth and the bottom seventh of the height also show only the background, because the profile bar and the Meta Ads overlay cover them. If the art has a call to action, place it right below the headline, also left-aligned, never at the bottom. Do not draw any button at the bottom: Instagram places its own button there. Never let text touch the edges.
````

#### E) Prompt de Animação pro Freepik (Magnific)

Texto pronto pra colar na ferramenta de imagem-pra-vídeo do Freepik (Magnific). Serve tanto pro Feed quanto pro Stories.

````
Anima essa imagem com um movimento sutil e orgânico estilo conteúdo nativo do Instagram. APENAS a foto de fundo se mexe. A caixinha de pergunta, a resposta sobre a foto e o botão de CTA ficam 100% ESTÁTICOS, não se movem em nenhum momento.

MOVIMENTO DA CENA:
Foto de fundo com leve movimento natural do nicho (vapor subindo do café, mão ajustando um objeto, página virando, luz oscilando levemente, qualquer micro-movimento real do contexto do nicho). Sem zoom agressivo, sem panning largo. Loop suave de 3-5 segundos. Tem que parecer Story orgânico capturado na hora, não vídeo produzido.

REGRA CRÍTICA: a caixinha cinza da pergunta (formato nativo do Instagram), o texto da resposta hack sobre a foto e o botão "Clica aqui pra aprender" são ESTÁTICOS. Não balançam, não aparecem com animação, não se movem. Ficam fixos o tempo todo. Só o fundo é que tem micro-movimento.

NÃO INVENTA: não adiciona nenhum elemento que não existe na imagem original. Nada de objeto novo, pessoa nova, texto novo, logo, partícula ou efeito que não estava lá. Anima somente o que já existe.

SE HOUVER PESSOA NA IMAGEM: sem falas, sem diálogo, sem movimento labial. A pessoa não conversa com a câmera. Apenas o movimento descrito acima.

MÚSICA DE FUNDO SUGERIDA: trilha lo-fi calma, instrumental, sem letra, no padrão de áudio nativo de Reels que não distrai. Algo que combine com Story de criador, não com anúncio. Beat suave e contínuo.
````

### 4. Auto-revisão obrigatória

Antes de mostrar ao aluno: aplicar a rotina de auto-revisão de copy do CLAUDE.md (carregar Manual da Copy + acionar a skill `revisora`) no título e na legenda. Corrigir direto. Nunca mostrar versão bruta.

A pergunta + resposta NÃO precisam de revisão da revisora (são conteúdo do nicho com tom específico), mas devem respeitar Light Copy nas regras do Passo 2.

### 5. Apresentação e aprovação

```
Pronto. Aqui está o seu criativo Caixinha de Perguntas:

📌 PERGUNTA + RESPOSTA ESCOLHIDA (nº {numero_pergunta})
P: [pergunta]
R: [resposta hack]

📌 TÍTULO DO ANÚNCIO
[título gerado]

📝 LEGENDA PRO INSTAGRAM
[legenda gerada terminando na chamada do CTA escolhido]

🎨 PROMPT PRO CHATGPT, FORMATO FEED
[prompt Feed preenchido, dentro de bloco de código]

🎬 PROMPT DE ANIMAÇÃO PRO FREEPIK (MAGNIFIC)
[prompt de animação, dentro de bloco de código]

📱 PROMPT PRO CHATGPT, FORMATO STORIES
[prompt Stories, dentro de bloco de código]

---
1. Aprovar e salvar
2. Quero ajustar algo
3. Voltar e escolher outra pergunta da lista
```

Se escolher 2, perguntar o que ajustar (título, legenda, descrição visual do nicho ou tag de público) e refazer apenas a parte indicada.

Se escolher 3, apresentar a lista de perguntas novamente e perguntar o novo número.

### 6. Gerar e salvar

Após a aprovação, pergunte como o aluno quer gerar a imagem:

```
Como você quer gerar a imagem?

1. Colar no ChatGPT ou Gemini (grátis)
   Eu te entrego os prompts prontos. Você cola, gera as artes e salva.

2. Gerar agora pelo OpenRouter (tem custo)
   Eu mando o prompt direto pro modelo de imagem e já salvo o PNG na sua
   pasta. Custa centavos por imagem.

Digite o número:
```

Em qualquer um dos modos, salve o arquivo `.md` do criativo. Descubra o próximo número sequencial verificando arquivos existentes em `meus-produtos/{ativo}/entregas/criativos/` (procurar `criativo-caixinha-*.md` e pegar o maior número + 1; se nenhum existir, começar em 1).

Salve em:
`meus-produtos/{ativo}/entregas/criativos/criativo-caixinha-{numero}.md`

Conteúdo do arquivo:

```markdown
# Caixinha de Perguntas nº {numero}

**Data:** {data atual no formato YYYY-MM-DD}
**Produto:** [nome do produto]
**Nicho:** [nicho]
**Público:** [público]
**Origem das perguntas:** [ideias geradas | perguntas reais do público | perguntas reais + ideias geradas]

## Pergunta + Resposta escolhida (nº {numero_pergunta} da lista)

**P:** [pergunta escolhida]
**R:** [resposta hack]

## Título do anúncio

[título]

## Legenda pro Instagram

[legenda terminando na chamada do CTA escolhido]

## Prompt pro ChatGPT. Formato Feed (1080x1350, 4:5)

\`\`\`
[prompt Feed preenchido]
\`\`\`

## Prompt de Animação pro Freepik (Magnific) (serve pro Feed e pro Stories)

\`\`\`
[prompt de animação preenchido]
\`\`\`

## Prompt pro ChatGPT. Formato Stories (1080x1920, 9:16)

\`\`\`
[prompt Stories]
\`\`\`

## Como usar

1. Abra o ChatGPT (com geração de imagem habilitada).
2. Cole o **Prompt Feed** e espere a arte ser gerada.
3. Quando estiver pronto, mande "ok" no chat.
4. Cole o **Prompt Stories** pra gerar a versão vertical da mesma arte.
5. Pra animar, abra o Freepik (Magnific) (ferramenta de imagem-pra-vídeo), suba a imagem gerada e cole o **Prompt de Animação**. O mesmo prompt serve pro Feed e pro Stories. No modo vídeo do Magnific, defina a MESMA imagem como quadro inicial e quadro final, isso fecha o loop sem salto. Modelo recomendado: Google Veo Lite (melhor custo-benefício).

## Banco completo (todas as perguntas desta sessão)

Liste aqui todas as perguntas + respostas hack desta sessão, numeradas, separadas pelas 3 categorias (Oportunidade, Aprofundamento, Quebra de Objeção), com as marcas da etapa 2R quando houver (`(resposta sugerida)`, `(ideia gerada)`, `(perguntada várias vezes)`). No caminho das perguntas reais, inclua também as que passaram de 15 e não foram mostradas.
```

### 6b. Modo API (só se o aluno escolheu a opção 2)

Depois de salvar o `.md`, gere apenas a imagem do Feed pela API. A versão Stories sai depois, como opção no menu do Passo 7, reaproveitando a imagem do Feed como referência visual.

1. Leia `OPENROUTER_API_KEY` no `.env`. Se faltar, ofereça configurar com o `/configurar-imagens` ou voltar pro modo ChatGPT.

2. Pergunte o modelo:

```
Qual modelo de imagem?

1. GPT Image 2 (recomendado)
   Cerca de US$ 0,05 por imagem.
2. Gemini Nano Banana 2
   Cerca de US$ 0,07 por imagem.

Digite o número:
```

Opção 1 vira `openai/gpt-5.4-image-2`, opção 2 vira `google/gemini-3.1-flash-image-preview`. Guarde o modelo escolhido, ele vai ser reaproveitado se o aluno pedir Stories no Passo 7.

3. Grave o Prompt Feed num arquivo `.txt` na pasta de criativos. Conteúdo é o Prompt Feed apresentado ao aluno, sem alterações.

4. Anuncie e rode o script no formato Feed (4:5):

```
🔍 Próximo passo: gerar a imagem do Feed via API. Tempo estimado: 2 a 3 minutos.
```

Use o comando Python correto da sessão (`python3` ou `py -3`), conforme a seção Execução de Scripts Python do CLAUDE.md.

```bash
py -3 scripts/gerar-criativo-estatico.py --prompt-file "meus-produtos/{ativo}/entregas/criativos/prompt-caixinha-{numero}-feed.txt" --model "{modelo}" --aspect "4:5" --out "meus-produtos/{ativo}/entregas/criativos/criativo-caixinha-{numero}-feed.png"
```

5. Se o script falhar (erro de chave, rede ou modelo), avise o aluno em linguagem simples e ofereça o modo ChatGPT mostrando os prompts.

6. NÃO gere Stories automaticamente. A opção aparece como primeira no menu do Passo 7 e usa a imagem do Feed como referência (image-to-image), economizando chamada quando o aluno só quer Feed.

### 7. Confirmação final e próximo passo

Apresente o resultado conforme o modo escolhido. Sempre mostrar o caminho absoluto (regra 4a do CLAUDE.md).

**No modo ChatGPT:**

```
✅ Concluído: criativo Caixinha de Perguntas salvo.

Caminho: {caminho-raiz-projeto}\meus-produtos\{ativo}\entregas\criativos\criativo-caixinha-{numero}.md

Como usar:
1. Abra o ChatGPT ou o Gemini (com geração de imagem habilitada).
2. Cole o Prompt Feed do arquivo salvo.
3. Quando a arte de Feed estiver pronta, mande "ok".
4. Cole o Prompt Stories pra gerar a versão vertical da mesma arte.
```

Depois ofereça o menu padrão (3 opções):

```
Quer fazer mais alguma coisa?
1. Gerar outra Caixinha de Perguntas com outra pergunta da lista
2. Trocar o nicho ou público e gerar 15 ideias novas
3. Voltar e escolher outro formato
```

**No modo API:**

```
✅ Concluído: criativo Caixinha de Perguntas gerado e salvo.

Imagem do Feed: {caminho-raiz-projeto}\meus-produtos\{ativo}\entregas\criativos\criativo-caixinha-{numero}-feed.png
Briefing: {caminho-raiz-projeto}\meus-produtos\{ativo}\entregas\criativos\criativo-caixinha-{numero}.md
```

Depois ofereça o menu com "Gerar para o formato de Stories" como nova primeira opção:

```
Quer fazer mais alguma coisa?
1. Gerar para o formato de Stories (a partir da imagem do Feed)
2. Gerar outra Caixinha de Perguntas com outra pergunta da lista
3. Trocar o nicho ou público e gerar 15 ideias novas
4. Voltar e escolher outro formato
```

#### Sub-fluxo "Gerar para o formato de Stories" (opção 1 do menu acima)

Quando o aluno escolher 1, execute:

a) Grave num arquivo `.txt` na pasta de criativos o prompt curto de recomposição abaixo (sem placeholders), com o nome `prompt-caixinha-{numero}-stories.txt`:

```
Recompose this exact same creative for a vertical 9:16 Instagram Stories and Reels canvas (1080x1920). Keep the same scene, same person, same colors, same text content, same on-image text boxes, same CTA, same elements, same design language. Only recompose the framing to fill the entire vertical screen. Do not redesign, do not change typography, do not change wording. Only adapt the proportion from 4:5 to 9:16. SAFE ZONE: the bottom seventh of the height shows only the background, because the Meta Ads overlay and the native button cover it. On a 9:16 Stories or Reels canvas, also: left-align all the text, with a small left margin, and break lines short so that no line goes past three quarters of the width; the right quarter of the canvas and the top eighth of the height show only the background, because the Instagram action icons and the profile bar cover them. Reposition text and CTA to respect these margins, without changing wording.
```

b) Anuncie:

```
🔍 Próximo passo: gerar a versão Stories a partir da imagem do Feed. Tempo estimado: 2 a 3 minutos.
```

c) Rode o script reaproveitando o modelo escolhido no Passo 6b, passando a imagem do Feed como referência visual (image-to-image):

```bash
py -3 scripts/gerar-criativo-estatico.py --prompt-file "meus-produtos/{ativo}/entregas/criativos/prompt-caixinha-{numero}-stories.txt" --model "{modelo}" --aspect "9:16" --reference-image "meus-produtos/{ativo}/entregas/criativos/criativo-caixinha-{numero}-feed.png" --out "meus-produtos/{ativo}/entregas/criativos/criativo-caixinha-{numero}-stories.png"
```

d) Confirme:

```
✅ Concluído: versão Stories gerada e salva.

Imagem do Stories: {caminho-raiz-projeto}\meus-produtos\{ativo}\entregas\criativos\criativo-caixinha-{numero}-stories.png
```

e) Reapresente o mesmo menu de 4 opções.

#### Sub-fluxo "Animar em loop" (vídeo a partir da imagem gerada)

Sempre que uma imagem do criativo estiver pronta (Feed ou Stories), inclua a opção **"Animar em loop (vídeo)"** no menu final, logo depois das opções de geração de imagem.

Quando o aluno escolher animar, pergunte o caminho:

```
Como você quer animar?

1. Colar o prompt numa ferramenta externa (Freepik/Magnific)
2. Higgsfield direto por aqui (conector do Claude)
3. Automático via Replicate (API)

Digite o número:
```

Antes de mostrar o menu, verifique a disponibilidade e marque na própria linha:

- **Linha 2 (Higgsfield):** disponível se existir alguma ferramenta MCP com "higgsfield" no nome nesta sessão. Se não existir, escreva a linha como "2. Higgsfield direto por aqui (não conectado, eu te ajudo a conectar)". Se o aluno escolher assim mesmo, acione a skill `configurar-higgsfield` e retome este sub-fluxo depois.
- **Linha 3 (Replicate):** disponível se `REPLICATE_API_TOKEN` existir no `.env` da raiz. Se não existir, escreva a linha como "3. Automático via Replicate (precisa de chave, eu te ajudo a criar)". Se o aluno escolher assim mesmo, acione a skill `configurar-replicate` e retome este sub-fluxo depois.

**Opção 1. Colar o prompt numa ferramenta externa:** entregue o Prompt de Animação do formato. Se este formato não tiver seção própria de Prompt de Animação, use o prompt padrão abaixo. Instrua: "Abra o Freepik (Magnific) no modo vídeo, suba a imagem gerada e defina a MESMA imagem como quadro inicial e quadro final, isso fecha o loop sem salto. Cole o prompt e gere. Modelo recomendado: Google Veo Lite, melhor custo-benefício." Se o aluno for usar outro modelo de vídeo, adapte o prompt às características dele antes de entregar (instruções mais restritivas ou prompt negativo, quando o modelo aceitar).

**Opção 2. Higgsfield pelo conector:** use as ferramentas MCP do Higgsfield para gerar o vídeo image-to-video: envie a imagem gerada e o prompt de animação (o do formato, ou o padrão abaixo), pedindo loop com a mesma imagem como quadro inicial e quadro final quando a ferramenta aceitar. Salve o vídeo na pasta de criativos com o sufixo `-loop.mp4`, no mesmo padrão da Opção 3. Requer assinatura ativa do Higgsfield.

**Opção 3. Automático via Replicate (API):** execute:

a) Grave o prompt de animação num arquivo `.txt` na pasta de criativos, com o nome `prompt-caixinha-{numero}-loop.txt`. Use o Prompt de Animação do formato; se não houver, use o prompt padrão abaixo.

b) Anuncie:

```
🔍 Próximo passo: animar a imagem em loop via API. Tempo estimado: 3 a 5 minutos.
```

c) Rode o script. Ele fecha o loop sozinho, mandando a mesma imagem como quadro inicial e quadro final:

```bash
py -3 scripts/animar-criativo.py --image "meus-produtos/{ativo}/entregas/criativos/criativo-caixinha-{numero}-feed.png" --prompt-file "meus-produtos/{ativo}/entregas/criativos/prompt-caixinha-{numero}-loop.txt" --out "meus-produtos/{ativo}/entregas/criativos/criativo-caixinha-{numero}-loop.mp4"
```

Para animar a versão Stories, troque `-feed.png` por `-stories.png` no `--image` e o sufixo do `--out` para `-stories-loop.mp4`.

d) Confirme:

```
✅ Concluído: vídeo em loop gerado e salvo.

Vídeo: {caminho-raiz-projeto}\meus-produtos\{ativo}\entregas\criativos\criativo-caixinha-{numero}-loop.mp4
```

**Prompt padrão de animação em loop** (só quando o formato não tem Prompt de Animação próprio):

```
Anima essa imagem em loop com um movimento sutil e elegante. APENAS o fundo e os elementos visuais se mexem. Os textos ficam 100% ESTÁTICOS, não se movem em nenhum momento.

MOVIMENTO DA CENA: micro-movimento de respiração na imagem (leve zoom in/out de 1-2% no eixo central), com leve parallax horizontal se houver fundo. Sem cortes, sem panning agressivo. Loop suave de 3 a 5 segundos: o último frame emenda no primeiro sem salto perceptível.

REGRA CRÍTICA: todo texto na imagem (título, legenda, CTA) é ESTÁTICO. Não balança, não aparece com animação, não se move. Só os elementos visuais por trás é que respiram.

NÃO INVENTA: não adiciona nenhum elemento que não existe na imagem original. Nada de objeto novo, pessoa nova, texto novo, logo, partícula ou efeito que não estava lá. Anima somente o que já existe.

SE HOUVER PESSOA NA IMAGEM: sem falas, sem diálogo, sem movimento labial. A pessoa não conversa com a câmera. Apenas o movimento descrito acima.
```

Nem todo criativo vale animar: quanto mais texto na arte, maior a chance de o modelo remover, alterar ou inventar texto no vídeo. Em formato de texto pesado, avise o aluno desse risco antes de gerar. Se o vídeo vier com texto distorcido ou tremido, gere de novo uma vez. Se persistir, avise que essa imagem não anima bem e sugira manter a versão estática.

## Regras

- **CTA:** o padrão é "Saiba mais", que é o botão nativo do Meta Ads. Se o aluno indicou outro em qualquer momento, usar esse. Nunca inventar CTA. Nunca usar "Link na bio" nem "Clique no link da bio", porque em anúncio pago o clique acontece no botão nativo, não na bio.
- **Perguntar o CTA antes de gerar:** se o aluno ainda não indicou a chamada, pergunte antes de montar a legenda e os prompts:

  ```
  Qual chamada você quer no criativo?

  1. Saiba mais (padrão do Meta Ads)
  2. Cadastre-se
  3. Comprar agora
  4. Outra (me diga qual)

  Digite o número:
  ```

  Se o aluno já indicou o CTA antes, não repita a pergunta, apenas confirme em uma linha.
- **Zona segura no formato Stories/Reels:** o rodapé 14% fica vazio, é onde o Meta Ads sobrepõe o nome do anunciante e o botão "Saiba mais". O topo 12% e a lateral direita 15% ficam livres de texto crítico, cobertos pela barra de perfil e pela coluna de ícones. Texto nunca encosta na borda. Para garantir a lateral direita, o prompt de Stories pede o texto alinhado à esquerda, em linhas curtas, com o quarto direito da tela livre: sem essa instrução, o modelo de imagem centraliza o texto e o fim das linhas cai embaixo dos ícones.
- **Texto legível na arte:** pouco texto e fonte grande. Todo texto da arte precisa ser lido com facilidade na tela de um celular, a um braço de distância. Se o conteúdo não couber com fonte grande, corte conteúdo, nunca diminua a fonte. Título e CTA sempre em alto contraste com o fundo.

- Light Copy obrigatória no título e na legenda. Sem travessão, sem exclamação, sem pergunta no título, sem promessa vaga, sem "não é X. É Y.".
- Produto NÃO aparece no lead do título nem da legenda.
- A pergunta + resposta seguem regras próprias (nicho explícito, contra-intuitiva, curta) e NÃO passam pela revisora, mas devem respeitar Light Copy.
- Auto-revisão obrigatória de copy (Manual da Copy + revisora) antes de apresentar o título e a legenda.
- Substituir TODOS os placeholders dos prompts pro ChatGPT. O texto final no chat e no arquivo salvo NÃO pode ter colchetes.
- Texto pro ChatGPT em linguagem coloquial brasileira, como se estivesse pedindo pra um designer do lado.
- Tag de público no topo da arte sempre específica: "Pra donos de cafeteria", "Pra tarólogas", "Pra criadores de conteúdo". Nunca genérica tipo "Pra empreendedores".
- Descrição da imagem do nicho dá referências visuais concretas (4 a 6 elementos), sem desfoque pesado, fundo nítido.
- Botão "Clica aqui pra aprender" é pequeno e discreto. Nunca grande ou chamativo.
- Aprovação obrigatória antes de salvar (regra 5 do CLAUDE.md). Pular só se o aluno pediu explicitamente "ir direto à versão final" na mesma sessão.
- Perguntas reais (etapa 2R) mantêm as palavras de quem perguntou, saem sem nome nem @, e nenhuma pergunta gerada é apresentada como real. Resposta que o aluno não deu vem marcada como sugerida.
- Se o aluno não especificou público, assumir um plausível com base no produto e avisar antes de gerar as 15 perguntas. Não travar o fluxo.
- Acentuação correta em todo o texto gerado: não, são, você, está, três, público, próximo, último, vídeo, página, específico, lógico, estratégia, técnica.
- Número do criativo é sequencial dentro da pasta do produto. Verificar arquivos existentes antes de numerar.
- Após salvar, sempre exibir caminho absoluto no chat (regra 4a do CLAUDE.md).
