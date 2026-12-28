---
name: "source-command-estrategia-lancamento"
description: "Planejar lançamento ou evento completo. cronograma, estrutura de pico de vendas, comunicação pré-evento, pitch e oferta. Baseado nas metodologias VTSD e C10X."
---

# source-command-estrategia-lancamento

Use esta skill quando o usuário pedir o comando `/estrategia-lancamento` do workshop (ou `estrategia-lancamento`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/estrategia-lancamento.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Lançamento. Planejamento Completo de Evento

Planeja lançamento ou evento usando a estrutura C10X (High Ticket via eventos) e Pico de Vendas do VTSD.

## Usage

```
/estrategia-lancamento
```

## O Que Fazer

### 1. Contexto
Leia `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme o CLAUDE.md).

### 2. Entrevista (UMA pergunta por vez, com progresso visual)

**Bloco 1/6. Tipo de Evento:**
```
Qual tipo de evento?

1. Retiro Online (imersão de 1-3 dias)
2. Webinar/Aula ao vivo (evento único com pitch)
3. Lançamento clássico (CPLs + abertura de carrinho)
4. Desafio (3-7 dias com missões)

Digite o número:
```

```
--- Bloco 1/6 concluído ---
Evento: [tipo escolhido]
Próximo: Data
---
```

Se o aluno escolher a opção 2 e quiser o roteiro da aula escrito, indique o `/fluxo-copia-e-cola-2026:roteiro-aula-que-vende` para essa parte. Ele também serve para trocar a VSL por uma aula no funil perpétuo.

**Bloco 2/6. Data:**
```
Qual a data planejada para o evento?
(ex: "15 de abril de 2026", "daqui 30 dias", "ainda não defini")
```

```
--- Bloco 2/6 concluído ---
Evento: [tipo]
Data: [data]
Próximo: Metas
---
```

**Bloco 3/6. Metas:**
```
Qual a meta de participantes e de vendas?
(ex: "500 inscritos, meta de R$50k em vendas")
```

```
--- Bloco 3/6 concluído ---
Evento: [tipo]
Data: [data]
Meta: [participantes] inscritos, R$ [valor] em vendas
Próximo: Orçamento
---
```

**Bloco 4/6. Orçamento:**
```
Qual o orçamento de tráfego para o evento?
(ex: "R$2.000", "R$5.000", "ainda não defini")
```

```
--- Bloco 4/6 concluído ---
Evento: [tipo]
Meta: [participantes] inscritos, R$ [valor] em vendas
Orçamento: R$ [valor]
Próximo: Plano B (sem live, Análise de MQL)
---
```

**Bloco 5/6. Plano B para pouca gente ao vivo:**

Só para evento com live (opções 1, 2 e 4 do Bloco 1, e o Lançamento clássico quando tiver live de abertura de carrinho). Sem live, pule este bloco.

```
Com quantas pessoas ao vivo ainda vale fazer a live?
Abaixo desse número, o plano troca a live por vídeo gravado.
(ex: "30 pessoas", "50 pessoas", "não sei, me ajuda a pensar")
```

Se o aluno não souber, explique que o sinal costuma aparecer antes: orçamento pequeno de captação e poucos inscritos na véspera. Peça um número mesmo assim, porque é ele que dispara o plano B. Nunca invente o número nem uma taxa de comparecimento.

**Bloco 6/6. Análise de MQL (para todos):**

Antes de perguntar, procure no `idconsumidor.md` do produto ativo a seção `## Lead que mais compra (análise de MQL)` (busque só o título e leia só essa seção, nunca o arquivo inteiro). Se ela existir, não pergunte: confirme numa linha ("Encontrei a análise de quem mais compra no seu produto: [frase do MQL]. Vou usar no plano.") e siga para a confirmação.

Sem a seção, pergunte:
```
Você já fez a análise de quais leads mais compram (MQL) em lançamentos anteriores?

1. Já fiz, está salva no produto
2. Ainda não

Digite o número:
```

Se o aluno responder 1 e a seção não estiver no `idconsumidor.md`, procure a leitura mais recente em `meus-produtos/{ativo}/entregas/trafego/mql/analise-mql-*.md` e use a frase do MQL e os perfis de lá. Se nenhuma das duas existir, siga como "Ainda não".

```
--- Bloco 6/6 concluído ---
Análise de MQL: [já feita: frase do MQL | ainda não]
Próximo: Confirmação
---
```

**Confirmação antes de gerar:**
```
Resumo do lançamento:
- Tipo: [tipo de evento]
- Data: [data]
- Meta: [participantes] inscritos, R$ [valor] vendas
- Orçamento: R$ [valor]
- Plano B: abaixo de [número] pessoas ao vivo, troca a live por vídeo gravado (ou "sem live")
- Análise de MQL: [já feita, o plano ganha a seção "Plano por perfil" | ainda não, o plano prepara os dados para a primeira análise]

1. Tudo certo, pode gerar
2. Quero ajustar algo
```

### 3. Geração

**Estrutura do Plano:**

1. **Big Idea do Evento (C10X):**
   - Promessa do evento
   - Mote (máx 5 palavras, memorável)
   - Oferta do evento

2. **Cronograma completo:**
   - Comunicação pré-evento (WhatsApp + Email)
   - Agenda do evento
   - Abertura de carrinho
   - Fechamento

3. **Materiais necessários:**
   - Página de inscrição
   - Sequência de emails (convite → lembrete → carrinho)
   - Anúncios de captação
   - Script do pitch
   - Página de vendas

4. **Estrutura de Campanha:**
   - Campanha 1: Aquisição (cadastros)
   - Campanha 2: Remarketing
   - Métricas de acompanhamento

5. **Plano B: pouca gente ao vivo** (só para evento com live):
   - **Ponto de decisão:** na véspera da live, compare os inscritos e a previsão de quem vai estar ao vivo com o número do Bloco 5. Abaixo dele, siga o plano B. Fazer a live do pitch para poucas pessoas gasta a melhor apresentação com quase ninguém.
   - **Vídeo gravado no lugar da live:** grave o conteúdo e o pitch e mande o vídeo para todos os inscritos, com o mesmo prazo da oferta. O vídeo é apresentado como gravado: nunca dizer que é ao vivo.
   - **Remarketing:** trechos do vídeo e da oferta para quem se inscreveu e para quem viu o vídeo, durante o carrinho aberto.
   - **Atendimento um a um:** com pouca gente, falar com cada inscrito vende mais que a live. Só entra quando o preço do produto (do resumo) passa de R$ 97: no low ticket, a conversa individual custa mais que a margem da venda, então ali o plano B fica só no vídeo e no remarketing. No middle ticket, conversa individual no WhatsApp ou call; no high ticket, call individual com cada inscrito.
   - **Mensagens prontas:** o aviso aos inscritos de que o conteúdo chega em vídeo e o convite para o atendimento individual (quando couber), no Light Copy.

6. **Análise de MQL** (conforme o Bloco 6):
   - **Ainda não fez a análise:** o plano ganha um item só. Colocar uma pesquisa curta na página de confirmação da inscrição, ligada à UTM de origem do lead, para a próxima análise ter dados. Depois do carrinho fechado, rodar o `/fluxo-copia-e-cola-2026:analise-mql`. Nada além disso.
   - **Já fez a análise:** o plano ganha a seção **Plano por perfil**, usando os perfis e a frase do MQL:
     - **Pesquisa embutida na página de confirmação,** ligada à UTM de origem, para saber o perfil de cada inscrito e alimentar a próxima análise.
     - **Lembretes diferentes por perfil antes das aulas:** cada perfil recebe a mensagem com o argumento que pesa para ele.
     - **Criativo de antecipação só para quem já se inscreveu:** público de inscritos, com a ideia "você já se inscreveu, não perca a parte mais importante".
     - **Um material ou ferramenta por aula que valha o ingresso:** tratar o lançamento gratuito como se o ingresso fosse pago, para quem assiste sentir que já saiu com algo de valor.
     - **Recuperação de quem não comprou:** o comercial usa o perfil do lead para escolher a abordagem e o argumento da conversa.

### 4. Salvar
`meus-produtos/{ativo}/entregas/textos-de-venda/lancamento-[evento].md`

### 5. Próximo Passo
"Plano salvo. Comece criando os materiais: `/copy-pagina` para a página do evento e `/copy-anuncio` para os anúncios de aquecimento."
