# Caminho manual: Google Forms

Para quem não quer ou não pode usar o Lovable, ou vende fora da Hotmart e da Kiwify. Diga com clareza o que se perde antes de seguir:

- **Sem trava automática:** o formulário não sabe se a pessoa comprou nem se o prazo venceu. O presente não aparece na tela: o aluno manda à mão, para a lista que o Severino separa.
- **Sem rotina que leia o banco sozinha:** a lista de compradores e as respostas entram por planilha (ou pela API da Hotmart e da Kiwify, quando as credenciais já estão no `.env`), sempre que o aluno rodar o relatório.

## Montar o formulário

Um passo por mensagem, esperando o aluno dizer que fez:

1. Abra forms.google.com e crie um formulário em branco com o nome "{produto}: como está sendo a sua experiência".
2. Crie as perguntas aprovadas no Passo 3, na mesma ordem, todas com "Obrigatória" ligado. O e-mail é uma pergunta de resposta curta com validação de e-mail. A nota é "Escala linear" de 1 a 5.
3. Como última pergunta, crie uma "Caixas de seleção" não obrigatória com uma opção só, o texto de `consentimento.md`.
4. Em "Configurações", desligue a coleta automática de e-mail (o e-mail já é a pergunta 1).
5. Em "Configurações", "Apresentação", troque a mensagem de confirmação por: "Obrigado pelas suas respostas. O presente chega no seu e-mail em até 1 dia, para compras com mais de {N} dias." Sem as palavras reembolso, garantia ou devolução.
6. Clique em "Enviar", no ícone de link, e copie o link do formulário. Ele vai dentro do produto (Passo 6 do comando).

## Lista de compradores

O script aceita duas fontes. Pergunte uma vez e grave a escolha em `meus-produtos/_depoimentos/configuracao.md`:

1. **API da Hotmart ou da Kiwify** (recomendado quando já existe no `.env`): confira só a presença, sem mostrar valor: `grep -q "^HOTMART_CLIENT_ID=." .env` ou `grep -q "^KIWIFY_CLIENT_ID=." .env`. Sem credencial, ofereça gravar pelo mesmo caminho da seção 6.4 de `.claude/skills/trafego-dashboard/SKILL.md` (um valor por vez, gravação no `.env` sem eco no chat) e pergunte o id do produto na plataforma.
2. **Planilha exportada da plataforma** (qualquer plataforma): o aluno exporta o relatório de vendas do produto em .csv, com e-mail, nome, telefone, data de aprovação e status, e salva em `meus-produtos/{ativo}/entregas/depoimentos/dados/vendas.csv`. Nunca peça para colar a planilha no chat.

As respostas do Google Forms entram por planilha: no formulário, aba "Respostas", três pontinhos, "Baixar respostas (.csv)". O aluno salva o arquivo (descompactado) em `meus-produtos/{ativo}/entregas/depoimentos/dados/respostas.csv`.

## Rodar o cruzamento

```bash
{python3 ou py -3} .claude/skills/fluxo-copia-e-cola-2026/depoimentos/scripts/cruzar-compradores.py \
  --pasta meus-produtos/{ativo}/entregas/depoimentos \
  --garantia {N} --ligado-em {AAAA-MM-DD} --ultima-leitura "{AAAA-MM-DD HH:MM}" \
  --respostas meus-produtos/{ativo}/entregas/depoimentos/dados/respostas.csv \
  {--compradores meus-produtos/{ativo}/entregas/depoimentos/dados/vendas.csv | --fonte hotmart|kiwify --produto-id {id}}
```

O script grava em `dados/` e mostra só as contagens. Mostre ao aluno no chat apenas os números e o caminho absoluto de cada lista:

- `presente-a-enviar.csv`: responderam, compra ativa e prazo vencido. O aluno manda o presente (e-mail ou WhatsApp, com o telefone da lista) e avisa "enviei". Depois, rode o script com `--marcar-enviados presente`.
- `lembrete-a-enviar.csv`: compra ativa, prazo vencido há até 7 dias, sem resposta. Com o Gmail ligado e até 100 por dia, ofereça enviar o lembrete aprovado pelo conector (lendo os e-mails do arquivo, sem mostrar no chat); sem Gmail, o aluno envia. Depois, `--marcar-enviados lembrete`.
- `respostas-novas.json`: o modo relatório lê este arquivo para separar depoimentos e notas baixas.

Erros: `ERRO_CREDENCIAIS` (falta credencial no `.env`), `ERRO_TOKEN` (a plataforma recusou; na Hotmart, conferir se não é sandbox), `ERRO_PLANILHA` (faltam as colunas de e-mail e data: exportar de novo). Mostre em linguagem simples, sem valores do `.env`.

Quem já tinha passado do prazo mais 7 dias quando o formulário foi ligado nunca recebe lembrete (`--ligado-em`), para a primeira rodada não disparar para a base inteira.
