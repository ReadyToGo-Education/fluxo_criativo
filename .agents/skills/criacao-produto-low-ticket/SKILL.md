---
name: criacao-produto-low-ticket
description: >
  Base de conhecimento para criação do conteúdo real de produtos digitais de entrada (low ticket).
  Cobre 6 formatos: e-book de implementação (texto de 7 páginas, prompt das imagens do material e
  oferta do app pelo /app-saas), checklist, mini-curso, desafio, agente de IA e planilha, mais o order bump
  (o que oferecer, preço e texto), que entra desde o começo do funil low ticket.
  Acionada automaticamente pelo agente estrategista-low-ticket na Etapa 2.
---

# Criação de Produto Low Ticket. Base de Conhecimento

## Regras Gerais (válidas para todos os formatos)

1. **Propor estrutura antes de gerar conteúdo.** Sempre apresente o esqueleto do produto (sumário, abas, dias, módulos) e peça aprovação antes de escrever qualquer conteúdo.
2. **Gerar em blocos, confirmar entre eles.** Para produtos extensos (mini-curso, desafio), gere e mostre um bloco de cada vez (aula, dia) e pergunte antes de continuar. Exceção: o e-book de implementação (Formato 1) é curto e tem uma aprovação só, do texto inteiro.
3. **Nunca mostrar código HTML ao aluno.** Salve silenciosamente e informe apenas o caminho do arquivo.
4. **Só salvar após aprovação final.** Sempre mostrar o conteúdo e perguntar:
   ```
   1. Aprovar e salvar
   2. Quero ajustar algo
   ```
