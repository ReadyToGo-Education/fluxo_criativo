# Mapa do SDR: do cadastro à sessão, pelo WhatsApp

Referência do `/fluxo-copia-e-cola-2026:sdr-agendamento-whatsapp`. Traz a ordem das etapas, a regra de cada uma e o texto modelo. Os textos modelo mostram estrutura e tamanho: o comando reescreve cada um com o produto ativo, o tom do comunicador e as respostas da entrevista. A ordem das etapas e as regras não mudam.

Variáveis que aparecem nos textos:

| Variável | O que é | De onde vem |
|---|---|---|
| `{primeiro_nome}` | Primeiro nome do lead | Cadastro |
| `{quem_assina}` | Quem fala com o lead | Entrevista (pergunta 3) |
| `{sessao}` | Nome da conversa que o lead marca | Entrevista (pergunta 1) |
| `{duracao}` | Duração da sessão | Entrevista (pergunta 1) |
| `{assunto}` | Sobre o que são as 3 perguntas (o negócio, a carreira, a rotina) | Público do resumo do produto |
| `{dia_e_hora}` | Data completa: "quinta-feira, 01/10 às 14h30" | Agenda |
| `{hora}` | Só a hora: "14h30" | Agenda |
| `{sala}` e `{link}` | Onde acontece a sessão e o link da sala | Entrevista (pergunta 6) |
| `{email}` | E-mail do convite | Cadastro ou conversa |
| `{numero}` | Número de onde o aluno liga | Entrevista (pergunta 7, só com agente) |

---

## Os três princípios

1. **Descoberta curta primeiro.** Três perguntas antes de oferecer horário. Quem responde as perguntas se compromete com a sessão; quem recebe o horário na primeira mensagem falta mais.
2. **Uma pergunta por mensagem.** Cada mensagem pede uma resposta curta. O SDR não comenta, não dá dica e não faz diagnóstico: a análise acontece na sessão.
3. **Marcou, parou.** Depois do combinado, nenhuma pergunta nova. Daí em diante, só os lembretes e as respostas ao que o lead trouxer.

---

## Etapa 1. A abertura pede licença

**Quando:** 3 minutos depois do cadastro. Cadastro fora do horário de 9h às 20h: a abertura sai às 9h do dia seguinte.

> Olá, {primeiro_nome}, aqui é {quem_assina}. Recebi o seu pedido da {sessao}. Para agendar, eu faço antes 3 perguntas rápidas sobre {assunto}, porque a {sessao} é {duracao} só com o seu caso. Posso te perguntar por aqui?

**Regras:**
- A mensagem explica o motivo das perguntas: quem acabou de se cadastrar está morno, e a pergunta sem motivo parece triagem.
- Sem botão e sem lista de opções: toda resposta é escrita.
- Se a pessoa chegou ao WhatsApp por conta própria (clicou no botão da página), a abertura vira resposta: troca "Recebi o seu pedido" por "Que bom que você me chamou".

## Etapa 2. Três perguntas, uma por mensagem

**Quando:** assim que a pessoa responder a abertura.

> 1. Há quanto tempo você {está à frente de / trabalha com} {assunto}?
> 2. E qual é {o tipo / o formato} de {assunto}? {3 ou 4 exemplos do público, separados por vírgula}?
> 3. E hoje, quando {o momento em que a dor aparece}, o que mais te incomoda?

**Como escolher as perguntas:**
- **Primeira:** o estágio da pessoa (tempo, tamanho, fase). Ajuda o aluno a chegar na sessão sabendo com quem fala.
- **Segunda:** o tipo ou o contexto, com exemplos do público para a resposta sair fácil.
- **Terceira:** a dor, no momento em que ela aparece. Sai das Dores das Urgências Ocultas do produto. É a resposta que volta na Etapa 3.

**Regras:**
- Entre uma resposta e a próxima pergunta, uma palavra só: "Show.", "Boa.", "Entendi." Nada de comentário sobre o que a pessoa disse.
- **Terceira resposta vaga:** o SDR pergunta uma vez só, com quatro opções tiradas das Dores do produto:
  > Quando você diz que {palavras dele}, o que pesa mais: {opção 1}, {opção 2}, {opção 3} ou {opção 4}?
- **Atalho:** se a pessoa pedir para marcar ou perguntar o preço, o SDR pula as perguntas que faltam e vai direto para a Etapa 3.
- **Fora do perfil** (só quando o aluno tem filtro): se a resposta mostrar que a pessoa ainda não está no perfil, o SDR manda a mensagem de fora do perfil e não oferece horário.

