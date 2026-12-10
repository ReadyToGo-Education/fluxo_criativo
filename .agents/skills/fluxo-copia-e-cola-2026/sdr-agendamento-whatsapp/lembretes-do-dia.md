# Lembretes de hoje

Parte B do `/fluxo-copia-e-cola-2026:sdr-agendamento-whatsapp`. Roda uma vez por dia, de manhã, depois das 9h. Lê a agenda, separa quem recebe qual lembrete, manda com segurança e devolve a lista de quem ligar.

Pasta de trabalho: `meus-produtos/{ativo}/entregas/comercial/sdr-agendamento/` (abaixo, `<pasta>`).
Script: `.claude/skills/fluxo-copia-e-cola-2026/sdr-agendamento-whatsapp/scripts/lembretes-sdr.py`. Ele decide quem recebe qual lembrete e entrega o envio ao script comum `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py`, com as regras de `_comum/whatsapp/envio-seguro.md`.

## B1. A agenda

A agenda é a planilha `<pasta>/agenda.csv`, criada na Parte A a partir do `agenda-modelo.csv`. Uma linha por sessão marcada:

| Coluna | O que vai | Exemplo |
|---|---|---|
| `nome` | Nome do lead | Maria Souza |
| `whatsapp` | Telefone com DDD | (11) 91234-5678 |
| `email` | E-mail do convite | maria@email.com |
| `autorizou` | Se o cadastro autorizou mensagem no WhatsApp | sim |
| `sessao` | Data e hora da sessão | 15/12/2026 14:30 |
| `marcado_em` | Quando a sessão foi marcada | 09/12/2026 10:05 |
| `link` | Link da sala, se muda a cada sessão | (opcional) |
| `situacao` | marcado, confirmado, cancelado, realizado ou faltou | marcado |

O aluno mantém a planilha (ou exporta da ferramenta dele com essas colunas). Remarcou: troca a data em `sessao` e os lembretes recomeçam pela data nova. Nome e telefone nunca aparecem no chat: o script lê e mostra só a contagem.

Antes de rodar, pergunte uma vez por dia:

```
A agenda está atualizada com as marcações, confirmações e faltas de ontem?

1. Sim, pode seguir
2. Ainda não (vou atualizar e te aviso)

Digite o número:
```

## B2. Quem recebe o quê hoje

```
⏳ Passo 1/2: separar os lembretes de hoje e a lista de quem ligar.
```

```
python3 .claude/skills/fluxo-copia-e-cola-2026/sdr-agendamento-whatsapp/scripts/lembretes-sdr.py preparar \
  --agenda "<pasta>/agenda.csv" --pasta "<pasta>/lembretes"
```

- Quem está na lista única de não enviar do produto (`meus-produtos/{ativo}/nao-enviar-whatsapp.csv`) sai sozinho. Se ainda existir a lista antiga `entregas/comercial/nao-enviar.csv`, o script junta na única na primeira vez.
- Se a saída for `SEM_COLUNA_AUTORIZACAO`, pergunte:
  ```
  A sua agenda não tem a coluna de autorização para WhatsApp.
  O seu formulário de cadastro avisava que a pessoa receberia mensagens no WhatsApp sobre o agendamento?

  1. Sim, avisava e a pessoa aceitou ao se cadastrar
  2. Não avisava (não vou enviar lembretes para essa agenda)

  Digite o número:
  ```
  Só com a opção 1, rode de novo com `--cadastro-autorizou`. Com a opção 2, encerre a parte de envio e sugira incluir o aviso no formulário.
- Mostre a contagem por lembrete, por motivo de exclusão e o tamanho da lista de ligação, com o caminho absoluto de `lembretes-{data}.csv` e `ligar-{data}.csv` para o aluno abrir e conferir.
- Os textos de cada lembrete estão em `<pasta>/mensagens/` (`lembrete-confirmar.txt`, `lembrete-meio.txt`, `lembrete-vespera.txt`, `lembrete-vespera-cedo.txt`, `lembrete-dia.txt`, `lembrete-falta.txt`), aprovados na Parte A.

