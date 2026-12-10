---
name: "source-command-fluxo-copia-e-cola-2026-sdr-agendamento-whatsapp"
description: "Roteiro do SDR no WhatsApp que leva o lead do cadastro à call: 3 perguntas, 2 horários, confirmação, lembretes, remarcação e falta."
---

# source-command-fluxo-copia-e-cola-2026-sdr-agendamento-whatsapp

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:sdr-agendamento-whatsapp` do workshop (ou `fluxo-copia-e-cola-2026:sdr-agendamento-whatsapp`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/sdr-agendamento-whatsapp.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# SDR de agendamento no WhatsApp

Leva quem se cadastrou para a sessão estratégica até a sessão, pelo WhatsApp. Entrega três peças:

1. **O roteiro do SDR**, com todas as mensagens: abertura, 3 perguntas de qualificação, 2 horários, confirmação com combinado, lembretes até a sessão, remarcação, falta, retomada de quem sumiu, fora do perfil e respostas curtas.
2. **As instruções do agente**, para quem quer um agente de IA conduzindo a conversa na ferramenta de atendimento que já usa: o texto para colar, o passo a passo e as 8 mensagens de teste.
3. **A rotina dos lembretes de hoje**: lê a agenda, separa quem recebe qual lembrete, envia com segurança e devolve a lista de quem ligar.

Esta skill leva até a call. Quem conduz a call é o `/fluxo-copia-e-cola-2026:apresentacao-que-fecha`.

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/sdr-agendamento-whatsapp/`:
- `mapa-do-sdr.md`: as etapas, as regras de cada uma e os textos modelo. Leia antes da Parte A3.
- `instrucoes-do-agente.md`: o modelo das instruções do agente, a configuração e os testes. Leia antes da Parte A4.
- `lembretes-do-dia.md`: a Parte B inteira.
- `agenda-modelo.csv`: a planilha da agenda, vazia.
- `scripts/lembretes-sdr.py`: separa os lembretes e entrega o envio ao script comum `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py` (regras em `_comum/whatsapp/envio-seguro.md`, na mesma pasta).

O Severino não conecta agenda, CRM nem ferramenta de atendimento, e não liga agente nenhum. Ele escreve, o aluno aprova e configura. Nenhuma mensagem sai para lead sem o texto e a regra aprovados.

---

## Passo 0. Contexto

1. Mostre, antes de qualquer pergunta:

> Esta é uma estratégia apresentada no Fluxo Copia e Cola, fora da recomendação padrão do Severino. Se o seu analisador orientou outro caminho, siga o analisador.

2. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme "Contexto Persistente do Negócio" no CLAUDE.md).
3. **Confira se a venda é por call.** Veja o preço em `## Produto`. A partir de cerca de R$ 3.800, siga. Abaixo disso, pergunte:

```
Como você vende o {nome do produto} hoje?

1. Em chamada de vídeo, com sessão estratégica
2. Por WhatsApp ou direto pela página

Digite o número:
```

   - **1:** siga.
   - **2:** avise e deixe o aluno decidir:

```
Este roteiro foi feito para levar o lead até uma chamada com você.
Com o {nome do produto} a {preço} vendido por mensagem, o caminho
que costuma render mais é o playbook de venda por WhatsApp.

1. Criar o playbook de venda por WhatsApp com /comercial-playbook (recomendado)
2. Seguir com o roteiro de agendamento mesmo assim

Digite o número:
```

   Com 1, encaminhe para `/comercial-playbook` e encerre. Com 2, siga.

4. **Escolha da parte.** Procure `meus-produtos/{ativo}/entregas/comercial/sdr-agendamento/roteiro-sdr.md`.
   - Não existe: vá para a Parte A.
   - Existe: pergunte:

```
Você já tem o roteiro do SDR do {nome do produto}.

1. Mandar os lembretes de hoje
2. Ajustar uma parte do roteiro
3. Refazer o roteiro do zero

Digite o número:
```

   Com 1, vá para a Parte B. Com 2, vá para "Ajustar o roteiro". Com 3, Parte A.

---

## Parte A. O roteiro do SDR

### A1. O que já existe

Antes de perguntar, aproveite o produto:

| No produto | Vira no roteiro |
|---|---|
| Público e "Para quem é" | O `{assunto}` das perguntas, os exemplos da segunda pergunta e a proposta de filtro de perfil |
| Dores das Urgências Ocultas | A terceira pergunta e as quatro opções da pergunta de reforço |
| Identidade do Comunicador | Quem assina, o tom das mensagens e o "jeito de falar" do agente |
| Objeções principais | As respostas curtas (preço, "é de graça?", "como funciona?") |
| `entregas/comercial/apresentacao-que-fecha/` | Se existir, a sessão entrega o diagnóstico com 3 ações: proponha isso como "o que a pessoa leva" |

### A2. Entrevista, uma pergunta por vez

Pule o que o produto já respondeu. Ordem:

1. Como se chama a conversa que o lead marca com você, quanto tempo ela dura e se ela tem custo? (ex: "Sessão Estratégica, 1 hora, gratuita"; "Diagnóstico, 30 minutos, gratuito")
2. O que a pessoa leva dessa conversa, comprando ou não? (ex: "um raio X do negócio com 3 ações para a semana"). Com a apresentação que fecha pronta, proponha o diagnóstico e peça confirmação.
3. Quem vai conduzir as conversas no WhatsApp?

```
1. Eu (ou alguém da minha equipe), com o roteiro na mão
2. Um agente de IA, na ferramenta de atendimento que eu já uso
3. Ainda não sei

Digite o número:
```

   - **2:** pergunte em seguida qual é a ferramenta (resposta aberta). Se o aluno não tiver nenhuma, recomende começar pela opção 1.
   - **3:** recomende começar pela opção 1 nas primeiras 10 a 20 conversas, para ajustar as mensagens com respostas reais, e passar para o agente depois (rodando o comando de novo, em "Ajustar uma parte do roteiro").
4. Quem pode marcar a sessão? (ex: "quem fatura acima de R$ 50 mil por mês", "quem já atende pelo menos 10 clientes", "qualquer pessoa do público"). Proponha o critério a partir de "Para quem é" e peça confirmação. Sem filtro, a mensagem de fora do perfil não entra.
5. Como você marca os horários hoje?

```
1. Olho a minha agenda e combino o horário na conversa
2. Tenho um link de agendamento (Google Agenda, Calendly ou parecido)

Digite o número:
```

   - **2:** peça o link. O Severino só usa o link: não conecta a agenda.
   - **1 com agente:** avise que o agente só oferece horário se a ferramenta dele enxergar a agenda. Pergunte se enxerga (`1. Sim` / `2. Não ou não sei`). Com 2, recomende criar uma página de agendamento (o Google Agenda tem essa função) e peça o link.
6. Por onde acontece a sessão, e o link da sala é sempre o mesmo? (ex: "Google Meet, link fixo"; "Zoom, link novo a cada sessão"). Link fixo fica guardado no roteiro; link que muda vai na coluna `link` da agenda.
7. Só com agente: de qual número você liga quando precisa falar com o lead? (entra no combinado da confirmação)

Resumo com confirmação antes de escrever:

```
Resumo do que vou montar:
- Sessão: {nome}, {duração}, {com ou sem custo}
- A pessoa leva: {o que leva}
- Quem conduz: {você com o roteiro | agente na {ferramenta}}
- Perfil: {critério | sem filtro}
- Horários: {você oferece olhando a agenda | o agente oferece pela agenda conectada | link de agendamento}
- Sala: {sala}, link {fixo | por sessão}

1. Tudo certo, pode escrever
2. Quero ajustar algo
```

### A3. Escrever o roteiro

```
🔍 Próximo passo: escrever o roteiro do SDR com todas as mensagens, do cadastro à sessão. Tempo estimado: 2 a 3 minutos.
```

Siga `mapa-do-sdr.md`. Mantenha a ordem das etapas, os três princípios e as regras de cada etapa; reescreva os textos modelo com o produto ativo, o tom do comunicador e as respostas da entrevista:

- As 3 perguntas: estágio, tipo (com 3 ou 4 exemplos do público) e dor no momento em que ela aparece, tirada das Dores das Urgências Ocultas. A pergunta de reforço leva quatro opções das mesmas Dores, na linguagem do público.
- Os dois horários: deixe `{opção de manhã}` e `{opção de tarde}` como lacunas, com a regra ao lado. Com link de agendamento, use a variação com link.
- Lembretes, remarcação, falta, retomadas, fora do perfil e respostas curtas: todos os textos do mapa, adaptados. Fora do perfil, com caminho para agora, leva link com rastreio `sck=whatsapp|sdr|1a1|fora-do-perfil`, barra codificada como `%7C` (`.claude/rules/rastreio/rastreio-de-vendas.md`).
- Com o aluno conduzindo, a abertura e o combinado falam em nome dele. Com agente, também, e a resposta do "é um robô?" entra nas respostas curtas.

Antes de mostrar, aplique a rotina "AUTO-REVISÃO OBRIGATÓRIA DE COPY" do CLAUDE.md em todas as mensagens. As perguntas das mensagens são a exceção do item 3 do checklist: fazem parte do método de conversa e não são gancho. Nenhuma mensagem fala do produto, do método ou do preço.

Mostre em dois blocos, cada um com o momento de envio e a regra ao lado de cada mensagem:
- **Bloco 1, até marcar:** abertura, 3 perguntas, reforço, dois horários, confirmação e combinado, fora do perfil, respostas curtas.
- **Bloco 2, depois de marcar e quem sumiu:** os 6 lembretes, remarcação e cancelamento, falta (10 minutos depois e dia seguinte), as duas retomadas.

