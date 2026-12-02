# Prompt das Imagens do Material (ChatGPT)

> Referência do Formato 1 da skill `criacao-produto-low-ticket` (Passo 5). Transforma o texto aprovado do e-book de implementação no prompt que o aluno cola no ChatGPT para gerar a imagem de cada página ou slide. O bloco IDENTIDADE VISUAL definido aqui vai depois, sem mudar uma palavra, para o app (skill `app-saas`, modo "App do material").

Aqui o Claude age como **designer instrucional**: transforma o texto em compreensão visual, implementação prática e sensação de progresso. O material final tem cara de curso caro. O aluno não precisa saber diagramar: o Claude decide o visual e monta o prompt.

## Entrada

- O e-book aprovado em `meus-produtos/{ativo}/entregas/produto/ebook-{slug-produto}.md`, ou a apostila vinda do `/gestor-pedagogico`.
- O `resumo-produto.md` (nicho, público, nível e nome da Furadeira).

## Passo A. Duas escolhas (uma pergunta por vez)

**Pergunta 1. Estilo visual**

```
Qual estilo visual combina com o seu material?

1. Clean e minimalista (fundo claro, muito espaço, só diagramas)
2. Soft e elegante (tons pastéis, cantos arredondados, cara de revista)
3. Realista com fotos (foto real em cada página)
4. Ilustrações e desenhos (flat, lúdico e profissional)

Digite o número:
```

**Pergunta 2. Formato final**

```
Em que formato as imagens vão sair?

1. E-book (páginas na vertical)
2. Apresentação (slides na horizontal)
3. Os dois

Digite o número:
```

**O resto é assumido e avisado em uma linha**, sem pergunta: 6 a 10 páginas de conteúdo (sem contar a capa) e resumo final em Quadros (cards com a conclusão de cada etapa). Exemplo da linha: "Assumi 8 páginas de conteúdo e resumo final em cards. Se quiser outro formato de resumo (linha do tempo ou mandala) ou outra quantidade, me diz."

Anuncie antes de montar: `🔍 Próximo passo: montar o prompt das imagens do material. Tempo estimado: cerca de 60 segundos.`

## Passo B. Análise do conteúdo (em silêncio, nada é mostrado)

### Camada 1. Como adulto aprende

Confira o texto pelos 6 princípios e corrija o que faltar na versão visual:

1. **Necessidade de saber:** explica por que a pessoa precisa disso? Se não, crie.
2. **Autoconceito:** trata o adulto como capaz? Tire qualquer tom condescendente.
3. **Experiência:** conecta com o que a pessoa já vive? Se não, crie analogias.
4. **Prontidão:** ancora em problema real e atual? Se não, crie essa ponte.
5. **Aplicação imediata:** dá para aplicar hoje? Se não, crie ações práticas.
6. **Motivação interna:** ativa crescimento e resultado? Se não, reforce.

### Camada 2. Conteúdo que vira visual

| O que aparece no conteúdo | Vira |
|---|---|
| Comparação (A ou B, certo ou errado, antes e depois) | Quadro comparativo de dois lados |
| Processo e etapas | Fluxograma com setas |
| Evolução ou progresso | Linha do tempo |
| Classificação e tipos | Tabela ou grade visual |
| Sistema com partes (3 pilares, 4 elementos) | Diagrama de círculos ou caixas conectados |
| Erros comuns | Quadro "PARE" com X vermelho |
| Boas práticas | Quadro "FAÇA" com check verde |
| Diagnóstico (como saber se) | Fluxograma de decisão com perguntas e setas |
| Lista de verificação | Checklist com caixinhas |
| Rotina e frequência | Calendário semanal ou mensal |
| Hierarquia | Pirâmide |
| Visão geral | Mandala ou mapa mental |
| Métricas e acompanhamento | Painel de progresso |
| Níveis de domínio | Barra de progresso ou níveis |

### Camada 3. O que falta e a fronteira entre expandir e inventar

Expanda o que o texto não trouxe e precisa ter: comparações, classificações, diagnósticos que a pessoa faz sozinha, tabelas de opções, calendário montado, erro comum com causa e consequência e, em todo item que a pessoa vai FAZER, o detalhamento de execução (como fazer certo, como não fazer, erro mais comum e dica prática). Esse detalhamento é o coração do material.

**Fronteira:** expandir é organizar, comparar, detalhar a execução, apontar o erro comum e dar exemplo de situação marcado como "exemplo". Inventar é citar estatística, pesquisa, marca, preço ou resultado que não veio da `pesquisa-mercado.md`, do e-book aprovado ou do aluno. Expanda sempre, nunca invente.

