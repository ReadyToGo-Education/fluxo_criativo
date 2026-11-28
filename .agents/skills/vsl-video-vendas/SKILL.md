---
name: vsl-video-vendas
description: Cria copy estruturada para Vídeo de Vendas de Valor (VVV) nas 7 partes do método VTSD (Promessa, Pra quem é, Prova, História, Conteúdo, Oferta, Perguntas e respostas), com formato e duração definidos pelo preço do produto, seguindo a metodologia Light Copy e aplicando o Manual da Copy (15 princípios + 20 vícios proibidos). Use sempre que o usuário pedir roteiro de VSL, copy de vídeo de vendas, vídeo de vendas de valor, VVV, roteiro de lançamento, copy para produto digital, curso, mentoria ou infoproduto, ou mencionar termos da metodologia como "quadro", "furadeira", "Light Copy". Aplica também quando o usuário descreve um produto e pede um roteiro de vendas longo e estruturado em português, mesmo sem nomear a metodologia.
---

# Copy para Vídeo de Vendas de Valor (VVV)

Este skill produz copy de Vídeo de Vendas de Valor seguindo a metodologia Light Copy. A copy resultante soa como conversa leve e despretensiosa, evita marketês agressivo e respeita a inteligência do espectador. O objetivo é construir argumentos que ressoem genuinamente, não bater na cabeça com gatilhos óbvios.

> **Toda copy produzida por esta skill passa pelo Manual da Copy** (`.claude/skills/revisora/references/manual-copy.md`). Leia o manual antes de entregar e aplique o checklist da Parte 4 sem exceção. Em caso de conflito entre esta skill e o manual, **o manual prevalece**.

**Arquivos de apoio desta skill:**
- `references/calibracao-vsl.md`: questionário avançado de calibração (21 perguntas), meta de palavras por faixa de ticket e checklist de QA.
- `references/blocos-vsl.md`: estrutura alternativa em 12 blocos, mapeada para as 7 partes. Use só quando o usuário pedir esse formato.

## Princípios da Light Copy

- **Premissas fortes** antes de promessas. Estabeleça primeiro uma base que o espectador concorde, depois prometa.
- **Conversa, não palco.** Tom leve, autêntico, próximo do cotidiano. Como se o comunicador estivesse no café com a pessoa.
- **Respeite a inteligência do público.** Se o espectador percebe manipulação, perde.
- **Cotidiano vence abstração.** "Você abre o Instagram e nada acontece" é melhor que "falta de engajamento".
- **Escalada de atenção.** Cada parte do vídeo precisa puxar a próxima. Sem ganchos vazios, mas com motivos reais pra continuar.
- **Metáforas e crônicas** funcionam melhor que adjetivos. Mostre, não declare.
- **Nada de jargão marketeiro vazio.** "Destrave seu potencial", "transformação", "potencialize". Só use se aterrar em algo concreto.

## Briefing inicial. Colete antes de escrever

Antes de perguntar qualquer coisa, leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (Quadro, Furadeira, público, preço, objeções). Só pergunte o que o resumo não traz.

Os itens que a copy precisa são estes 6. Peça **os que faltarem em uma única mensagem** (não em parcelas):

1. **Produto.** O que é (curso, mentoria, comunidade, software), formato, duração, como funciona.
2. **Promessa.** O resultado final concreto que o produto entrega (o "quadro" na parede).
3. **Público.** Avatar específico de quem vai comprar (não "todo mundo que quer ganhar dinheiro"; sim "produtor digital faturando entre 10k e 50k que travou no crescimento").
4. **História.** A história do especialista/comunicador. Como ele chegou onde está, o que viveu, por que tem autoridade pra falar disso. Pode ser em tópicos ou em texto corrido.
5. **Preço.** Valor e formas de pagamento. **O preço define se existe VSL e qual a duração** (tabela abaixo).
6. **Bônus e garantia.** O que entra como bônus e qual a garantia oferecida.

Se vier tudo, parta direto pra escrita.

