# Contas e formatos

Toda conta sai do `scripts/numeros.py` ou de uma soma feita a partir da saída dele, nunca de número digitado de cabeça. Cada número da resposta diz a fonte e o período.

## 1. Fechamento do mês

O fechamento usa as **vendas do mês** (data da venda). O dinheiro que entrou no banco no mês aparece à parte, porque a plataforma repassa depois e o parcelamento espalha o recebimento.

```
Fechamento de {mês}                                   Fonte
Receita bruta (vendas aprovadas)          R$ ...      checkout
(-) Reembolsos e chargebacks              R$ ...      relatório da plataforma
(-) Taxas da plataforma                   R$ ...      checkout (bruto menos líquido)
= Receita líquida                         R$ ...
(-) Impostos pagos no mês                 R$ ...      extrato ou financeiro
(-) Custo de vendas                       R$ ...      Meta e financeiro
    anúncios, comissões (afiliado, coprodução, comercial),
    mensagens e ferramentas que crescem junto com as vendas
= Margem de contribuição                  R$ ...      ({%} da receita líquida)
(-) Despesas fixas                        R$ ...      financeiro
    equipe, ferramentas fixas, serviços, estrutura
= Resultado do mês                        R$ ...

Fora do resultado
Investimentos (equipamento, obra, curso)  R$ ...
Dinheiro que entrou no banco no mês       R$ ...
```

Regras:
- Linha sem fonte fica "não encontrado nos arquivos" e o resultado ganha a marca "incompleto".
- Gasto da Meta: o valor do período pela Meta. Se o extrato mostrar valor diferente (cobrança no cartão, imposto sobre o serviço), usar o do extrato e dizer a diferença.
- Imposto: só o que foi pago. Nunca calcular imposto devido.
- No modo tela compartilhada, as linhas saem como percentual da receita bruta.

## 2. Premissas do caixa (`numeros.py caixa`)

```json
{
  "saldo_inicial": 0,
  "inicio": "AAAA-MM-DD",
  "semanas": 8,
  "entradas": [
    {"descricao": "repasses da plataforma", "valor": 0, "recorrente": "semanal"},
    {"descricao": "parcelas a receber", "valor": 0, "data": "AAAA-MM-DD"}
  ],
  "saidas": [
    {"descricao": "equipe", "valor": 0, "recorrente": "mensal", "dia": 5},
    {"descricao": "anúncios", "valor": 0, "recorrente": "semanal"},
    {"descricao": "compra pontual", "valor": 0, "data": "AAAA-MM-DD"}
  ]
}
```

`inicio` é a segunda-feira da semana atual. Entradas e saídas recorrentes saem da média dos últimos 3 meses do extrato (`somar --por Categoria --mensal`); as pontuais, do que o aluno contar. Uma ação nova (pico de vendas, contratação) entra com a data e o valor que o aluno espera, e a resposta mostra também o cenário com metade das vendas esperadas.

## 3. Premissas das alavancas (`numeros.py alavancas`)

```json
{
  "base": {
    "visitas": 0, "conversao_pct": 0, "ticket": 0,
    "bump_pct": 0, "bump_valor": 0,
    "upsell_pct": 0, "upsell_valor": 0,
    "recompra_pct": 0, "recompra_valor": 0,
    "midia": 0, "custo_variavel_pct": 0
  },
  "melhora_pct": 10,
  "midia_acompanha_visitas": true,
  "cenarios": [
    {"nome": "mais tráfego, público mais frio", "muda": {"visitas": 0, "conversao_pct": 0, "midia": 0}}
  ]
}
```

- `conversao_pct`: vendas sobre visitas da página (não sobre cliques no anúncio).
- `custo_variavel_pct`: taxa da plataforma, impostos pagos e comissões, como percentual da receita (do fechamento do mês).
- `midia_acompanha_visitas`: mais visitas custam mais mídia na mesma proporção. Deixar `true`, salvo se o aluno tiver tráfego orgânico.
- Leitura que quase sempre aparece: conversão e ticket mexem mais que volume de visitas, porque visita a mais traz mídia a mais. Um plano que aumenta visitas e derruba a conversão pode deixar o resultado igual ou pior.

