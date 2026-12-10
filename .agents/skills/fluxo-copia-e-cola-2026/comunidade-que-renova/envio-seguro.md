# Envio seguro no WhatsApp (convite e renovação)

Vale para toda mensagem individual desta skill: convite para quem está fora do grupo (modo 5) e sequência de renovação (modo 6). Mensagem no grupo o aluno manda ele mesmo.

As regras, a escolha do caminho e os três jeitos de enviar são os mesmos de todas as skills e estão em `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio-seguro.md`. Leia esse arquivo antes da primeira leva. Em resumo: só para quem autorizou; lista única de quem não recebe, `meus-produtos/{ativo}/nao-enviar-whatsapp.csv`; levas de até 20; 2 minutos entre uma pessoa e outra, só entre 9h e 20h; ler as últimas 15 mensagens e pular luto, doença, pagamento, cancelamento, pedido para parar e quem já conversou hoje; aprovação a cada leva; parar no primeiro aviso de bloqueio.

O que é só desta skill:

- Uma etapa e uma mensagem por leva (`convite`, `d7` ou `d1`). Quem já recebeu a mensagem daquela etapa não recebe de novo.
- A lista antiga `entregas/comunidade/nao-enviar.csv`, se existir, é juntada na lista única na primeira vez que qualquer comando roda.
- Gravar a escolha do caminho em `configuracao.md` para não perguntar de novo.

## Participantes do grupo

O modo 4 (medir) e o modo 5 (convite) precisam dos telefones de quem está nos grupos. Três jeitos, na ordem:

1. **Z-API** (se as 3 chaves estiverem no `.env`):
   ```
   python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py membros --listar
   python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py membros \
     --grupo "{nome exato do grupo}" --saida "<pasta>/membros-{grupo}.csv"
   ```
2. **WhatsApp Web, pelo Claude no Chrome** (sem Z-API). Os telefones passam pela conversa neste caminho; avise o aluno em uma linha antes de começar. Só leitura:
   - Pedir ao aluno que abra `web.whatsapp.com` no Chrome, já conectado, e diga o nome do grupo. **Nunca pedir senha nem código, nunca escanear ou gerar QR Code, nunca clicar em "Desconectar", "Sair do grupo", "Remover" ou em qualquer configuração do grupo.**
   - Abrir o grupo, clicar no nome dele no topo da conversa (dados do grupo) e abrir a lista completa de participantes ("Ver tudo").
   - Ler a lista rolando até o fim. Participante que aparece com número: anotar o número. Participante que aparece só com nome (está salvo nos contatos do aluno): passar o mouse ou clicar no nome para ver o número no cartão do contato e anotar; se o número não aparecer, contar como "sem número" e seguir.
   - Gravar só os números, um por linha, em `<pasta>/participantes-{grupo}.txt` (nunca os nomes), e rodar:
     ```
     python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py membros \
       --importar "<pasta>/participantes-{grupo}.txt" --saida "<pasta>/membros-{grupo}.csv"
     ```
     O script limpa o formato, tira repetidos e números de outro país e grava no mesmo formato da Z-API.
   - Mostrar no chat só a contagem (gravados, sem número) e o caminho do CSV. Depois de gravar o CSV, apagar o conteúdo do `.txt`.
   - Grupo com mais de 300 participantes: avisar que a leitura pelo navegador fica longa e oferecer a Z-API ou a planilha.
3. **Planilha do aluno** com uma coluna de telefone (ex.: exportada da ferramenta de gestão do grupo): usar direto em `--membros`, ou passar por `membros --importar` para limpar.

## 1. WhatsApp conectado (Z-API)

1. Conferir a leva sem enviar:
   ```
   ⏳ Passo {X}/{Y}: ler as últimas mensagens de cada pessoa da leva.
   ```
   `python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py enviar --lista "<lista do dia>.csv" --mensagem "<pasta>/mensagem-{etapa}.txt" --leva 20 --simular`
2. Pedir a aprovação no formato de `_comum/whatsapp/envio-seguro.md`, com a linha `Etapa: {convite | aviso de uma semana | véspera}`.
3. Só com a opção 1, rodar o mesmo comando sem `--simular`, em segundo plano.
4. No fim, o resumo (enviadas, puladas por motivo, erros, quantos faltam) e o caminho do `envios.csv`.
5. Saídas (`FORA_DO_HORARIO`, `INTERROMPIDO`, `BLOQUEIO_OU_DESCONEXAO`, `ZAPI_NAO_CONFIGURADA`): tratar como no arquivo comum.

## 2. WhatsApp Web (Claude no Chrome)

O passo a passo do arquivo comum, com a lista do dia (só as linhas `pronto`), o texto da etapa com `{primeiro_nome}` e `{vencimento}` trocados pelos da linha, e o registro na pasta da lista:

`python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py registrar --log "<pasta da lista>/envios.csv" --telefone {telefone} --resultado "{enviada | pulada: motivo | erro}" --mensagem mensagem-{etapa} --campo etapa={etapa}`

O registro com a etapa é o que o comando `renovacao` usa para saber quem já recebeu o aviso e quem recebeu a véspera.

## 3. O aluno envia

Entregar as mensagens aprovadas, o caminho absoluto da lista do dia (com a coluna de situação) e o roteiro em 5 linhas do arquivo comum.

Uma leva de 20 leva cerca de 40 minutos por causa da pausa. O aluno pode deixar rodando e voltar no fim.