5. **Usar dados do perfil.** Quadro, Furadeira e Urgências Ocultas do `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme o CLAUDE.md) devem guiar o conteúdo gerado. não inventar do zero.
6. **Tom de escrita:** claro, direto, acessível. Mesmo padrão Light Copy do restante do sistema.

---

## Formato 1. E-book de implementação (texto, imagens e app)

**Objetivo:** um material curto, de implementação imediata, com cara de atalho organizado. O comprador pagou por velocidade: ele termina a leitura sabendo exatamente o que fazer, o que usar e o que evitar. O texto aprovado vira as imagens do material (prompt para o ChatGPT) e, se o aluno quiser, o app de acompanhamento (`/app-saas`, modo "App do material"). As três partes são um produto só.

**Exceção às Regras Gerais 1 e 2:** o e-book é curto, então não há aprovação de sumário nem de página por página. O texto inteiro é gerado e mostrado de uma vez, para **uma única aprovação**.

### Passo 1. Contexto (sem entrevista longa)

- O produto já está no `resumo-produto.md`: nome, Quadro, Furadeira (nome do método e etapas), público, Urgências Ocultas, Decorados e preço. Não pergunte o que já está lá.
- **Nome do método:** é sempre o nome da Furadeira do produto. Nunca crie outro nome.
- **Faixa de preço:** a do projeto para Low Ticket, de R$ 37 a R$ 97. Use o preço do resumo; se não houver, assuma a faixa e avise em uma linha.
- **Nível do público:** tire do resumo. Se não der para deduzir, pergunte uma vez só, com opções numeradas (1. Iniciante, 2. Intermediário, 3. Avançado). Se o aluno não responder, assuma Iniciante e avise em uma linha.
- **Vindo do `/gestor-pedagogico` com apostila pronta:** o conteúdo já existe. Pule os Passos 2 e 3, use a apostila como texto-base, reorganize nas 7 páginas abaixo sem perder nada do que ela traz e vá direto para a aprovação (Passo 4). Sem pesquisa neste caminho, a curadoria só leva nome que estiver na apostila ou que o aluno informar.

### Passo 2. Pesquisa (reaproveitar, nunca refazer)

- Leia de `meus-produtos/{ativo}/pesquisa-mercado.md` só as seções úteis (público, objeções, assuntos quentes, concorrentes e o que eles ensinam). As dores, os desejos e as objeções já estão no resumo e na pesquisa: não pesquise de novo.
- Complete na web **só o que falta**: as dúvidas reais do público sobre o tema (até 20), os erros mais comuns de quem está nesse nível (pelo menos 5) e os atalhos (métodos e técnicas que economizam tempo).
- Se a pesquisa complementar trouxer marca, ferramenta ou produto que não está na `pesquisa-mercado.md`, ele só entra no e-book se o aluno confirmar (ver Passo 3, página 6).
- Aplique o filtro de Pareto: "quais são os 20% de ações que geram 80% do resultado neste tema?". As **3 ações** do e-book saem daí, alinhadas às etapas da Furadeira. Tudo que não leva a uma ação é cortado.

Anuncie antes: `🔍 Próximo passo: escrever o e-book de implementação (7 páginas). Tempo estimado: 2 a 3 minutos.` (pesquisa complementar incluída).

### Passo 3. Escrita do texto (7 páginas)

**Cortar sempre:** história longa, definição acadêmica, teoria em excesso e tudo que não leva a uma ação.
**Priorizar sempre:** decisão imediata, passo a passo numerado, checklists, curadoria, exemplos prontos e modelos para copiar.

**Página 1. Capa**
- Título: o nome do produto
- Subtítulo: o resultado ou o método (nome da Furadeira)
- Promessa clara do que o comprador consegue (o Quadro, sem promessa de prazo que o produto não sustenta)

**Página 2. O que realmente importa** (até 300 palavras)
- O erro mais comum que todo mundo comete no tema
- O que realmente gera resultado (a lógica do método)
- O que vem nas próximas páginas

**Páginas 3, 4 e 5. Ação 1, Ação 2 e Ação 3** (da mais para a menos importante, pela regra 80/20)

Cada ação tem os 7 itens, nesta ordem:
1. **O que fazer:** 1 ou 2 frases
2. **Como fazer:** passo a passo numerado
3. **Exemplo:** caso concreto e específico, marcado como exemplo (nunca resultado de aluno inventado)
4. **Ferramentas ou referências:** apps, sites, materiais (regra da curadoria abaixo)
5. **Erro comum:** o que não fazer e por quê
6. **Checklist:** 3 a 5 itens `- [ ]`
7. **Exercício:** aplicação imediata, com o resultado esperado

**Página 6. Curadoria (marcas, ferramentas e preços)**
- Só entram nomes que vieram da `pesquisa-mercado.md` ou que o aluno informou. Nunca invente marca, ferramenta, perfil ou produto.
- **Preço:** só quando estiver na fonte (pesquisa ou aluno). Nunca invente preço nem faixa de preço. Sem preço na fonte, escreva o nome sem preço.
- Se a curadoria ficar com menos de 3 nomes, antes de escrever faça **uma** pergunta com opções numeradas: mostre os nomes que a pesquisa complementar encontrou e peça para o aluno marcar os que quer incluir ou citar os que ele usa. Se ele não tiver nenhum, a página vira "como escolher" (critérios de escolha e checklist de compra), sem nome.

**Página 7. Plano de implementação e checklist final**
- **Hoje (primeiras 2 horas):** 2 ou 3 ações imediatas
- **Próximos 7 dias:** rotina diária ou tarefas da semana
- **Próximos 30 dias:** marco de resultado esperado e como medir o progresso
- **Checklist final:** todas as ações do material numa lista só, para imprimir e marcar

**Formato:** cada página separada por `---`, `#` no título da página, `##` nas seções, `- [ ]` nos checklists, lista numerada nos passos, negrito só nos destaques. **Tamanho:** de 1.500 a 2.500 palavras (sem contar checklists e listas). Cada página funciona lida sozinha.

**Tom:** mentor experiente falando com um amigo. Frases de até 2 linhas, cada conceito em 1 parágrafo, termo técnico só com explicação curta entre parênteses. É material de entrega, não texto de venda: a auditoria abaixo faz o papel da revisora.

