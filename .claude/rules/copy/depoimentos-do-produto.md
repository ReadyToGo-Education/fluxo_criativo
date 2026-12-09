---
paths:
  - "meus-produtos/**/depoimentos.md"
  - "meus-produtos/**/entregas/paginas/**"
  - "meus-produtos/**/entregas/copy-pagina/**"
---

# Depoimentos do produto: um arquivo só, usado antes dos provisórios

> Vale para toda skill que recebe ou usa depoimento: `/lt-pagina`, `/copy-pagina`, `/pagina-de-vendas`, `/feedback-pagina`, `/feedback-low-ticket`, `/copy-anuncio`, `/criativo-estatico`, `/comercial-playbook` e qualquer outra que monte prova social.

Depoimento real que o aluno passou uma vez não pode se perder na conversa. Ele fica em **`meus-produtos/{ativo}/depoimentos.md`**, e toda página e peça de prova social usa esse arquivo **antes** de criar depoimento provisório.

## Quando gravar

Sempre que o aluno colar depoimentos reais (print, mensagem de WhatsApp, avaliação da Hotmart ou da Kiwify, resposta de formulário, comentário), em qualquer skill:

1. Separar cada depoimento e montar a entrada no formato abaixo, com a frase **nas palavras originais** (só corrigir erro de digitação que atrapalhe a leitura).
2. Mostrar as entradas ao aluno e perguntar se pode salvar e se cada pessoa autorizou o uso público. Sem autorização confirmada, a entrada fica com `Pode usar na página: não confirmado`.
3. Com o "sim", acrescentar ao arquivo (criar se não existir). Nunca apagar entrada antiga; depoimento repetido não entra duas vezes.

**Nota baixa ou crítica** (nota de 1 a 3, reclamação, sugestão) não vai para a página. Entra na seção "Para melhorar o produto" do mesmo arquivo: é o retorno que mostra o que ajustar no produto.

## Formato

```markdown
# Depoimentos do {nome do produto}

## Para usar na página

### {Nome, ou primeiro nome e inicial}
- Antes: {como a pessoa estava, se ela contou}
- Resultado: {o que mudou, com número ou prazo, se ela contou}
- Frase literal: "{palavras da pessoa}"
- Fonte: {WhatsApp | avaliação Hotmart nota 5 | formulário | comentário} · {data}
- Pode usar na página: {sim | não confirmado}
- Usado em: {páginas e peças onde já entrou}

## Para melhorar o produto

- {data} · {fonte} · {o que a pessoa criticou ou sugeriu, nas palavras dela}
```

## Como as páginas usam

1. **Antes de perguntar "você já tem depoimentos reais?",** ler o arquivo. Se houver entradas com `Pode usar na página: sim`, mostrar quantas são e perguntar: "1. Usar estes", "2. Usar estes e colar mais", "3. Escolher quais entram".
2. **Ordem de escolha:** primeiro os que têm resultado concreto (antes, resultado e número ou prazo), depois os que só elogiam. Depoimento que só elogia ("material lindo", "mudou minha vida") não abre a seção: entra no fim ou fica de fora (item 11 do checklist de Light Copy).
3. **Provisórios só completam o que falta.** Nas páginas low ticket, se os reais não bastam para a seção, a régua completa com provisórios, sempre listados em "DEPOIMENTOS PROVISÓRIOS (troque pelos reais antes de publicar)". Em qualquer outra página, nenhum depoimento é inventado.
4. Depois de entregar, anotar em `Usado em` a página ou a peça.
5. `Pode usar na página: não confirmado` não entra em página nem em anúncio: lembrar o aluno de pedir a autorização.