## B3. Como enviar

As regras e a escolha do caminho são as de `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio-seguro.md`, iguais em todas as skills: só para quem autorizou, lista única de quem não recebe, levas de até 20, 2 minutos entre uma pessoa e outra, só entre 9h e 20h, ler as últimas 15 mensagens antes de cada envio, aprovação a cada leva e parada no primeiro aviso de bloqueio. Pergunte o caminho uma vez por sessão, com o menu do arquivo comum.

O que é só desta skill:

- Um lembrete por leva. Ordem das levas no dia: `dia` primeiro (a sessão é hoje), depois `vespera` e `vespera-cedo`, `confirmar`, `falta` e `meio`.
- Quem já conversou hoje é pulado em todos os lembretes, menos no `confirmar`: ele existe justamente para quem marcou e ficou calado, e a marcação pode ter sido hoje.
- O lembrete `dia` não sai se a sessão começa em menos de 30 minutos (nessa hora vale o lembrete de 5 minutos antes, que leva o link).
- Lembrete em lote nunca leva o link da sala: o script recusa a mensagem com `{link}`.
- Se o agente atende pela API oficial em outro número, os lembretes saem do número que a pessoa já conhece; nesse caso, o aluno envia pela própria ferramenta (caminho 3).

### Pelo WhatsApp conectado

1. Conferir a leva sem enviar nada:
   ```
   ⏳ Passo 2/2: ler as últimas mensagens de cada pessoa da leva.
   ```
   `python3 .claude/skills/fluxo-copia-e-cola-2026/sdr-agendamento-whatsapp/scripts/lembretes-sdr.py enviar --pasta "<pasta>/lembretes" --tipo {tipo} --mensagem "<pasta>/mensagens/lembrete-{tipo}.txt" --leva 20 --simular`
2. Pedir a aprovação no formato do arquivo comum, com a linha `Lembrete: {nome do lembrete}`.
3. Só com a opção 1, rodar o mesmo comando sem `--simular`, em segundo plano.
4. No fim, o resumo (enviadas, puladas por motivo, erros, quantos faltam) e o caminho do `envios-lembretes.csv`. Cada nova leva pede nova aprovação.
5. Saídas (`FORA_DO_HORARIO`, `INTERROMPIDO`, `BLOQUEIO_OU_DESCONEXAO`, `ZAPI_NAO_CONFIGURADA`): tratar como no arquivo comum.

### Pelo WhatsApp Web (Claude no Chrome)

O passo a passo do arquivo comum, com o `lembretes-{data}.csv` (só as linhas `pronto` do tipo da leva), o texto do lembrete com `{primeiro_nome}`, `{dia_e_hora}` e `{hora}` trocados pelos da linha, e o registro:

`python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py registrar --log "<pasta>/lembretes/envios-lembretes.csv" --telefone {telefone} --resultado "{enviada | pulada: motivo | erro}" --campo tipo={tipo} --campo sessao={sessao da linha}`

O registro com `tipo` e `sessao` é o que o `preparar` do dia seguinte usa para não repetir lembrete.

### Envio manual

Entregar os textos de cada lembrete de hoje, prontos para copiar, o caminho absoluto do `lembretes-{data}.csv` (com nome, lembrete e data de cada pessoa) e o roteiro em 5 linhas do arquivo comum.

## B4. Fechamento do dia

Uma mensagem só:

```
✅ Concluído: lembretes de hoje {enviados | prontos para você enviar}.

Enviados: {N} · Pulados: {N} · Para atender pessoalmente: {N}
Para ligar hoje: {N} (lista: {caminho absoluto do ligar-{data}.csv})

Antes de cada sessão de hoje, mande o lembrete de 5 minutos antes:
"{texto aprovado do lembrete de 5 minutos antes}"

Atualize a agenda: quem respondeu "ok" vira confirmado; quem faltou vira faltou.
```