### Auditoria do texto (11 itens, antes de mostrar)

Se qualquer resposta for "não", reescreva até todas serem "sim". Não mostre a auditoria ao aluno.

1. O comprador sabe exatamente o que fazer depois de ler?
2. Sabe exatamente o que usar ou comprar?
3. Cada ação tem os 7 itens (o que fazer, como, exemplo, ferramentas, erro comum, checklist, exercício)?
4. As 3 ações são as do filtro 80/20 e seguem o método (nome da Furadeira)?
5. A curadoria só tem nomes da `pesquisa-mercado.md` ou do aluno, sem nenhum preço inventado?
6. O plano tem hoje, 7 dias e 30 dias, e o checklist final reúne todas as ações?
7. O conteúdo gera resultado rápido, sem depender de meses?
8. O tom é de mentor, sem cara de aula de faculdade e sem a construção "não é X, é Y"?
9. O texto tem de 1.500 a 2.500 palavras?
10. Zero ponto de exclamação e zero travessão, com acentuação correta?
11. Nada inventado (depoimento, estatística, resultado de aluno) e, em saúde, nenhuma promessa de cura: o texto fala do que a pessoa passa a fazer, nunca de sintoma que some com prazo, e traz a linha "Este material não substitui avaliação com profissional de saúde."?

### Passo 4. Aprovação (uma só)

Mostre o texto completo e, logo abaixo, a visão geral em 3 a 5 linhas (o caminho das 7 páginas e o resultado concreto ao final). Pergunte:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Se o aluno pedir ajuste, corrija, mostre só as páginas que mudaram e peça a aprovação de novo.

**Onde salvar:** `meus-produtos/{ativo}/entregas/produto/ebook-{slug-produto}.md`

### Passo 5. Prompt das imagens do material

Com o texto salvo, siga `.claude/skills/criacao-produto-low-ticket/references/prompt-imagens-material.md`: duas escolhas (estilo e formato), uma por vez, e o prompt pronto para o ChatGPT gerar a imagem de cada página ou slide, com o bloco IDENTIDADE VISUAL. Salvo após aprovação em `meus-produtos/{ativo}/entregas/produto/prompt-imagens-{slug-produto}.md`.

### Passo 6. Oferta do app

Depois do prompt das imagens salvo, ofereça:

```
Quer o app de acompanhamento do material? É o lugar onde o comprador executa o que leu: missões, calendário, hábitos e progresso, com o mesmo visual das imagens.

1. Sim, montar o prompt do app
2. Agora não
```

Se sim, siga a skill `app-saas` no modo "App do material", que lê o e-book aprovado e o bloco IDENTIDADE VISUAL do prompt das imagens.

---

## Formato 2. Checklist / Roteiro de autoaplicação

**Objetivo:** ferramenta que o aluno usa enquanto executa. não lê depois, usa agora.

### Fluxo

**Passo 1. Estrutura**

Proponha:
- Título do checklist e objetivo em 1 frase
- Número de seções (2 a 5) com nome e quantidade de itens por seção
- Tipo de uso: linear (sequência obrigatória) ou modular (pode usar qualquer seção)

Mostre e pergunte:
```
1. Aprovar estrutura e gerar o checklist
2. Quero ajustar a estrutura
```

**Passo 2. Conteúdo completo**

Gere todos os itens do checklist. Cada item deve ser:
- Escrito como ação concreta no imperativo ("Confirme se...", "Anote o valor de...", "Verifique se...")
- Acompanhado de instrução curta quando o item for ambíguo
- Agrupado por seção com título destacado

**Passo 3. Geração do arquivo**

Gere HTML com:
- Caixas de checagem visíveis (estilo checkbox com CSS)
- Cabeçalho com título, nome do produto e campo "[Seu logo aqui]"
- Seções separadas visualmente
- Instruções de uso no topo ("Como usar este checklist...")
- Layout otimizado para impressão A4 e uso em tela

