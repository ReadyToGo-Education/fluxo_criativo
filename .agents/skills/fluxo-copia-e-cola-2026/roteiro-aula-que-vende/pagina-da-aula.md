# Página da Aula que Vende

> Lido pelo `/fluxo-copia-e-cola-2026:roteiro-aula-que-vende` na Parte B. A página tem a aula em vídeo no topo e tudo o que vende fica fechado até o minuto do convite.

## Como a página funciona

1. **Primeira dobra:** nome ou logo da marca, rótulo da aula, título com a grande ideia, promessa da aula e o player do vídeo. Nenhum botão de compra, nenhum preço.
2. **Área fechada:** a oferta, todos os botões de compra (inclusive o fixo do celular) e os demais blocos de venda ficam ocultos até o ponto de abertura.
   - Com o minuto do convite anotado: abre no início do convite, mesmo que ele caia depois de 80% do vídeo.
   - Sem o minuto anotado: abre em 80% da duração (vídeo de 50:00 abre em 40:00).
   - Conta só o tempo realmente assistido: pausar não abre e adiantar o vídeo também não. A pausa de 3 minutos da aula conta, porque o vídeo segue rodando.
   - Depois de aberta, a oferta continua visível se a pessoa voltar à página no mesmo navegador.
   - **YouTube, Vimeo, Panda e VTurb** leem o tempo real do player. **Hotmart e outras** contam o tempo com a página aberta e visível, sem saber se o vídeo está pausado. Avise o aluno dessa diferença.
   - Para conferir sem esperar: abrir a página com `?liberar=1` no fim do endereço.
3. **Rastreio:** a página leva o `sck` até o checkout (seção 3 de `.claude/rules/rastreio/rastreio-de-vendas.md`). Todo botão de compra tem `data-checkout`.
4. **Evento da Meta:** quando a oferta abre, a página dispara o evento personalizado `OfertaLiberada` no Pixel (se o Pixel estiver instalado pelo `/pagina-pixel`). Ele vira público de remarketing: quem chegou ao convite e não comprou.

**Limite do YouTube:** o player mostra o título do vídeo, o logo do YouTube e sugestões no fim, sem como esconder. Player limpo só em plataforma paga (Panda, VTurb). Avise quando o aluno usar YouTube.

## Seções e componentes

Visual: design system do produto (`.claude/rules/design/design-system-do-produto.md`) aplicado nas CSS variables do design system do Severino. Estrutura e componentes: só os de `.claude/skills/paginas/references/design-system-components.md` e `design-referencia-vtsd.md`.

| Ordem | Seção (id) | Componente do design system | O que a copy faz |
|---|---|---|---|
| Topo | `#aula` (aberta) | Hero + Section Header + Video card com chrome | Promessa: avanço específico numa situação que o público já vive, o que a aula demonstra e um primeiro passo aplicável. Vende o Quadro ou o Decorado, nunca o produto. Linha curta abaixo do player (ex.: "A condição para continuar aparece durante a aula."). |
| 1 | `#oferta` | Stack de Valor + botão CTA + Garantia (selo), se houver garantia real | Abre com uma premissa que a pessoa aceitou na aula e liga ao produto. O que recebe, como usa, tempo de acesso, preço e próximo passo. |
| 2 | `#diferenciais` | Pain/Dor Cards (glassmorphism) | Cada diferencial vira situação real de uso. |
| 3 | `#publico` | Seção "Para quem é" | Duas colunas, "É para você se" e "Talvez não seja, se", com situações observáveis (baldes do resumo). |
| 4 | `#provas` | Depoimentos (carrossel com cards) | Responde "isso funciona para alguém no meu ponto de partida". Só depoimento real de `depoimentos.md` com uso autorizado. Sem depoimento, a seção usa uma demonstração ou amostra real, ou sai. |
| 5 | `#aprendizado` | Section Header + lista com Material Symbols | Cada item começa com verbo, nomeia uma tarefa e diz quando ela é usada. Quadro e Decorado. |
| 6 | `#metodo` | Método/Solução Cards (passos numerados) + facilitação visual da Furadeira (`metodo-visual.md`) | Para cada etapa: o problema que resolve e "Na prática: ...". |
| 7 | `#conteudo` | FAQ Accordion (um item por módulo ou etapa) | O que a pessoa consegue fazer ao fim de cada etapa. |
| 8 | `#autoridade` | Seção "Quem é [Autor]" | Credenciais reais do resumo, jornada com virada. Curta. |
| 9 | `#fechamento` | Section Header + Stack de Valor resumido + botão CTA | Recapitula o que recebe, responde a objeção mais provável e diz o que acontece depois do clique (só se confirmado). |
| Fixo | `#cta-fixo` | CTA Flutuante (Mobile) | Aparece só depois da abertura e some quando outro botão de compra está na tela. |

- Seção sem conteúdo real sai da página, menos `#oferta` e `#fechamento`.
- Texto do botão coerente com o destino: "Quero entrar no {produto}" (checkout ou pré-checkout), "Quero conversar no WhatsApp" ou "Quero agendar minha conversa" (faixas de preço da `estrutura-do-roteiro.md`).
- Foto de quem ensina e logo: placeholder "[Sua foto aqui]" quando o aluno não mandar. Imagem enviada como arquivo vai em base64, para a página seguir em um único arquivo.

## Montagem do HTML

1. Esqueleto: "Template HTML Base" do `design-system-components.md` (CSS no `<style>`, JS no `<script>`, Google Fonts e Material Symbols).
2. Topo em `<header id="aula">`. Todas as seções de venda dentro de `<div id="conteudo-liberado" hidden> ... </div>`, na ordem da tabela.
3. Player dentro de `.video-embed`, conforme a plataforma:
   - **YouTube:** `<div id="player"></div>` e o ID do vídeo em `videoId`.
   - **Vimeo:** `<iframe id="player" src="https://player.vimeo.com/video/ID" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>`.
   - **Panda:** o iframe do Panda; o `id` dele (começa com `panda-`) vai em `videoId`.
   - **VTurb:** o código de incorporação inteiro; a página acha o player sozinha.
   - **Hotmart e outras:** o código de incorporação, com `plataforma: "outro"`.
4. Botões de compra: `<a class="..." data-checkout href="{link}">`. O CTA Flutuante recebe `id="cta-fixo"`.
5. Antes do `</body>`, nesta ordem: o script de rastreio da seção 3 de `.claude/rules/rastreio/rastreio-de-vendas.md` e o script de `trava-da-oferta.html`, com o `CONFIG` preenchido.
6. Não usar o script de CTA Flutuante por rolagem do design system nesta página: quem controla o botão fixo é a trava da oferta.
7. No `<style>`, acrescentar `#conteudo-liberado[hidden], #cta-fixo[hidden] { display: none !important; }`, para nenhuma regra de exibição do design system mostrar a área fechada antes da hora.

## Conferência antes de publicar

- [ ] Primeira dobra sem preço e sem botão de compra; vídeo e play fáceis de achar no celular.
- [ ] Título promete o que a aula entrega.
- [ ] Com a página publicada: pausar antes do minuto de abertura deixa a oferta fechada; depois de aberta, voltar no vídeo mantém a oferta visível.
- [ ] A oferta aparece abaixo do player sem interromper o vídeo.
- [ ] `?sck=teste|teste|teste|teste` no endereço, clique no botão: o checkout abre com `sck=teste`.
- [ ] Preço, garantia e condições batem com o que é dito no convite e com o checkout.
- [ ] Página conferida no celular e no computador, em aba anônima.
