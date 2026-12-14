# Envio seguro no WhatsApp (comum a todas as skills)

Vale para toda mensagem individual que uma skill do Fluxo Copia e Cola 2026 manda para várias pessoas: pós-live do YouTube, convite e renovação da comunidade, lembretes do SDR, convite e pós-compra da coprodução e qualquer skill nova. Mensagem postada dentro de um grupo o aluno manda ele mesmo.

Script comum: `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py`. Os scripts das skills montam a lista do jeito delas e entregam o envio para ele; qualquer outra lista (CSV com nome e telefone, e colunas `grupo` ou `mensagem` se houver) usa o script comum direto.

## Regras (valem nos três caminhos)

1. **Só para quem autorizou.** Se a lista não tem a coluna de autorização, o script para com `SEM_COLUNA_AUTORIZACAO` e a skill pergunta se o cadastro avisava que a pessoa receberia mensagens no WhatsApp. Só com "sim" roda de novo com `--cadastro-autorizou` (na comunidade, `--compra-autorizou`).
2. **Uma lista só de quem não recebe, por produto:** `meus-produtos/{ativo}/nao-enviar-whatsapp.csv`. Todo envio consulta essa lista antes. Quem pede para parar em qualquer skill entra nela e nunca mais recebe de nenhuma. Na primeira execução, o script junta as listas antigas das skills (`entregas/youtube/nao-enviar.csv`, `entregas/comunidade/nao-enviar.csv`, `entregas/comercial/nao-enviar.csv`, `entregas/coproducao/nao-enviar.csv` e qualquer `nao-enviar*.csv` dentro de `entregas/`); as antigas ficam onde estão, sem uso.
3. **Levas de até 20 pessoas.** Pedido acima de 20 vira 20.
4. **2 minutos entre uma pessoa e outra, só entre 9h e 20h.** O aluno pode estreitar a faixa (`--horario 10-18`), nunca alargar.
5. **Ler as últimas 15 mensagens da conversa antes de cada envio.** Pular quem falou de luto, doença, pagamento ou cancelamento, quem pediu para parar e com quem já houve conversa hoje. Quem falou de luto, doença ou pagamento vai para a lista de atender pessoalmente.
6. **Lista e texto aprovados a cada leva.** Primeiro a conferência sem envio (`--simular`), depois o "sim" do aluno, depois o envio. Nunca emendar duas levas sem um novo "sim".
7. **Parar na hora** ao primeiro aviso de bloqueio, pedido de verificação ou desconexão do WhatsApp, e depois de 3 envios seguidos com erro.
8. **Número secundário e aquecido,** nunca o principal do negócio.

Nome e telefone nunca aparecem no chat: só contagens e o caminho dos arquivos. Exceção: no caminho do WhatsApp Web, o Claude lê os telefones da lista para abrir cada conversa.

## Escolha do caminho

Conferir a Z-API sem mostrar valores: `grep -q "^ZAPI_INSTANCE_ID=." .env`, o mesmo para `ZAPI_TOKEN` e `ZAPI_CLIENT_TOKEN`.

```
Como você quer enviar?

1. Pelo seu WhatsApp conectado (eu envio em levas pequenas, com a sua aprovação)
2. Pelo WhatsApp Web no seu Chrome (eu abro cada conversa e envio, em levas pequenas, com a sua aprovação)
3. Eu mesmo envio (você recebe as mensagens e a lista organizada)

Digite o número:
```

- Sem as 3 variáveis da Z-API: tirar a opção 1 e dizer em uma linha que ela pode ser ligada depois com o `/configurar-zapi`.
- Sem o Claude no Chrome conectado: tirar a opção 2.

## 1. WhatsApp conectado (Z-API)

1. Conferir a leva sem enviar nada, com o comando `enviar` da skill (ou do script comum) e `--simular`. O script grava a conferência (`conferencia-*.csv`) com o resultado de cada pessoa: `pode receber`, `pulada: {motivo}` ou `conferir à mão` (não deu para ler a conversa).
2. Pedir a aprovação, sem nomes nem telefones:
   ```
   Leva pronta para enviar

   {Grupo | Etapa | Lembrete}: {qual}
   Mensagem: {texto aprovado, com {primeiro_nome}}
   Pessoas que podem receber: {N}
   Puladas: {N por motivo}
   Para conferir à mão (não deu para ler a conversa): {N}
   Lista completa da leva: {caminho absoluto do conferencia-*.csv}
   Tempo de envio: cerca de {N x 2} minutos

   1. Aprovar e enviar esta leva
   2. Quero ajustar algo
   3. Cancelar
   ```
3. Só com a opção 1, rodar o mesmo comando sem `--simular`, em segundo plano (a leva leva vários minutos). O script confere a conversa de novo e a conexão do WhatsApp logo antes de cada envio.
4. No fim, mostrar o resumo (enviadas, puladas por motivo, erros, quantos faltam) e o caminho do registro de envios. Cada nova leva pede nova aprovação.
5. Tratar a saída:
   - `FORA_DO_HORARIO`: avisar e oferecer retomar no horário.
   - `INTERROMPIDO`: 3 erros seguidos; pedir para conferir a conexão no `/configurar-zapi`.
   - `BLOQUEIO_OU_DESCONEXAO`: parar tudo, avisar o aluno e pedir que confira o WhatsApp no celular antes de qualquer nova leva. Não tentar de novo no mesmo dia sem o "sim" dele.
   - `ZAPI_NAO_CONFIGURADA`: seguir pelo caminho 2 ou 3.