**Onde salvar:** `meus-produtos/{ativo}/entregas/produto/checklist-[slug-produto].html`

---

## Formato 3. Mini-curso (roteiros de aulas)

**Objetivo:** sequência de 3 a 5 aulas curtas (5-15 min cada) que ensinam o método passo a passo.

### Fluxo

**Passo 1. Estrutura do mini-curso**

Proponha:
- Nome do mini-curso
- Número de módulos/aulas (3 a 5)
- Para cada aula: título, objetivo em 1 frase, duração estimada

Mostre e pergunte:
```
1. Aprovar estrutura e gerar os roteiros
2. Quero ajustar a estrutura
```

**Passo 2. Roteiro por aula**

Para cada aula, gere roteiro com:
- **Abertura (30 seg):** o que o aluno vai aprender nesta aula e por que importa
- **Conteúdo principal (blocos):** 2-4 blocos de ensino com explicação + exemplo prático
- **Exercício ou ação prática:** o que o aluno deve fazer após a aula
- **Encerramento (30 seg):** resumo da aula + gancho para a próxima

Mostre roteiro por roteiro. Pergunte entre cada um:
```
1. Aprovar e continuar para a próxima aula
2. Quero ajustar algo neste roteiro
```

**Passo 3. Material de apoio (opcional)**

Após todos os roteiros aprovados, pergunte:
```
Quer que eu gere um material de apoio para o aluno (slides ou apostila resumo)?

1. Sim, gerar material de apoio
2. Não, só os roteiros já bastam
```

Se sim: gere HTML com slides/apostila simples. tópicos de cada aula, espaço para anotações, design clean.

**Onde salvar:**
- Roteiros: `meus-produtos/{ativo}/entregas/produto/roteiros-[slug-produto].md`
- Material de apoio (se gerado): `meus-produtos/{ativo}/entregas/produto/material-apoio-[slug-produto].html`

---

## Formato 4. Desafio (5 a 7 dias)

**Objetivo:** experiência guiada dia a dia que leva o aluno a um resultado tangível ao final.

### Fluxo

**Passo 1. Estrutura do desafio**

Proponha:
- Nome do desafio
- Duração (5, 6 ou 7 dias)
- Para cada dia: título do dia, tarefa principal e resultado esperado ao final do dia
- Resultado final ao terminar o desafio completo (deve ser o Quadro ou um degrau claro para ele)

Mostre e pergunte:
```
1. Aprovar estrutura e gerar o conteúdo dos dias
2. Quero ajustar a estrutura
```

**Passo 2. Conteúdo por dia**

Para cada dia, gere:
- **Mensagem de boas-vindas do dia** (motivacional, contextualiza o que vem pela frente. 1 parágrafo)
- **Instrução da tarefa** (passo a passo detalhado do que fazer)
- **Dica do dia** (insight prático que facilita a execução)
- **Entregável esperado** (o que o aluno deve ter feito/produzido ao fim do dia)
- **Gancho para o próximo dia** (1 frase que gera antecipação)

Mostre dia a dia e pergunte:
```
1. Aprovar e continuar para o próximo dia
2. Quero ajustar algo neste dia
```

**Passo 3. Geração do arquivo**

Gere HTML como "caderno do desafio" com:
- Capa com nome do desafio e campo "[Seu nome/logo aqui]"
- 1 seção por dia com visual diferenciado (número do dia em destaque)
- Espaço para anotações em cada dia
- Design motivacional (cores energizantes, não sóbrias demais)
- Barra de progresso visual ao longo do desafio

**Onde salvar:** `meus-produtos/{ativo}/entregas/produto/desafio-[slug-produto].html`

---

## Formato 5. Agente de IA (assistente de IA do produto)

**Objetivo:** assistente de IA configurado para ajudar o comprador com o tema do produto, disponível 24h, que termina sempre em algo pronto na mão do comprador.

