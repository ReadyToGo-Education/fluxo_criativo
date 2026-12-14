# Configurar do zero, um clique por passo

Use só as partes que o Passo 0 apontou como faltando, nesta ordem. Mande um passo por mensagem e espere o aluno dizer que fez. Os nomes entre aspas são os que aparecem na tela (conferidos no Claude, no Lovable, na Hotmart e no Mailchimp em novembro de 2026). Se a tela do aluno estiver diferente, peça um print e oriente a partir dele.

Nenhuma senha, chave ou código passa pelo chat. Se o aluno colar uma credencial na conversa, diga para não fazer de novo e para excluir aquela credencial na plataforma e criar outra.

## Conta no Lovable

1. Abra lovable.dev no navegador.
2. No canto superior direito, clique no botão de criar conta e entre com a conta Google que você usa no trabalho.
3. Quando o Lovable abrir a tela "O que vamos criar?", não escreva nada: volte ao Claude. Quem cria o projeto é o Severino, pelo conector.

Avise: o Lovable cobra créditos da conta dele pela construção do formulário (construir e ajustar costuma custar de 7 a 12 créditos). O Claude não cobra nada além do plano.

## Conector do Lovable no Claude

Siga o mesmo caminho do Cenário B de `.claude/skills/pagina-lovable/SKILL.md` (no Claude: "+" da caixa de mensagem, "Conectores", "Procurar conectores", Lovable, "Conectar"). Em versões mais novas do app, o caminho é "Plugins" na barra lateral, caixa "Procurar", resultado "Lovable" (o que diz "Conector · Lovable"), botão "Adicionar". Entre com a mesma conta do Lovable e autorize. Depois, abra uma conversa nova e digite `/fluxo-copia-e-cola-2026:depoimentos` de novo: conector ligado com a conversa aberta não aparece nela.

## Conector do Gmail no Claude (opcional)

1. Pelo mesmo caminho do conector do Lovable, procure Gmail e clique no resultado "Gmail" (o que diz "Conector · Por Google").
2. Conecte com a conta de e-mail que você usa para atender os alunos, a mesma que aparece como contato de suporte na plataforma de venda. É dela que saem os lembretes e os e-mails de suporte, e as respostas dos alunos chegam onde você já atende.
3. Autorize o acesso, abra uma conversa nova e digite `/fluxo-copia-e-cola-2026:depoimentos`.

Sem Gmail (ou com outro provedor de e-mail), siga assim mesmo: os e-mails saem prontos para o aluno copiar e enviar.

## Credenciais da Hotmart (vão direto para o Lovable)

É o que permite ao formulário saber sozinho, todo dia, quem comprou e quem cancelou. O aluno precisa estar logado na Hotmart como produtor.

1. Abra app-vlc.hotmart.com/tools/credentials (ou, no menu da Hotmart: "Ferramentas", "Credenciais Developers").
2. Clique em "Criar credencial", deixe a opção sandbox desmarcada e dê o nome Depoimentos.
3. A Hotmart mostra três valores: Client ID, Client Secret e Basic. Eles só aparecem agora: faça o download ou deixe a tela aberta. Não cole nada no Claude.
4. Abra o projeto no Lovable (o Severino manda o link). Clique no nome do projeto, no topo à esquerda, e em "Configurações". Na coluna da esquerda, clique em "Secrets". Clique em "Add secret" três vezes e crie: HOTMART_CLIENT_ID com o Client ID, HOTMART_CLIENT_SECRET com o Client Secret e HOTMART_BASIC com o Basic. No Basic, copie só o código, sem a palavra "Basic" que aparece antes dele.
5. Avise no Claude: "colei as credenciais". O Severino publica o projeto de novo.

Se o aluno já tem essas credenciais no `.env` do Severino (do `/trafego-dashboard`), pode usar as mesmas: ele copia os valores do arquivo dele para os segredos do Lovable. O Severino não lê nem copia o `.env` para isso.