## 2. WhatsApp Web (Claude no Chrome)

Usa o WhatsApp Web que o aluno já deixou conectado no Chrome dele. **Nunca pedir senha nem código, nunca escanear ou gerar QR Code, nunca clicar em "Desconectar" nem sair da conta.**

1. Pedir ao aluno que abra `web.whatsapp.com` e confirme que está conectado.
2. Rodar a conferência da leva com `--simular` (como no caminho 1, se a Z-API existir) ou, sem ela, pegar as primeiras 20 linhas `pronto` da lista. Mostrar a contagem e o texto e pedir `1. Aprovar e enviar esta leva` / `2. Quero ajustar algo`. Sem aprovação, nada sai.
3. Para cada pessoa da leva aprovada, lendo o telefone direto do arquivo da lista:
   - conferir a lista única: `python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py nao-enviar --contem {telefone}`; se estiver nela, pular;
   - abrir `https://web.whatsapp.com/send?phone={telefone com 55}`;
   - ler as últimas 15 mensagens da conversa, gravar só as que a pessoa mandou em `conversa-atual.txt` (na pasta da leva, sobrescrevendo a cada pessoa) e rodar `envio_seguro.py conferir-conversa --arquivo "<pasta>/conversa-atual.txt"`, com `--conversou-hoje` se a conversa tiver mensagem de hoje (de qualquer lado). Se a resposta for `pular: {motivo}`, pular;
   - colar o texto com os campos trocados pelos da linha (`{primeiro_nome}` e os outros) e enviar;
   - anotar: `envio_seguro.py registrar --log "<registro da skill>" --telefone {telefone} --resultado "{enviada | pulada: motivo | erro}"` mais as colunas da skill (`--grupo`, `--mensagem` ou `--campo coluna=valor`). Quem pediu para parar entra sozinho na lista única;
   - esperar 2 minutos antes da próxima pessoa.
4. Só entre 9h e 20h. Ao fim da leva, apagar o conteúdo de `conversa-atual.txt`, mostrar o resumo e pedir a aprovação da próxima.
5. Parar na hora e avisar o aluno se o WhatsApp mostrar aviso de bloqueio, pedir verificação, pedir para escanear o QR Code de novo, desconectar ou se 3 envios seguidos falharem.

Uma leva de 20 leva cerca de 40 minutos por causa da pausa. O aluno pode deixar rodando e voltar no fim.

## 3. O aluno envia

Entregar as mensagens aprovadas, o caminho absoluto da lista (com a coluna de situação) e o roteiro em 5 linhas: uma leva de até 20 por vez; abrir a conversa e ler as últimas mensagens antes de colar; pular e anotar quem falou de luto, doença, pagamento ou cancelamento; esperar 2 minutos entre uma pessoa e outra; anotar quem pediu para parar com `envio_seguro.py nao-enviar --adicionar {telefone}` (ou mandar a lista para o Claude anotar).

## Comandos do script comum

| Comando | Para quê |
|---|---|
| `preparar --lista X.csv --saida Y.csv` | Limpa qualquer lista: telefone inválido, repetido, sem autorização e quem está na lista única. Colunas `grupo` e `mensagem` são opcionais; as outras colunas viram campos da mensagem (ex.: `Cidade` vira `{cidade}`). |
| `enviar --lista Y.csv --mensagem m.txt` | A mesma mensagem para todos. |
| `enviar --lista Y.csv --mensagens grupo1=a.txt grupo2=b.txt` | Uma mensagem por grupo, na mesma leva. |
| `enviar ... --grupo X` | Só as pessoas de um grupo. |
| `conferir-conversa --arquivo c.txt` | Os mesmos filtros do envio, para o caminho do WhatsApp Web. |
| `registrar --log e.csv --telefone T --resultado R` | Anota um envio do WhatsApp Web; "pediu para parar" vai para a lista única. |
| `nao-enviar` | Tamanho da lista única; `--contem T` confere um telefone; `--adicionar T` acrescenta. |

Opções de todo envio: `--leva` (até 20), `--intervalo` (no mínimo 120 segundos), `--horario` (dentro de 9-20), `--simular`, `--produto` (padrão: o produto ativo). A opção antiga `--nao-enviar` continua aceita: os telefones dela valem e são juntados à lista única.

Cada mensagem vai uma vez por pessoa: o registro de envios guarda telefone e mensagem, e a mesma mensagem não sai duas vezes para o mesmo telefone. A mensagem seguinte da sequência segue normalmente.

Códigos de saída: 0 ok, 1 erro de uso ou de arquivo, 2 Z-API não configurada, 3 fora do horário, 4 interrompido por 3 erros seguidos, 5 autorização não confirmada, 7 aviso de bloqueio ou WhatsApp desconectado.
