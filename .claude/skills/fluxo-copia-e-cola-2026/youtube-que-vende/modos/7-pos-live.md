# Modo 7. Pós-live no WhatsApp

Converte quem já assistiu. Quem chega do YouTube já conhece o criador, então a conversa é mais curta e mais pessoal. O modo escreve as mensagens por grupo e organiza o envio com segurança.

## O que já vem do produto (não perguntar)

Produto, preço, tom do comunicador e objeções, do `resumo-produto.md`. Se a live foi feita no modo 6, ler o arquivo salvo (tema, oferta, condição, prazo, link) e não perguntar de novo.

## Perguntas (uma por vez, só as que faltam)

1. A live (pular se veio do modo 6):
   ```
   Qual foi a live ou o vídeo, e qual a oferta?
   (ex: "live de quinta sobre os 3 erros da primeira venda; mentoria por R$ 497 até domingo 23h59")
   ```
2. As listas que o aluno tem:
   ```
   Quais listas você tem desta live? Pode marcar mais de uma, separando por vírgula.

   1. Inscritos (com nome e WhatsApp)
   2. Quem assistiu (presença)
   3. Quem comprou

   Digite os números:
   ```
3. Envio:
   - Conferir se a Z-API está configurada, sem mostrar valores: `grep -q "^ZAPI_INSTANCE_ID=." .env`, o mesmo para `ZAPI_TOKEN` e `ZAPI_CLIENT_TOKEN`.
   - Com as 3 presentes:
     ```
     Como você quer enviar?

     1. Pelo seu WhatsApp conectado (eu envio em levas pequenas, com a sua aprovação)
     2. Pelo WhatsApp Web no seu Chrome (eu abro cada conversa e envio, em levas pequenas, com a sua aprovação)
     3. Eu mesmo envio (você recebe as mensagens e a lista organizada)

     Digite o número:
     ```
   - Sem a Z-API: tirar a opção 1 do menu e oferecer as opções 2 e 3. A opção 2 é o caminho padrão de quem não tem Z-API. Dizer em uma linha que o envio pelo celular conectado pode ser ligado depois com o `/configurar-zapi`.
   - Sem o Claude no Chrome conectado: tirar a opção 2 e seguir com a 3.
   - Em qualquer opção, o número usado deve ser secundário e aquecido, nunca o principal.

## Parte A. As mensagens

```
🔍 Próximo passo: escrever as mensagens de pós-live para os 3 grupos. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/rules/tempo-estimado.md`}.
```

Três grupos, de 3 a 5 mensagens curtas cada, com o momento de envio:

- **Assistiu e não comprou:** lembrete do ponto mais forte da live, resposta a uma objeção, convite para conversar, aviso de encerramento.
- **Se inscreveu e faltou:** link da gravação ou de um trecho, resumo, oferta.
- **Comprou:** boas-vindas, primeiro passo, pedido de retorno (o retorno que chegar vai para o `depoimentos.md`, pela regra de depoimentos).

Regras das mensagens:
- Cada mensagem termina com uma pergunta ou um único link. Link com rastreio `sck=whatsapp|{slug-da-live}|pos-live|msg-{n}`, barra codificada como `%7C` (`.claude/rules/rastreio/rastreio-de-vendas.md`).
- Começa com `{primeiro_nome}` quando fizer sentido; o envio troca pelo nome da pessoa.
- Prazo e bônus só se forem reais. Nada de urgência inventada.
- A última mensagem de cada grupo diz como parar de receber ("se não quiser mais receber, é só responder SAIR").

Junto, os **critérios para passar a conversa para uma pessoa do comercial** (ex: perguntou de parcelamento, pediu para falar com alguém, respondeu duas vezes). Se o aluno tem comercial, apontar o `/comercial-playbook` para o roteiro da conversa.

Formato:

```
GRUPO: ASSISTIU E NÃO COMPROU
| Momento | Mensagem pronta | Objetivo |
GRUPO: SE INSCREVEU E FALTOU
...
GRUPO: COMPROU
...
QUANDO PASSAR PARA O COMERCIAL
```

Aprovação das mensagens (`1. Aprovar e salvar` / `2. Quero ajustar algo`). Salvar em `meus-produtos/{ativo}/entregas/youtube/pos-live/{slug-da-live}/mensagens.md` e cada mensagem aprovada em `mensagem-{grupo}-{n}.txt` na mesma pasta.

## Parte B. A lista

O aluno salva as listas exportadas (CSV, da plataforma de cadastro, da live e do checkout) na pasta `meus-produtos/{ativo}/entregas/youtube/pos-live/{slug-da-live}/` e avisa. Nome e telefone nunca aparecem no chat: o script lê, separa e mostra só a contagem.

```
⏳ Passo 1/2: organizar a lista em 3 grupos e tirar quem não pode receber.
```

```
python3 .claude/skills/fluxo-copia-e-cola-2026/youtube-que-vende/scripts/pos-live-whatsapp.py preparar \
  --inscritos "<pasta>/inscritos.csv" [--presentes "<pasta>/presentes.csv"] [--compradores "<pasta>/compradores.csv"] \
  --pasta "<pasta>" --nao-enviar "meus-produtos/{ativo}/entregas/youtube/nao-enviar.csv"
