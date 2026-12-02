# Referência: Questionário Completo de Calibração VSL (21 Perguntas)

Este arquivo contém o questionário completo de calibração usado para gerar o perfil estratégico da VSL.
O briefing de 6 itens do SKILL.md (produto, promessa, público, história, preço, bônus e garantia) é a versão simplificada. Use este arquivo quando o usuário quiser calibração avançada.

A estrutura padrão é a das **7 partes** do SKILL.md (Promessa, Pra quem é, Prova, História, Conteúdo, Oferta, Perguntas e respostas). Onde este arquivo cita blocos, eles são da estrutura alternativa em `blocos-vsl.md`, que tem o mapeamento para as 7 partes.

---

## Classificação Interna (não mostrar ao usuário)

Para cada pergunta, classifique internamente em A/B/C/D conforme a tabela abaixo.

| # | Dimensão | A | B | C | D |
|---|----------|---|---|---|---|
| Q1 | Tipo de produto | Digital | Serviço | Físico | Híbrido |
| Q2 | Ticket | R$ 97 a R$ 297 (VSL curta) | R$ 397 a R$ 900 (VSL média) | R$ 1.000 a R$ 2.500 (VSL longa) | Fora da faixa de VSL (até R$ 97 ou acima de R$ 2.500) |
| Q3 | Formato de entrega | Autoatendimento | Grupo | Individual | Misto |
| Q4 | Nível de consciência | Não sabe que tem o problema | Sabe o problema, não a solução | Sabe a solução, tentou alternativas | Conhece concorrentes |
| Q5 | Tentativas anteriores | Nenhuma | 1-2 tentativas | 3-5 tentativas | Muitas tentativas frustradas |
| Q6 | Objeção dominante | "Não acredito que funciona" | "Não confio no expert" | "Não é prioridade agora" | "Não tenho dinheiro" |
| Q7 | Demonstrabilidade | Demo em 90s | Precisa explicar | Abstrato | Impossível demonstrar |
| Q8 | Volume de provas | Nenhuma | 1-3 provas | 4-10 provas | 10+ provas |
| Q9 | Nível de autoridade | Nenhuma | Experiência prática | Credencial formal | Referência no nicho |
| Q10 | Força da história | Sem história | História fraca | História boa | História épica |
| Q11 | Tipo de diferencial | Mecanismo único | Resultado superior | Método exclusivo | Sem diferencial claro |
| Q12 | Saturação do mercado | Virgem | Pouca concorrência | Saturado | Muito saturado |
| Q13 | Complexidade de explicação | Simples | Moderada | Complexa | Muito complexa |
| Q14 | Tipo de transformação | Financeira | Saúde | Relacionamento | Habilidade/Carreira |
| Q15 | Urgência real | Nenhuma | Baixa | Média | Alta |
| Q16 | Canal | YouTube/Orgânico | Meta Ads | Google Ads | Múltiplo |
| Q17 | Formato preferido | Direto ao ponto | Com história | Educativo | Emocional |
| Q18 | Evidência disponível | Prints/Screenshots | Vídeo depoimento | Dados numéricos | Sem evidência |
| Q19 | Objetivo primário | Vendas diretas | Captação de leads | Upsell | Lançamento |
| Q20 | Tom desejado | Agressivo/Urgente | Educativo | Inspiracional | Conversacional |
| Q21 | Densidade | Direto | Equilibrado | Narrativo | não se aplica |

**Q2 = D:** não gere VSL. Até R$ 97, direcione para `/lt-pagina`. Acima de R$ 2.500, direcione para `/comercial-playbook` ou para o agente `consultor-comercial` (captura, WhatsApp, call e pitch). Detalhes na seção "Ticket define formato e duração" do SKILL.md.

---

## Regras de Calibração Automática

### Definição do tipo de abertura da Promessa

| Condição | Abertura |
|----------|-----------|
| Q4 = A ou B (público não consciente) | `pain` ou `violation` |
| Q4 = C ou D (público consciente, tentou alternativas) | `result_first` ou `demo` |
| Q7 = A (pode demonstrar em 90s) | `demo` |
| Q10 = C ou D (história forte) | manter narrativo na abertura |