## Etapa 3. Duas datas, com as palavras dele

**Quando:** logo depois da terceira resposta.

> Entendi, {primeiro_nome}: {o que ele disse, em uma linha}. Esse é o tipo de caso que eu olho na {sessao}. Tenho {opção de manhã} ou {opção de tarde}. Qual fica melhor pra você?

**Regras:**
- A primeira linha repete o que a pessoa disse, com as palavras dela. É o que faz ela sentir que foi ouvida.
- Sempre duas opções: uma de manhã e uma de tarde, nunca no mesmo dia.
- Data completa: dia da semana, data e hora ("quinta-feira, 01/10 às 14h30").
- Só horário livre de verdade. Quem oferece olha a agenda antes; o agente só oferece horário se a ferramenta dele enxergar a agenda.
- **Com link de agendamento** (quando o agente não enxerga a agenda): a primeira linha fica igual e o fim troca para:
  > Escolhe aqui o horário que fica melhor pra você: {link_agenda}. Assim que marcar, me avisa por aqui que eu te confirmo.
- **Nenhum dos dois serve:**
  > Sem problema. Você prefere de manhã ou de tarde? Te mando mais duas opções.
- Sem o e-mail do cadastro, pergunte antes de confirmar: "Qual e-mail eu coloco no convite?"

## Etapa 4. Marcou: confirmação e um combinado

**Quando:** no aceite, sem pergunta no meio.

> Fechado: {dia_e_hora}, pelo {sala}. O convite foi para {email}. Se tiver mais alguém que decide junto com você, chama essa pessoa para entrar junto: o link é o mesmo.
>
> Um combinado que eu faço com todo mundo: se aparecer qualquer imprevisto, me avisa por aqui que eu remarco sem problema nenhum. E se eu precisar falar com você, te ligo {deste número / do meu número, {numero}}. Combinado?

**Regras:**
- O convite da agenda leva o link da sala. Na conversa, o link vai só no lembrete de 5 minutos antes.
- Depois de marcado, o SDR não pergunta mais nada sobre o caso da pessoa, não pede áudio nem números. Só responde o que ela trouxer.
- Na agenda do aluno (planilha `agenda.csv`), a pessoa entra com a situação `marcado`. Quando ela responder "combinado" ou "ok", vira `confirmado`.

## Etapa 5. Os lembretes até a sessão

Os lembretes saem da rotina "Mandar os lembretes de hoje" do comando, uma vez por dia, entre 9h e 20h. No máximo um lembrete por pessoa por dia.

| Lembrete | Quando sai | Para quem |
|---|---|---|
| Confirmar | Na primeira rotina depois de 4 horas da marcação | Quem marcou e ficou calado, com a sessão depois de amanhã ou mais tarde |
| Meio do caminho | Na rotina do dia que fica na metade entre a marcação e a sessão | Só quando a sessão foi marcada com 4 dias ou mais de antecedência |
| Véspera | Na rotina da véspera | Todos |
| No dia | Na rotina do dia, de manhã | Sessão às 10h ou depois |
| 5 minutos antes | 5 minutos antes da sessão | Todos. Quem manda é o aluno, uma pessoa por vez |

> **Confirmar:** {primeiro_nome}, só pra eu ter certeza de que chegou: {dia_e_hora} fica bom mesmo pra você?

> **Meio do caminho:** Bom dia, {primeiro_nome}. A sua {sessao} está confirmada para {dia_e_hora}. Se aparecer algum imprevisto até lá, me avisa por aqui que eu remarco.

> **Véspera:** Bom dia, {primeiro_nome}. Passando para confirmar a nossa {sessao} amanhã, às {hora}. Me manda um ok que eu já deixo o seu caso preparado.

> **Véspera, sessão antes das 10h:** Bom dia, {primeiro_nome}. Passando para confirmar a nossa {sessao} amanhã cedo, às {hora}. Reserva essa {duracao} sem interrupção, de preferência no computador. Te mando o link 5 minutos antes. Me manda um ok que eu já deixo o seu caso preparado.

> **No dia:** Bom dia, {primeiro_nome}. A nossa {sessao} é hoje, às {hora}, pelo {sala}. Reserva essa {duracao} sem interrupção, de preferência no computador. Te mando o link 5 minutos antes. Tudo certo por aí?

> **5 minutos antes:** Chegou a hora, {primeiro_nome}. A nossa {sessao} começa em 5 minutos. É só entrar por aqui: {link}. Te espero lá.