No fim de cada bloco:

```
1. Aprovar este bloco
2. Quero ajustar algo
```

### A4. Instruções do agente (só com agente)

```
🔍 Próximo passo: escrever as instruções do agente SDR com o roteiro aprovado. Tempo estimado: cerca de 90 segundos.
```

Siga `instrucoes-do-agente.md`: as instruções com os textos aprovados, o passo a passo adaptado à ferramenta que o aluno citou e as 8 mensagens de teste. Mostre a contagem de caracteres das instruções. Pergunte `1. Aprovar e salvar` / `2. Quero ajustar algo`.

### A5. Salvar

Pasta: `meus-produtos/{ativo}/entregas/comercial/sdr-agendamento/`. Se já houver roteiro, pergunte antes de substituir.

1. `roteiro-sdr.md`: o mapa em 6 linhas, os três princípios, todas as mensagens aprovadas com o momento e a regra, e "O que o SDR nunca faz".
2. `mensagens/`: um `.txt` por lembrete que sai pela rotina (`lembrete-confirmar.txt`, `lembrete-meio.txt`, `lembrete-vespera.txt`, `lembrete-vespera-cedo.txt`, `lembrete-dia.txt`, `lembrete-falta.txt`), com `{primeiro_nome}`, `{dia_e_hora}` e `{hora}` no lugar dos dados de cada pessoa (nome da sessão, duração e sala já escritos por extenso; sem link da sala, que o script recusa em lembrete de lote). Mais `lembrete-5-minutos.txt`, que o aluno manda pessoalmente.
3. `agenda.csv`: cópia de `agenda-modelo.csv`, só se ainda não existir. Nunca sobrescrever a agenda.
4. Com agente: `instrucoes-agente-sdr.md`.

Feche com uma mensagem só:

```
✅ Concluído: roteiro do SDR salvo. Caminho: {caminho absoluto do roteiro-sdr.md}

Agenda: {caminho absoluto do agenda.csv}
{Com agente: Instruções do agente: {caminho absoluto}}

Como usar:
1. {Com o aluno: Deixe o roteiro aberto no WhatsApp Web ou salve as mensagens como respostas rápidas do WhatsApp Business. | Com agente: Configure o agente pelo passo a passo e rode as 8 mensagens de teste antes de ligar.}
2. A cada sessão marcada, preencha uma linha da agenda.
3. Todo dia de manhã, rode este comando e escolha "Mandar os lembretes de hoje".
4. Cinco minutos antes de cada sessão, mande o lembrete com o link da sala.
```

Diga ainda, em uma linha, que o formulário de cadastro precisa avisar que a pessoa vai receber mensagens no WhatsApp sobre o agendamento: sem esse aviso, os lembretes não saem.

---

## Parte B. Os lembretes de hoje

```
🔍 Próximo passo: separar e enviar os lembretes de hoje (2 passos). Tempo estimado: cerca de 15 segundos para separar, e cerca de 40 minutos por leva de 20 pessoas no envio.
```

Siga `lembretes-do-dia.md`: confirmar se a agenda está atualizada, separar os lembretes com o script, escolher o jeito de enviar (WhatsApp conectado pela Z-API, WhatsApp Web pelo Claude no Chrome ou o aluno envia), aprovar e enviar leva por leva, e fechar com a lista de quem ligar e o lembrete de 5 minutos antes.

---

## Ajustar o roteiro

Pergunte o que mudar (uma mensagem, uma regra, quem conduz, o jeito de marcar horário). Altere só o que foi pedido, passe o trecho novo pela auto-revisão de copy, mostre antes e depois e peça `1. Aprovar e salvar` / `2. Quero ajustar algo`. Se a mudança tocar uma mensagem de lembrete, atualize o `.txt` dela; se tocar o agente, atualize as instruções e diga quais testes rodar de novo.

Quando o aluno trouxer conversas reais (colando ou com o caminho do arquivo), aponte onde o lead travou ou sumiu e proponha o ajuste. Não repita no chat mais do que o trecho que justifica cada mudança.

---

## Próximo passo

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔭 Próximo passo recomendado: /fluxo-copia-e-cola-2026:apresentacao-que-fecha
Para conduzir a sessão que o SDR marcou: diagnóstico e apresentação de fechamento.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Regras

1. Nada inventado: critério de perfil, horário, custo da sessão, o que a pessoa leva e número de telefone só com dado do aluno.
2. Nenhuma mensagem sai para lead sem o texto e a regra aprovados pelo aluno. O Severino não liga agente e não conecta conta.
3. Nome e telefone de lead nunca aparecem no chat: a agenda e as listas são lidas pelo script, que mostra só a contagem.
4. As credenciais da Z-API ficam só no `.env` e nunca aparecem no chat.
5. Mensagem que o SDR começa (abertura, lembretes, retomadas) só entre 9h e 20h. Resposta a quem escreveu pode sair a qualquer hora.