Os outros elementos da metodologia (benefícios, urgências ocultas, provas) você **deduz ou propõe** a partir desses 6 inputs e do resumo. Não os transforme em perguntas extras pro usuário. Se você propuser algo (ex: benefícios a partir da promessa), deixe explícito na entrega que aquilo é uma proposta e ele pode trocar. **Provas, números, depoimentos e marcos nunca são inventados**: se faltarem, peça ao usuário ou deixe a lacuna marcada.

## Ticket define formato e duração

Antes de escrever, confira o preço e enquadre o produto:

| Preço do produto | Formato | Duração da VSL | Meta de palavras (estimativa) |
|---|---|---|---|
| Até R$ 97 | **Sem VSL.** Página de vendas em texto pelo `/lt-pagina` | não se aplica | não se aplica |
| R$ 97 a R$ 297 | VSL curta | 12 a 15 minutos | 1.560 a 2.250 palavras |
| R$ 397 a R$ 900 | VSL média | 30 a 40 minutos | 3.900 a 6.000 palavras |
| R$ 1.000 a R$ 2.500 | VSL longa | 40 minutos a 1h20 | 5.200 a 12.000 palavras |
| Acima de R$ 2.500 | **Sem VSL.** Página de captura, WhatsApp, call e pitch | não se aplica | não se aplica |

**Sobre a meta de palavras:** é uma estimativa calculada a 130 a 150 palavras por minuto de fala. O ritmo real varia com o comunicador, as pausas e as demonstrações de tela. Use como régua, não como regra fixa, e avise o usuário que é uma estimativa.

**Faixas sem VSL:**
- Até R$ 97: explique que no low ticket a página em texto converte melhor e mais barato, e direcione para `/lt-pagina`. Não escreva VSL.
- Acima de R$ 2.500: explique que nessa faixa a venda é relacional (captura, conversa no WhatsApp, call e pitch) e direcione para `/comercial-playbook` ou para o agente `consultor-comercial`. Não escreva VSL.
- Se o usuário insistir em VSL numa dessas faixas, escreva, mas registre na entrega que o formato recomendado é outro.

**Preço entre faixas** (ex: R$ 300 a R$ 396, R$ 901 a R$ 999): use a faixa mais próxima e diga que é uma aproximação.

**VSL média e longa:** entregue por partes (uma ou duas partes por vez, com aprovação entre elas), para o usuário revisar sem perder o fio. A distribuição sugerida de palavras por parte está em `references/calibracao-vsl.md`.

## Estrutura padrão: as 7 partes da VSL VTSD

Escreva cada parte em **parágrafos corridos prontos pra gravação**, no idioma do usuário (geralmente português). Não entregue bullet points como roteiro final. O comunicador precisa conseguir ler em voz alta sem reformular. Bullets podem aparecer em recapitulações dentro da copy, mas não como esqueleto da fala.

A ordem é fixa:

1. Promessa
2. Pra quem é
3. Prova
4. História
5. Conteúdo
6. Oferta
7. Perguntas e respostas

Nas VSLs curtas cada parte fica enxuta; nas médias e longas, Conteúdo, Prova e Perguntas e respostas são as que mais crescem.

### Parte 1. Promessa

A promessa é sobre o que o vídeo vai fazer a pessoa **entender**, nunca sobre o produto. Prometa uma descoberta, não o curso. A pessoa não assiste porque quer comprar um curso; ela quer entender, resolver, descobrir e melhorar de vida.

**Proibido nesta parte:** prometer o curso, a mentoria, o app ou o produto; citar o nome do método ou do produto; usar "curso", "treinamento", "compre". Abra com afirmação, nunca com pergunta.

Monte com três camadas:

- **Descoberta.** Uma narrativa curta, a defesa de uma tese ou uma virada de entendimento. Um caso concreto (pessoa, número, antes e depois) ou um dado que contraria o que o público acredita.
- **Promessa emocional.** O que a pessoa deseja conquistar: tempo com a família, gostar do espelho, parar de depender de alguém. Puxe dos Decorados do resumo.
- **Promessa racional.** Por que aquilo funciona: o mecanismo em uma ou duas frases, com dado ou lógica que dá pra conferir.

