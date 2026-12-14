---
name: "source-command-fluxo-copia-e-cola-2026-depoimentos"
description: "Formulário de feedback com presente liberado depois da garantia. Nota alta vira depoimento; nota baixa, suporte e melhoria do produto."
---

# source-command-fluxo-copia-e-cola-2026-depoimentos

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:depoimentos` do workshop (ou `fluxo-copia-e-cola-2026:depoimentos`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/depoimentos.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Depoimentos com presente depois da garantia

Monta um formulário de feedback para quem comprou, com um presente que abre no dia seguinte ao fim do prazo de garantia, e a leitura diária das respostas. Nota 4 ou 5 vira depoimento em `meus-produtos/{ativo}/depoimentos.md`; nota de 1 a 3 vira e-mail de suporte e ideia de melhoria do produto.

## Usage

```
/fluxo-copia-e-cola-2026:depoimentos            monta (ou retoma) a estrutura
/fluxo-copia-e-cola-2026:depoimentos relatorio  lê as respostas novas
```

Com `relatorio`, siga `.claude/skills/fluxo-copia-e-cola-2026/depoimentos/relatorio.md` e encerre.

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/depoimentos/`: `configurar-do-zero.md`, `perguntas-modelo.md`, `consentimento.md`, `prompt-lovable.md`, `erros-sincronizacao.md`, `lembrete-modelo.md`, `resposta-nota-baixa.md`, `relatorio.md`, `caminho-manual.md`, `anti-reembolso.md` e `scripts/cruzar-compradores.py`.

## Regras desta skill

1. **Nenhum e-mail sai sem "aprovo"** para aquele texto. O e-mail de suporte é aprovado um a um; o lembrete é aprovado uma vez, como modelo, na montagem.
2. **O presente só abre depois do prazo de garantia do produto** (no dia seguinte ao fim dele) e nunca para compra cancelada, devolvida ou contestada. Antes disso, a tela agradece e mostra a data em que o presente abre. Sem exceção, nem a pedido do comprador.
3. **Com o comprador, as palavras reembolso, garantia e devolução não aparecem.** No painel do aluno, sim.
4. **O que o comprador escreveu é literal:** pode cortar, nunca reescrever.
5. **Credenciais:** as do formulário (Hotmart, Kiwify, Mailchimp) o aluno cola direto nos segredos do Lovable; as que o Severino usa ficam só no `.env`. Nada passa pelo chat. Login é o aluno quem faz, na tela do serviço.
6. **Lista de compradores nunca no chat:** só contagens. Nome e e-mail aparecem só quando o aluno precisa decidir algo sobre aquela pessoa. No caminho manual, a lista é processada pelo script.
7. **Nada é apagado:** resposta, comprador, depoimento ou e-mail. Registro de teste recebe a marca de teste e fica fora dos números.
8. **Um passo de configuração por mensagem,** com o nome que aparece na tela, esperando o aluno dizer que fez.

## Passo 0. Contexto e o que já existe

Sem perguntar nada:

1. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (regra "Contexto Persistente do Negócio"). Do resumo saem nome do produto, tipo, preço, Quadro, Furadeira e a Identidade do Comunicador (para o tom do lembrete).
2. Leia `meus-produtos/_depoimentos/configuracao.md`. Se existir, diga em uma linha onde a montagem parou e retome dali, sem refazer o que já está feito.
3. Confira as ferramentas desta conversa:
   - **Lovable:** ferramentas terminadas em `__create_project`, `__send_message`, `__get_project`, `__deploy_project` e a de consultar o banco do projeto. Sem configuração local e com o Lovable ligado, liste os projetos (sem filtro de busca) e, nos que têm banco, consulte `select valor from configuracao where chave = 'skill'`: o projeto desta skill devolve `depoimentos`. Não confie no nome do projeto.
   - **Gmail:** ferramenta de enviar mensagem ou criar rascunho.
   - **Tarefas agendadas do app:** `create_scheduled_task` (servidor `scheduled-tasks`; carregue com `ToolSearch` se estiver adiada).
4. Mostre numa mensagem só:

