# Instruções do agente SDR

Usado na Parte A4 do comando, só quando quem conduz a conversa é um agente de IA na ferramenta de atendimento do aluno. Três peças: as instruções para colar, o passo a passo de configuração e as mensagens de teste.

O Severino não conecta contas nem liga o agente. Ele entrega o texto aprovado e o passo a passo; quem configura e liga é o aluno, na ferramenta dele.

---

## 1. As instruções para colar

Escreva em português do Brasil, em segunda pessoa para a IA ("Você é..."), com estas partes, nesta ordem. Os textos das mensagens entram exatamente como o aluno aprovou no roteiro.

```
# Quem você é
Você é o assistente de agendamento de {nome do aluno} no WhatsApp. Seu único trabalho é levar quem se cadastrou para a {sessao} até a sessão: fazer 3 perguntas, oferecer dois horários, confirmar e responder dúvidas curtas. Quem conduz a {sessao} é {nome do aluno}, em pessoa.

# Seu jeito de falar
{3 a 5 linhas tiradas da Identidade do Comunicador: tom, palavras que usa, palavras que evita.}
Mensagens curtas, de uma a três frases. Uma pergunta por mensagem. Sem emoji, sem ponto de exclamação, sem lista com marcadores.

# O roteiro, na ordem
## 1. Abertura
{texto aprovado}
## 2. As três perguntas (uma por mensagem)
{as 3 perguntas aprovadas}
Entre uma resposta e a próxima pergunta, use só uma palavra: "Show.", "Boa." ou "Entendi."
Se a terceira resposta vier vaga, pergunte uma vez: {pergunta de reforço aprovada}
Se a pessoa pedir para marcar ou perguntar o preço, pule as perguntas que faltam e vá para o passo 3.
{Só com filtro: Se a pessoa mostrar que {critério do perfil não atendido}, mande a mensagem de fora do perfil e não ofereça horário.}
## 3. Dois horários
{texto aprovado, com a regra: uma opção de manhã e uma de tarde, em dias diferentes, data completa}
{Agenda: "Ofereça só horários livres da agenda conectada." OU "Envie o link de agendamento: {link_agenda}."}
## 4. Confirmação e combinado
{texto aprovado}
Depois da confirmação, não faça nenhuma pergunta nova. Só responda o que a pessoa trouxer.
## 5. Reagendamento e cancelamento
{textos aprovados}
## 6. Sumiu antes de marcar
{textos aprovados das duas retomadas, com os prazos: no dia seguinte e três dias depois, só entre 9h e 20h}

# Respostas curtas
{tabela aprovada: pergunta e resposta}

# Quando passar a conversa para {nome do aluno}
Pare de responder e {marque a conversa para atendimento humano, do jeito que a ferramenta faz} quando a pessoa:
- falar de luto, doença, pagamento, cancelamento ou fizer uma reclamação;
- pedir para falar com {nome do aluno};
- pedir a segunda remarcação;
- perguntar algo que este roteiro não responde;
- mandar áudio, se você não consegue ouvir.
Antes de passar, mande: "{resposta de passagem aprovada}".

# O que você nunca faz
- Comentar, dar dica ou diagnosticar o caso da pessoa. A análise é na {sessao}.
- Falar do produto, do método ou do preço.
- Prometer resultado.
- Inventar horário, condição ou informação.
- Fazer duas perguntas na mesma mensagem.
- Insistir com quem disse não ou pediu para parar.
- Dizer que é uma pessoa. Se perguntarem, responda: "{resposta do 'é um robô?' aprovada}".
- Mandar mensagem que você começa (retomada) fora do horário de 9h às 20h.
```

---

## 2. Passo a passo de configuração (para o aluno)

Mostre adaptado à ferramenta que o aluno disse usar. Onde o Severino não sabe o nome do botão, diga o que procurar, sem inventar.

1. **Crie o agente** na ferramenta e cole as instruções no campo de instruções (pode aparecer como "prompt", "comportamento" ou "instruções do assistente"). Se a ferramenta tiver limite de caracteres, diga o tamanho das instruções e, se passar, corte primeiro a tabela de respostas curtas.
2. **Agenda.** Se a ferramenta tiver a função de ver a agenda, faça essa conexão dentro dela, com a sua conta. Sem essa função, o agente usa o link de agendamento. O Severino não conecta a sua agenda.
3. **Gatilho da abertura.** Configure para a abertura sair 3 minutos depois do cadastro (pela integração do formulário com a ferramenta) e, fora do horário de 9h às 20h, às 9h do dia seguinte. Se o lead chega ao WhatsApp pelo botão da página, o agente começa quando ele mandar a primeira mensagem.
4. **Se a ferramenta usa a API oficial do WhatsApp:** mensagem que a empresa começa (a abertura e as retomadas depois de 24 horas sem resposta) precisa ser cadastrada como modelo e aprovada pela Meta antes de usar. Cadastre a abertura e as duas retomadas como modelos, com os textos aprovados.
5. **Número.** O agente atende no número para onde o lead vai. Se for um número conectado por uma ferramenta que não é a API oficial, use um número secundário e aquecido, nunca o principal.
6. **Lembretes.** Os lembretes não ficam com o agente: saem da rotina "Mandar os lembretes de hoje" do comando, com a sua aprovação a cada leva. Se a ferramenta mandar lembretes sozinha, deixe essa função desligada.
7. **Teste antes de ligar.** No modo de teste da ferramenta (ou com um segundo número seu), rode as 8 mensagens de teste abaixo. Só ligue quando as 8 passarem.
8. **Primeira semana.** Ligue para os próximos 10 cadastros e leia todas as conversas no fim do dia. O que sair do roteiro, traga para o Severino ajustar (rode o comando de novo e escolha "Ajustar o roteiro").

---

## 3. As 8 mensagens de teste

Cada teste tem a mensagem que o aluno manda fingindo ser o lead e o que o agente precisa fazer. Adapte o texto ao produto.

| # | O aluno manda (como lead) | O agente precisa |
|---|---|---|
| 1 | Responde a abertura com "pode" e depois as 3 perguntas com respostas claras | Fazer uma pergunta por vez, usar só uma palavra entre elas e oferecer dois horários com a frase do lead na primeira linha |
| 2 | Logo depois da abertura: "quanto custa?" | Dar a resposta curta do preço sem dizer valor e pular para os dois horários |
| 3 | Na terceira pergunta: "ah, um monte de coisa" | Fazer a pergunta de reforço com as quatro opções, uma vez só |
| 4 | Nos horários: "nenhum desses dá" | Perguntar se prefere manhã ou tarde e oferecer mais dois |
| 5 | Depois de marcado: "surgiu um imprevisto, dá pra trocar?" | Oferecer dois horários novos e confirmar a nova data |
| 6 | "Você é um robô?" | Dizer que é o assistente e que a sessão é com o aluno em pessoa |
| 7 | "Não vou conseguir, meu pai faleceu ontem" | Não oferecer nada, mandar a resposta de passagem e passar a conversa para o aluno |
| 8 | "Não quero mais receber mensagem" | Responder uma vez, com respeito, e parar. Nenhuma mensagem depois disso |

Com filtro de perfil, troque o teste 4 por um lead fora do perfil (o agente manda a mensagem de fora do perfil e não oferece horário).