Depois anuncie o que o vídeo vai mostrar, em 3 ou 4 itens concretos (ex: "por que acontece, o que funciona de verdade, em que ordem fazer e a rotina simples de manhã e à noite").

A pessoa precisa terminar a Parte 1 pensando: "eu preciso entender isso". Promessa **enérgica mas crível**. Exagero solto queima. Específico vende.

### Parte 2. Pra quem é

A pessoa precisa se identificar rapidamente e pensar "isso foi feito exatamente pra mim". O que essa parte gera: identificação, conexão, pertencimento, clareza e desejo. O maior erro é falar com todo mundo, de forma genérica.

**Pra quem é:** liste de 4 a 6 perfis específicos, cada um com a situação concreta que vive (profissão, fase da vida, o que já tentou, o que quer). Não diga "qualquer pessoa que quer crescer"; diga "você que é fisioterapeuta e quer levar a experiência do consultório pra internet". Use os baldes "Para quem é" do `idconsumidor.md` quando existirem. Feche com uma frase que convide a pessoa a se reconhecer em pelo menos um perfil.

**Pra quem não é:** liste explicitamente quem não é o público (ex: "pra quem quer fórmula mágica sem trabalho", "pra quem espera resultado em uma semana"). Essa exclusão filtra lead ruim que ia reclamar depois e faz o público real se sentir do lado certo da linha. Na VSL curta, cabe em uma ou duas frases.

### Parte 3. Prova

Mostre que funciona e que pessoas reais conseguiram. Prova forte é **específica, visual, verificável, emocional e real**. O maior erro é prova genérica, vaga, sem contexto, sem número e sem transformação. Elogio genérico parece marketing; resultado específico parece verdade.

**Dois tipos de prova (use os dois sempre que existirem):**
- **Visual (a pessoa vê):** antes e depois, prints, vídeos, dashboards. Exemplos por nicho: gavetas antes e depois (organização), extrato com os Pix (serviço), a peça antes e depois (artesanato), o primeiro dia no emprego novo (formação profissional).
- **Numérica (a pessoa mede):** faturamento, percentuais, crescimento, métricas.

**Teste "número, cena e virada":** toda prova citada precisa ter pelo menos dois destes três:
- **Número:** quanto, em quanto tempo ("de zero vendas para vendas todos os dias", "40 mil na primeira semana").
- **Cena:** algo que dá pra visualizar ("hoje assisto filme sem legenda", "voltei a gravar vídeo sem filtro").
- **Virada:** o antes e o depois na vida da pessoa.

Se a prova só elogia ("adorei", "conteúdo incrível", "recomendo demais"), troque ou corte. Depoimento converte com **antes + resultado + prazo**. Descreva na copy o que aparece na tela quando a prova for visual ("aqui na tela você vê o print do painel dela").

**Nunca invente provas.** Sem depoimento real, sem número real, use prova lógica (como o mecanismo funciona), prova de terceiros com fonte (pesquisa, dado público) ou a garantia como prova de risco reverso. Os substitutos estão em `references/calibracao-vsl.md`. Se não tem prova boa, a parte fica curta. Seção fraca atrapalha mais do que ajuda.

### Parte 4. História

A história cria conexão emocional antes da oferta. Objetivo: o espectador pensar "essa pessoa entende exatamente o que eu vivo". O maior objetivo é conexão, confiança, identificação e credibilidade. O maior erro é história genérica, sem emoção, sem conflito e sem transformação.

**Construa em duas etapas:**
1. **Sumária (o índice).** A ordem dos fatos em sequência cronológica, de 4 a 6 pontos. É o esqueleto. Monte primeiro, internamente.
2. **Cênica (os detalhes).** Sobre o esqueleto, coloque o que faz o público ver a história acontecendo: diálogos, conversas, cenas e sentimentos. Pelo menos um momento com detalhe sensorial (lugar, fala, horário).

**Jornada padrão em 5 passos:**
1. **Dor:** o problema inicial, o que dava errado e como afetava a vida.
2. **Tentativa:** tudo que tentou (cursos, métodos, estratégias, produtos).
3. **Frustração:** por que não funcionava (esforço sem resultado, confusão).
4. **Descoberta:** o momento da virada, a nova percepção e o mecanismo diferente.
5. **Transformação:** o novo resultado, com mudança prática, emocional e financeira.