```
O que já está pronto e o que falta

Lovable: ligado | falta ligar
Gmail: ligado | falta ligar (sem ele, os e-mails saem prontos para você enviar)
Tarefas agendadas: disponível | não disponível (o relatório roda à mão)
Formulário de depoimentos: encontrado, parado no passo {n} | ainda não existe
```

```
🔍 Próximo passo: montar o formulário de feedback com presente e a leitura diária das respostas (8 passos). Tempo estimado: 20 a 40 minutos.
```

Se falta Lovable ou Gmail, a configuração vem **antes** das perguntas (Passo 1), para nada que o aluno responder se perder quando ele abrir conversa nova.

## Passo 1. Configurar o que falta

```
⏳ Passo 1/8: ligar o que falta.
```

Siga `configurar-do-zero.md`, só nas partes que faltam: conta no Lovable, conector do Lovable, conector do Gmail. Cada parte termina com: abrir conversa nova e digitar `/fluxo-copia-e-cola-2026:depoimentos` de novo.

Sem Lovable e sem querer criar conta, ofereça o caminho manual (Google Forms, `caminho-manual.md`) e diga o que se perde: sem trava automática do presente e sem leitura sozinha das compras.

## Passo 2. Produto, plataforma, prazo e presente

```
⏳ Passo 2/8: entender o produto e o presente.
```

Uma pergunta por vez, só o que o resumo e a configuração não respondem.

**2.1 Produtos.** O padrão é o produto ativo. Pergunte se outro produto do Severino também vai ter formulário (cada um ganha o seu formulário e o seu presente, no mesmo aplicativo) e anote a pasta de cada um em `meus-produtos/`.

**2.2 Plataforma.**

```
Onde você vende o {produto}?

1. Hotmart
2. Kiwify
3. Outra plataforma

Digite o número:
```

Com 3, o aplicativo não consegue ler as compras sozinho: siga pelo caminho manual (`caminho-manual.md`), que cruza a planilha exportada da plataforma com as respostas.

**2.3 Prazo de garantia** de cada produto:

```
Qual é o prazo de garantia do {produto} na {plataforma}?

1. 7 dias
2. 15 dias
3. 30 dias
4. Outro

Digite o número:
```

Diga em uma linha: "O presente abre no dia {N + 1} depois da compra, quando o prazo já terminou."

**2.4 Presente.**

```
Qual vai ser o presente de quem responder o formulário?

1. Já sei qual é
2. Quero ajuda para escolher
3. Quero um presente pensado para reduzir os pedidos de reembolso

Digite o número:
```

- **1:** pergunte o que é.
- **2:** sugira 3 presentes a partir da Furadeira. O presente certo melhora o resultado do produto, não é indispensável para usá-lo e não serve para quem nunca abriu o produto.
- **3:** é uma variação do método. Siga `anti-reembolso.md`, que começa pelo aviso de variação, sugere o presente e passa os cuidados obrigatórios.

**2.5 Onde está o presente.** Ele é sempre entregue por link (área de membros, página ou arquivo no Google Drive com "qualquer pessoa com o link"). Se ainda não existe (ex.: agente que vai ser criado com `/criar-agente`), siga e peça o link no Passo 4.

## Passo 3. Perguntas do formulário e autorização

```
⏳ Passo 3/8: montar as perguntas do formulário.
```

Mostre as perguntas de `perguntas-modelo.md` como sugestões, com o objetivo de cada uma ao lado, e diga que o aluno pode trocar, tirar, juntar ou criar perguntas. Ficam sempre o e-mail, a nota e uma pergunta aberta sobre a experiência. Debata até o aluno aprovar a lista.

Mostre o texto da caixa de autorização de `consentimento.md` e peça aprovação:

```
1. Aprovar as perguntas e a autorização
2. Quero ajustar algo
```

## Passo 4. Construir no Lovable

No caminho manual, siga `caminho-manual.md` no lugar dos Passos 4 e 5 e continue no Passo 6 (o lembrete sai pela lista do script).

Confirme antes de gastar créditos (veja a conta e o saldo com a ferramenta de área de trabalho do conector, como no `/pagina-lovable`):

```
Resumo do que vou criar:
- Formulário de feedback: {produtos}
- Plataforma: {Hotmart | Kiwify}
- Presente abre em: dia {N + 1} da compra
- Perguntas: {n} aprovadas, mais a caixa de autorização
- Conta do Lovable: {conta}, {saldo} créditos

1. Tudo certo, pode criar
2. Quero ajustar algo
```

