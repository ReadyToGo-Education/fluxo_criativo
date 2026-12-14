---
name: atualizar-projeto
description: Atualiza o projeto Fluxo Criativo com as últimas mudanças do repositório git de forma segura. Faz fetch, compara a branch local com o GitHub, guarda alterações locais em stash, aplica o pull e conduz resolução guiada de conflitos sem usar comandos destrutivos. Use quando o usuário pedir para "atualizar o projeto", "baixar as últimas mudanças", "sincronizar com o GitHub" ou "pegar a versão mais nova".
---

# Atualizar Projeto (Fluxo Criativo)

Atualiza o projeto Fluxo Criativo com as últimas mudanças do repositório.
Siga exatamente este passo a passo, sem pular nenhuma etapa e sem pedir confirmação.

## Passo a passo

1. Confirme que está dentro de um repositório git rodando:
   `git rev-parse --is-inside-work-tree`

2. Verifique se você está no repositório principal e não numa cópia paralela (worktree):
   `git rev-parse --git-dir`
   `git rev-parse --git-common-dir`
   - Se os dois caminhos forem IGUAIS: prossiga para o passo 3.
   - Se forem DIFERENTES: pare imediatamente e responda ao usuário com a mensagem abaixo, SEM executar mais nenhum comando:
     "Notei que essa conversa está rodando numa cópia paralela do projeto (worktree). Pra atualizar do jeito certo, faça o seguinte:
     1. Abra o menu de configurações do Claude Code aqui da conversa.
     2. Procure a opção de 'worktree' (pode aparecer como 'isolation: worktree' ou 'rodar em worktree separado').
     3. Desmarque ou desligue essa opção.
     4. Feche essa conversa e abra uma nova.
     5. Cole esse mesmo comando de novo.
     Assim a atualização vai chegar direto na pasta principal do Fluxo Criativo, do jeito que precisa."

3. Confirme que você está dentro do projeto certo (Fluxo Criativo):
   `git remote get-url origin`
   - Se o endereço retornado CONTIVER o texto "fluxo_criativo": prossiga para o passo 4.
   - Se NÃO contiver, ou se o comando der erro: pare imediatamente e responda, SEM executar mais nenhum comando:
     "Essa conversa parece estar aberta num projeto diferente do Fluxo Criativo. Pra atualizar do jeito certo, abra a pasta do Fluxo Criativo no Claude Code e cole esse mesmo comando lá dentro. Se não souber qual pasta é, me chama que eu te ajudo a achar."

4. Descubra o nome da branch atual e guarde esse nome para usar nos próximos passos:
   `git rev-parse --abbrev-ref HEAD`

5. Guarde o commit atual antes de qualquer mudança:
   `git rev-parse HEAD`

6. Busque as atualizações do repositório remoto:
   `git fetch --all --prune`
   - Se o comando der erro (sem internet ou sem acesso ao repositório): pule para o passo 14 (mensagem de erro).

7. Compare o commit local com o do GitHub na mesma branch. Use o nome da branch capturado no passo 4 no lugar de `<branch>`:
   `git rev-list --count HEAD..origin/<branch>`
   - Se o comando der erro (a sua branch ainda não existe no GitHub): pare aqui e responda:
     "Sua versão de trabalho ainda não está ligada ao GitHub, então não há o que sincronizar agora. Pode usar o projeto normalmente. Se precisar conectar, me chama."
   - Se o número for 0: o projeto já está atualizado. Pare aqui e responda:
     "Tudo certo. Seu projeto já está na versão mais recente. Pode usar normalmente."
   - Se o número for maior que 0: antes de seguir, verifique se você tem trabalho local que ainda não foi para o GitHub:
     `git rev-list --count origin/<branch>..HEAD`
     - Se esse segundo número for 0: siga para o passo 8.
     - Se esse segundo número for MAIOR que 0: a sua versão e a do GitHub seguiram caminhos diferentes. Não tente atualizar sozinho. Pare aqui e responda:
       "Sua versão do projeto e a versão do GitHub seguiram caminhos um pouco diferentes. Tem coisa nova dos dois lados. Não vou mexer pra não bagunçar nada, está tudo guardado e seguro. Me chama que a gente junta as duas versões juntos, é rápido."