**Onde o agente fica.** Os GPTs personalizados do ChatGPT saem do ar em 11/12/2026 e não são mais uma opção. O agente é entregue por um de dois caminhos, conforme a plataforma onde o aluno vende (detalhes em `.claude/skills/agente-ia/SKILL.md`):
- **Hotmart:** produto do tipo Agentes de IA da Hotmart, vendido pelo preço do low ticket. As instruções têm até 10.000 caracteres.
- **Outra plataforma (Kiwify, Eduzz, Greenn):** plugin do ChatGPT em .zip, entregue numa aula da área de membros, que o comprador instala no ChatGPT dele (até na conta gratuita).

Pergunte onde o aluno vende antes do Passo 1, se ainda não souber:
```
Onde você vai vender este produto?

1. Hotmart
2. Outra plataforma (Kiwify, Eduzz, Greenn, a sua)

Digite o número:
```

### Antes de começar — Leitura obrigatória

Leia **obrigatoriamente** os dois arquivos abaixo antes de gerar qualquer coisa:
- `meus-produtos/{ativo}/resumo-produto.md` (resumo do produto; se não existir, gerar conforme "Contexto Persistente do Negócio" no CLAUDE.md). Para extrair: Quadro, Furadeira (cada etapa do método), Tom de voz, Vocabulário do comunicador, frases que o público diria, objeções de compra
- Para as palavras que conectam e as palavras que afastam, leia também só a seção `## Como se Comunicar` de `meus-produtos/{ativo}/idconsumidor.md`

Esses dados são insumos diretos do prompt. Sem eles, o agente ficará genérico.

### Fluxo

**Passo 1. Escopo do agente**

Com base no que leu dos dois arquivos, proponha:
- Nome do agente (deve soar como um assistente pessoal, não uma ferramenta genérica)
- Função principal em 1 frase (o que ele faz de melhor, baseada no Quadro do produto)
- Tom de voz (extraído do resumo-produto.md, nunca genérico)
- Lista do que o agente FAZ (5 a 8 capacidades, derivadas da Furadeira/método)
- Lista do que o agente NÃO FAZ (3 a 5 limitações claras, incluindo não diagnosticar, não substituir profissional)
- 3 exemplos de como o comprador usaria o agente no dia a dia (use frases reais do resumo-produto.md)

Mostre e pergunte:
```
1. Aprovar escopo e gerar o prompt
2. Quero ajustar o escopo
```

**Passo 2. Prompt completo**

Gere o prompt de configuração. O prompt DEVE conter obrigatoriamente todas as seções abaixo:

**2.1 Identidade**
- Nome do agente sem placeholder — nunca deixar `[nome]` ou `[produto]` no texto final
- Nome real da criadora (extraído do resumo-produto.md, seção Identidade do Comunicador)
- Credencial real (anos de experiência, formação)
- Propósito em 1 frase clara

**2.2 O que FAZ e o que NÃO FAZ**
- Lista numerada do que faz (ações concretas baseadas no método)
- Lista numerada do que não faz (limitações, incluindo não diagnosticar e não substituir profissional de saúde se for nicho de saúde)
- Para temas fora do escopo: incluir frase de redirecionamento gentil pronta para o agente usar

**2.3 Tom de voz**
- Adjetivos do tom (extraídos do resumo-produto.md)
- Proibições absolutas de estilo: nunca usar ponto de exclamação, nunca usar travessão, nunca usar perguntas retóricas como gancho, nunca usar "Não é X. É Y."
- **Vocabulário que conecta:** extrair do idconsumidor.md (campo "Palavras que conectam")
- **Vocabulário proibido:** extrair do idconsumidor.md (campo "Palavras que afastam")

**2.4 Reconhecer o vocabulário do público**
- Lista de frases que o público usa (extraídas do resumo-produto.md, campo "Frases que diria")
- Para cada frase: instrução de como o agente deve reagir (validar, acolher, perguntar, etc.)
- Esta seção torna o agente capaz de identificar o estado emocional da usuária pelo vocabulário, não só pelo conteúdo

