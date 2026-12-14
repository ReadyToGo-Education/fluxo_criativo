---
name: "source-command-fluxo-copia-e-cola-2026-gestao-do-dono"
description: "Responde 13 perguntas de gestão (fechar o mês, caixa, custo por venda, clientes, testes, contratação, plano) com número e próxima decisão."
---

# source-command-fluxo-copia-e-cola-2026-gestao-do-dono

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:gestao-do-dono` do workshop (ou `fluxo-copia-e-cola-2026:gestao-do-dono`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/gestao-do-dono.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Gestão do dono

O aluno escolhe uma pergunta de gestão. O Severino diz de onde vem o dado, busca pelo que já está ligado (Meta, checkout) ou pede o arquivo certo (extrato, planilha, relatório da plataforma), faz a conta no computador do aluno e responde com o número, a fonte e a próxima decisão.

## Usage

```
/fluxo-copia-e-cola-2026:gestao-do-dono                       mostra as 13 perguntas
/fluxo-copia-e-cola-2026:gestao-do-dono 1                     vai direto para a pergunta 1
/fluxo-copia-e-cola-2026:gestao-do-dono fecha o meu mês de novembro
```

Com número ou texto, identifique a pergunta em `perguntas.md` e pule o Passo 2. Texto que não cabe em nenhuma das 13 (ex.: "qual regime tributário escolher") recebe a resposta da regra 4 e o menu.

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/gestao-do-dono/`: `perguntas.md` (as 13 perguntas, fonte e conta de cada uma), `fontes.md` (como chegar a cada dado e a "casa arrumada"), `contas.md` (fechamento, premissas e regras de decisão), `situacao-das-vendas.md` (o que é venda em cada situação da Hotmart e da Kiwify, e o prazo de liberação do dinheiro), `plano-de-contas.md`, `socio-que-discorda.md` e `scripts/numeros.py`.

## Regras desta skill

1. **Os arquivos ficam no computador.** Extrato, planilha e relatório ficam em `meus-produtos/_gestao/arquivos/` (ou onde o aluno disser). O Severino nunca abre esses arquivos com a leitura de arquivo nem cola o conteúdo no chat: lê só pelo `scripts/numeros.py`, que devolve totais, contagens e percentuais. Para listar lançamentos suspeitos, `numeros.py linhas`, no máximo 30 linhas. Nenhum desses números vai para artefato publicado, página ou serviço de fora.
2. **Dado de cliente nunca aparece.** Nome, e-mail, CPF e telefone servem só para contar clientes dentro do script. Se o aluno pedir a lista de quem fez algo, explicar que a skill entrega contagens e que a lista ele tira na própria plataforma.
3. **Credenciais só no `.env`**, conferidas com `grep -q "^NOME=." .env`, sem mostrar valor. Os coletores leem sozinhos.
4. **Organiza e calcula, não aconselha.** Imposto, regime tributário, obrigação fiscal e aplicação financeira: a skill mostra o que está nos arquivos e escreve "confirme com o seu contador". Nunca calcula imposto devido nem recomenda investimento. A exceção são os encargos de uma contratação: a skill calcula o custo completo da pessoa com as regras gerais (`apoio/contas.md`, seção 6) e pede para confirmar o número com o contador.
5. **Todo número tem fonte e período.** O que falta fica "não encontrado nos arquivos", nunca estimado em silêncio. Estimativa do aluno entra marcada como estimativa.
6. **Discordar quando o dado manda.** Toda resposta fecha com "O que pode estar errado nesta conta". Se o dado contraria o que o aluno espera, dizer.
7. **Só leitura.** Nada é alterado na Meta, no checkout ou no financeiro. Ação vira encaminhamento para a skill que executa.
8. **Modo tela compartilhada.** Se o aluno disser que está mostrando a tela ou pedir "sem valores", todas as respostas da conversa saem em percentual (`--so-percentual` no script e linhas do fechamento como percentual da receita).

## Passo 0. Contexto e fontes

Sem perguntar nada:

1. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (regra "Contexto Persistente do Negócio"). Do resumo saem nome, tipo e preço do produto, público e objeções. A gestão é do negócio inteiro: sem produto ativo, as perguntas 1, 2, 3, 5, 6, 7, 8 e 12 seguem; as outras pedem `/produto-novo` antes.
2. Leia `meus-produtos/_gestao/fontes.md`. Se não existir, o Passo 1 vem antes do menu.
3. Confira o que está ligado, sem mostrar valores: `META_AUTH_MODO` (`grep "^META_AUTH_MODO=" .env | cut -d= -f2-`), `grep -q "^HOTMART_CLIENT_ID=." .env`, `grep -q "^KIWIFY_CLIENT_ID=." .env` e o registro `meus-produtos/dashboard-trafego.md`.
4. Descubra o comando do Python da sessão (`python3 --version 2>&1 || py -3 --version 2>&1`) e use o mesmo em todos os scripts.