```

- O script só aceita quem autorizou receber mensagem. Se a lista não tiver coluna de autorização, ele para e avisa. Perguntar ao aluno:
  ```
  A sua lista não tem a coluna de autorização para WhatsApp.
  O formulário de cadastro da live avisava que a pessoa receberia mensagens no WhatsApp?

  1. Sim, avisava e a pessoa aceitou ao se cadastrar
  2. Não avisava (não vou enviar para essa lista)

  Digite o número:
  ```
  Só com a opção 1 rodar de novo com `--cadastro-autorizou`. Com a opção 2, encerrar a parte de envio e entregar só as mensagens.
- Mostrar a contagem por grupo e por motivo de exclusão e o caminho absoluto de `lista-pos-live.csv`, para o aluno abrir e conferir.

## Parte C. O envio seguro

Regras que valem nos dois jeitos de enviar:

1. Só para quem autorizou. Quem pediu para parar entra no `nao-enviar.csv` e nunca mais recebe.
2. Levas pequenas: até 20 pessoas por vez (máximo 30), um grupo e uma mensagem por leva.
3. 2 minutos entre uma pessoa e outra. Só entre 9h e 20h.
4. Antes de cada envio, ler as últimas mensagens da conversa. Quem falou de luto, doença, pagamento ou cancelamento não recebe oferta: vai para a lista de atender pessoalmente.
5. O aluno aprova a lista e o texto de cada leva antes de sair qualquer mensagem.

### Envio pelo WhatsApp conectado

1. Conferir a leva sem enviar nada:
   ```
   ⏳ Passo 2/2: ler as últimas mensagens de cada pessoa da leva.
   ```
   `python3 .claude/skills/fluxo-copia-e-cola-2026/youtube-que-vende/scripts/pos-live-whatsapp.py enviar --pasta "<pasta>" --grupo {grupo} --mensagem "<pasta>/mensagem-{grupo}-{n}.txt" --leva 20 --nao-enviar "<...>/nao-enviar.csv" --simular`
2. Mostrar o pedido de aprovação, sem nomes nem telefones no chat:
   ```
   Leva pronta para enviar

   Grupo: {grupo}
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
3. Só com a opção 1, rodar o mesmo comando sem `--simular`, em segundo plano (a leva leva vários minutos). O script confere a conversa de novo logo antes de cada envio.
4. No fim, mostrar o resumo (enviadas, puladas por motivo, erros, quantos faltam no grupo) e o caminho do `envios.csv`. Cada nova leva pede nova aprovação.
5. Tratar a saída: `FORA_DO_HORARIO` (avisar e oferecer retomar no horário), `INTERROMPIDO` (3 erros seguidos: pedir para conferir a conexão no `/configurar-zapi`), `ZAPI_NAO_CONFIGURADA` (seguir no envio manual).

### Envio pelo WhatsApp Web (Claude no Chrome)

Usa o Claude no Chrome no WhatsApp Web que o aluno já deixou conectado no navegador dele. Nunca pedir senha nem código, nunca desconectar a conta.

1. Pedir ao aluno que abra `web.whatsapp.com` no Chrome e confirme que o WhatsApp está conectado.
2. Mostrar a leva (até 20 pessoas, só a contagem por grupo e os primeiros nomes) e o texto de cada grupo, e pedir a aprovação da leva: `1. Aprovar e enviar esta leva` / `2. Quero ajustar algo`. Sem aprovação, nada sai.
3. Para cada pessoa da leva aprovada:
   - abrir a conversa pelo endereço `https://web.whatsapp.com/send?phone={telefone com 55}`;
   - ler as últimas mensagens da conversa. Se a pessoa falou de luto, doença, pagamento ou cancelamento, ou pediu para parar, pular, anotar o motivo e seguir para a próxima (quem pediu para parar vai para o `nao-enviar.csv`);
   - colar o texto do grupo dela e enviar;
   - anotar no `envios.csv` (enviada, pulada ou erro) e esperar 2 minutos antes da próxima pessoa.
4. Só entre 9h e 20h. Ao fim da leva, mostrar o resumo (enviadas, puladas por motivo, erros) e pedir a aprovação da próxima. Nunca emendar duas levas sem um novo "sim".
5. Parar na hora e avisar o aluno se o WhatsApp mostrar aviso de bloqueio, pedir verificação, desconectar ou se 3 envios seguidos falharem.

Uma leva de 20 leva cerca de 40 minutos por causa da pausa entre as pessoas. O aluno pode deixar rodando e voltar no fim.

### Envio manual

Entregar:
- as mensagens aprovadas por grupo, prontas para copiar;
- o caminho absoluto da `lista-pos-live.csv` (com a coluna de grupo e de situação);
- o roteiro de envio seguro em 5 linhas: uma leva de até 20 por vez, abrir a conversa e ler as últimas mensagens antes de colar, pular e anotar quem falou de luto, doença, pagamento ou cancelamento, esperar 2 minutos entre uma pessoa e outra, anotar quem pediu para parar no `nao-enviar.csv`.

## Próximo passo sugerido

Quem respondeu com interesse vai para o comercial (`/comercial-playbook`). Na semana seguinte, recomeçar pelo modo 1 com o que a live mostrou.
