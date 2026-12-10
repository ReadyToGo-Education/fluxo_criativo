# Situação das vendas: o que é venda e o que não é

Tabela única da skill. Toda conta que olha a situação (status) de uma venda usa esta tabela: fechamento do mês, clientes, custo por venda, projeção de caixa. O `numeros.py somar --situacao {coluna}` já agrupa por ela.

## Hotmart

| Grupo | Situações (relatório) | Na API | É venda? | Na conta |
|---|---|---|---|---|
| Em andamento | Iniciada, Aguardando pagamento, Boleto Gerado, Em Análise | STARTED, WAITING_PAYMENT, PRINTED_BILLET, UNDER_ANALISYS | Ainda não | Fica fora. Pode virar venda depois |
| Paga, na garantia | **Aprovada** | APPROVED | Sim | Pagamento confirmado e o comprador já tem acesso. Ainda pode ser reembolsada pela plataforma, porque a garantia (7, 15, 21 ou 30 dias) não acabou |
| Paga, garantia encerrada | **Completa** | COMPLETE | Sim | A garantia acabou e não dá mais para reembolsar pela plataforma. Não quer dizer que o dinheiro já pode ser sacado: o saque segue o prazo do meio de pagamento (parte "Quando o dinheiro entra no caixa") |
| Não concluída | Cancelada (cartão recusado), Expirada (boleto ou Pix não pago), Atrasada ou Vencida (parcela de assinatura não paga) | CANCELLED, EXPIRED, OVERDUE, DELAYED | Não | Fica fora de toda soma |
| Contestada, em risco | **Reclamada** (pedido de reembolso aberto, ainda pode voltar atrás) | DISPUTE | Sim, por enquanto | Entra na receita bruta e aparece numa linha "em risco" |
| Contestada, devolvida | **Reembolsada** (devolvido, irreversível), Reembolsada parcialmente | REFUNDED, PARTIALLY_REFUNDED | Foi venda | Entra na receita bruta e sai como dedução |
| Contestada, devolvida | **Chargeback** (contestação no cartão) | CHARGEBACK | Foi venda | Entra na receita bruta e sai como dedução |

A diferença entre Aprovada e Completa é só se a garantia já acabou. As duas são venda, e nenhuma das duas diz se o dinheiro já está disponível para saque. Filtrar só "aprovada" deixa as vendas Completas de fora (no teste da skill, 24% do mês).

A exportação às vezes escreve no masculino (Aprovado, Completo, Reembolsado). Por isso os filtros usam o começo da palavra: `aprovad`, `complet`, `reembolsad`.

## Kiwify

| Situação | Na API | É venda? | Na conta |
|---|---|---|---|
| Pago | paid, approved | Sim | Venda paga |
| Reembolso solicitado | refund_requested, pending_refund | Sim, por enquanto | Em risco: ainda não foi devolvido |
| Reembolsado | refunded | Foi venda | Dedução |
| Chargeback | chargedback | Foi venda | Dedução |
| Aguardando pagamento | waiting_payment | Ainda não | Fica fora |
| Recusado | refused | Não | Fica fora |

## Regras das contas

