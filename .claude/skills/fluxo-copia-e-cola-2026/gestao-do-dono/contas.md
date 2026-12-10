# Contas e formatos

Toda conta sai do `scripts/numeros.py` ou de uma soma feita a partir da saída dele, nunca de número digitado de cabeça. Cada número da resposta diz a fonte e o período.

## 1. Fechamento do mês

O fechamento usa as **vendas do mês** (data da venda). O dinheiro que entrou no banco no mês aparece à parte, porque a plataforma repassa depois e o parcelamento espalha o recebimento. O que é venda e o que não é sai de `situacao-das-vendas.md`.

```
Fechamento de {mês}                                   Fonte
Receita bruta (tudo que foi pago no mês)  R$ ...      relatório da plataforma
(-) Reembolsos e chargebacks              R$ ...      relatório da plataforma
(-) Taxas da plataforma                   R$ ...      checkout (bruto menos líquido das vendas mantidas)
= Receita líquida                         R$ ...
    Em risco (reclamada, ainda não devolvida)  R$ ...  relatório da plataforma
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
- **Receita bruta** = vendas feitas no mês com situação Aprovada, Completa, Reclamada, Reembolsada ou Chargeback (tudo que foi pago), inclusive o que foi reembolsado depois. Reembolsada e Chargeback saem na linha de dedução; Reclamada fica na linha "em risco", sem descontar. Venda não concluída ou em andamento nunca entra. Um comando dá as três linhas: `somar {relatório} --valor {preço} --data {data} --de ... --ate ... --situacao {situação}`. Taxas: o mesmo comando com `--valor {taxa}` (linha "vendas mantidas").
- **Anúncios:** o gasto do mês é o do Gerenciador (ou do conector da Meta) no período. O extrato serve só para explicar diferença de imposto ou câmbio. Cobrança no começo do mês que é gasto do mês anterior, ou estorno, é diferença de calendário e não muda o gasto do mês.
- Imposto: só o que foi pago. Nunca calcular imposto devido.

### Fechamento com várias fontes (extrato, planilha, cartão)

1. **O extrato da conta da empresa é a base** de tudo que é custo, despesa, imposto e retirada.
2. **A planilha de gastos entra só para o que não passou pelo banco:** cartão pessoal, dinheiro vivo, outra conta. Filtro comum: `--filtro "{pago com}!=conta pj"`.
3. **Lançamento que aparece nos dois conta uma vez,** e fica o do extrato. Para achar: `duplicados {extrato} --data ... --valor ... --outro {planilha} --outro-data ... --outro-valor ...` (mesmo valor com até 3 dias de diferença). Repetido dentro do mesmo arquivo: `duplicados {arquivo} --data ... --valor ...`; duas cobranças iguais no mesmo dia podem ser legítimas, então perguntar ao aluno.
4. **Gasto da empresa pago no cartão pessoal** é custo da empresa (entra na categoria dele). **Gasto pessoal pago pela conta da empresa** é retirada do dono (linha 7.1 de `plano-de-contas.md`), nunca despesa.
5. **Entrada no extrato sem origem conhecida** (Pix de pessoa, transferência sem descrição clara) vira pergunta ao aluno antes de entrar no fechamento: venda avulsa, empréstimo, aporte do dono ou dinheiro pessoal.
6. **Valor digitado à mão na planilha para algo que tem fonte própria** (ex.: "Anúncios Meta novembro") fica fora: anúncio vem do Gerenciador, venda vem da plataforma.
7. **O mesmo extrato em .ofx e .csv:** usar só um (de preferência o .ofx). O script avisa quando acha os dois com o mesmo nome.
8. **Extrato .csv de banco tradicional:** o script descarta sozinho as linhas SALDO ANTERIOR, SALDO DO DIA, SALDO FINAL e parecidas e avisa quantas. Se o arquivo tem texto do banco antes da tabela, o script para com `ERRO_CABECALHO` e diz o `--pular N` certo.
- No modo tela compartilhada, as linhas saem como percentual da receita bruta.

## 2. Premissas do caixa (`numeros.py caixa`)

```json
{
  "saldo_inicial": 0,
  "inicio": "AAAA-MM-DD",
  "ate": "AAAA-MM-DD",
  "libera_em_dias": 30,
  "entradas": [
    {"descricao": "vendas já feitas, ainda a liberar", "valor": 0, "data_venda": "AAAA-MM-DD"},
    {"descricao": "perpétuo (vendas por dia × ticket líquido)", "liquido_por_dia": 0,
     "de": "AAAA-MM-DD", "ate": "AAAA-MM-DD", "libera_em_dias": 30},
    {"descricao": "pico de vendas, um dia (estimativa do aluno)", "valor": 0, "data_venda": "AAAA-MM-DD"},
    {"descricao": "cartão com prazo de 14 dias e 10% retido", "valor": 0, "data_venda": "AAAA-MM-DD",
     "libera_em_dias": 14, "retencao_pct": 10, "retencao_dias": 30},
    {"descricao": "saldo disponível na Carteira da plataforma", "valor": 0, "data": "AAAA-MM-DD"},
    {"descricao": "parcelas a receber", "valor": 0, "data": "AAAA-MM-DD"}
  ],
  "saidas": [
    {"descricao": "equipe", "valor": 0, "recorrente": "mensal", "dia": 5},
    {"descricao": "anúncios", "valor": 0, "recorrente": "semanal"},
    {"descricao": "anúncios extras do pico, por dia", "valor": 0, "recorrente": "diario",
     "de": "AAAA-MM-DD", "ate": "AAAA-MM-DD"},
    {"descricao": "compra pontual", "valor": 0, "data": "AAAA-MM-DD"}
  ]
}
```

- **`inicio` é o dia do saldo informado** (normalmente hoje), não a segunda-feira. Começar antes contaria duas vezes o que entrou e saiu entre a segunda e hoje. Lançamento com data anterior ao `inicio` fica fora (o script avisa), porque já está no saldo.
- **`ate`** é a data final (ou `semanas`, se o aluno preferir contar em semanas). A janela vai até o dinheiro da ação planejada entrar de fato: se uma venda pontual (com `data_venda`, como um pico) só é liberada depois do `ate`, o script estende a janela sozinho e avisa. Venda recorrente nunca estende a janela.
- **Venda entra pela `data_venda`, nunca pelo dia em que o aluno "espera o dinheiro".** O script põe o valor no dia em que a plataforma libera: `data_venda` + `libera_em_dias` (o padrão do arquivo, ou o do próprio item). `retencao_pct` e `retencao_dias` separam a parte retida, que entra depois. Prazos de cada plataforma: `situacao-das-vendas.md`, parte "Quando o dinheiro entra no caixa". Perguntar ao aluno o prazo da conta dele (aparece na Carteira da plataforma); se ele não souber, usar o maior entre a garantia do produto e o prazo do meio de pagamento (cartão em reais: 30 dias) e dizer que é a hipótese mais segura.
- **A situação da venda não decide a liberação** (regra completa em `situacao-das-vendas.md`, parte "Quando o dinheiro entra no caixa"). Toda venda paga, Aprovada ou Completa, cujo dinheiro cai de hoje em diante (data da venda + prazo) entra com a `data_venda`. O saldo que o aluno vê como disponível na Carteira entra uma vez, com `data` (o dia em que ele vai sacar), e as vendas já liberadas estão dentro dele: nunca lançar de novo.
- **Valor da venda no caixa é o líquido** (depois da taxa da plataforma). Para as vendas já feitas: `somar {relatório} --valor {líquido} --data {data da venda} --de {hoje menos o prazo} --ate {ontem} --filtro "{situação}=aprovad|complet|pago|paid"`, uma vez por meio de pagamento (o prazo do cartão e o do Pix são diferentes), e uma entrada por semana de venda, contando as semanas a partir de {hoje menos o prazo} (assim cada semana de venda cai inteira numa semana da projeção).
- **Venda recorrente (perpétuo, assinatura nova) entra num item só,** com `liquido_por_dia` ou `liquido_por_semana`, `de` (primeiro dia de venda) e, se houver, `ate` (último dia; sem `ate`, vai até o fim da janela). O script espalha o valor dia a dia e desloca cada dia pelo prazo (`libera_em_dias` do item ou o padrão; `retencao_pct` e `retencao_dias` também valem). Valor = vendas por dia (ou por semana) × ticket líquido. Nunca lançar o perpétuo como uma venda por semana com `data_venda`: o dinheiro da semana inteira cairia num dia só, o buraco sai menor (no teste da skill, 39% menor) e a janela se estende atrás do próprio perpétuo, com uma queda falsa no fim.
- **Venda pontual (pico de vendas, lançamento) entra com `data_venda`,** um item por dia de venda, e é ela que estende a janela.
- **Saída diária com começo e fim** (anúncio extra durante um pico): `"recorrente": "diario"` com `de` e `ate`.
- Saídas recorrentes saem da média dos últimos 3 meses do extrato (`somar --por Categoria --mensal`); com menos meses, usar os que houver e perguntar ao aluno se foram meses normais. O ritmo do perpétuo sai do relatório de vendas (média dos últimos 30 dias sem pico, só o produto principal para contar vendas, o líquido de todas as linhas para o ticket) e o aluno confirma ou ajusta. Imposto: o valor que o contador informou para cada mês (a skill não calcula imposto). As pontuais saem do que o aluno contar. Uma ação nova (pico de vendas, contratação) entra com a data da venda e o valor que o aluno espera, e a resposta mostra também o cenário com metade das vendas esperadas.
- **Efeito do prazo:** quando há `data_venda` ou venda recorrente, o script mostra a linha "EFEITO DO PRAZO", que compara com as vendas a partir de hoje entrando no dia da venda. Mostrar essa linha ao aluno, em uma frase: "Com o prazo de liberação, o menor saldo cai de X para Y na semana Z".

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

- `conversao_pct`: vendas sobre visitas da página (não sobre cliques no anúncio). Vendas e `ticket` são só do produto principal; order bump e upsell entram nos campos próprios (regra em `situacao-das-vendas.md`, "Regras das contas").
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
