# Medidor do grupo

Três números mostram se a comunidade está segurando a cliente. Medir uma vez por trimestre e antes de cada ciclo de renovação.

| Número | O que mostra | De onde vem |
|---|---|---|
| Sua parte da conversa, por trimestre | Se a parte do dono cai enquanto o total sobe, a comunidade anda sozinha | Conversa exportada do grupo de conversa (`.txt`) |
| Perguntas respondidas primeiro por outro membro | Se as pessoas se ajudam ou esperam o dono | A mesma conversa |
| Renovação de quem está no grupo e de quem está fora | Onde vale investir tempo | Lista de quem venceu no período, lista de quem renovou (exportadas da plataforma de venda) e participantes do grupo |

## Formato

- **Relatório do trimestre** em `meus-produtos/{ativo}/entregas/comunidade/medidor/medicao-{AAAA-MM-DD}.md`: os três números, a comparação com a medição anterior e de 1 a 3 próximos passos ligados ao checklist.
- **Histórico** em `meus-produtos/{ativo}/entregas/comunidade/medidor/historico.csv`, uma linha por medição (abre em qualquer planilha). O script acrescenta a linha sozinho.
- **Página do medidor** em `meus-produtos/{ativo}/entregas/comunidade/medidor/painel-medidor.html`, montada a partir do relatório e publicada como artefato do Claude (seção "Página do medidor").

Nenhum deles traz nome, telefone ou mensagem de membro: só contagens.

No relatório, termine com a seção `## Histórico`: uma tabela com uma linha por medição do `historico.csv` (data, período, mensagens, sua parte, respondidas por membro, renovação no grupo e fora), com os nomes das colunas em português.

## O que o aluno exporta

1. **Conversa do grupo de conversa:** no WhatsApp, abrir o grupo, menu, Mais, Exportar conversa, Sem mídia. Salvar o `.txt` em `medidor/`.
2. **Para a renovação dentro e fora (opcional):**
   - quem venceu no período (lista de assinaturas da Hotmart, da Kiwify ou de outra plataforma, com telefone);
   - quem renovou no mesmo período (vendas de renovação, com telefone ou e-mail);
   - participantes do grupo: pela Z-API, pelo WhatsApp Web no Chrome do aluno ou por uma planilha com a coluna de telefone (seção "Participantes do grupo" de `envio-seguro.md`).

## Rodar

Participantes pela Z-API (primeiro `--listar` para conferir o nome exato do grupo). Pelo WhatsApp Web ou por planilha, seguir a seção "Participantes do grupo" de `envio-seguro.md`, que termina no mesmo CSV com `membros --importar`:

```
python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py membros --listar
python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py membros \
  --grupo "{nome do grupo}" --saida "<pasta>/membros-conversa.csv"
```

Medição:

```
python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py medir \
  --conversa "<pasta>/{conversa}.txt" --seu-nome "{nome do aluno na conversa}" [--seu-nome "{equipe}"] \
  [--de AAAA-MM-DD --ate AAAA-MM-DD] \
  [--venceram "<pasta>/venceram.csv" --renovaram "<pasta>/renovaram.csv" --membros "<pasta>/membros-*.csv"] \
  --historico "<pasta>/historico.csv"
```

- `NOME_NAO_ENCONTRADO`: perguntar ao aluno como o nome dele aparece nas mensagens dele na conversa exportada (é o nome do perfil dele no WhatsApp) e rodar de novo.
- Quem tem equipe respondendo no grupo passa um `--seu-nome` para cada pessoa da equipe: a parte "sua" é a do negócio.

## Página do medidor

Depois de salvar o relatório aprovado:

```
python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/montar_painel.py --titulo "Medidor do grupo" \
  --rotulo "Comunidade que renova" --entrada "<pasta>/medicao-{AAAA-MM-DD}.md" \
  --saida "<pasta>/painel-medidor.html" [--acento "{cor}" --cta "{cor}" --fonte-titulo "{fonte}" --fonte-texto "{fonte}"]
```

Cores e fontes pelo `.claude/rules/design/design-system-do-produto.md`; sem design system, rode sem essas opções. Com `ERRO_DADO_PESSOAL`, tire o dado do relatório e rode de novo (seção 6 de `../_comum/artefato.md`).

Com o conector de artefatos, publique a página (ou republique no mesmo link a cada medição), com o nome "Medidor do grupo", ícone `chart` e sem banco, pelas regras de `../_comum/artefato.md`. Sem o conector, entregue o caminho absoluto do `painel-medidor.html`. Antes de o aluno compartilhar o link, lembre em uma linha: quem abrir vê os números da comunidade.

## Como ler

- A pergunta "respondida primeiro por outro membro" é contada pela próxima mensagem de outra pessoa em até 24 horas. É uma aproximação: serve para comparar trimestres, não como número exato.
- A diferença de renovação entre dentro e fora não prova que o grupo causa a renovação (quem já está engajado entra no grupo). Ela mostra onde estão as pessoas que ficam, e é motivo para convidar quem está fora (modo 5).
- Grupo com menos de 50 mensagens no trimestre: os percentuais oscilam muito; dizer isso ao aluno.