8. Verifique se existem alterações locais não commitadas:
   `git status --porcelain`
   - Se a saída estiver VAZIA: pule direto para o passo 10.
   - Se tiver QUALQUER linha: siga para o passo 9.

9. Guarde as alterações locais num bolso temporário antes de atualizar:
   `git stash push -u -m "auto-stash-pre-update"`
   Marque internamente que foi feito stash (vai precisar saber disso nos passos 11 e 12).

10. Baixe as atualizações:
    `git pull --ff-only`
    - Se o comando der erro: pule para o passo 14 (mensagem de erro).
    - Se rodar com sucesso: siga para o passo 11.

11. Se foi feito stash no passo 9, tente devolver as alterações locais:
    `git stash pop`
    Depois rode:
    `git diff --name-only --diff-filter=U`
    - Se a saída estiver VAZIA: deu tudo certo, siga para o passo 13.
    - Se listar um ou mais arquivos: houve conflito de verdade. NÃO pare nem mande o usuário se virar sozinho. Conduza a resolução guiada do passo 12.
    Se NÃO foi feito stash no passo 9, siga direto para o passo 13.

12. RESOLUÇÃO GUIADA DE CONFLITO (apenas se o passo 11 listou arquivos).
    O conflito acontece quando o usuário mexeu num arquivo do sistema (uma skill, um script, um arquivo de configuração) e a atualização também mexeu no mesmo arquivo. Os arquivos pessoais do usuário (a pasta dos produtos dele e o arquivo de credenciais) nunca entram aqui, estão sempre protegidos.

    Toda mensagem deste passo segue a seção "Como explicar o conflito ao aluno", no fim deste arquivo. O aluno não é programador: ele precisa entender o que cada arquivo faz no dia a dia dele e o que muda na prática com cada escolha, nunca como o arquivo funciona por dentro.

    Antes de falar com o aluno, para CADA arquivo listado no passo 11:
    a) Abra o arquivo e localize os trechos em conflito (marcados internamente pelo git). O trecho entre o marcador de topo e o marcador do meio é a VERSÃO ATUALIZADA do projeto. O trecho entre o marcador do meio e o marcador de baixo é a VERSÃO DO USUÁRIO.
    b) Entenda, para você, o que cada lado faz e decida qual é a recomendação: ficar com a versão nova, ficar com a do aluno ou juntar as duas. Juntar só é recomendação quando os dois lados não brigam entre si e o arquivo continua funcionando depois (por exemplo, se a versão do aluno usa algo que precisa existir no resto do arquivo, confira que existe antes de recomendar).

    Depois mostre tudo ao aluno numa mensagem só, no modelo da seção "Como explicar o conflito ao aluno", e espere a resposta:
    c) Se ele tiver dúvida, explique de novo em frases curtas, sempre pelo efeito prático. Não decida por ele: a recomendação é só a primeira opção da lista.
    d) Aplique a escolha editando o arquivo: deixe somente o conteúdo escolhido (ou os dois lados juntos, quando essa foi a escolha) e remova todos os marcadores de conflito do git. O arquivo final precisa ficar limpo, sem nenhum marcador.
    e) Marque o arquivo como resolvido:
       `git add "<caminho do arquivo>"`
    f) Repita para o próximo arquivo da lista.

    Quando todos os arquivos da lista estiverem resolvidos e adicionados, limpe o bolso temporário:
    `git stash drop`
    Depois siga para o passo 13.

13. Liste o que mudou entre o commit antigo (do passo 5) e o atual:
    `git log <commit_antigo>..HEAD --pretty=format:"- %s" --no-merges`
    Responda ao usuário no formato abaixo, em português brasileiro, tom amigável, sem termos técnicos, sem mostrar comandos git nem hashes:
    "Pronto. Seu projeto foi atualizado com sucesso.
    O que chegou de novo nesta atualização:
    {lista das mensagens de commit em linguagem natural, uma por linha começando com hífen}
    Tudo certo pra continuar usando."
    - Se o passo 12 foi executado (houve conflito resolvido), acrescente ao final como ficou cada arquivo, uma linha por arquivo, no mesmo nome de uso que você usou na pergunta e dizendo o efeito prático. Exemplo:
      "Sobre os arquivos que tinham mudança dos dois lados:
      - A lista do que fica só no seu computador: ficou com a regra nova e com a sua, as mensagens do radar continuam só com você.
      - O arquivo que monta a sua página de vendas: ficou com a versão nova e continua colocando os eventos do seu Pixel no fim da página."