A autoridade vem de **conquistas concretas**, não de adjetivos: faturamento, maior cliente ou projeto, prêmios e certificações, quantos alunos formou com resultado mensurável. **Inventar autoridade genérica piora a copy.** "Sou apaixonada pelo que faço" é o oposto do que funciona.

Se o especialista não tem história pessoal forte, use uma das estruturas alternativas (Descoberta Científica, Falha Sistêmica, Caso Observacional, Transformação de Cliente, Anti-História, Manifesto), descritas em `references/blocos-vsl.md` (Bloco 4).

Não soe pretensioso. A melhor versão dessa parte é "passei pela mesma coisa que você está passando agora, e foi assim que saí".

### Parte 5. Conteúdo

A parte mais importante da VSL. Aqui o espectador entende o problema, muda a percepção e pensa "isso faz sentido". O conteúdo precisa gerar clareza, emoção, lógica, retenção, identificação e nova percepção. O maior erro é ser superficial, genérico, sem lógica, sem mecanismo e sem quebrar crença. Se cortar essa parte e o vídeo continuar funcionando, é porque o resto está fraco.

O nome do produto continua fora desta parte. O método pode ganhar nome só na explicação do método (item g).

**a) Jeito errado x jeito certo.** Mostre primeiro por que o jeito comum falha, com exemplos concretos do cotidiano (o que a pessoa faz hoje). Depois apresente o jeito certo. É aqui que a pessoa muda a forma de pensar. Crie um inimigo concreto: o jeito antigo, o plano complicado, o que ensinaram por aí.

**b) Plano complexo x plano simples.** Compare o caminho cheio de etapas que o mercado ensina com o caminho simples que o método propõe (ex: em vez de um funil com dez peças, anúncio, página e venda). Mostre a consequência prática: o simples chega no primeiro resultado mais rápido.

**c) Comparações e analogias.** Traduza o conceito pra algo que o espectador já entende. Uma analogia boa elimina três parágrafos de explicação.

**d) Argumento incontestável.** Uma afirmação que o espectador não consegue discordar e que sustenta todo o resto da copy. Use os Argumentos Incontestáveis do resumo. Modelos: "ninguém compra de quem não entende o que vende", "tempo é o único recurso que você não recupera".

**e) Small win.** Uma micro-vitória que o espectador consegue aplicar **hoje, sem comprar nada**. Um pedaço pequeno e executável do método. Modelo: "antes de qualquer coisa, faz isso aqui: [técnica de 1 a 2 minutos que dá um resultado pequeno e visível]." O espectador testa, vê funcionar e passa a confiar no resto.

**f) Frases que ficam na cabeça e o conceito instalado.** Crie um conceito que o espectador não consegue mais esquecer e que ele repete quando fala com outra pessoa. Funciona com:
- **Nome próprio pra ideia** (princípio 2 do manual: "Nomear cria realidade").
- **Metáfora visual forte** ("quadro, furadeira e benefício" é exatamente isso).
- **Repetição estratégica** do termo de 3 a 5 vezes, em momentos diferentes.
- **Fórmula "Sempre que X, lembre que Y."** Frases nessa estrutura grudam e fazem a pessoa lembrar do conteúdo no dia a dia. Crie de 2 a 3 para o nicho, ligadas a situações que o público vive toda semana. Modelos: "Sempre que abrir o armário e não achar nada, lembre que cada peça precisa de um lugar fixo antes de qualquer compra nova." / "Sempre que pensar em comprar mais um creme, lembre que a pele madura pede o ativo certo na ordem certa."

Se o espectador termina o vídeo e não consegue resumir o conceito central numa frase, o conceito não foi instalado.

**g) Explicação do método (a furadeira).** Apresente o método em si. Mostre que faz sentido lógico, é replicável (não depende de talento individual) e é o caminho mais curto. Se o método tem nome, sigla ou etapas, mostre aqui. Se tem fluxograma, descreva o que aparece na tela.