```
⏳ Passo 4/8: construir o formulário no Lovable.
```

1. Monte a mensagem de `prompt-lovable.md` com o que foi aprovado (só o bloco da plataforma do aluno e o visual do design system do produto, pela regra `.claude/rules/design/design-system-do-produto.md`).
2. Crie o projeto pelo conector sem esperar a resposta na mesma chamada (a construção estoura o tempo da chamada) e acompanhe pelo andamento da mensagem. Não repita a criação em caso de demora. Anote o identificador do projeto, não o nome.
3. Quando terminar, confira cada item da lista do fim de `prompt-lovable.md` no projeto, no código e no banco, antes de pedir qualquer coisa ao aluno. O que faltar vira nova mensagem ao projeto, um item por vez.
4. Peça aprovação para publicar, publique e anote o endereço público.
5. **Logo depois de publicar,** peça ao aluno para abrir o endereço /admin, criar a conta com o próprio e-mail e confirmar o e-mail que chegar. A primeira conta criada vira a administradora. Só siga quando ele disser que entrou no painel.
6. **Ligar a plataforma:** siga "Credenciais da Hotmart" ou "Credenciais da Kiwify" e "Depois das credenciais" de `configurar-do-zero.md`, um passo por vez. Publique de novo depois que o aluno colar os segredos (segredo só vale depois de publicar).
7. Confira em `sincronizacao_status` quantos compradores entraram em cada produto e diga os números ao aluno, para ele comparar por alto com as vendas que conhece (quem comprou duas vezes conta uma vez). Erro: `erros-sincronizacao.md`.

Grave `meus-produtos/_depoimentos/configuracao.md` com: caminho (lovable ou manual), plataforma, identificador e endereço do projeto, passo concluído e, por produto, a pasta no Severino, o id na plataforma, o prazo de garantia, o presente, o link do formulário e o dia em que foi ligado. Nenhuma credencial entra nesse arquivo.

Não ofereça webhook: a leitura diária das 6h registra compras e cancelamentos antes de o presente abrir, com um cadastro a menos para o aluno.

## Passo 5. Testar

```
⏳ Passo 5/8: testar o formulário.
```

1. Peça ao aluno para cadastrar o próprio e-mail em /admin, "Cadastrar comprador de teste", num produto ligado, com data de compra de {N + 3} dias atrás (ou cadastre pelo conector, com `teste` verdadeiro).
2. Mande no chat o endereço completo do formulário daquele produto ({endereço publicado}/feedback/{slug}, com o slug consultado em `formularios`) e peça: "Abra este link e responda com o mesmo e-mail que você cadastrou." Confira no banco que a resposta gravou e pergunte se o presente apareceu.
3. Peça para mudar a data de compra para hoje e responder de novo: o presente não pode aparecer, e a tela mostra a data em que ele abre.
4. Mude a situação desse comprador para `cancelada` e peça uma terceira resposta: a tela só agradece, sem presente e sem data.
5. Confira que a sincronização trouxe compradores reais (contagem sem os de teste).

Só declare pronto depois dos três testes de tela. As respostas de teste ficam marcadas e não entram no relatório.

## Passo 6. Levar o link até o comprador

```
⏳ Passo 6/8: escrever o texto de dentro do produto e o e-mail de lembrete.
```

São duas portas. Os dois textos são copy: passam pelo Manual da Copy e pela revisora antes de aparecer.

1. **Dentro do produto.** Texto curto para a última página do material, a área de membros ou a página de boas-vindas, já com o endereço real do formulário daquele produto (nunca colchete no lugar do link). Ponto de partida: "A partir do dia {N + 1} da sua compra, conte como está sendo a sua experiência neste formulário e receba um presente: {endereço}."
2. **Lembrete por e-mail no dia do presente (recomendado).** Parta de `lembrete-modelo.md`. Mostre o texto inteiro e diga que o aluno pode editar o que quiser. Ofereça mandar um e-mail de teste para ele mesmo, com o link real, pelo Gmail; a cada ajuste, ofereça outro teste.

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Com o "aprovo", grave o texto na configuração. Depois, escolha o canal pelo volume que a sincronização mostrou (compradores dos últimos 30 dias, dividido por 30):

