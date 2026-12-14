---
name: "source-command-fluxo-copia-e-cola-2026-comunidade-que-renova"
description: "Comunidade no WhatsApp que faz a base renovar. Kit de 14 mensagens, pedidos do mês, medidor do grupo e sequência de renovação com envio seguro."
---

# source-command-fluxo-copia-e-cola-2026-comunidade-que-renova

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:comunidade-que-renova` do workshop (ou `fluxo-copia-e-cola-2026:comunidade-que-renova`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/comunidade-que-renova.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Comunidade que renova

Para quem tem assinatura, turma com renovação, mentoria ou comunidade paga. A renovação não começa na mensagem de renovação: a cliente decide ficar ao longo do ciclo, quando se sente parte do grupo, quando vê o pedido dela virar entrega e quando usa o que já pagou. Esta skill monta essa rotina e fecha o ciclo com uma renovação que dá a melhor condição a quem já está e mostra o caminho para cancelar.

## Usage

```
/fluxo-copia-e-cola-2026:comunidade-que-renova             menu
/fluxo-copia-e-cola-2026:comunidade-que-renova checklist   por onde começar
/fluxo-copia-e-cola-2026:comunidade-que-renova kit         14 mensagens da comunidade
/fluxo-copia-e-cola-2026:comunidade-que-renova pedidos     pedidos do mês pelos 4 critérios
/fluxo-copia-e-cola-2026:comunidade-que-renova medir       medidor do grupo
/fluxo-copia-e-cola-2026:comunidade-que-renova convite     convidar quem está fora do grupo
/fluxo-copia-e-cola-2026:comunidade-que-renova renovacao   sequência de renovação
```

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/`: `checklist-18-passos.md`, `modelos-de-mensagem.md`, `pedidos-do-mes.md`, `medidor.md`, `renovacao.md`, `envio-seguro.md` e `scripts/comunidade-whatsapp.py`. O envio em si usa o script comum `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py`, com as regras de `_comum/whatsapp/envio-seguro.md`. A página do medidor é montada por `.claude/skills/fluxo-copia-e-cola-2026/_comum/montar_painel.py` e publicada pelas regras de `.claude/skills/fluxo-copia-e-cola-2026/_comum/artefato.md`.

Tudo é salvo em `meus-produtos/{ativo}/entregas/comunidade/`.

## Regras desta skill

1. **Nenhuma mensagem individual sai sem aprovação** da lista e do texto de cada leva, pelas regras de `envio-seguro.md`. Mensagem nos grupos o aluno manda ele mesmo.
2. **Dado de cliente e de membro nunca aparece no chat:** listas, telefones e conversas exportadas são lidos pelo script, que mostra só contagens. A conversa do grupo nunca é lida inteira pela skill. Única exceção: quando o aluno escolhe ler os participantes pelo WhatsApp Web, os números passam pela conversa (só os números, nunca os nomes nem as mensagens do grupo).
3. **O Severino nunca cancela, cobra nem muda assinatura na plataforma.** Ele monta a lista e o aluno decide.
4. **Condição de renovação, prêmio e bônus só se forem reais.** Nada de urgência inventada.
5. **Quem falou de luto, doença ou pagamento não recebe oferta:** vai para a lista de atender pessoalmente.

## Passo 0. Contexto

Sem perguntar nada:

1. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (regra "Contexto Persistente do Negócio"). Do resumo saem produto, tipo, preço, Quadro, Furadeira, Identidade do Comunicador (tom), público, Urgências Ocultas e Decorados.
2. Leia `meus-produtos/{ativo}/entregas/comunidade/configuracao.md`, se existir: formato de cobrança, grupos, nome de quem participa, frase de propósito, dia da entrega, o que entrega todo mês, canal de suporte, caminho de envio e a condição de renovação do ciclo. Não pergunte de novo o que estiver lá.
3. Com argumento, vá direto ao modo. Sem argumento, mostre o menu:

```
O que você quer fazer na sua comunidade?

1. Ver por onde começar (checklist de 18 passos)
2. Montar o kit de mensagens da comunidade
3. Organizar os pedidos do mês
4. Medir o grupo
5. Convidar quem ainda está fora do grupo
6. Preparar a renovação

Digite o número:
```

Na primeira vez (sem `configuracao.md`), antes do modo escolhido, faça uma pergunta por vez, só o que o resumo não responde:

```
Como o {produto} é cobrado?

1. Assinatura mensal
2. Assinatura anual (ou plano que renova uma vez por ano)
3. Turma ou mentoria com renovação ao fim do ciclo
4. Pagamento único, sem renovação

Digite o número:
```

```
Como está a comunidade hoje?

1. Tenho grupo de avisos e grupo de conversa
2. Tenho um grupo só
3. Ainda não tenho grupo

Digite o número:
```