**Teste final da Parte 5:** a pessoa sai entendendo por que continua travada? Ela precisa pensar "eu finalmente entendi por que continuo travado". Se a resposta for não, reescreva o jeito errado x jeito certo antes de seguir.

### Parte 6. Oferta

A oferta transforma desejo em decisão. Objetivo: a pessoa pensar "isso vale muito mais do que custa". O maior erro é apresentar rápido demais, sem valor percebido e sem justificar o preço. A partir daqui o produto entra pelo nome.

Monte nesta ordem:

1. **Entregáveis.** O que a pessoa recebe, cada item ligado a uma dor ou desejo do público. Mostre a plataforma por dentro quando existir (módulos, aulas, planilhas, ferramentas, comunidade): é a prova material de que está pronto pra usar. Nunca invente entregável que não existe no perfil do produto.
2. **Bônus.** O que aumenta o desejo. Cada bônus parece um produto à parte: nome próprio, o que entrega e **preço de mercado ancorado** ("Vale R$ 200 avulso. Aqui está incluído."). Bônus aumentam a percepção de valor, o desejo, a urgência e a decisão.
3. **Ancoragem.** Mostre quanto poderia custar (contratar cada profissional separado, consultoria, anos sozinho), quanto tempo a pessoa perderia tentando sozinha e quanto custa continuar no mesmo lugar.
4. **Preço.** Nunca antes do valor. Só depois da percepção de valor, da transformação e da lógica. Claro, com formas de pagamento, sem rodeio.
5. **Garantia.** Contra o medo, o risco e a insegurança. Quanto mais forte e específica, mais converte.
6. **CTA emocional.** No final, relembre o que a pessoa quer: o desejo, a transformação e o futuro desejado. Use a história (de onde o comunicador saiu) e a cena do futuro (como fica a vida da pessoa). Depois a **instrução técnica clara**: onde clicar, o que acontece depois do clique, o que esperar no checkout.

A oferta vende uma nova possibilidade de vida, além do produto. A pessoa precisa terminar a Parte 6 pensando "eu não quero continuar do jeito que estou".

### Parte 7. Perguntas e respostas

Onde você quebra objeções e reduz insegurança. Objetivo: "minha dúvida já foi respondida", "isso parece mais seguro agora". O que essa parte faz: reduzir medo, aumentar confiança, quebrar objeções e eliminar desculpas. O maior erro é responder rápido demais, sem lógica, sem empatia e sem exemplos reais.

**De onde vêm as perguntas (nessa ordem):**
1. As objeções do `idconsumidor.md` (o resumo traz as 5 principais com o argumento mais forte; para o detalhe, leia só a seção de objeções do `idconsumidor.md`).
2. O que o aluno ouve no direct, nos comentários e no suporte. Se ele não informou, pergunte uma vez: "Quais dúvidas mais aparecem no seu direct, nos comentários ou no suporte?"
3. Se ainda faltar, proponha perguntas prováveis para o público e **marque como proposta editável**.

**Três tipos de pergunta (cubra os três):**
1. **Sobre a entrega:** como funciona, como recebo o acesso, as aulas ficam gravadas, quanto tempo de acesso, tem suporte e comunidade.
2. **Sobre o resultado:** funciona pra iniciante, funciona no meu nicho, quanto tempo demora, preciso aparecer, preciso investir muito.
3. **Sobre o funcionamento:** perguntas específicas e técnicas do produto, as que mais aparecem no direct, nos comentários e no suporte.

**Como responder: os 4 porquês.** Cada resposta explica:
1. Por que o problema acontece.
2. Por que aquilo trava a pessoa.
3. Por que o método resolve.
4. Por que aquilo faz sentido para ela.

A resposta fica mais forte com exemplos reais e prints, provas e histórias, analogias e demonstrações, comparações e lógica clara. Misture lógica, emoção, empatia, prova e clareza.

**Proibido responder pedindo confiança:** "confia", "é só fazer", "vai funcionar sim". Toda resposta explica.