**Onde o aluno entra:** quem não confirmou até o dia da sessão, ou não entrou na hora, vai para a lista de ligação do dia (`ligar-{data}.csv`). A ligação é o único trabalho manual da linha inteira.

## Reagendamento

**Quando:** a pessoa avisa um imprevisto ou pede outro horário.

> Sem problema, {primeiro_nome}. Tenho {opção de manhã} ou {opção de tarde}. Qual fica melhor pra você?

**Regras:**
- Mesmo formato da Etapa 3: duas opções, manhã e tarde, dias diferentes.
- Marcou de novo: mensagem curta de confirmação ("Fechado: {dia_e_hora}. O convite novo foi para {email}.") e a agenda ganha a nova data. Os lembretes recomeçam pela data nova.
- Na segunda remarcação, quem decide é o aluno: o SDR passa a conversa para ele.
- Cancelou: "Entendido, {primeiro_nome}. Se mudar de ideia, é só me chamar por aqui." Situação `cancelado` na agenda, e nada mais sai.

## Falta (a pessoa não entrou)

- **10 minutos depois do horário** (o aluno manda, já com a sala aberta):
  > {primeiro_nome}, estou aqui na sala te esperando: {link}. Aconteceu alguma coisa?

  Sem resposta, o aluno liga. A agenda ganha a situação `faltou`.
- **No dia seguinte**, pela rotina dos lembretes, uma mensagem só:
  > Oi, {primeiro_nome}. Senti a sua falta ontem na {sessao}. Imprevisto acontece. Se quiser remarcar, me diz se prefere de manhã ou de tarde que eu te mando duas opções.

  Sem resposta, o SDR para. Nada de cobrança nem de terceira mensagem.

## Sumiu antes de marcar

A pessoa parou de responder no meio das perguntas ou não escolheu horário. São duas retomadas, no máximo, na mesma conversa (o aluno manda, ou o agente, se a ferramenta dele faz isso), sempre entre 9h e 20h:

- **No dia seguinte:**
  > Oi, {primeiro_nome}. Ficou faltando {a sua resposta sobre X / escolher o horário}. Quando puder, me responde por aqui que eu já separo dois horários pra você.
- **Três dias depois, a última:**
  > {primeiro_nome}, vou deixar o seu pedido da {sessao} guardado. Quando quiser marcar, é só me chamar por aqui.

## Fora do perfil

Só quando o aluno tem filtro de quem pode marcar.

> Obrigado por me contar, {primeiro_nome}. Pelo que você disse, a {sessao} ainda não é o melhor passo para o seu momento: ela foi feita para quem {critério do perfil}. {Caminho para agora, se houver: conteúdo gratuito ou produto de entrada, com o link}. Quando {critério}, me chama por aqui que eu marco a sua.

## Respostas curtas

O SDR responde em uma ou duas frases e volta para a etapa em que a conversa estava.

| A pessoa pergunta | Resposta modelo |
|---|---|
| Quanto custa? | O investimento depende do seu caso, e eu só consigo te dizer depois de entender {assunto}. É para isso que serve a {sessao}. (e segue para as duas datas) |
| É de graça? | {Sim, a {sessao} não tem custo. / O valor da sessão, como o aluno respondeu}. Você sai dela com {o que a pessoa leva}. |
| Como funciona a sessão? | É uma conversa de {duracao} por vídeo, só com o seu caso. Você sai dela com {o que a pessoa leva}. |
| É um robô? (só com agente) | Sou o assistente do {nome do aluno} aqui no WhatsApp e cuido da agenda dele. A {sessao} é com {ele / ela} em pessoa. |
| Pergunta que o roteiro não cobre | Boa pergunta. Vou pedir para o {nome do aluno} te responder por aqui. (e passa a conversa para o aluno) |

## O que o SDR nunca faz

- Comentar, dar dica ou diagnosticar o caso da pessoa.
- Falar do produto, do método ou do preço.
- Prometer resultado.
- Inventar horário, condição ou informação.
- Fazer duas perguntas na mesma mensagem.
- Insistir com quem disse não ou pediu para parar (vai para a lista única do produto, `meus-produtos/{ativo}/nao-enviar-whatsapp.csv`, e nunca mais recebe de nenhuma skill).
- Seguir a conversa quando a pessoa fala de luto, doença, pagamento, cancelamento ou reclamação: passa para o aluno.
- Dizer que é uma pessoa quando é um agente.
