# Sequência de renovação

A mensagem de renovação é o último passo: a decisão de ficar foi tomada durante o ciclo. Ela faz duas coisas: dá a quem já é cliente uma condição melhor que a pública, e antes dela, e garante que ninguém seja pego de surpresa por uma cobrança.

## O que o aluno define (uma vez por ciclo)

Salvar em `meus-produtos/{ativo}/entregas/comunidade/configuracao.md`, seção "Renovação":

1. **Como renova:** cobrança automática no cartão (assinatura recorrente) ou a pessoa precisa pagar de novo (plano que termina).
2. **Condição de quem já está:** preço da renovação, preço público de comparação (o próximo preço de venda ou o da próxima campanha) e bônus garantidos. A condição tem de ser real e melhor que a pública.
3. **Validade:** até 1 dia antes da renovação automática (ou do fim do acesso).
4. **Link de renovação** (checkout ou cupom), com rastreio `sck=whatsapp|renovacao-{AAAA-MM}|1a1|msg-d7` e `msg-d1`, barra codificada como `%7C` (`.claude/rules/rastreio/rastreio-de-vendas.md`).
5. **Como cancelar:** o caminho real na plataforma (ou "responda esta mensagem que eu cancelo para você").

Na cobrança automática, oferecer a condição especial só faz sentido se ela for diferente da renovação automática (preço menor, bônus, plano anual no lugar do mensal). Se for a mesma coisa, a sequência vira aviso de renovação com o caminho para cancelar.

## As mensagens

| Etapa | Quem recebe | O que diz |
|---|---|---|
| **D-7** (uma semana antes) | Vence nos próximos 2 a 7 dias, ainda não renovou | O ciclo termina em `{vencimento}`; o que a pessoa viveu no ciclo (entregas, grupo, pedidos atendidos); a condição de quem já está, melhor que a pública; validade; link. |
| **D-1** (véspera) | Vence amanhã e ainda não pagou | Lembrete curto de que amanhã renova (ou o acesso termina) e duas respostas prontas, como opções numeradas: "1. Quero renovar com a condição especial" e "2. Quero cancelar". |
| Resposta "quero renovar" | Quem escolheu 1 | Link e agradecimento. |
| Resposta "quero cancelar" | Quem escolheu 2 | Confirmação de que será cancelado, até quando o acesso vale e a porta aberta para voltar. Sem insistir. |

As mensagens seguem as regras de `modelos-de-mensagem.md`, começam com `{primeiro_nome}` e usam `{vencimento}` (o script troca pela data da pessoa). Nenhuma promete o que o produto não entrega nem inventa prazo.

## Quem não recebe (filtros)

Feitos pelo script antes de montar a lista e, de novo, logo antes de cada envio:

- já renovou neste ciclo (lista de pagos);
- cancelou ou pediu reembolso;
- pagamento pendente, cartão recusado ou em negociação (o assunto dessa pessoa é outro: atender pessoalmente);
- pediu para não receber (lista única do produto, `meus-produtos/{ativo}/nao-enviar-whatsapp.csv`);
- não autorizou mensagens no WhatsApp;
- telefone inválido ou repetido;
- já recebeu esta mesma etapa;
- nas últimas 15 mensagens da conversa, falou de luto, doença, pagamento ou cancelamento, ou pediu para parar;
- já houve conversa com a pessoa hoje.

Quem falou de luto ou doença não recebe oferta: vai para a lista de atender pessoalmente, e o aluno decide quando e se volta a falar de renovação.

## O dia seguinte à véspera (decisão do aluno)

O script monta `decidir-{data}.csv` com quem recebeu a véspera e não pagou, separando "sem resposta" e "respondeu". O Severino nunca cancela nada na plataforma. Mostrar a contagem e perguntar:

```
{N} pessoas receberam a véspera, não pagaram e não responderam.

1. Cancelar a renovação automática delas na plataforma (eu passo o caminho, você cancela)
2. Deixar a renovação automática seguir
3. Decidir uma por uma (abro a lista para você)

Digite o número:
```

Recomendação a mostrar em uma linha: sem resposta depois de dois avisos, cancelar a renovação evita cobrança que a pessoa não esperava e pedido de reembolso depois.

## Comandos do script

Lista do dia (o aluno salva as exportações em `meus-produtos/{ativo}/entregas/comunidade/renovacao/{AAAA-MM}/`):

```
python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py renovacao \
  --assinaturas "<pasta>/assinaturas.csv" [--pagos "<pasta>/pagos.csv"] --etapa d7|d1|d0 \
  --pasta "<pasta>"
```

- `SEM_COLUNA_AUTORIZACAO`: perguntar ao aluno se, na compra ou nas boas-vindas, a pessoa foi avisada de que receberia mensagens no WhatsApp sobre a assinatura. Só com "sim", rodar de novo com `--compra-autorizou`. Com "não", entregar só as mensagens para ele usar onde a pessoa autorizou (e-mail, por exemplo).
- A lista precisa da data da próxima cobrança ou do vencimento. Sem ela, pedir a exportação de assinaturas da plataforma (não a de vendas).

Envio: `envio-seguro.md`.

## Rotina diária durante o ciclo

Do primeiro D-7 até o último vencimento, a renovação é uma rotina de todo dia: exportar assinaturas e pagos, montar as listas D-7, D-1 e D-0, aprovar e enviar. Quem quiser pode agendar o lembrete da rotina como tarefa do app do Claude (`create_scheduled_task`, todo dia às 9h, com o prompt "Na pasta {raiz do projeto}, rode /fluxo-copia-e-cola-2026:comunidade-que-renova renovacao e monte as listas do dia. Não envie nada sem a minha aprovação."). A tarefa nunca envia sozinha: cada leva espera o "sim" do aluno.