- **Receita bruta do mês** = vendas feitas no mês (data da venda) com situação Aprovada, Completa, Reclamada, Reembolsada ou Chargeback, ou seja, tudo que foi pago.
- **(-) Reembolsos e chargebacks** = Reembolsada e Chargeback (na Kiwify, Reembolsado e Chargeback), pelo valor bruto.
- **Em risco** = Reclamada (na Kiwify, reembolso solicitado). Aparece numa linha à parte do fechamento, sem descontar, com o valor.
- **Taxas da plataforma** = bruto menos líquido das vendas mantidas (pagas e reclamadas). Se o relatório mostrar taxa cobrada sobre venda reembolsada, ela entra também nessa linha.
- **Nunca somar** venda não concluída nem em andamento.
- **Vendas pagas, para contar clientes e custo por venda** = Aprovada e Completa (Kiwify: Pago).
- **Order bump e upsell não são venda a mais.** O número de vendas (custo por venda, ticket médio, conversão, clientes) conta só o produto principal. O valor líquido do order bump e do upsell soma na receita, inclusive na receita da campanha, mas não aumenta o número de vendas. Ticket médio = líquido de todas as linhas ÷ vendas do produto principal.
  - **Como achar o principal no relatório exportado:** a coluna de produto (Produto, Nome do produto) diz qual linha é de qual produto, e o `perfil` lista os nomes com a contagem. O order bump costuma vir em linha própria, com o mesmo comprador e o mesmo horário da venda principal, e às vezes com "order bump" no nome. Se houver mais de um produto e não estiver claro qual é o principal, perguntar ao aluno com os nomes numerados e anotar a resposta em `meus-produtos/_gestao/fontes.md`.
  - **Como contar:** acrescentar `--por {produto}` ao `somar`. A contagem de linhas do produto principal é o número de vendas; o TOTAL é o líquido (principal mais bump e upsell). Para filtrar direto: `--filtro "{produto}={nome do principal}"`; se o nome do principal aparece dentro do nome do bump, excluir o bump (`--filtro "{produto}!={trecho que só o bump tem}"`).
  - O coletor do checkout (`vendas`) já conta por pedido, com o bump dentro do pedido: nada a filtrar.
- **Status que a tabela não conhece:** o `somar --situacao` avisa. Perguntar ao aluno o que significa antes de somar.

## Filtros prontos para o `numeros.py`

| Para | Filtro |
|---|---|
| Vendas pagas (Hotmart e Kiwify) | `--filtro "{situação}=aprovad|complet|pago|paid|approved"` |
| Tudo que entra na receita bruta | `--filtro "{situação}=aprovad|complet|reclamad|reembolsad|chargeback|pago|paid|approved|refund|chargedback"` |
| Só devoluções | `--filtro "{situação}=reembolsad|chargeback|refunded|chargedback"` |
| Tirar o que não é venda | `--filtro "{situação}!=cancel|expirad|atrasad|vencid|aguardando|iniciad|boleto|analise|recusad|refused|waiting"` |
| Contar vendas sem o order bump | `--por {produto}` (linhas do principal) ou `--filtro "{produto}={nome do principal}"` |
| Fechamento numa chamada só | `somar ... --situacao {situação}` (rodar uma vez para o preço total, uma para a taxa e uma para o líquido) |

## Quando o dinheiro entra no caixa

O dinheiro de uma venda entra no caixa no dia em que a plataforma libera, não no dia da venda.

| Plataforma e meio | Prazo de liberação |
|---|---|
| Hotmart, cartão em reais | 30 dias corridos da venda no prazo padrão. Algumas contas têm 2 ou 14 dias, mas com 10% retido até completar 30 dias |
| Hotmart, Pix e boleto | 2 dias corridos, mas só depois que a garantia acaba: vale o maior dos dois (com garantia de 7 dias, 7 dias depois da venda) |
| Kiwify | Cerca de 30 dias, com reserva de 4% |

**A situação da venda não diz quando o dinheiro cai.** Uma venda no cartão com garantia de 7 dias fica Completa no 8º dia e, no prazo padrão, só é liberada no 30º. A regra é uma só, para Aprovada e Completa:

- **Data em que o dinheiro cai = data da venda + prazo da conta do aluno.** O prazo aparece na Carteira da plataforma. Se o aluno não souber, usar o maior entre a garantia do produto e o prazo do meio de pagamento (cartão em reais: 30 dias) e dizer que é a hipótese mais segura.
- **O que já está disponível para saque** é o valor que o aluno vê na Carteira (saldo disponível). Pedir esse valor e usar como saldo da plataforma. As vendas cujo prazo já passou estão dentro dele e não entram de novo.
- **O que ainda vai cair** são as vendas pagas (Aprovada ou Completa) com data da venda + prazo de hoje em diante: `somar {relatório} --valor {líquido} --data {data da venda} --de {hoje menos o prazo} --ate {ontem} --filtro "{situação}=aprovad|complet|pago|paid"`, uma vez por meio de pagamento (o prazo muda). Reclamada fica fora, porque está em risco.