Os quatro tipos de abertura estão descritos no Bloco 1 de `blocos-vsl.md`. Em qualquer tipo, a Promessa traz descoberta + promessa emocional + promessa racional e não cita produto nem nome do método.

### Definição do Proof Mode (Parte 3. Prova)

| Q8 (volume de provas) | Q18 (evidência) | Proof Mode |
|-----------------------|-----------------|------------|
| A (nenhuma) | D (sem evidência) | `logic_only` |
| B (1-3) | A/B/C | `hybrid` |
| C ou D (4+) | A/B/C | `social_proof` |
| Qualquer | D (sem evidência) | `logic_only` (bloqueado) |

### Ajustes por Objeção Dominante (Q6)

| Objeção | Ajuste na VSL |
|---------|---------------|
| A. "não funciona" | Ampliar a Parte 5 (Conteúdo, mecanismo) e a Parte 3 (Prova) |
| B. "não confio" | Ampliar a Parte 4 (História, com conquistas concretas) e a Parte 3 (Prova) |
| C. "não é prioridade" | Ampliar o custo de continuar no mesmo lugar (ancoragem da Parte 6) e a urgência no CTA emocional |
| D. "sem dinheiro" | Ampliar a ancoragem da Parte 6 e responder a objeção de preço na Parte 7 pelos 4 porquês |

### Ajustes por Saturação (Q12)

| Saturação | Ajuste |
|-----------|--------|
| A. virgem | Educar primeiro, menos jeito errado x jeito certo |
| B. pouca | Estrutura padrão |
| C. saturado | Ampliar jeito errado x jeito certo e plano complexo x simples na Parte 5, mecanismo forte |
| D. muito saturado | A História pode ser Manifesto, abordagem tribal, foco no diferencial de método |

### Meta de palavras por faixa de ticket

**Estimativa** calculada a 130 a 150 palavras por minuto de fala. O ritmo real varia com o comunicador, as pausas e as demonstrações de tela; use como régua, não como regra fixa.

| Ticket (Q2) | Formato | Duração | Meta total de palavras (estimativa) |
|--------|---------|---------|-------|
| A. R$ 97 a R$ 297 | VSL curta | 12 a 15 min | 1.560 a 2.250 |
| B. R$ 397 a R$ 900 | VSL média | 30 a 40 min | 3.900 a 6.000 |
| C. R$ 1.000 a R$ 2.500 | VSL longa | 40 min a 1h20 | 5.200 a 12.000 |
| D. Fora da faixa | Sem VSL | não se aplica | não se aplica |

**Distribuição sugerida pelas 7 partes** (proposta; ajuste conforme a calibração acima):

| Parte | % do total | Curta (~1.900 palavras) | Média (~5.000) | Longa (~8.500) |
|-------|-----------|-------|-------|-------|
| 1. Promessa | 5% | ~95 | ~250 | ~425 |
| 2. Pra quem é | 5% | ~95 | ~250 | ~425 |
| 3. Prova | 10% | ~190 | ~500 | ~850 |
| 4. História | 15% | ~285 | ~750 | ~1.275 |
| 5. Conteúdo | 35% | ~665 | ~1.750 | ~2.975 |
| 6. Oferta | 20% | ~380 | ~1.000 | ~1.700 |
| 7. Perguntas e respostas | 10% | ~190 | ~500 | ~850 |

Na VSL média e na longa, entregue por partes, com aprovação entre elas.

---

## Módulos Substitutos

Use quando um ativo está ausente:

### Sem história pessoal (Q10 = A ou B)

Escolher alternativa conforme perfil:

| Situação | Estrutura alternativa para a Parte 4 (História) |
|----------|------------------------------------|
| Expert técnico com pesquisa | Descoberta Científica |
| Mercado saturado e prometedor | Falha Sistêmica do Mercado |
| Tem casos de clientes | Transformação de Cliente |
| Público analítico, ticket alto | Anti-História (ir direto ao mecanismo) |
| Público tribal, nicho forte | Manifesto |