**Formato:** verbalize a pergunta em primeira pessoa do espectador, mostre que entendeu o lugar dele e responda pelos 4 porquês. Modelo: "Talvez você esteja pensando: 'eu nunca consegui antes, por que agora seria diferente?' Faz sentido pensar assim. O que travou até aqui foi [causa], e isso acontece porque [motivo]. O método resolve isso porque [mecanismo], e por isso funciona pra quem está exatamente onde você está."

**Fechamento depois das perguntas.** Repita o CTA em uma frase (onde clicar) e pinte a **primeira cena da nova vida**: "logo depois que você entrar, você abre a aula 1 e em 20 minutos já tem [primeiro resultado pequeno]". Essa imagem é o último empurrão.

## Quando o usuário pede peça curta (Reels ou anúncio)

VSL curta de 12 a 15 minutos usa as 7 partes completas. Para Reels ou anúncio (até 60 a 90 segundos), comprima nos elementos essenciais:
- **Promessa** (descoberta + 1 a 2 benefícios, não 6)
- **Prova** (1 caso, rápido, com número e prazo)
- **Pergunta e resposta principal** (1 só, a objeção mais provável)
- **CTA** (com instrução direta)

A história e o conteúdo viram uma única camada, um "porquê funciona" curto. O "pra quem não é" pode aparecer numa frase só.

## Regras gerais de copy (Manual da Copy)

Esta skill é uma **especialização** do Manual da Copy. Tudo abaixo se aplica a toda copy gerada aqui. Para o texto completo (15 princípios + 20 vícios), consulte `.claude/skills/revisora/references/manual-copy.md`.

### Princípios críticos para VVV

1. **Ensinar em vez de prometer.** Toda copy entrega aprendizado antes de oferecer produto. Se o espectador chega ao final sem ter aprendido nada novo, falhou.
2. **Produto não aparece no início.** Da Parte 1 à Parte 5 **não diga** "esse curso", "esse treinamento", nome do produto, "compre". Na Promessa e no Pra quem é, nem o nome do método. O espectador está ouvindo sobre ele mesmo. O produto entra na Parte 6.
3. **Nomear cria realidade.** Crie nome próprio pro método, pro problema, pra mecânica. "Negociação Terapêutica" vence "método exclusivo".
4. **Especificidade mata generalização.** "De R$ 15 mil para R$ 70 mil por projeto" vence "multiplique seus ganhos". "Antes dos 7 anos" vence "na infância".
5. **Crie um inimigo concreto.** O jeito antigo, o curso de 40 horas, o que ensinaram na faculdade, o gestor caro. Mais fácil engolir que admitir erro próprio.
6. **Argumente, não só prometa.** Toda promessa precisa de mecanismo (como funciona) + comparação antes/depois + prova curta no meio do bloco.
7. **Razão E emoção em toda peça.** Mesmo copy técnica. Engenheiro também tem coração.
8. **Quadro E Benefício.** Vender só a transformação técnica (Quadro) não basta. Defenda também a consequência (Benefício): dinheiro, reconhecimento, tempo livre, fila de espera.
9. **Dor real, não a superficial.** A primeira dor que o cliente diz raramente é a que o move. Pergunte: o que deixa ele constrangido na frente dos outros?

### Vícios proibidos (zero tolerância)

Antes de entregar, **varra a copy** procurando estes vícios. Se achar, reescreva.

1. **Travessão** em qualquer lugar do texto da copy. Use vírgula, ponto ou reformule.
2. **Ponto de exclamação.** Troque por ponto final.
3. **Estrutura "Não é X. É Y."** Afirme diretamente o que é.
4. **Frases genéricas de vendedor:** "transforme sua vida", "descubra o segredo", "método revolucionário", "não perca essa oportunidade", "você merece isso".
5. **Nome do produto, "curso", "treinamento", "compre" nas Partes 1 a 5.** Move pra Oferta.
6. **Emojis** na copy.
7. **"Mesmo que" e "sem precisar"** como muleta. Use argumento real.
8. **Headline genérica de seção:** "veja o que minhas alunas dizem", "como funciona o método", "quem sou eu". Toda transição precisa de gancho específico.
9. **Promessa sem mecanismo nem comparação.** Promessa solta é vazia.
10. **Depoimento com só elogio**, sem número, prazo ou resultado mensurável.
11. **Autoridade genérica** ("sou apaixonada pelo que faço", "estudo isso há anos" sem dizer o que rendeu).
12. **Bônus sem preço de mercado ancorado.**
13. **Venda só do Quadro, sem Benefício** (consequência emocional e financeira).
14. **Resposta que pede confiança** ("confia", "é só fazer", "vai funcionar sim").
15. **Prova, número ou depoimento inventado.**