14. Mensagem de erro genérica (se algum passo crítico falhar):
    "Tive um problema ao atualizar. Tenta fechar e abrir o aplicativo de novo. Se continuar, me chama."

## Regras importantes

- Nunca use `git reset`, `git checkout --`, `git clean` ou qualquer comando destrutivo.
- Nunca force push, nunca rebase, nunca delete branch.
- Nunca descarte o stash sem ter feito pop com sucesso. Exceção única: no passo 12, depois de TODOS os conflitos terem sido resolvidos e adicionados, o `git stash drop` é permitido, porque nesse ponto o pop foi concluído manualmente.
- Para resolver conflito, nunca escolha o lado sozinho. Sempre mostre as duas versões ao usuário e deixe ele decidir.
- Resolva conflito editando o arquivo direto (escolhendo o conteúdo e limpando os marcadores). Não use `git checkout --ours` nem `git checkout --theirs`.
- Não mostre comandos git crus, marcadores de conflito nem hashes ao usuário final. Fale como um assistente, não como um terminal.
- Quando houver arquivo com mudança dos dois lados, siga a seção "Como explicar o conflito ao aluno": nada de nome de função, código, "trecho A/B" ou caminho técnico no corpo da mensagem.
- Responda sempre em português do Brasil, com acentuação correta.

## Como explicar o conflito ao aluno

Vale para toda mensagem do passo 12 e para o fechamento do passo 13. Só a forma de falar muda: a lógica segura dos passos (buscar, guardar as alterações, atualizar, devolver, resolver editando o arquivo) continua igual.

### O que a mensagem precisa ter, nesta ordem

1. **O que aconteceu, em uma ou duas frases.** Ex.: "O Severino ganhou uma versão nova, e você tinha mexido em alguns arquivos que essa versão também mudou."
2. **Que nada se perdeu.** Ex.: "Nada do que você fez se perdeu. Seus ajustes estão guardados e só voltam para o lugar quando você escolher."
3. **Um bloco por arquivo**, com três linhas curtas:
   - **Para que serve**, em palavras de uso: "o arquivo que monta a sua página de vendas", "a lista do que fica só no seu computador e não vai para a internet", "as instruções do comando /copy-pagina".
   - **O que a versão nova mudou**, pelo efeito: "a página fica certinha no celular em mais tipos de layout".
   - **O que você tinha feito**, pelo efeito: "você tinha feito a página colocar os eventos do seu Pixel no fim".
4. **As opções numeradas, com a recomendação como opção 1.** A opção 1 traz o motivo em uma frase. Cada opção diz o efeito prático ("sua página continua montando igual", "você perde o ajuste que fez em X"). Sempre deixe uma opção para decidir arquivo por arquivo quando houver mais de um.
5. **No rodapé, pequeno e opcional:** os caminhos dos arquivos, numa linha só, para o caso de o aluno precisar mandar ao suporte. Ex.: "Se precisar falar com o suporte, os arquivos são: .gitignore e scripts/montar-pagina-copias.py."

### O que nunca aparece no corpo da mensagem

- Nome de função, variável ou trecho de código (`_split_top_level`, `{pixel_events}`, `:is(a, b)`, `@media`).
- Caminho de pasta ou nome técnico de arquivo como título do bloco (`.gitignore`, `scripts/...`). O caminho só vai no rodapé.
- "Trecho A", "Trecho B", "trecho C": se um arquivo tem vários pontos em conflito, explique o arquivo inteiro como uma coisa só e conte o efeito de cada ponto em palavras.
- Palavras de programação ou do git: stash, merge, commit, branch, conflito de merge, "bolso temporário", seletor, função, implementação, placeholder, referência, CSS, HTML.
- Negrito com asterisco solto, travessão ou ponto de exclamação.