### Sem prova social (Q8 = A, Q18 = D)

Substitutos para a Parte 3 (Prova). Nunca invente depoimento ou número.

| Substituto | Quando usar |
|------------|-------------|
| Prova Lógica: "Funciona porque A causa B, que causa C" | Sempre disponível |
| Prova Analógica: "Funciona pelo mesmo princípio que [algo conhecido]" | Quando há analogia forte |
| Prova de Engenharia: mostrar o mecanismo por dentro | Quando produto é técnico |
| Prova Estatística: citar dado de terceiros, com fonte | Quando há dado de mercado |
| Prova de Risco Reverso: garantia como prova | Sempre disponível |

### Sem mecanismo claro (Q11 = D)

Ativar abordagem de desconstrução na Parte 5:
> "O erro que o mercado comete é tratar [sintoma] como se fosse o problema real. A causa está em [causa raiz]."

Nomear a desconstrução com um conceito próprio.

---

## Perguntas Avançadas para Calibração Aprofundada

Use estas perguntas quando o usuário quiser detalhamento extra:

**Sobre o produto:**
- O que exatamente você vende? (curso, mentoria, SaaS, produto físico, serviço)
- Qual problema específico ele resolve?
- O que torna seu método diferente de tudo que já existe?
- Qual é o mecanismo interno que faz funcionar?

**Sobre o público:**
- Quem é seu cliente ideal? (idade, gênero, profissão, situação)
- Qual a maior dor que essa pessoa sente hoje?
- O que essa pessoa já tentou antes e não funcionou?
- Qual o resultado dos sonhos dessa pessoa?
- Que palavras essa pessoa usa para descrever o problema?
- Quais dúvidas mais aparecem no seu direct, nos comentários e no suporte?

**Sobre história e provas:**
- Você tem uma história pessoal de transformação relacionada ao produto?
- Tem histórias de clientes com resultados?
- Tem números, dados, screenshots, depoimentos?
- Tem alguma credencial, formação ou autoridade no tema?

**Sobre a oferta:**
- Qual o preço?
- Tem bônus? Quais?
- Tem garantia? De quanto tempo?
- Qual a forma de pagamento?

---

## Checklist de QA da VSL

Antes de entregar o script final, verificar:

### Checklist Universal
- [ ] As 7 partes presentes, na ordem (Promessa, Pra quem é, Prova, História, Conteúdo, Oferta, Perguntas e respostas)
- [ ] Total de palavras dentro da meta estimada da faixa de ticket
- [ ] CTA emocional na Parte 6 e CTA repetido no fechamento, depois das perguntas
- [ ] Objeção dominante respondida na Parte 7 pelos 4 porquês
- [ ] Se proof_mode = logic_only: nenhum texto tipo depoimento
- [ ] Mecanismo tem nome próprio na Parte 5
- [ ] Preço só depois dos entregáveis, bônus e ancoragem
- [ ] Garantia mencionada na Parte 6

### Checklist Light Copy
- [ ] Nenhum travessão
- [ ] Nenhum ponto de exclamação
- [ ] Nenhuma pergunta na abertura da Promessa
- [ ] Nenhuma estrutura "Não é X. É Y."
- [ ] Nenhum "mesmo que" ou "sem precisar"
- [ ] Nenhuma promessa vaga sem dado ou situação
- [ ] Nenhum "confia" ou "é só fazer" nas respostas

### Checklist de Coerência
- [ ] O que a Promessa anuncia é entregue no Conteúdo
- [ ] A narrativa suporta a promessa do Quadro
- [ ] Tom consistente do início ao fim
- [ ] Linguagem combina com o perfil do público (idconsumidor.md)
- [ ] Ancoragem de preço é credível
- [ ] Bônus e valores existem no perfil do produto

### Checklist de Áudio
- [ ] Frases de 10 a 25 palavras (naturais para fala)
- [ ] Transições suaves entre todas as partes
- [ ] Pausas indicadas com "..." nos momentos dramáticos
- [ ] Sem bullets, caps ou formatação visual no corpo da copy