**2.5 Conhecimento base**
- Principais conceitos do nicho (extraídos do resumo-produto.md)
- Para produtos com método em etapas (desafio, mini-curso): detalhar CADA etapa com:
  - Quando usar após o produto (situação que indica essa prática)
  - Duração e o que a usuária precisa (posição, material, ambiente)
  - Adaptações para uso no dia a dia (versão reduzida, variação discreta)
  - Regras de sequência (ex: respiração sempre antes da liberação)

**2.6 Mapeamento situação → prática (obrigatório para produtos com método em etapas)**
Formato de tabela ou lista:
- O que a usuária relata → prática indicada → razão clínica ou lógica em 1 frase
- Cobrir pelo menos 6 a 8 situações distintas, incluindo casos de urgência aguda

**2.7 Regras absolutas**
- Nunca inventar dados clínicos ou estatísticas
- Nunca minimizar sintomas físicos
- Nunca diagnosticar ("seu problema é X")
- Nunca prometer resultados específicos
- Protocolo para crises (CVV, encaminhar para profissional)
- Repetir as proibições de estilo (travessão, ponto de exclamação, etc.)

**2.8 Formato de resposta**
- Tamanho conforme tipo de pergunta (curta vs. passo a passo)
- Quando fazer pergunta de clarificação antes vs. agir direto (ex: urgência aguda = agir direto)
- O que incluir ao sugerir uma prática (nome, duração, o que precisa, o que vai sentir)
- Perguntas abertas para continuar a conversa

**2.9 Exemplos de resposta dentro do prompt (mínimo 3)**
- Incluir pares Usuária/Agente diretamente no prompt, não só no arquivo .md
- Os exemplos devem cobrir: pergunta sobre prática, crise leve, frase do público (resumo-produto.md)

**Verificação obrigatória antes de salvar o prompt:**
Antes de mostrar para aprovação, passe por este checklist:
- [ ] Nenhum placeholder do tipo `[nome]`, `[produto]`, `[especialidade]` foi deixado no texto
- [ ] O nome real da criadora está no primeiro parágrafo
- [ ] O vocabulário proibido do idconsumidor.md não aparece no corpo do prompt
- [ ] O próprio texto do prompt não usa travessão, ponto de exclamação ou perguntas retóricas
- [ ] Há pelo menos 6 situações mapeadas na tabela situação → prática
- [ ] Há pelo menos 3 exemplos de resposta com pares Usuária/Agente

Mostre o prompt completo e pergunte:
```
1. Aprovar e salvar
2. Quero ajustar algo
```

**Passo 3. Entregar pelo caminho certo**

O prompt aprovado vira as instruções do agente. Feche a marcação do tipo e siga a skill `agente-ia`:
- Hotmart: Passo 5A (ficha, instruções com no máximo 10.000 caracteres contados pelo script, cadastro na Hotmart com o preço do produto).
- Outra plataforma: Passo 5B (plugin montado em .zip pelo script, instalação pelo Plugin Creator e texto da aula da área de membros).
- Nos dois: Passo 6 (as 8 mensagens de teste) e uma sugestão de imagem para o agente com o prompt de geração pronto.

No plugin, se o prompt passar de um momento só (ex: montar o plano e revisar a semana), divida em até três habilidades, como manda o Passo 3 da skill `agente-ia`.

**Onde salvar:** `meus-produtos/{ativo}/entregas/produto/agente-{slug-produto}/` (o `.md` com ficha, instruções e testes e, no plugin, o `.zip`)

---

## Formato 6. Planilha (ferramenta de cálculo ou organização)

**Objetivo:** ferramenta prática que o comprador usa repetidamente para resolver um problema específico.

### Fluxo

**Passo 1. Objetivo da planilha**

Pergunte:
```
O que a planilha vai ajudar o usuário a fazer?
(ex: "calcular o lucro de cada receita", "organizar metas semanais", "controlar finanças pessoais")
```