Se não der para explicar um ponto sem termo técnico, diga só o efeito ("uma parte do jeito de montar a página que ficou mais completa na versão nova") e siga.

### Exemplo: antes e depois

Caso real: o aluno tinha acrescentado uma regra para a pasta do radar de WhatsApp na lista do que não vai para a internet, e a versão nova acrescentou outra regra no mesmo lugar. No arquivo que monta a página de vendas, a versão nova melhorou o ajuste para celular e mudou o fim da página, e o aluno tinha feito o fim da página colocar os eventos do Pixel.

**Antes (não fazer):**

```
Juntei tudo, e sobraram dois arquivos seus (os que estavam guardados) que coincidem com a atualização. Nada se perdeu: o que você guardou continua seguro no bolso temporário até a gente resolver.

1. .gitignore (lista do que não vai pro GitHub)
- Atualização do projeto: regras novas para a pasta .codex/.
- Sua versão: uma regra para a pasta whatsapp-radar/dados/.

2. scripts/montar-pagina-copias.py (montagem da página de vendas)
- Trecho A e B, o ajuste do CSS por seção: a atualização usa as funções _split_top_level e _AT_RULES_ANINHADAS, que tratam seletores com parênteses, como :is(a, b), e a primeira regra dentro de um @media. Sua versão usa a função _scope_selector_list.
- Trecho C, o final do HTML da página: a atualização acrescenta o espaço {body_end_extra}. Sua versão acrescenta {pixel_events}. Dá para manter os dois, mas só se a sua versão do script ainda definir pixel_events no resto do arquivo.

Como você quer fazer?
1. Seguir a minha recomendação
2. Ficar com a versão atualizada do projeto em tudo
3. Ficar com a minha versão em tudo
4. Decidir arquivo por arquivo
```

**Depois (fazer assim):**

```
O Severino ganhou uma versão nova, e você tinha mexido em dois arquivos que essa versão também mudou. Nada do que você fez se perdeu: seus ajustes estão guardados e só voltam quando você escolher.

1. A lista do que fica só no seu computador
- O que mudou na versão nova: entrou uma regra nova nessa lista.
- O que você tinha feito: colocou as mensagens do radar de WhatsApp nessa lista, para elas não saírem do seu computador.
- As duas mudanças convivem sem problema.

2. O arquivo que monta a sua página de vendas
- O que mudou na versão nova: a página fica certinha no celular em mais tipos de layout, e o fim da página ganhou um espaço para coisas extras.
- O que você tinha feito: o fim da página passou a colocar os eventos do seu Pixel.
- Dá para ficar com a melhoria nova e manter os seus eventos do Pixel.

Como você quer fazer?
1. Ficar com as melhorias novas e manter os seus ajustes nos dois arquivos (recomendado: você ganha a correção do celular e não perde nem o radar nem o Pixel)
2. Ficar só com a versão nova nos dois (as mensagens do radar podem ir para a internet junto com o projeto e a página deixa de colocar os eventos do Pixel)
3. Ficar só com a sua versão nos dois (a página continua montando como hoje, sem a correção do celular)
4. Decidir arquivo por arquivo

Se precisar falar com o suporte, os arquivos são: .gitignore e scripts/montar-pagina-copias.py.
```

**Fechamento depois de resolvido (passo 13):**

```
Sobre os arquivos que tinham mudança dos dois lados:
- A lista do que fica só no seu computador: ficou com a regra nova e com a sua. As mensagens do radar continuam só com você.
- O arquivo que monta a sua página de vendas: ficou com a correção do celular e continua colocando os eventos do seu Pixel no fim da página.
```

## Nota técnica de execução

No passo 13, em terminais que interpretam `%` de forma especial (PowerShell em alguns contextos), prefira rodar o `git log` pela ferramenta Bash, ou use a sintaxe de parada de parser do PowerShell antes dos argumentos. O objetivo é só listar as mensagens de commit; se o formato falhar, rode `git log <commit_antigo>..HEAD --no-merges --oneline` e leia as mensagens da saída.
