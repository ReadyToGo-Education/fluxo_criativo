# Situação das vendas: o que é venda e o que não é

Tabela única da skill. Toda conta que olha a situação (status) de uma venda usa esta tabela: fechamento do mês, clientes, custo por venda, projeção de caixa. O `numeros.py somar --situacao {coluna}` já agrupa por ela.

## Hotmart

| Grupo | Situações (relatório) | Na API | É venda? | Na conta |
|---|---|---|---|---|
| Em andamento | Iniciada, Aguardando pagamento, Boleto Gerado, Em Análise | STARTED, WAITING_PAYMENT, PRINTED_BILLET, UNDER_ANALISYS | Ainda não | Fica fora. Pode virar venda depois |
| Paga, na garantia | **Aprovada** | APPROVED | Sim | Pagamento confirmado e o comprador já tem acesso. O valor entra no saldo da Hotmart, mas fica bloqueado até a garantia acabar (7, 15, 21 ou 30 dias) |
| Paga, liberada | **Completa** | COMPLETE | Sim | A garantia acabou, não dá mais para reembolsar pela plataforma e o valor fica liberado para saque |
| Não concluída | Cancelada (cartão recusado), Expirada (boleto ou Pix não pago), Atrasada ou Vencida (parcela de assinatura não paga) | CANCELLED, EXPIRED, OVERDUE, DELAYED | Não | Fica fora de toda soma |
| Contestada, em risco | **Reclamada** (pedido de reembolso aberto, ainda pode voltar atrás) | DISPUTE | Sim, por enquanto | Entra na receita bruta e aparece numa linha "em risco" |
| Contestada, devolvida | **Reembolsada** (devolvido, irreversível), Reembolsada parcialmente | REFUNDED, PARTIALLY_REFUNDED | Foi venda | Entra na receita bruta e sai como dedução |
| Contestada, devolvida | **Chargeback** (contestação no cartão) | CHARGEBACK | Foi venda | Entra na receita bruta e sai como dedução |

A diferença entre Aprovada e Completa é só se o dinheiro já está liberado. As duas são venda. Filtrar só "aprovada" deixa as vendas Completas de fora (no teste da skill, 24% do mês).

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
- **Status que a tabela não conhece:** o `somar --situacao` avisa. Perguntar ao aluno o que significa antes de somar.

## Filtros prontos para o `numeros.py`

| Para | Filtro |
|---|---|
| Vendas pagas (Hotmart e Kiwify) | `--filtro "{situação}=aprovad|complet|pago|paid|approved"` |
| Tudo que entra na receita bruta | `--filtro "{situação}=aprovad|complet|reclamad|reembolsad|chargeback|pago|paid|approved|refund|chargedback"` |
| Só devoluções | `--filtro "{situação}=reembolsad|chargeback|refunded|chargedback"` |
| Tirar o que não é venda | `--filtro "{situação}!=cancel|expirad|atrasad|vencid|aguardando|iniciad|boleto|analise|recusad|refused|waiting"` |
| Fechamento numa chamada só | `somar ... --situacao {situação}` (rodar uma vez para o preço total, uma para a taxa e uma para o líquido) |

## Quando o dinheiro entra no caixa

O dinheiro de uma venda entra no caixa no dia em que a plataforma libera, não no dia da venda.

| Plataforma e meio | Prazo de liberação |
|---|---|
| Hotmart, cartão em reais | 30 dias corridos da venda no prazo padrão. Algumas contas têm 2 ou 14 dias, mas com 10% retido até completar 30 dias |
| Hotmart, Pix e boleto | 2 dias corridos, mas o saldo só é liberado depois que a garantia acaba |
| Kiwify | Cerca de 30 dias, com reserva de 4% |

O prazo da conta do aluno aparece na Carteira da plataforma. Se ele não souber, usar 30 dias para tudo e dizer que é a hipótese mais segura. Venda Aprovada ainda na garantia é dinheiro a liberar, não saldo; venda Completa já está liberada (falta só o saque).