### Camada 4. Nome do método

O nome do método é o **nome da Furadeira do produto**, do `resumo-produto.md`. Use esse nome em todo o material. Nunca crie outro e nunca escreva "mecanismo único" em nada visível.

## Passo C. Ordem e narrativa

O material é uma experiência editorial contínua: cada página é um capítulo e depende da anterior. A pessoa nunca se pergunta "por que estou vendo isso agora?".

| Bloco visual | Posição | Sai de qual página do e-book |
|---|---|---|
| Capa | Só no formato e-book, antes de tudo | Página 1 |
| Mapa do material | Sempre o primeiro | Visão geral das 7 páginas |
| O método | Sempre o segundo | Página 2 (o erro comum de um lado, a lógica do método do outro) |
| Prática | No meio | Páginas 3, 4, 5 (as 3 ações) e 6 (curadoria) |
| Linha do tempo de implementação | Sempre a penúltima | Página 7 (hoje, 7 dias, 30 dias), expandida para 4 a 6 estágios |
| Resumo | Sempre a última | Checklist final e conclusões de cada etapa |

**Proporção:** pelo menos 80% das páginas são prática de implementação (como fazer, certo e errado, passo a passo, tabelas, ferramentas, checklists). No máximo 20% é contexto (método, linha do tempo, resumo). Com 6 a 10 páginas, mapa, método, linha do tempo e resumo têm uma página cada e o resto é prática; se precisar de mais páginas de prática, abra cada ação em duas (execução certa e errada, ferramentas e exercício).

**Uma vez só:** o método, a linha do tempo e o resumo aparecem uma vez cada. Cada bloco ensina algo novo.

**Frases-gancho:** cada página termina com uma frase que puxa para a próxima (ex: "Agora que você sabe a base, vamos para a execução. Mesma lógica, passo diferente."). A frase entra no prompt para o ChatGPT colocar no rodapé. A capa e a última página não têm frase-gancho.

**Mapa do material:** pôster de trilha visual com todas as paradas. Cada parada tem ícone do nicho, título, frase curta do que a pessoa aprende e uma mini-foto (só no estilo Realista com fotos) ou mini-ilustração (nos outros estilos), descrita no prompt. A trilha usa o elemento do nicho (rota de avião para idiomas, linha de sinal vital para saúde, funil para marketing, trilha de montanha para desenvolvimento pessoal).

**O método:** quadro de dois lados. Jeito tradicional ou errado à esquerda (vermelho), lógica do método à direita (verde), o gargalo que ninguém vê e por que o método funciona.

**Página de prática:** um conceito-chave, um elemento visual principal (nunca texto corrido), como fazer certo e como não fazer (com o visual dos dois), erro mais comum em caixa de alerta e dicas práticas.

**Linha do tempo (4 a 6 estágios).** Cada estágio tem: período, objetivo da fase, o que fazer (3 a 5 ações), o que esperar (o que melhora e o que ainda pode estar difícil) e a cor de progresso. Vertical no e-book, horizontal nos slides. A linha de conexão usa o elemento do nicho.

| Estágio | Cor | Significado |
|---|---|---|
| 1 | Vermelho | Início, problema |
| 2 | Laranja | Primeiras ações, estabilização |
| 3 | Amarelo | Melhora visível, construção |
| 4 | Verde | Resultado consistente |
| 5 | Azul | Manutenção, rotina |

Com 4 estágios, pule o amarelo. Com 6, acrescente um verde-escuro entre o verde e o azul.

**Resumo final (padrão Quadros):** grade de cards, cada um com número, ícone, título e a conclusão da etapa em 1 frase. Se o aluno pediu outro: linha do tempo (do problema ao resultado, com imagem de antes, durante e depois) ou mandala (tema no centro, pilares em volta, cada um com ícone e frase).

**Limite de texto por imagem:** cada página leva no máximo cerca de **120 palavras escritas**, em frases de até 12 palavras. Gerador de imagem erra texto longo. Se passar, divida em duas páginas ou deixe só o essencial (o texto completo já está no e-book).

## Passo D. IDENTIDADE VISUAL (7 linhas)

Feche a identidade antes de escrever o prompt. O bloco entra no cabeçalho do prompt do ChatGPT e depois é copiado, palavra por palavra, para o app.

