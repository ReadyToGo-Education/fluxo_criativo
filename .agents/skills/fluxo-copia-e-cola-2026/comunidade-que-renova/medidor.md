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

Nenhum dos dois traz nome, telefone ou mensagem de membro: só contagens.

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

## Como ler

- A pergunta "respondida primeiro por outro membro" é contada pela próxima mensagem de outra pessoa em até 24 horas. É uma aproximação: serve para comparar trimestres, não como número exato.
- A diferença de renovação entre dentro e fora não prova que o grupo causa a renovação (quem já está engajado entra no grupo). Ela mostra onde estão as pessoas que ficam, e é motivo para convidar quem está fora (modo 5).
- Grupo com menos de 50 mensagens no trimestre: os percentuais oscilam muito; dizer isso ao aluno.