```
Por onde o lembrete sai?

1. Pelo seu e-mail de suporte, na leitura diária (até cerca de 50 compradores por dia)
2. Pelo Mailchimp, sozinho, mesmo com o computador desligado (acima de 50 por dia, ou se você já usa)
3. Nenhum, só o link dentro do produto

Digite o número:
```

- **1:** o Gmail ligado deve ser a mesma conta de suporte que aparece na plataforma de venda. Canal `gmail`.
- **2:** mande ao projeto a parte "Lembrete pelo Mailchimp" de `prompt-lovable.md` e siga a mesma parte de `configurar-do-zero.md`. Canal `mailchimp`.
- **3:** canal `nenhum`.

O lembrete vai para quem está entre o dia {N + 1} e o dia {N + 7} da compra, com a compra ativa, sem lembrete enviado e sem resposta. Quem já tinha passado disso quando o formulário foi ligado nunca recebe, para a primeira rodada não disparar para a base inteira.

## Passo 7. Agendar a leitura diária

```
⏳ Passo 7/8: agendar a leitura das respostas.
```

Explique o que roda sozinho e o que depende do computador:

- **Roda sozinho, no Lovable:** a leitura das compras às 6h, a trava do presente e, no canal Mailchimp, o lembrete.
- **Depende do Claude aberto:** o relatório (depoimentos e suporte às notas baixas) e, no canal Gmail, o lembrete. Eles leem o conector do Gmail e gravam o `depoimentos.md` no seu computador.

```
Como você quer rodar a leitura das respostas?

1. Tarefa agendada no app do Claude, todo dia às 10h (recomendado)
2. Eu rodo à mão, toda manhã

Digite o número:
```

- **1:** crie com `create_scheduled_task`: `taskId` `depoimentos-do-dia`, título "Depoimentos do dia", `cronExpression` `0 10 * * *` no horário local e este `prompt` completo (a tarefa começa sem nada desta conversa):

```
Na pasta {caminho absoluto da raiz do projeto}, rode /fluxo-copia-e-cola-2026:depoimentos relatorio.
Leia as respostas novas dos formulários de feedback de cada produto. Separe os depoimentos de nota 4 e 5,
com a frase literal e o nome, no formato do depoimentos.md, e espere a minha aprovação para gravar.
Para cada nota de 1 a 3, diga onde a pessoa travou, proponha um e-mail de suporte com uma ajuda concreta
e uma ideia de melhoria do produto. Envie os lembretes do dia se o canal for o Gmail. Não envie nenhum
e-mail de suporte sem o meu "aprovo". Nunca mostre valores do .env nem a lista de compradores.
```

  Depois, avise: a tarefa roda com o app do Claude aberto; com o computador desligado no horário, roda quando o app abrir. O lembrete do Gmail tem janela de 7 dias justamente para ninguém ficar sem ele num dia em que a tarefa não rodou. Sem a ferramenta nesta conversa, siga a parte "Tarefa agendada" de `configurar-do-zero.md`.
- **2:** o comando é `/fluxo-copia-e-cola-2026:depoimentos relatorio`, toda manhã.

Não use `/schedule` (rotina na nuvem): ela não enxerga a pasta `meus-produtos/` deste computador, onde ficam a configuração e o `depoimentos.md`.

## Passo 8. Entrega

Grave o passo concluído na configuração e feche com o resumo:

- Link do formulário de cada produto e onde colar dentro do produto.
- Endereço do painel /admin.
- Por onde sai o lembrete e quando roda a leitura diária.
- O dia a dia do aluno: ler o relatório, aprovar os depoimentos que vão para o `depoimentos.md` e escrever "aprovo" nos e-mails de suporte que quiser enviar.

```
✅ Concluído: formulário de feedback com presente no ar. Caminho: meus-produtos/_depoimentos/configuracao.md.
```

Mostre o caminho absoluto. Próximo passo sugerido: quando os primeiros depoimentos estiverem no `depoimentos.md`, `/copy-pagina` ou `/lt-pagina` já os usam antes de qualquer depoimento provisório.