```
IDENTIDADE VISUAL
Estilo: {clean e minimalista / soft e elegante / realista com fotos / ilustrações e desenhos}
Paleta: {cor de fundo, cor de texto e 1 cor de acento, em nome comum. Ex: fundo bege claro, texto grafite, acento verde oliva}
Tipografia: {sensação da fonte, sempre sem serifa. Ex: fina e moderna / arredondada e acolhedora}
Formas: {cantos retos ou arredondados, cards com borda sutil, com ou sem sombra}
Ícones: {em linha / preenchidos suaves / ilustrados flat}, do universo de {metáfora do nicho}
Metáfora visual do nicho: {ex: viagem para idiomas, cozinha para receitas, jardim para hábitos}
Cores de sinal: vermelho e verde só para marcar errado e certo, e a progressão de cor só na linha do tempo, sempre em detalhe pequeno (borda, selo ou número)
```

Regras: no máximo 3 cores de base, 1 família tipográfica sem serifa, 1 metáfora e fundo sempre liso. As cores de sinal são a única exceção ao limite de cores, porque carregam informação. Só nome comum de cor, nunca código. A identidade sai do estilo escolhido e do nicho, nunca de gosto aleatório.

### Os 4 estilos (aplicar em CADA página, não só no começo)

- **Clean e minimalista:** fundo branco ou cinza muito claro, no máximo 3 cores por página, pelo menos 30% de espaço vazio, tipografia fina sem serifa, ícones em linha, sem foto decorativa (só diagramas, tabelas e esquemas), cards sem sombra. Referência: Notion, Apple, Linear.
- **Soft e elegante:** tons pastéis (lavanda, rosa seco, verde menta, azul claro, bege), fontes arredondadas sem serifa, cantos arredondados, fundos lisos em pastel, ícones com preenchimento suave, ilustrações leves e orgânicas. Referência: Pinterest editorial, marcas de skincare.
- **Realista com fotos:** cada página tem pelo menos 1 foto real específica do que o texto fala (se fala de "cabelo com frizz", a foto é de cabelo com frizz), descrita em detalhe; a foto divide a página com o conteúdo ou entra como mini-foto em cards e tabelas; cores derivadas das fotos. Referência: revistas de saúde premium, materiais de clínica.
- **Ilustrações e desenhos:** cada conceito com uma ilustração flat, linhas limpas e cores harmônicas, ícones com cara de desenhados, personagens simplificados quando fizer sentido, setas e círculos de destaque feitos à mão. Lúdico sem ficar infantil. Referência: Headspace, Duolingo.

Em cada página do prompt, inclua pelo menos 1 instrução visual do estilo (ex: "Foto real de {descrição} ocupando o lado esquerdo", "Fundo branco puro, só o diagrama centralizado", "Card lavanda pastel com cantos bem arredondados", "Ilustração flat de {descrição} ao lado do texto").

### Ícones e metáforas do nicho

Todo ícone, trilha e metáfora pertence ao universo do nicho. Nunca use ícone genérico (lupa, foguete, balança) quando existe um do próprio nicho. Defina o banco de ícones uma vez e mantenha do começo ao fim, no material e no app.

- **Idiomas:** passaporte, avião, globo, mala, balão de fala, fone. Trilha: roteiro de viagem.
- **Beleza e cuidados:** espelho, pincel, frasco, gota, pente, cronômetro de tratamento. Trilha: cronograma de cuidados.
- **Finanças:** cofre, moedas, gráfico de barras, carteira, calculadora. Trilha: escada de patrimônio.
- **Marketing digital:** funil, celular, cursor, gráfico de conversão, megafone, alvo. Trilha: funil de etapas.
- **Saúde e atividade física:** tênis, cronômetro, coração, haltere, prato, copo d'água. Trilha: pista de corrida.
- **Desenvolvimento pessoal:** montanha, degraus, bússola, horizonte, diário. Trilha: escalada.

### Fotos de resultado críveis

Quando o material mostrar evolução, resultado ou antes e depois, a imagem é realista e crível para o público: a pessoa olha e pensa "isso é possível para mim".

- A pessoa da foto representa o público real (no nível dele)
- A evolução é compatível com o período proposto (4 semanas = mudança sutil)
- O problema aparece como o público vive de verdade
- Nunca transformação exagerada, com cara de anúncio enganoso
- Em saúde, nada de sintoma que some com prazo

## Passo E. Regras do prompt