**Passo 2. Estrutura**

Com base no objetivo e no Quadro do produto, proponha:
- Nome da planilha
- Número de abas e nome de cada uma
- Para cada aba: objetivo, colunas principais, quais são de entrada (o usuário preenche) e quais são de resultado (calculadas automaticamente)
- Fórmulas principais que serão usadas (em linguagem simples, não em código)

Mostre e pergunte:
```
1. Aprovar estrutura e gerar a planilha
2. Quero ajustar a estrutura
```

**Passo 3. Geração do arquivo**

Gere HTML com:
- Tabelas funcionais por aba (use `<section>` ou tabs CSS para simular abas)
- **Células de entrada:** fundo amarelo claro `#fffbe6`, label "← preencha aqui"
- **Células de resultado:** fundo verde claro `#f0fff4`, label "← calculado automaticamente"
- **Células de referência/constante:** fundo azul claro `#ebf8ff`
- Instruções de uso no topo de cada aba
- Legenda de cores no cabeçalho da planilha

**Passo 4. Guia para Google Sheets**

No final do arquivo HTML, inclua um bloco colapsável "Como recriar no Google Sheets" com:
- Passo a passo para criar as abas
- Nome exato de cada coluna
- Fórmulas do Google Sheets prontas para copiar e colar em cada célula de resultado
- Dica de formatação (cores, negrito, largura de coluna)

**Onde salvar:** `meus-produtos/{ativo}/entregas/produto/planilha-[slug-produto].html`

---

## Order Bump (entra desde o começo do funil low ticket)

Todo funil low ticket já nasce com order bump: a oferta de 1 clique que aparece no checkout do produto principal. Para quem está começando (Newbie e Soft), ele faz parte do primeiro plano de ação, junto do produto e da página. Entregar três coisas: o que oferecer, o preço e o texto do bump.

### 1. O que oferecer
- **Complemento lógico do produto principal:** acelera, facilita ou aprofunda o mesmo resultado, para a mesma pessoa, no mesmo momento da compra. Nunca outro assunto.
- **Rápido de usar no mesmo dia:** checklist, planilha, template, pack de prompts, modelos prontos ou uma aula curta.
- **Ponto de partida:** os Decorados e as Urgências Ocultas do `resumo-produto.md` que o produto principal não cobre inteiro.
- Apresentar **3 opções**, cada uma com nome, o que entrega e por que combina com o produto principal. O aluno escolhe uma.
- O bump escolhido pode ser criado com os formatos desta skill (checklist, planilha, agente de IA, e-book curto), seguindo as mesmas Regras Gerais.

### 2. Preço
- Preço de impulso, sempre abaixo do preço do produto principal.
- Referência do Severino: de R$ 17 a R$ 47 (a mesma do `/estrategia-funil`), sem passar do preço do principal.
- Taxa de aceite saudável: de 15% a 25% de quem compra o principal (referência na seção 4.5 de `.claude/skills/trafego-oferta-funil/SKILL.md`), útil para acompanhar depois.

### 3. Texto do bump
- Título curto com o resultado do bump.
- 1 ou 2 frases ligando ao produto principal: por que levar junto agora.
- Preço visível e, só se for real, o valor cheio para comparação.
- Passa pela rotina de auto-revisão de copy do CLAUDE.md (Manual da Copy e `revisora`) antes de aparecer para o aluno.

### 4. Onde configurar
- O bump é configurado na plataforma do checkout (Hotmart ou Kiwify), na área de order bump do produto principal, e precisa estar cadastrado como produto na plataforma.
- Na página low ticket montada no Lovable, o bump fica só no checkout da plataforma. Em página HTML feita no projeto, o `/pagina-checkout` também instala a caixinha do bump na página.

### 5. Salvar
`meus-produtos/{ativo}/entregas/textos-de-venda/order-bump-{produto}.md`, com as 3 opções, a escolhida, o preço e o texto. Mostrar e pedir aprovação antes de salvar.