Se o aluno perder os valores antes de colar, basta excluir a credencial na mesma tela e criar outra.

## Credenciais da Kiwify (vão direto para o Lovable)

1. Entre na Kiwify e abra o menu "Apps".
2. Clique em "API" e depois em "Criar API Key". Dê o nome Depoimentos.
3. A Kiwify mostra o client_id e o client_secret da chave. No mesmo lugar aparece o Account ID da conta. Não cole nada no Claude.
4. No Lovable, no mesmo lugar descrito acima (nome do projeto, "Configurações", "Secrets", "Add secret"), crie KIWIFY_CLIENT_ID, KIWIFY_CLIENT_SECRET e KIWIFY_ACCOUNT_ID e cole cada valor.
5. Avise no Claude: "colei as credenciais". O Severino publica o projeto de novo.

## Depois das credenciais (Hotmart ou Kiwify)

1. Abra o painel /admin do formulário: em "Formulários por produto" aparece um cartão para cada produto seu.
2. Ligue a chave dos produtos que vão ter formulário. Ligar já busca todos os compradores daquele produto, inclusive os antigos; espere sair "Sincronizando..." do cartão. É a única ação manual: daí em diante a lista se atualiza sozinha todo dia às 6h.
3. Em cada cartão ligado, preencha o "Prazo de garantia (dias)" daquele produto e clique em "Salvar".
4. No mesmo cartão, cole o link do presente e clique em "Salvar". Se for um arquivo, suba no Google Drive, clique em "Compartilhar", escolha "Qualquer pessoa com o link" e copie o link.

## Lembrete pelo Mailchimp (só se o aluno escolher esse canal)

### Parte 1. Chave da API e ID do público vão direto para o Lovable

1. No Mailchimp, clique na sua inicial, no canto superior direito, e em "Conta e cobrança".
2. No menu do topo, abra "Extras" e escolha "Chaves de API".
3. Role até "Your API keys" e clique em "Create a key". Dê o nome Depoimentos e copie a chave na hora: depois ela não aparece mais. Não cole no Claude.
4. No menu da esquerda, clique em "Público".
5. Clique nos três pontinhos ao lado de "Adicionar contatos" e escolha "Configurações de público".
6. Em "ID do público", clique em "copy".
7. No Lovable, em "Secrets", crie MAILCHIMP_API_KEY e MAILCHIMP_LIST_ID e cole cada valor.
8. Avise no Claude: "colei as chaves do Mailchimp". O Severino publica o projeto de novo.

### Parte 2. A jornada que envia o lembrete

1. No menu da esquerda, clique em "Automações" e depois em "Criar do zero".
2. Dê o nome "Depoimentos - lembrete do presente" e escolha o mesmo público da Parte 1.
3. Como ponto de partida, escolha "Contato marcado" e selecione a etiqueta `depoimentos-presente` (ela aparece depois que o primeiro comprador recebe a etiqueta; se ainda não aparecer, digite o nome exato).
4. Logo abaixo, adicione a etapa "Enviar e-mail" e cole o modelo aprovado: assunto, prévia e corpo, com o campo FORMLINK no lugar do link.
5. Ative o fluxo pelo botão do canto superior direito.
6. Confira na lista de "Automações": o fluxo aparece com "Ativo".

## Tarefa agendada (quando a ferramenta não aparece nesta conversa)

1. Na barra lateral do Claude, clique em "Agendados".
2. Clique em "Nova tarefa" e escolha "Criar com o Claude".
3. Escreva: "Crie a tarefa Depoimentos do dia, todo dia às 10h, com este texto:" e cole o texto da tarefa que o Severino mostrou.
4. Confira a tarefa na lista de "Tarefas agendadas", com "Diariamente às 10:00".

Se "Agendados" não aparecer na barra lateral, a conta não tem tarefas agendadas: o relatório roda à mão, digitando `/fluxo-copia-e-cola-2026:depoimentos relatorio` toda manhã.