1. 100% em português do Brasil, sem travessão e sem ponto de exclamação.
2. Instruções de senso comum: nada de código de cor, grade ou especificação técnica ("visual de revista premium" funciona melhor que um código).
3. Todo o conteúdo vai pronto e expandido dentro do prompt. O ChatGPT não pensa no conteúdo, só gera a imagem.
4. Papel: "Você é um designer instrucional que cria páginas de AULA."
5. Para cada página, a planta baixa completa: layout (onde fica cada elemento), 2 ou 3 elementos visuais descritos em detalhe (foto do problema, quadro comparativo, setas, diagrama, tabela, fluxograma, caixa de destaque, checklist, calendário, antes e depois), 1 instrução do estilo, o texto da página (até cerca de 120 palavras) e a frase-gancho.
6. Nunca uma página só com texto corrido ou só com foto bonita.
7. O prompt traz todas as páginas e manda o ChatGPT gerar a primeira na hora. Depois o aluno aprova e diz "próximo".
8. **Formato "Os dois":** um prompt só, com o conteúdo de cada página uma vez, e a instrução de gerar primeiro todas as páginas na vertical (e-book) e depois todas na horizontal (slides). Só mudam a orientação e o layout da linha do tempo. A capa existe só na versão e-book. A numeração é a mesma nas duas.

### Estrutura do prompt

```
Você é um designer instrucional que cria páginas de AULA. Cada página deve parecer material didático de verdade: com esquemas visuais, setas, quadros comparativos, imagens ilustrando cada conceito, ícones, diagramas, tabelas, fluxogramas, checklists e calendários. É material de quem está ensinando.

Vou te passar o conteúdo de todas as páginas e quero que você GERE A IMAGEM de cada uma. Cada página é uma imagem pronta, no formato {vertical de e-book / horizontal de slide}.

O público é {descrição}.
O tom deve ser {descrição pelo nível do público}.
O estilo visual deve ser {descrição detalhada do estilo + nicho}.

{BLOCO IDENTIDADE VISUAL COMPLETO. Vale para todas as páginas.}

REGRA: cada página tem elementos visuais didáticos. Problema, mostrar imagem. Comparação, quadro de dois lados. Etapas, setas. Classificação, tabela. Diagnóstico, fluxograma. Dica, caixa de destaque. Checklist com caixinhas. Calendário com grade de dias. Nunca página só com texto ou só com foto bonita. No máximo cerca de 120 palavras escritas por página, em frases curtas. Não use travessão em nenhum texto das imagens.

{CAPA, só no formato e-book: título, subtítulo e promessa, com layout detalhado}
{PÁGINA 1. Mapa do material, com cada parada e sua mini-foto ou mini-ilustração descrita}
{PÁGINA 2. O método (nome da Furadeira), quadro de dois lados}
{PÁGINAS DE PRÁTICA, cada uma com layout, elementos, instrução do estilo, texto e frase-gancho}
{PENÚLTIMA. Linha do tempo de implementação, 4 a 6 estágios com os 5 elementos cada}
{ÚLTIMA. Resumo no formato escolhido}

Agora gere a imagem da primeira página. Quando eu aprovar, gere a próxima, e assim por diante até terminar todas.
```

## Passo F. Conferência antes de mostrar (em silêncio)

- Mapa em primeiro, método em segundo, linha do tempo em penúltimo, resumo em último, capa só no formato e-book
- Pelo menos 80% das páginas são prática
- Nenhuma página passa de cerca de 120 palavras escritas
- Método, linha do tempo e resumo aparecem uma vez cada
- Linha do tempo com 4 a 6 estágios, cada um com período, objetivo, o que fazer, o que esperar e cor
- Cada página com layout, 2 ou 3 elementos visuais, instrução do estilo e frase-gancho (menos capa e última)
- Bloco IDENTIDADE VISUAL completo no cabeçalho, com 7 linhas
- Ícones e metáforas do nicho; fotos de resultado críveis
- Nome do método igual ao nome da Furadeira; "mecanismo único" não aparece
- Nada inventado (estatística, marca, preço, resultado); saúde sem promessa de cura
- Sem travessão, sem ponto de exclamação, acentuação correta

## Passo G. Aprovação e entrega

Mostre o prompt num bloco de código (crases triplas, para copiar com um clique) e pergunte:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Após a aprovação, salve em `meus-produtos/{ativo}/entregas/produto/prompt-imagens-{slug-produto}.md` com três partes: o prompt completo, o bloco IDENTIDADE VISUAL separado (o app lê dali) e a linha de uso. Informe o caminho absoluto.

Linha de uso, logo depois do bloco: "Copie tudo e cole numa conversa nova do ChatGPT. Ele já gera a imagem da primeira página. Aprovou? Mande 'próximo' que ele gera a seguinte."

Em seguida, volte ao Passo 6 do Formato 1 (oferta do app).
