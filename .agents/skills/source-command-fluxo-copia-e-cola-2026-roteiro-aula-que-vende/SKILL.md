---
name: "source-command-fluxo-copia-e-cola-2026-roteiro-aula-que-vende"
description: "Aula que Vende no lugar da VSL. Roteiro da aula de 20 a 90 minutos com convite único no fim, página com a oferta fechada até o convite e funil."
---

# source-command-fluxo-copia-e-cola-2026-roteiro-aula-que-vende

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:roteiro-aula-que-vende` do workshop (ou `fluxo-copia-e-cola-2026:roteiro-aula-que-vende`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/roteiro-aula-que-vende.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Aula que Vende

No lugar da VSL, uma aula de verdade, de 20 a 90 minutos, que resolve uma dor que o público já conhece. O produto aparece só em citações rápidas, e o convite acontece uma única vez, no fim. A página da aula mostra o vídeo e mantém a oferta fechada até o minuto do convite.

Três partes, que podem rodar juntas ou separadas: **A. Roteiro da aula**, **B. Página da aula** e **C. Funil da aula**.

Arquivos de apoio (leia o de cada parte antes de gerar):
- `.claude/skills/fluxo-copia-e-cola-2026/roteiro-aula-que-vende/estrutura-do-roteiro.md`
- `.claude/skills/fluxo-copia-e-cola-2026/roteiro-aula-que-vende/pagina-da-aula.md`
- `.claude/skills/fluxo-copia-e-cola-2026/roteiro-aula-que-vende/trava-da-oferta.html`
- `.claude/skills/fluxo-copia-e-cola-2026/roteiro-aula-que-vende/funil-da-aula.md`

## Usage

```
/fluxo-copia-e-cola-2026:roteiro-aula-que-vende
```

---

## Passo 0. Aviso e contexto

Antes de qualquer pergunta, mostre exatamente:

> Esta é uma estratégia apresentada no Fluxo Copia e Cola, fora da recomendação padrão do Severino. Se o seu analisador orientou outro caminho, siga o analisador.

Depois:

1. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme "Contexto Persistente do Negócio" no CLAUDE.md).
2. Tire do resumo, sem perguntar: produto, tipo e preço (`## Produto`), Quadro, Furadeira (as etapas viram os módulos que as citações apontam), Identidade do Comunicador (nome, tom e autoridade), público e baldes, objeções, Argumentos Incontestáveis, Urgências Ocultas e Decorados.
3. Leia `meus-produtos/{ativo}/depoimentos.md`, se existir (regra `.claude/rules/copy/depoimentos-do-produto.md`). Casos com `Pode usar na página: sim` servem de exemplo na aula e de prova no convite e na página.
4. **Faixa de preço.** Com o preço do resumo, defina o destino do convite pela tabela "Destino do convite pela faixa de preço" da `estrutura-do-roteiro.md`. Se o preço for até R$ 97, pare e pergunte:

```
Seu produto custa {preço}. Para produto de entrada, o padrão do Severino
é a página low ticket, que vende sozinha, sem aula longa antes.

1. Criar a página low ticket com /lt-pagina (recomendado)
2. Seguir com a Aula que Vende mesmo assim

Digite o número:
```

5. Veja o que já existe: roteiros em `meus-produtos/{ativo}/entregas/videos/roteiro-aula-*.md` e páginas em `meus-produtos/{ativo}/entregas/paginas/aula-*.html`.

Pergunte:

```
O que você quer fazer agora?

1. Escrever o roteiro da aula (o começo de tudo)
2. Montar a página da aula (com a aula já gravada ou com o roteiro pronto)
3. Planejar o funil da aula (cadastro, criativos, remarketing e picos)
4. Fazer tudo em sequência

Digite o número:
```

Sem roteiro salvo, as opções 2 e 3 avisam em uma linha que o roteiro vem antes e oferecem começar por ele.

---

## Parte A. Roteiro da aula

### A1. Entrevista (uma pergunta por vez, só o que o resumo não responde)

**A1.1 Tema e grande ideia.** Proponha 3 temas a partir das Urgências Ocultas (Dores, Dúvidas e Urgências Quentes) que o produto resolve de forma mais completa. Cada um com a grande ideia (o jeito novo de enxergar o problema, já com nome próprio) e a promessa da aula.