## 4. Recuperação de parcelas e cobrança recorrente

Com o relatório de safras (`numeros.py safras ... --contratado ... --recebido ...`):

- **R** = percentual recebido do valor contratado, nas safras que já tiveram tempo de terminar.
- **C** = percentual dessas vendas que aconteceria no cartão se a recuperação estivesse desligada (estimativa do aluno ou teste).

Vale manter a recuperação ligada quando **R é maior que C**. Empata quando são iguais. Exemplo de leitura: se entra cerca de metade do contratado e só 2 em cada 10 compradores pagariam no cartão, a recuperação traz mais dinheiro. A conta não inclui o custo de cobrar (mensagens, equipe); se ele for relevante, descontar de R.

## 5. Testes: veredito e duração

- **Mínimo por lado:** 50 conversões em low e middle ticket, 30 em high ticket (o mesmo do `/trafego-testes`). Se a venda é rara, medir uma etapa anterior (cadastro, início do checkout) e dizer isso no veredito.
- **Duração:** dias = mínimo por lado ÷ (conversões por dia ÷ 2), e nunca menos de 7 dias, para pegar a semana inteira.
- **Veredito** (mesmo critério do `/trafego-testes`):
  - Um dos lados sem o mínimo: "sem dado suficiente", com quantos dias faltam no ritmo atual.
  - Mínimo nos dois lados e diferença de 10% ou mais na métrica do teste (taxa de conversão, custo por venda ou ticket): ganhou.
  - Mínimo nos dois lados e diferença menor que 10%: inconclusivo; fica o lado mais simples de manter, e o próximo teste muda algo maior.
- Um teste muda uma coisa só. Mudou duas, o veredito vale para o conjunto e não diz qual das duas fez a diferença.

## 6. Contratação

- **Valor da sua hora** = quanto você quer ganhar por mês ÷ horas trabalhadas no mês (horas da semana × 4,3).
- **Custo da pessoa por mês**, calculado pela skill a partir do salário (S) e da forma de contratação. Percentuais sobre S:

  | Item | CLT, empresa no Simples Nacional (anexos I, II, III ou V) | CLT, Lucro Presumido, Lucro Real ou Simples anexo IV |
  |---|---|---|
  | 13º salário (S ÷ 12) | 8,33% | 8,33% |
  | Férias com 1/3 (S ÷ 12 × 4/3) | 11,11% | 11,11% |
  | FGTS (8% sobre salário, 13º e férias) | 9,56% | 9,56% |
  | Reserva para a multa do FGTS na demissão (40% do FGTS) | 3,82% | 3,82% |
  | INSS da empresa, risco de acidente e terceiros (cerca de 27,8% sobre salário, 13º e férias) | 0% (já está no DAS) | 33,2% |
  | **Total sobre o salário** | **cerca de 32,8%** | **cerca de 66%** |

  Somar os benefícios: vale-transporte (custo das passagens menos 6% do salário, que é descontado do funcionário), vale-refeição ou alimentação, plano de saúde e outros que o aluno informar.
  - **Prestador ou PJ:** o valor do contrato, sem encargos. Avisar que contratar como PJ alguém que cumpre horário, recebe ordens e trabalha só para a empresa pode ser reconhecido como vínculo de emprego.
  - **Estágio:** bolsa + vale-transporte + seguro contra acidentes + recesso remunerado (bolsa ÷ 12).
  - **MEI com funcionário:** pode ter um só, que ganhe até um salário mínimo ou o piso da categoria; encargos de 3% de INSS mais 8% de FGTS sobre o salário, mais 13º e férias.
  - O resultado sai sempre com: "Conta feita com as regras gerais. Confirme com o seu contador: piso da categoria, convenção coletiva, risco de acidente da sua atividade e o anexo do Simples podem mudar o número."
- **Custo real da vaga por mês** = custo da pessoa por mês + horas suas de treinamento e acompanhamento no mês × valor da sua hora.
- **Risco:** se a pessoa não render, o custo é o período pago mais o tempo para trocar ou voltar a fazer.
- **A vaga se paga** quando as horas que ela libera, usadas no que só você faz, geram mais que o custo real. Mostrar quanto essas horas precisam gerar por mês.