## Passo 1. Mapear as fontes (só na primeira vez)

```
🔍 Próximo passo: mapear de onde vêm os números do seu negócio (4 passos). Tempo estimado: 3 a 5 minutos.
```

Uma pergunta por vez, só o que o Passo 0 não respondeu.

**1.1 Financeiro.**

```
Onde fica o financeiro do seu negócio hoje?

1. Num sistema financeiro (diga qual)
2. Numa planilha minha
3. Só no extrato do banco
4. Ainda não organizo

Digite o número:
```

Com 1, veja em `fontes.md` seção 3 se dá para ler por conector ou por exportação.

**1.2 Conta da empresa.**

```
As contas da empresa e a sua conta pessoal são separadas?

1. Sim, nada se mistura
2. Separadas, mas às vezes pago algo pessoal pela empresa (ou o contrário)
3. Uso uma conta só

Digite o número:
```

**1.3 Vendas** (só se o Passo 0 não achou Hotmart nem Kiwify no `.env`):

```
Onde você vende?

1. Hotmart
2. Kiwify
3. Outra plataforma (diga qual)

Digite o número:
```

**1.4 Casa arrumada.**

```
⏳ Passo 4/4: conferir se os dados estão prontos para responder.
```

Com a Meta ligada, liste os nomes das campanhas dos últimos 90 dias (`fontes.md` seção 1) e conte quantos dizem a operação (perpétuo, pico, Black Friday, lançamento). Com o dashboard ou o coletor de vendas, veja o percentual de vendas sem rastreio. Junte com as respostas 1.1 e 1.2 e aplique a lista "Casa arrumada" de `fontes.md`.

Mostre o mapa:

```
De onde vêm os seus números

Anúncios: Meta pelo conector | pelo App | não ligada
Vendas: Hotmart | Kiwify | {outra}, por relatório exportado
Financeiro: {sistema} por conector | por exportação | planilha | extrato do banco | não organizado
Conta da empresa: separada | mistura às vezes | conta única

Antes de confiar nos números (até 3 pontos):
- {ex.: 7 de 12 campanhas não dizem se são perpétuo ou pico}
- {ex.: 35% das vendas de novembro chegaram sem rastreio}

1. Está certo, pode salvar
2. Quero ajustar algo
```

Grave `meus-produtos/_gestao/fontes.md` com o mapa e os pontos. Nenhuma credencial entra nele. Os pontos não travam nada: a skill responde assim mesmo, com a ressalva na resposta afetada.

## Passo 2. Escolher a pergunta

```
Qual pergunta de gestão você quer responder?

Números
1. Fechar o mês
2. Achar lançamentos errados no financeiro
3. Projetar o caixa semana a semana
4. Custo de cada venda por campanha
5. Quanto deu cada operação: perpétuo, picos e datas especiais
6. Clientes e recompra
7. Assinaturas e parcelamentos: quem segue pagando
8. Plano de contas: montar ou revisar

Vendas
9. Resultado dos testes e próximos testes
10. Qual alavanca do funil mexe mais no resultado
11. Onde está a minha próxima venda

Contratação
12. Contratar ou não: os 4 degraus e o custo real da vaga

Planejamento
13. Sócio que discorda: os furos de um plano

Digite o número:
```

## Passo 3. Período e o que falta

Abra a ficha da pergunta em `perguntas.md`. Uma pergunta por vez:

1. **Período**, quando a pergunta tem. Para olhar o que já aconteceu (padrão: o último mês fechado):
   ```
   Qual período?

   1. {último mês fechado}
   2. Últimos 3 meses
   3. Este ano até agora
   4. Outro (diga as datas)

   Digite o número:
   ```
   Para projetar para frente (pergunta 3), o menu é outro:
   ```
   Até quando quer projetar o caixa?

   1. Próximas 4 semanas
   2. Próximas 8 semanas
   3. Próximas 12 semanas
   4. Até uma data (diga qual)

   Digite o número:
   ```
   Se houver uma ação planejada (pico de vendas, lançamento), a projeção se estende sozinha até o dinheiro dela ser liberado pela plataforma. A pergunta 12 não tem período.
2. **Recorte**, só se o aluno tem mais de um produto em `meus-produtos/` e a pergunta é de vendas: o negócio inteiro ou só um produto (numerado).
3. **O que a ficha manda pedir** e ainda não está em `fontes.md`, em `meus-produtos/_gestao/arquivos/` ou numa resposta salva do mesmo período.

**Pedido de arquivo,** sempre com o caminho de clique de `fontes.md`:

```
Para essa conta eu preciso do {arquivo} de {período}.

Como tirar: {caminho de clique}.
Salve o arquivo na pasta {caminho absoluto de meus-produtos/_gestao/arquivos/} e me diga "pronto".
(Pode ser .csv, .xlsx ou .ofx. Não precisa colar nada aqui.)
```

Quando o aluno disser "pronto", rode `numeros.py perfil` e confira se as colunas necessárias existem. Se o script parar com `ERRO_CABECALHO` (texto do banco antes da tabela), rode de novo com o `--pular N` que ele indicar, sem perguntar ao aluno. Se avisar que o mesmo extrato veio em .ofx e .csv, use só o .ofx e diga isso ao aluno em uma linha. Linhas de saldo do extrato (SALDO ANTERIOR, SALDO DO DIA) o script descarta sozinho e avisa quantas. Coluna com nome ambíguo: mostre só os nomes das colunas (numerados) e pergunte qual é qual. Arquivo de outro período ou sem a coluna necessária: diga o que falta e peça de novo.

## Passo 4. Buscar e calcular

```
🔍 Próximo passo: {verbo da ficha, ex.: fechar o mês de novembro} ({N} passos). Tempo estimado: {linha da ficha em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

O tempo não conta a espera da exportação dos arquivos. Siga a ficha, com um `⏳ Passo X/N:` por fonte:

- **Meta:** `fontes.md` seção 1 (lê antes `regras-meta-api.md`).
- **Vendas do checkout:** `fontes.md` seção 2 (coletor do `/trafego-dashboard` com a configuração própria da gestão). Na pergunta 4, se o dashboard já tem vendas ligadas, entregue o link antes e pergunte se o aluno ainda quer o período fechado.
- **Arquivos:** `numeros.py` com o subcomando da ficha.
- **Premissas** (perguntas 3 e 10): grave o JSON em `meus-produtos/_gestao/arquivos/` no formato de `contas.md` e mostre as premissas em tabela antes de rodar, para o aluno corrigir o que estiver errado.
- **Perguntas 12 e 13:** a entrevista da ficha, uma pergunta por vez; depois, a conta ou a condução de `socio-que-discorda.md`.

Erro de credencial do coletor (`ERRO_CREDENCIAIS`, `ERRO_TOKEN`): explicar em linguagem simples e oferecer o relatório exportado. Nunca mostrar valores do `.env`.

## Passo 5. Responder

Monte a resposta neste formato (número primeiro, conversa depois):

```
{Pergunta}, {período}

{Número principal em uma linha. Ex.: "Novembro fechou com resultado de R$ 12.400, 18% da receita líquida."}

{Tabela da ficha}

O que merece atenção
- {até 3 itens, com número}

Próxima decisão
{Uma decisão concreta, com a condição. Ex.: "Se a campanha X seguir acima de R$ 180 por venda até sexta, pausar e passar a verba para a Y."}
{Skill que executa, se houver: /trafego-otimizar, /trafego-escalar, /trafego-testes, /trafego-oferta-funil, /pagina-checkout, /trafego-criar-campanha, /produto-novo, /toolkit-novo}

O que pode estar errado nesta conta
- {fonte que faltou, vendas sem rastreio, mistura de conta pessoal, safra recente, estimativa do aluno}

De onde veio cada número
- {fonte, período, arquivo ou conector}

{Se houver imposto, encargo ou obrigação legal: "Confirme com o seu contador: {o ponto}."}
```

Dados que os pontos da "casa arrumada" afetam entram em "O que pode estar errado nesta conta".

Se o aluno rebater ("esse número está errado", "faltou o cartão"), refaça só a parte afetada, com o arquivo ou dado novo, e mostre o que mudou.

## Passo 6. Salvar

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Com 1, grave em:

- `meus-produtos/_gestao/respostas/{AAAA-MM-DD}-{slug-da-pergunta}.md` quando a resposta é do negócio inteiro;
- `meus-produtos/{ativo}/entregas/gestao/{AAAA-MM-DD}-{slug-da-pergunta}.md` quando foi recortada para um produto.

Na pergunta 8, grave também o plano aprovado em `meus-produtos/_gestao/plano-de-contas.md`. Na pergunta 9, atualize `meus-produtos/_gestao/testes.md`. Na pergunta 5, a classificação das campanhas fica em `meus-produtos/_gestao/operacoes.md`.

```
✅ Concluído: {pergunta} de {período} salva. Caminho: {caminho relativo}.
```

Mostre o caminho absoluto. Depois, sugira a próxima pergunta que mais conversa com essa (fechar o mês leva ao caixa; custo por venda leva às alavancas; uma decisão grande leva ao sócio que discorda) ou a skill que executa a decisão.