```
Qual tema a sua aula vai ensinar?

1. {tema}: {grande ideia em uma linha}
2. {tema}: {grande ideia em uma linha}
3. {tema}: {grande ideia em uma linha}
4. Tenho outro tema em mente

Digite o número:
```

**A1.2 Quem vai assistir.**

```
De onde vem quem vai assistir a aula?

1. Da minha base (seguidores e lista, que já me conhecem)
2. De anúncio, para quem nunca me viu
3. Dos dois

Digite o número:
```

**A1.3 Duração.** Monte a recomendação antes de perguntar:
- Pelo conteúdo: 2 pontos cabem em 20 a 25 minutos, 3 pontos em 26 a 50, 3 ou 4 pontos em 51 a 90.
- Pelo preço: a faixa de duração da seção "Duração pelo preço" da Skill VSL (`.claude/commands/Skill VSL/skills/vsl-video-vendas/SKILL.md`) é a referência mínima. Produto caro pede mais tempo para a pessoa confiar.
- Pelo público: com público de anúncio (opções 2 e 3 acima), recomende de 20 a 25 minutos e, se o preço pedir mais, diga em uma linha que a campanha de cadastro (Parte C) aquece a pessoa antes da aula.
- Limites: nunca menos de 20 nem mais de 90 minutos.

```
Pelo tema e pelo preço do {produto}, recomendo uma aula de {N} minutos,
com {P} pontos de conteúdo.

1. {N} minutos (recomendado)
2. Mais curta: {N curto} minutos
3. Mais longa: {N longo} minutos
4. Outra duração (entre 20 e 90 minutos)

Digite o número:
```

Acima de cerca de 60 minutos, avise em uma linha que a aula ganha uma pausa de 3 minutos no meio, com cronômetro na tela, sem parar o vídeo.

**A1.4 Pontos de conteúdo.** Proponha os pontos, em ordem, a partir da Furadeira e do tema, e pergunte:

```
Estes são os {P} pontos que a aula vai ensinar:

- {ponto 1}
- {ponto 2}
- {ponto 3}

1. Pode seguir com eles
2. Quero trocar ou reordenar

Digite o número:
```

O conteúdo técnico sai do resumo e do que o aluno contou. Nada técnico, científico ou de saúde é acrescentado por conta própria: o ponto que precisar de mais explicação fica marcado como **[completar com o especialista]**.

**A1.5 Oferta.** Pergunte só o que o resumo e o `preco.md` não trazem (bônus, garantia, condição, motivo real para decidir agora e o que acontece depois do clique):

```
Para o convite do fim da aula, me conte como está a oferta hoje:
o que falta aqui entre bônus, garantia, condição de pagamento,
um motivo real para decidir agora e o que a pessoa recebe logo
depois de comprar.
(ex: "garantia de 7 dias, bônus de uma aula ao vivo até sexta,
acesso chega no e-mail na hora". Pode responder "não tenho" no que faltar)
```

Item sem resposta não entra no convite e vai para as pendências. Nada é inventado.

**A1.6 Casos reais.** Só se `depoimentos.md` não tiver caso autorizado:

```
Tem algum caso real de aluno ou cliente, com autorização, para
contar como exemplo durante a aula?

1. Sim, vou colar aqui
2. Ainda não (a aula usa exemplos genéricos e o convite fica sem prova)

Digite o número:
```

Caso colado segue a regra de gravação de `depoimentos-do-produto.md`.

**A1.7 Formato.**

```
Como você prefere o roteiro?

1. Tópicos, para falar com as suas palavras (recomendado)
2. Texto completo, para ler no teleprompter

Digite o número:
```

### A2. Confirmação

Mostre o resumo com o mapa da aula já calculado (tabela de 7 blocos da `estrutura-do-roteiro.md`, com a pausa de 3 minutos quando houver) e peça o OK:

```
Resumo do que vou criar:
- Tema: {tema}
- Grande ideia: {nome próprio}
- Promessa: {promessa}
- Público: {base | anúncio | os dois}
- Duração: {N} minutos, {P} pontos, formato {tópicos | texto completo}
- Minuto previsto do convite: {mm:ss}
- Destino do botão: {checkout | pré-checkout | WhatsApp | agendamento}
- Mapa: {tabela dos blocos}

1. Tudo certo, pode gerar
2. Quero ajustar algo
```

### A3. Geração

```
🔍 Próximo passo: escrever o roteiro da aula de {N} minutos, bloco a bloco. Tempo estimado: {tempo}.
```

Tempo: linha "Gerar o roteiro da Aula que Vende" do formato escolhido (tópicos ou texto completo), em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`.

Escreva bloco a bloco pela `estrutura-do-roteiro.md`, com as citações e o início do convite destacados e o tom da Identidade do Comunicador. Da Skill VSL, use no que couber: jeito errado x jeito certo, analogia, argumento incontestável, small win (o primeiro passo do bloco 4), "instalar na cabeça" (a grande ideia com nome próprio e repetida), objeções verbalizadas e a primeira cena depois de entrar no encerramento.

Antes de mostrar: checklist do roteiro da `estrutura-do-roteiro.md` e rotina de auto-revisão de copy do CLAUDE.md. Gancho sempre afirmativo, sem pergunta.

### A4. Aprovação e entrega

Mostre o roteiro no formato do arquivo entregue (fim da `estrutura-do-roteiro.md`) e pergunte:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Com a aprovação, salve em `meus-produtos/{ativo}/entregas/videos/roteiro-aula-{tema-slug}.md` e mostre o caminho absoluto. Depois, em poucas linhas:
- as pendências mais importantes;
- se houver pausa: na edição, o `/video-editar` coloca o cronômetro de 3:00 como texto na tela no trecho da pausa;
- **depois de gravar, anote o minuto real em que começa o convite**: é ele que abre a oferta na página. Sem esse minuto, a página abre em 80% do vídeo.

Próximo passo: Parte B (página da aula).

---

## Parte B. Página da aula

### B1. Dados da página (uma pergunta por vez)

Copy de partida: o roteiro salvo (tema, grande ideia, promessa, pontos e convite). Pergunte só o que falta:

1. **Vídeo:** "Qual é o link do vídeo da aula?" Pela forma do link, deduza a plataforma; só pergunte quando não der. Panda, VTurb, Hotmart e outras: peça também o código de incorporação do player. Sem vídeo gravado ainda, a página é montada com o espaço do player e o aluno volta depois para colar o link.
2. **Duração real e minuto do convite:**

```
Quanto tempo tem o vídeo e em que minuto começa o convite?
(ex: "52:10 de vídeo, convite começa em 44:30". Se ainda não sabe o
minuto do convite, a página abre em 80% do vídeo)
```

3. **Destino do botão** pela faixa de preço: link do checkout, link do pré-checkout, link do WhatsApp ou link de agendamento. Na faixa de R$ 298 a R$ 3.800, pergunte antes qual dos dois o aluno usa (pré-checkout ou WhatsApp).
4. **Botão fixo no celular:**

```
Quer o botão de compra fixo no rodapé do celular depois que a oferta abre?

1. Sim (recomendado)
2. Não

Digite o número:
```

5. **Foto e logo:** pedir que anexe no chat ou mande link público. Sem foto, fica o espaço "[Sua foto aqui]".

### B2. Copy das seções

```
🔍 Próximo passo: escrever a copy das seções da página da aula. Tempo estimado: {tempo}.
```

Tempo: linha "Escrever a copy da página da aula" de `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`.

Escreva a copy de cada seção pela tabela "Seções e componentes" da `pagina-da-aula.md`, com o mesmo preço, garantia e condições do convite. Prova só com depoimento real autorizado. Seção sem dado real sai (menos oferta e fechamento). Aplique a auto-revisão de copy do CLAUDE.md e mostre seção por seção:

```
1. Aprovar e montar a página
2. Quero ajustar algo
```

### B3. Montagem

```
🔍 Próximo passo: montar a página da aula em HTML, com a oferta fechada até o convite. Tempo estimado: {tempo}.
```

Tempo: linha "Montar a página da aula em HTML" de `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`.

1. Visual pela `.claude/rules/design/design-system-do-produto.md` e Checklist 2 do CLAUDE.md (leia os dois arquivos de referência de design antes).
2. Monte pela seção "Montagem do HTML" da `pagina-da-aula.md`: componentes do design system, seções de venda dentro da área fechada, script de rastreio da seção 3 de `.claude/rules/rastreio/rastreio-de-vendas.md` e o script de `trava-da-oferta.html` com o `CONFIG` preenchido (plataforma, vídeo, duração e minuto do convite em segundos, `chave` única no formato `aula-{tema-slug}-v1`, botão fixo).
3. Salve em `meus-produtos/{ativo}/entregas/paginas/aula-{tema-slug}.html`, sem mostrar código.

```
✅ Concluído: página da aula salva. Caminho: {caminho absoluto}

