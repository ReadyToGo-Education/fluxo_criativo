# Modo 4. Capas (3 direções para testar)

Cria 3 capas realmente diferentes para o mesmo vídeo e gera as imagens. As 3 sobem no YouTube Studio, em "Testar e comparar", e o YouTube mostra qual traz mais tempo assistido. O teste é sempre com as 3.

A capa tem um trabalho: fazer a pessoa certa clicar, sem prometer o que o vídeo não entrega.

## O que já vem do produto (não perguntar)

Público e Urgências Ocultas, do `resumo-produto.md`. Visual (cores, fontes, estilo de foto) do design system do produto, pela ordem de `.claude/rules/design/design-system-do-produto.md`. Título e conteúdo do vídeo: se os modos 2 ou 3 já rodaram para este vídeo, ler os arquivos salvos em `entregas/youtube/`.

## Perguntas (uma por vez, só as que faltam)

1. Tema e título (pular se veio do modo 3):
   ```
   Qual o título do vídeo (ou os 2 títulos que você está testando)?
   E, em 1 ou 2 frases, o que o vídeo entrega.
   (ex: "3 erros que travam a primeira venda. Mostro os erros e como corrigir cada um")
   ```
2. Fotos autorizadas:
   ```
   Você tem foto sua para usar na capa?

   1. Sim, vou anexar (de preferência com expressão marcante e fundo limpo)
   2. Não, quero capa sem rosto

   Digite o número:
   ```
   Só entram fotos do próprio aluno ou que ele confirmou poder usar.

## Como gerar as direções

```
🔍 Próximo passo: criar as 3 direções de capa do vídeo. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

1. Definir a única ideia que a capa precisa comunicar em menos de 1 segundo.
2. Criar 3 conceitos realmente diferentes:
   - **A. Problema:** a dor ou o erro que a pessoa reconhece.
   - **B. Resultado:** o depois, o número, a transformação (número só se for real).
   - **C. Prova ou demonstração:** print, gráfico, antes e depois, o objeto do nicho.
   - **Uma das 3 é a capa simples:** escolha um dos conceitos para ter acabamento propositalmente simples, com cara de foto tirada na hora (sem efeito, sem montagem, fundo comum e texto curto). Capa produzida demais parece propaganda, e a simples costuma ganhar no teste. Diga ao aluno qual é a simples e por quê, para ele não descartar achando que ficou feia.
3. Para cada conceito: elemento de maior destaque; texto da capa com no máximo 4 palavras (ou nenhum); composição (onde ficam rosto, texto e objeto); cores e contraste; como a capa completa o título sem repetir a mesma frase.
4. Filtro de copy (`.claude/skills/revisora/references/filtro-de-copy.md`): cenário e objetos que só o público reconhece. Cenário neutro só se for escolha consciente.
5. Estilo de capa do YouTube (rosto, palavra-chave, contraste), nunca cara de slide de curso.
6. Cortar tudo que não se lê em tamanho pequeno.

Mostrar os 3 conceitos e o checklist abaixo já conferido, e pedir aprovação (`1. Aprovar e gerar as capas` / `2. Quero ajustar algo`).

**Checklist do conjunto:** as 3 são realmente diferentes entre si e uma delas é a capa simples.

**Checklist de cada capa:** a promessa da capa aparece no vídeo; dá para ler no celular; não tem elemento demais; rosto e texto sem corte nas bordas nem embaixo do tempo do vídeo (canto inferior direito); o contraste funciona no tema claro e no escuro.

## Como gerar as imagens

Montar um prompt por conceito, em inglês, descrevendo a cena, com:
- formato 16:9, 1280x720, área segura longe das bordas;
- o texto da capa entre aspas, em português, escrito exatamente como aprovado;
- cores e estilo do design system do produto;
- quando houver foto do aluno, usar como imagem de referência e pedir para manter o rosto fiel.

Depois da aprovação, seguir `.claude/rules/imagem/modo-de-imagem.md` (lê o `IMAGEM_MODO` do `.env` sem mostrar outras linhas):
- `codex`: gerar as 3 pela skill `gerar-imagens-gpt`, com os nomes abaixo.
- `openrouter`: rodar `scripts/gerar-criativo-estatico.py --aspect 16:9` uma vez por conceito (com `--reference-image` quando houver foto), anunciando `⏳ Passo X/3: capa {A|B|C}.`
- `manual`: entregar os 3 prompts para colar no ChatGPT ou no Gemini.
- vazio: perguntar como gerar, como no `/criativo-estatico`, e avisar no fim que dá para deixar automático com o `/configurar-imagens`.

Conferir cada imagem gerada: texto escrito certo (a IA erra letra e acento), rosto fiel, nada cortado. Imagem com erro é refeita antes de mostrar.

## Salvar

- `meus-produtos/{ativo}/entregas/youtube/capas/{slug-do-video}/capas.md` (conceitos, prompts e recomendação de teste)
- `meus-produtos/{ativo}/entregas/youtube/capas/{slug-do-video}/capa-a.png`, `capa-b.png`, `capa-c.png`

## Fechamento

```
Como testar:
1. No YouTube Studio, abra o vídeo e clique em "Testar e comparar" na área da miniatura.
2. Suba as 3 capas (A, B e C).
3. Deixe o teste rodar até o YouTube indicar a vencedora.

O teste responde: {hipótese em 1 linha, ex: "o público clica mais na dor ou no resultado"}.
```

Listar também o que o aluno ainda precisa fornecer ou validar (foto melhor, número real para a capa B).
