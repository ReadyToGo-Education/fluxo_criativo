---
paths:
  - "meus-produtos/**/design-system.md"
  - "meus-produtos/**/entregas/paginas/**"
  - "meus-produtos/**/entregas/criativos/**"
  - "meus-produtos/**/entregas/conteudo-social/**"
  - "meus-produtos/**/entregas/furadeira/**"
---

# Design System do Produto

> Vale para todo material com design: página (vendas, captura, obrigado, low ticket), criativo, carrossel, banner, apresentação, material didático e e-book.

Um produto pode ter visual próprio (cores, fontes, logo, estilo de foto) guardado num design system na conta do Claude do aluno. Antes de gerar qualquer material com design, siga esta ordem:

1. **O produto já tem design system salvo?** Leia `meus-produtos/{ativo}/design-system.md`. Se existir e tiver conteúdo, use. Fim.
2. **Procure na conta do aluno.** Liste os artefatos do tipo Design System da conta pelo conector de artefatos do Claude (`list_artifacts` com o `type` "Design System"). Se o conector não estiver disponível, siga para o passo 4 sem travar o fluxo.
3. **Achou algum:**
   - Um só, e o aluno tem um só produto em `meus-produtos/`: mostre o nome e pergunte se é deste produto.
   - Em qualquer outro caso, pergunte a qual produto cada design system pertence:
     ```
     Achei o design system "{nome}" na sua conta. Ele é de qual produto?

     1. Deste produto ({nome do produto ativo})
     2. De outro produto
     3. De todos os meus produtos
     4. De nenhum, não usar

     Digite o número:
     ```
   - Grave a resposta em `meus-produtos/{slug}/design-system.md` de cada produto indicado, com o nome, o link e o slug do artefato, as cores, as fontes e as regras de marca lidas dele. "De nenhum" também é gravado (`nenhum`), para não perguntar de novo.
4. **Nenhum design system:** siga o visual padrão do Severino. Não pergunte de novo nesta sessão.

Como usar o design system do produto:

- **Cores, fontes, logo e estilo de imagem** vêm do design system do produto. Nas páginas, entram como valores das CSS variables do design system do Severino (as variáveis continuam as mesmas, mudam só os valores).
- **Estrutura, seções e componentes** continuam os do Severino (`.claude/skills/paginas/references/design-system-components.md`, estrutura 8D, régua do low ticket).
- Em prompts de imagem (criativo, carrossel, Furadeira), acrescente as cores e o estilo do design system à descrição visual.
- Se o design system do produto e uma regra do Severino entrarem em conflito (ex.: contraste baixo para leitura no celular), vale a regra do Severino e o aluno é avisado em uma linha.
