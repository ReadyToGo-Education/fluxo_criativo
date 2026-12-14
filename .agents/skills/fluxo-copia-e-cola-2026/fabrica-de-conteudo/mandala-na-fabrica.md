# A Mandala na Fábrica: como cada peça ganha o seu ângulo

Toda peça-filha nasce de três escolhas da Mandala da Criatividade: **objetivo**, **momento de consumo** e **tipo**. O aluno não escolhe nenhuma das três. O sorteio tira essa decisão das costas dele e varia os ângulos sozinho. O texto-mãe é a única peça que não passa pela Mandala: ele é a base de onde os ângulos saem.

**Peça que vem do calendário do mês** (`/fluxo-copia-e-cola-2026:mandala-em-volume`): o objetivo, o momento e o tipo já vêm escolhidos no calendário, para o mês ficar equilibrado. Use os três como vieram e não sorteie nada. Só sorteie o que o calendário deixou em branco.

Fontes oficiais (não copie as listas para cá, leia de lá):
- Tipos e CTA por objetivo: `.claude/skills/mandala-de-anuncios/SKILL.md` (seções "Os 21 tipos de anúncio" e "CTA por fase do funil"). São 18 tipos principais e 3 extras (Pesquisa Científica, Atualidades e Atualidades Trend). Use os nomes exatamente como estão lá.
- Momentos de consumo e combinação com o objetivo: `.claude/skills/anuncios/SKILL.md` (seções "Momentos de Consumo" e "Combinação Objetivo × Momento").

## 1. Objetivo: sorteio de baralho, não de dado

Os quatro objetivos: Descoberta, Relacionamento, Conversão e Remarketing.

- Só repita um objetivo depois de usar os quatro, para o lote alimentar todas as frentes do funil.
- Para saber o que já saiu, leia o campo `Objetivo` das peças mais recentes do mesmo tipo (ORG ou ADS) nas três colunas de `3. Peças-filhas/`, inclusive de conversas anteriores, e evite repetir os três últimos.
- **Orgânico:** a família tem mais Descoberta e Relacionamento do que Conversão e Remarketing. Os quatro aparecem, mas os dois primeiros saem com mais frequência.
- **Anúncio (ADS):** os quatro objetivos valem por igual.

## 2. Momento de consumo: sai da combinação com o objetivo

Depois do objetivo, sorteie o momento entre os que combinam com ele na tabela de `.claude/skills/anuncios/SKILL.md`:

| Objetivo | Momentos que combinam |
|---|---|
| Descoberta | Oportunidade ou Urgência Oculta |
| Relacionamento | Urgência Oculta |
| Conversão | Prontidão |
| Remarketing | Prontidão |

O momento muda o jeito de escrever o gancho:
- **Oportunidade:** público amplo, que ainda não pensa no assunto. O gancho abre o tema com uma informação que vale para qualquer pessoa do público.
- **Urgência Oculta:** a pessoa tem o problema e ainda não procura solução. O gancho dá nome ao problema que ela sente e não sabia explicar. Puxe da lista de Urgências Ocultas do resumo do produto.
- **Prontidão:** a pessoa já quer resolver. O gancho vai direto ao critério de escolha, à objeção ou à prova.

## 3. Tipo: o pedaço do texto-mãe pede alguns tipos, o sorteio escolhe um

Escolha os tipos que fazem sentido para o pedaço e sorteie um entre eles:

| O pedaço do texto-mãe | Tipos que combinam |
|---|---|
| Lista, passo a passo, conta | Explicação, Demonstração, Problema-Solução |
| Erro comum do público | Certo vs Errado, Mito, Contraste |
| Crença errada do mercado | Mito, Curiosidade, Reflexão |
| Caso vivido, bastidor, confissão | História, Apelo Emocional, Prova |
| Duas escolhas, dois caminhos | Comparação, Dilema, Contraste |
| Dado com fonte | Curiosidade, Pesquisa Científica, Oportunidade |
| Frase de impacto que se sustenta sozinha | Reflexão, Clickbait, Visual |
| Recorte de um público bem específico | Ultra Segmentado |
| Sensação física ou cena forte | Sensação, Visual |

- Varie o tipo dentro da família: o mesmo tipo não aparece em peças seguidas do mesmo bloco.
- **Pesquisa Científica, Atualidades e Atualidades Trend** só entram se o texto-mãe já trouxer a fonte ou se der para buscar uma fonte real na hora, pela web. Fora desses três tipos, não pesquise na web peça a peça: o texto-mãe e o produto já são a base.

## 4. Como mostrar o que saiu

Abra cada peça com uma linha dizendo o que saiu e por que combina:

`Saiu Relacionamento, Urgência Oculta, com Mito: dá para derrubar a crença de que <crença comum do público do produto>.`

No `post.md`, isso fica nos campos `Objetivo`, `Momento` e `Ângulo`.

Se o aluno pedir para escolher ("quero escolher a Mandala"), mostre o objetivo sorteado e de 3 a 4 tipos com a frase de gancho de cada um, em lista numerada. Se não gostar do que saiu, sorteie de novo.

## 5. A chamada no fim

A chamada segue a tabela de CTA da skill `mandala-de-anuncios` e vale por cima da chamada que outra skill de anúncio sugerir para o mesmo objetivo:

- **Descoberta:** seguir o perfil, sempre com um motivo concreto.
- **Relacionamento:** salvar, comentar ou mandar para alguém.
- **Conversão:** convidar para o próximo passo sem pedir a compra (aula, material gratuito, lista de espera, conversa no direct). Se o produto não tem material gratuito, convide para o direct ou para os destaques do perfil.
- **Remarketing:** pedir a compra.

No anúncio, a chamada aparece no fim do roteiro e no fim do texto principal, com verbo e objeto concreto. Grave no `post.md` do anúncio a linha `- Botão sugerido:` com o botão do Meta que combina (Saiba mais, Inscreva-se, Comprar agora, Enviar mensagem), sem perguntar.