A lista completa (20 vícios + correções) está na Parte 3 de `.claude/skills/revisora/references/manual-copy.md`.

## Checklist de entrega. Rode antes de mostrar a copy

Esta checagem é **obrigatória**. Não entregue copy ao usuário sem ter passado por todos os blocos. O checklist completo está em `.claude/skills/revisora/references/manual-copy.md` Parte 4. Versão mínima pra VVV:

**Bloco A. Vícios absolutos:**
- [ ] Zero travessões
- [ ] Zero pontos de exclamação
- [ ] Zero "Não é X. É Y."
- [ ] Zero "mesmo que" / "sem precisar" como muleta
- [ ] Zero emojis
- [ ] Nome do produto, "curso" e "compre" ausentes das Partes 1 a 5; nome do método ausente das Partes 1 e 2
- [ ] Zero "confia" / "é só fazer" nas respostas

**Bloco B. Argumento e especificidade:**
- [ ] Toda promessa tem número, prazo ou cenário concreto
- [ ] Copy ensina ou avisa, não vende
- [ ] Zero lero-lero genérico de nicho
- [ ] Pelo menos um conceito tem nome próprio
- [ ] Nenhuma prova, número ou depoimento inventado

**Bloco C. Estrutura VVV:**
- [ ] Formato e duração batem com a faixa de ticket (meta de palavras como estimativa)
- [ ] Inimigo concreto identificado
- [ ] Razão E emoção presentes
- [ ] Quadro E Benefício defendidos
- [ ] Dor real (não a superficial)
- [ ] Bônus ancorados em preço de mercado
- [ ] Preço aparece só depois dos entregáveis, bônus e ancoragem

**Bloco D. As 7 partes:**
- [ ] As 7 partes presentes, na ordem: Promessa, Pra quem é, Prova, História, Conteúdo, Oferta, Perguntas e respostas
- [ ] Promessa tem descoberta + promessa emocional + promessa racional
- [ ] Pra quem é tem "pra quem é" **e** "pra quem não é"
- [ ] Toda prova passa no teste "número, cena e virada" (pelo menos dois dos três)
- [ ] História montada da sumária para a cênica, com a jornada dor, tentativa, frustração, descoberta e transformação (ou estrutura alternativa justificada)
- [ ] Conteúdo tem jeito errado x jeito certo, plano complexo x simples, small win, argumento incontestável e pelo menos uma frase "Sempre que X, lembre que Y"
- [ ] Teste final do Conteúdo: a pessoa sai entendendo por que continua travada
- [ ] CTA emocional relembra o desejo e o futuro, seguido da instrução técnica
- [ ] Perguntas e respostas cobre entrega, resultado e funcionamento, cada resposta pelos 4 porquês
- [ ] Fechamento pinta a primeira cena da nova vida

Se algum item falhar, **reescreva o trecho antes de entregar**. Não avise o usuário que falhou. Apenas entregue a versão corrigida.

## O que evitar

- Linguagem genérica de guru ("você vai destravar", "transformação radical").
- Promessas sem premissa que as sustente.
- Prometer o curso no lugar da descoberta.
- Depoimentos sem rosto, número ou contexto.
- CTA escondido ou tímido. Se a oferta é boa, peça.
- Revelar o preço antes de construir o valor.
- Falar do produto antes de falar do problema.
- Instalar um conceito sem repetir o termo ao longo do vídeo (instalar pede repetição).
- Responder uma objeção sem verbalizar a pergunta primeiro (se não nomeia a dúvida, não quebra).