```
O {produto} tem uma entrega que se repete (material novo todo mês, aula ao vivo, encontro)?
(ex: "material novo todo dia 20", "encontro ao vivo toda primeira terça", "não tem")
```

Grave as respostas em `configuracao.md` (sem dado de cliente). Com a opção 4 da cobrança, avise em uma linha que os modos 1 a 5 valem para fazer a base usar o produto e comprar o próximo, e que o modo 6 não se aplica.

## Modo 1. Por onde começar (checklist)

```
🔍 Próximo passo: mostrar os 18 passos da comunidade que renova e o que falta para você. Tempo estimado: cerca de 30 segundos.
```

Leia `checklist-18-passos.md`. Mostre etapa por etapa (uma mensagem por etapa, com os passos numerados em uma linha cada) e pergunte quais o aluno já faz:

```
Etapa {n}/5: {nome da etapa}
{passos da etapa}

Quais destes você já faz? Digite os números separados por vírgula, ou 0 para nenhum.
```

No fim, entregue o diagnóstico: o que já faz, o que falta por etapa e os 3 próximos passos em ordem (se nada estiver marcado na etapa 4, o primeiro é a chamada de pedidos do mês), cada um com o modo desta skill que resolve. Aprovação (`1. Aprovar e salvar` / `2. Quero ajustar algo`) e salve em `entregas/comunidade/diagnostico-{AAAA-MM-DD}.md`.

## Modo 2. Kit de mensagens

1. Leia `modelos-de-mensagem.md` e, do `idconsumidor.md`, só as seções `## Identidade do Consumidor`, `## Frases que Essa Pessoa Diria` e `## Como se Comunicar`.
2. Pergunte, uma por vez, só o que falta na configuração: canal de suporte (onde a pessoa pede ajuda) e se o aluno quer um nome fixo para a chamada de pedidos.
3. Gere a frase de propósito e 3 opções de nome para quem participa. O aluno escolhe; grave na configuração.
4. Confirme antes de gerar:

```
Resumo do que vou criar:
- Produto: {produto}
- Nome de quem participa: {nome}
- Frase de propósito: {frase}
- Entrega que se repete: {dia e o que entrega | não tem}
- 14 mensagens, mais o calendário do mês

1. Tudo certo, pode gerar
2. Quero ajustar algo
```

```
🔍 Próximo passo: escrever as 14 mensagens da comunidade no tom do seu público. Tempo estimado: cerca de 90 segundos.
```

5. Gere o kit no formato de `modelos-de-mensagem.md`. As mensagens são copy: passam pelo Manual da Copy e pela revisora antes de aparecer.
6. Aprovação (`1. Aprovar e salvar` / `2. Quero ajustar algo`). Salve em `entregas/comunidade/kit-mensagens.md`.
7. Sugira em uma linha incluir a comunidade como entregável na página (`/copy-pagina` ou `/lt-pagina`), com o Decorado que ela entrega.

## Modo 3. Pedidos do mês

Siga `pedidos-do-mes.md`.

```
🔍 Próximo passo: separar os pedidos do mês e passar cada um pelos 4 critérios. Tempo estimado: cerca de 90 segundos.
```

1. Pergunte a origem (conversa exportada ou pedidos colados) e o período da chamada.
2. Com a conversa exportada, rode o comando `pedidos` do script e leia só o arquivo que ele gera.
3. Confira o `o-que-ja-tem.md` (monte e aprove na primeira vez).
4. Agrupe, aplique os 4 critérios e mostre a tabela com as decisões. Aprovação e salve em `entregas/comunidade/pedidos/{AAAA-MM}.md`.
5. Ofereça as mensagens do mês preenchidas (enquete, bastidor, aviso da entrega), com o Manual da Copy e a revisora, e aprovação antes de salvar no mesmo arquivo.
6. Pedido repetido que não cabe no produto: sugerir `/produto-novo` ou um bônus. Urgências novas: sugerir incluí-las pelo `/produto-concepcao`.

## Modo 4. Medir o grupo

Siga `medidor.md`.

1. Explique em 3 linhas os três números e peça as exportações, uma por vez (conversa do grupo; opcionalmente quem venceu, quem renovou e os participantes).
2. Participantes, pela seção "Participantes do grupo" de `envio-seguro.md`. Conferir a Z-API sem mostrar valores (`grep -q "^ZAPI_INSTANCE_ID=." .env` e as outras duas chaves) e perguntar:

```
Como eu leio os participantes do grupo?

1. Pelo seu WhatsApp conectado (Z-API)
2. Pelo WhatsApp Web no seu Chrome (eu abro o grupo e anoto só os números)
3. Por uma planilha que você já tem

Digite o número:
```

   Sem a Z-API, tirar a opção 1; sem o Claude no Chrome conectado, tirar a opção 2. Na opção 2, avisar em uma linha que os números passam pela conversa, nunca pedir senha nem código e nunca desconectar a conta nem mexer no grupo: só leitura. Os três terminam no mesmo `membros-{grupo}.csv`.