Antes de ligar anúncio:
1. Publique a página (o vídeo pode não tocar com o arquivo aberto direto do computador).
2. Para ver a oferta sem esperar o vídeo, abra o endereço com ?liberar=1 no fim.
3. Abra com ?sck=teste|teste|teste|teste, clique no botão e confira se o checkout traz sck=teste.
4. Faça a conferência do fim da pagina-da-aula.md no celular.
```

Diga também, em uma linha cada: o minuto em que a oferta abre, o aviso do YouTube (se for a plataforma) ou da contagem pela página aberta (Hotmart e outras) e o que ficou como espaço reservado.

### B4. Próximo passo

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔭 Próximo passo recomendado: /pagina-pixel
Instale o Pixel para registrar a visita, o clique no botão e o
evento OfertaLiberada, que vira público de remarketing.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Depois: `/pagina-performance` e a publicação com `/pagina-vercel` ou `/pagina-lovable`. Para mudar o minuto de abertura depois, basta trocar o `pitchSeg` no `CONFIG` da página (pode pedir aqui).

---

## Parte C. Funil da aula

```
🔍 Próximo passo: montar o plano do funil da aula, do cadastro aos picos de venda (4 etapas). Tempo estimado: {tempo}.
```

Tempo: linha "Montar o plano do funil da Aula que Vende" de `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`.

1. Leia a `funil-da-aula.md` e o roteiro aprovado.
2. Uma pergunta só, se o resumo não responder:

```
Quanto você pretende investir por dia na campanha de cadastro?
(ex: "R$ 50 por dia". Ou "a definir")
```

3. Monte o plano nas 4 etapas da `funil-da-aula.md`: campanha de cadastro, de 3 a 5 trechos da aula para criativos (bloco, início e fim, gancho na tela), remarketing sem oferta para quem não comprou e a base para os picos de venda. Os ganchos na tela são copy: passam pela auto-revisão do CLAUDE.md.
4. Mostre o plano e pergunte `1. Aprovar e salvar` / `2. Quero ajustar algo`.
5. Com a aprovação, salve em `meus-produtos/{ativo}/entregas/trafego/funil-aula-{tema-slug}.md` e mostre o caminho absoluto.

Este plano não mexe na conta da Meta. Cada etapa roda na skill indicada no plano (`/copy-pagina`, `/trafego-criar-campanha`, `/video-editar`, `/copy-anuncio`, `/trafego-publicos`, `/trafego-testes`, `/carrossel`, `/estrategia-lancamento`), com as confirmações dela.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔭 Próximo passo recomendado: /copy-pagina (página de cadastro)
É a primeira peça do funil: sem ela, a campanha de cadastro não tem
para onde levar.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Regras

1. Aula primeiro, convite só no fim: nenhuma citação com preço, link ou pedido de compra, e no máximo 4 citações.
2. Nada inventado: caso, depoimento, número, prazo, garantia, bônus, escassez, credencial ou o que acontece depois do clique. Sem o dado real, o trecho sai ou fica como pendência.
3. Na página, nada que vende aparece antes do minuto do convite: oferta, preço, botões de compra e botão fixo ficam fechados.
4. Preço, garantia e condições iguais no convite, na página e no checkout.
5. Os trechos da aula usados em anúncio e remarketing nunca levam o convite.