```
🔍 Próximo passo: medir a conversa do grupo e a renovação de quem está dentro e fora. Tempo estimado: cerca de 30 segundos.
```

3. Rode o comando `medir`. Com `NOME_NAO_ENCONTRADO`, pergunte como o nome do aluno aparece na conversa e rode de novo.
4. Escreva o relatório (números, comparação com a medição anterior do `historico.csv`, de 1 a 3 próximos passos e a tabela do histórico). Aprovação e salve em `entregas/comunidade/medidor/medicao-{AAAA-MM-DD}.md`.
5. Monte a página do medidor e publique como artefato do Claude, pela seção "Página do medidor" de `medidor.md` e pelas regras de `_comum/artefato.md` (só números, nenhum nome ou telefone). Na entrega, com o artefato, mostre o link; sem o conector, o caminho absoluto do `painel-medidor.html`.
6. Sugira repetir a cada trimestre. Se a renovação fora do grupo for menor, sugira o modo 5.

## Modo 5. Convidar quem está fora

1. Precisa da lista de clientes ativos (com telefone) e dos participantes dos grupos (como no modo 4: Z-API, WhatsApp Web ou planilha). Se o kit não existe, gere antes só os modelos 5 e 6, com o Manual da Copy e a revisora, e aprovação.

```
🔍 Próximo passo: cruzar seus clientes com os grupos e montar a lista do convite. Tempo estimado: cerca de 15 segundos.
```

2. Rode:
   ```
   python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py cruzar \
     --clientes "<pasta>/clientes.csv" --membros "<pasta>/membros-*.csv" --pasta "<pasta>"
   ```
   Pasta: `entregas/comunidade/convite/`. Quem está na lista única de não enviar do produto (`meus-produtos/{ativo}/nao-enviar-whatsapp.csv`) sai sozinho. Com `SEM_COLUNA_AUTORIZACAO`, pergunte se, na compra ou nas boas-vindas, a pessoa foi avisada de que receberia mensagens no WhatsApp; só com "sim", rode de novo com `--compra-autorizou`.
3. Mostre a contagem (já nos grupos, prontos para o convite, fora por motivo) e o caminho absoluto da lista.
4. Junte as 4 mensagens do convite num texto só, separado por linhas em branco, em `convite/mensagem-convite.txt`. Um contato por pessoa: quem já recebeu o convite não recebe de novo.
5. Envio pelo `envio-seguro.md`. A resposta de quem aceita (modelo 6) o aluno manda na conversa, ou a skill manda pelo mesmo caminho, com aprovação.

## Modo 6. Renovação

Siga `renovacao.md`. Com a cobrança "pagamento único", diga que o modo não se aplica e encerre.

1. Se o ciclo ainda não tem condição na configuração, pergunte uma por vez: como renova (automática ou novo pagamento), preço da renovação, preço público de comparação, bônus garantidos, validade, link de renovação e como cancelar. Mostre o resumo e peça `1. Tudo certo` / `2. Quero ajustar algo`.

```
🔍 Próximo passo: escrever as mensagens da renovação (uma semana antes, véspera e respostas). Tempo estimado: cerca de 60 segundos.
```

2. Gere D-7, D-1 e as duas respostas, com o Manual da Copy e a revisora. Aprovação e salve em `entregas/comunidade/renovacao/{AAAA-MM}/mensagens.md`, com cada mensagem em `mensagem-d7.txt`, `mensagem-d1.txt`, `resposta-renovar.txt` e `resposta-cancelar.txt`.
3. Peça as exportações do dia (assinaturas com a próxima cobrança; quem já renovou) na pasta do ciclo.

```
⏳ Passo 1/2: montar as listas do dia com os filtros.
```

4. Rode o comando `renovacao` com `--etapa d7`, depois `d1` e `d0`. Mostre as contagens por etapa e por motivo, e os caminhos.
5. Envio de D-7 e D-1 pelo `envio-seguro.md`, uma etapa por leva.
6. Com a lista `d0`, siga "O dia seguinte à véspera" de `renovacao.md`: o aluno decide, o Severino nunca cancela.
7. Ofereça a rotina diária do ciclo (tarefa agendada que só monta as listas e espera aprovação).

## Entrega

Ao fim de cada modo:

```
✅ Concluído: {o que foi entregue}. Caminho: meus-produtos/{ativo}/entregas/comunidade/{arquivo}.
```

Mostre o caminho absoluto. Próximo passo sugerido conforme o modo: checklist leva ao kit; kit leva à chamada de pedidos; pedidos levam ao aviso da entrega; medidor leva ao convite; convite e renovação levam a medir de novo no próximo trimestre.
