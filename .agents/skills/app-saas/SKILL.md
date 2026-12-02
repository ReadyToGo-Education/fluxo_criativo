---
name: app-saas
description: >
  Lê o perfil do produto ativo, sugere 10 ideias de mini-SaaS relevantes para
  os alunos do infoprodutor (tracker, diagnóstico, planner, gerador, checklist
  interativo etc.) e, após a escolha, gera o PRD completo + prompt técnico
  pronto para colar no Lovable.dev. O aluno não escreve código.
  Tem também o modo "App do material": a partir do e-book de implementação
  aprovado, monta o app de acompanhamento do comprador (PWA) com o mesmo
  visual das imagens do material, sem passar pelas 10 ideias.
---

# App SaaS. Gerador de Épicos para Alunos

Lê o perfil do produto ativo e propõe 10 ideias de mini-SaaS que o infoprodutor pode entregar como bônus, ferramenta complementar ou produto de entrada. Após a escolha, gera o PRD completo com schema de banco, telas, user stories e o prompt técnico copiável para o Lovable.dev construir.

A skill não gera código. Entrega especificação + prompt.

## Quando Usar

- Quando o aluno quiser criar uma ferramenta digital como bônus do produto ou produto separado.
- Quando disser "quero dar algo a mais pros alunos", "quero um app como bônus", "quero uma ferramenta pra ajudar meu público".
- Antes de o aluno entrar no Lovable sem saber o que pedir.
- Para transformar o conhecimento do nicho em software simples e útil.

## Dois modos

- **Modo Ideias (padrão):** as Etapas 1 a 6 abaixo. O aluno escolhe uma entre 10 ideias de mini-SaaS.
- **Modo App do material:** o app de acompanhamento do e-book de implementação (Formato 1 da skill `criacao-produto-low-ticket`). Pula as 10 ideias e preenche o app com o conteúdo do e-book aprovado. Fluxo completo na seção "Modo App do material", depois da Etapa 6.

**Qual modo usar:**
- Veio do `/lt-criar-produto` (oferta do app depois do prompt das imagens) ou o aluno pediu "o app do meu material / do meu e-book": modo App do material, direto.
- O aluno chamou `/app-saas` e existe `meus-produtos/{slug}/entregas/produto/ebook-*.md`: pergunte uma vez só:
  ```
  Que app você quer montar?

  1. O app do seu material (a partir do e-book aprovado)
  2. Uma ferramenta nova (vejo 10 ideias para o seu público)

  Digite o número:
  ```
- Nos outros casos: modo Ideias.

## O Que Fazer (modo Ideias)

### Etapa 1. Leitura mínima de contexto

- Ler `meus-produtos/.ativo` para pegar o slug do produto ativo.
- Ler `meus-produtos/{slug}/resumo-produto.md` (resumo do produto; se não existir, gerar conforme "Contexto Persistente do Negócio" no CLAUDE.md). É a fonte principal de ideias.
- Fazer `ls` em `meus-produtos/{slug}/` para ver que outros arquivos existem (entregas etc.).

### Etapa 2. Geração de 10 ideias de mini-SaaS

Com base no perfil, no Quadro, na Furadeira, nas Urgências Ocultas e no público descrito, gerar 10 ideias. Cada ideia deve:

- Ser simples de implementar (CRUD + 1 ou 2 features diferenciadas, máximo 5 tabelas).
- Ser relevante para os alunos do infoprodutor (o público do produto, não o criador).
- Resolver um problema real do nicho ou tema.
- Ter potencial como bônus do produto, ferramenta complementar ou mini-produto separado.
- Ser variada em tipo: diagnóstico, calculadora, tracker, gerador, dashboard, checklist interativo, simulador, comparador, planner, biblioteca de recursos.

**Formato obrigatório de apresentação:**

```
## 10 ideias de Epic para [nome do produto]

**1. [Nome da ferramenta]**
O que faz: [1 linha]
Problema que resolve: [1 linha]
Por que faz sentido para o público: [1 linha]
Complexidade: Simples / Média

**2. ...**
```

### Etapa 3. Escolha do usuário

Perguntar:

```
Qual ideia você quer desenvolver?
Digite o número (1 a 10), peça novas ideias ou proponha uma mistura (ex: "misturar a 3 com a 7").
```

Aceitar variações livres: "me dá mais 10", "adapta a ideia 5 para X", "combina a 2 com a 8".

Se o usuário pedir mais ideias, gerar mais 10 diferentes, sem repetir as anteriores.

### Etapa 4. Geração do PRD completo

Após a escolha, gerar o documento PRD com a seguinte estrutura:

```markdown
# [Nome do App]

## Visão geral
[Três linhas: o que o app faz, para quem é e como muda a rotina do aluno]

## Problema resolvido
[Descrição do problema real, com referência ao público e ao nicho do produto]

## Público-alvo e contexto de uso
[Puxado do resumo-produto.md: quem são, que situação vivem, quando vão usar o app]

## User stories

Separar por perfil. Mínimo 3 stories por perfil.

### Como usuário comum
- Como usuário, eu quero [ação], para [benefício]
- ...

### Como administrador
- Como admin, eu quero ver a lista de usuários cadastrados, para acompanhar o crescimento do app
- Como admin, eu quero promover ou rebaixar usuários, para conceder acesso administrativo a outras pessoas
- Como admin, eu quero [ação específica do app], para [benefício de gestão]

## Perfis de usuário (obrigatório, sempre 2 perfis)

Todo app gerado por esta skill tem 2 perfis de acesso:

### Perfil `admin`
- O criador do produto (infoprodutor) e quem ele autorizar.
- Acesso total ao app, mais a área administrativa em `/admin/*`.
- Pode ver todos os usuários, todos os dados, métricas gerais e fazer ações de gestão (ativar, desativar, promover, excluir).
- Ninguém vira admin sozinho no cadastro: o criador cria a própria conta e se promove pelo chat do Lovable (ver Etapa 6).

### Perfil `user`
- Aluno, cliente ou consumidor que usa a ferramenta.
- Acesso apenas às próprias rotas e aos próprios dados.
- Default ao se cadastrar via signup.
- Não enxerga `/admin/*`. Se tentar acessar, é redirecionado com mensagem.

## Schema do banco (máximo 5 tabelas + tabela `profiles` obrigatória)

### Tabela `profiles` (obrigatória, sempre incluir)
- `id` (uuid, pk, referencia `auth.users.id` com `on delete cascade`)
- `email` (text, unique)
- `nome` (text)
- `role` (text, valores permitidos `'admin'` ou `'user'`, default `'user'`)
- `ativo` (boolean, default true)
- `created_at` (timestamp, default now())

Trigger obrigatório: ao inserir em `auth.users` via signup, inserir automaticamente em `profiles` com `role = 'user'`.

### Tabela `nome_da_tabela`
- `id` (uuid, pk)
- `user_id` (uuid, fk → `profiles.id`, para isolar dados por usuário)
- `campo` (tipo)
- `created_at` (timestamp)

(repetir para cada tabela do app, sempre com `user_id` quando for dado pessoal do usuário)

## Telas (ordem de navegação)

### Telas do usuário comum
1. **[Nome da tela]** — [descrição]
2. ...

### Telas do admin
1. **Dashboard admin** — métricas gerais do app (total de usuários, ativos, novos no período, atividade)
2. **Lista de usuários** — tabela com nome, email, role, status, data de cadastro; busca, filtro por role, paginação; ações por linha (promover a admin, rebaixar, ativar/desativar, excluir)
3. **Detalhe do usuário** — dados completos, atividade no app, histórico, ações
4. [outras telas administrativas específicas do app]

## Mapa de rotas
- `/` → Landing ou redirect para login (pública)
- `/login` → Login (pública)
- `/cadastro` → Cadastro (pública)
- `/dashboard` → Dashboard do usuário (protegida, qualquer role)
- `/[feature]` → [Componente] (protegida, qualquer role)
- `/admin` → Dashboard admin (protegida, role admin)
- `/admin/usuarios` → Lista de usuários (protegida, role admin)
- `/admin/usuarios/:id` → Detalhe do usuário (protegida, role admin)
- `/admin/[feature]` → [Componente admin] (protegida, role admin)
- `*` → NotFound (pública)

(preencher com todas as rotas reais do app, sem deixar nenhuma em branco; sempre manter o bloco `/admin/*` e marcar `protegida (admin)` nas rotas administrativas)

## Regras de negócio
- [regra 1]
- [regra 2]

## Direção de design

### Tom visual
[escolher 1-2: minimalista / bold / corporativo / playful / premium / técnico / orgânico / editorial]

### Mood em 3 palavras
[ex: "sóbrio, confiável, moderno"]

### Referência visual
Pense em algo parecido com [app/site real: Linear, Notion, Stripe, Vercel, Arc, Cron, Raycast, Superhuman, Figma, Mercury], mas com [ajuste pro nicho].

### Paleta de cores (tokens semânticos — preencher em hex concreto, nunca "a definir")
- `--primary`: #XXXXXX (ação principal, CTAs)
- `--primary-hover`: #XXXXXX (10% mais escuro que o primary)
- `--secondary`: #XXXXXX (ação secundária)
- `--accent`: #XXXXXX (destaques pontuais)
- `--background`: #XXXXXX (fundo da página)
- `--surface`: #XXXXXX (cards, modais — 1 tom acima do background)
- `--border`: #XXXXXX (divisórias, bordas sutis)
- `--text-primary`: #XXXXXX (textos principais)
- `--text-secondary`: #XXXXXX (textos secundários, labels)
- `--text-muted`: #XXXXXX (placeholders, disabled)
- `--success`: #22C55E
- `--warning`: #F59E0B
- `--error`: #EF4444

Contraste obrigatório: texto primário sobre background com pelo menos 4.5:1 (WCAG AA). Validar antes de registrar.

### Tipografia (APENAS sans-serif — qualquer fonte serifada é proibida)

Fontes aprovadas:
- Padrão neutro profissional: Inter, Geist, DM Sans
- Modernas/tech: Space Grotesk, Satoshi, Plus Jakarta Sans, Manrope
- Display/Impacto: Bricolage Grotesque, Cabinet Grotesk, General Sans
- Monoespaçadas (para código/dados): JetBrains Mono, Geist Mono, IBM Plex Mono
- Humanistas amigáveis: Nunito, Outfit, Urbanist

- Títulos: [fonte escolhida da lista acima]
- Corpo: [fonte escolhida da lista acima — pode ser a mesma dos títulos]
- Mono (se houver dados/código): [fonte mono da lista acima]

Pesos permitidos: 400, 500, 600, 700. Nunca usar 800 ou 900.
Máximo de 2 famílias tipográficas no mesmo app.

### Verificação anti-serifa (obrigatória antes de avançar para a Etapa 5)
- A fonte de títulos está na lista aprovada acima? Sim / Não
- A fonte de corpo está na lista aprovada acima? Sim / Não
- O texto desta seção contém alguma das palavras proibidas: "Serif", "Slab", "Playfair", "Merriweather", "Lora", "Garamond", "Georgia", "Cormorant", "Roboto Slab", "Baskerville", "Crimson", "Tinos"? Se sim, substituir antes de continuar.

### Escala tipográfica (usar só estes tamanhos)
- text-xs: 12px / line-height 16px (labels, captions)
- text-sm: 14px / line-height 20px (texto secundário)
- text-base: 16px / line-height 24px (corpo padrão)
- text-lg: 18px / line-height 28px (subtítulos)
- text-xl: 20px / line-height 28px (títulos de card)
- text-2xl: 24px / line-height 32px (títulos de seção)
- text-3xl: 30px / line-height 36px (título de página)
- text-4xl: 36px / line-height 40px (hero)

### Sistema de espaçamento (grid de 4px)
Usar apenas múltiplos de 4: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96.
Entre seções: 64-96px. Entre cards: 16-24px. Padding interno de card: 24px. Padding de botão: 12px vertical / 24px horizontal.

### Border radius (tokens)
- rounded-sm: 4px (tags, badges)
- rounded-md: 8px (inputs, botões)
- rounded-lg: 12px (cards)
- rounded-xl: 16px (modais, containers grandes)
- rounded-full: avatares, pills

### Shadows
- shadow-sm: cards em listas (0 1px 2px rgba(0,0,0,0.05))
- shadow-md: dropdowns, tooltips
- shadow-lg: modais, dialogs
- Nunca empilhar sombras. Nunca usar sombra decorativa.

### Componentes padrão
- Botões: 3 variantes apenas — primary, secondary, ghost. Altura 40px padrão, 32px small, 48px large. Estado loading com spinner. Estado disabled com opacidade 0.5.
- Inputs: label acima, placeholder dentro, mensagem de erro abaixo em vermelho. Border 1px. Focus ring 2px no primary. Altura 40px.
- Cards: padding 24px, border-radius consistente, border 1px OU shadow-sm (um ou outro, nunca os dois juntos).
- Modais: max-width 500px para confirmações, 700px para formulários. Backdrop escurecido. Fechar com ESC e clique fora.
- Toasts: canto superior direito, 3 variantes (success verde, error vermelho, info neutro). Auto-dismiss em 4s. Máximo 3 simultâneos.
- Ícones: usar APENAS Lucide React (`lucide-react`). Tamanho padrão 16px ou 20px. Nunca misturar bibliotecas de ícone.

### Estados obrigatórios em todo componente interativo
- Default, Hover, Active, Focus, Disabled, Loading.
- Focus visível com ring (acessibilidade).
- Transições suaves (150-200ms ease).

### Telas com estados (sempre implementar os 4)
- Loading: skeleton ou spinner centralizado, nunca texto "carregando..."
- Empty: ícone + título + descrição + CTA para a primeira ação
- Error: mensagem clara + botão para tentar de novo
- Success: toast ou feedback inline + redirecionamento quando aplicável

### Acessibilidade (mínimos)
- Contraste AA em todos os textos (4.5:1 para texto normal, 3:1 para texto grande 18px+)
- Touch targets de pelo menos 44x44px em mobile
- Todo input tem label (não substituir label por placeholder)
- Focus ring visível sempre
- Semântica HTML correta (h1 único por página, button para ações, a para links externos)
- Não usar cor como único indicador de informação

### Hierarquia visual
- Uma única ação primária por tela (botão primary). O resto é secondary ou ghost.
- Hierarquia tipográfica clara: título, subtítulo, corpo, label — diferença de pelo menos 1 nível na escala entre eles.

### Responsividade
- Mobile-first: design pensado primeiro em 375px de largura.
- Breakpoints: sm 640px, md 768px, lg 1024px, xl 1280px.
- Container max-width 1280px com padding 24px desktop / 16px mobile.
- Nenhuma tela pode quebrar em mobile.
- Navegação em mobile: bottom tab bar (3-5 seções) ou menu hamburguer.
- Tabelas em mobile: converter em cards ou lista, nunca scroll horizontal.

### Dark mode
- Nichos que pedem dark mode padrão: dev, produtividade, finanças, gaming.
- Nichos que ficam melhor em light mode: saúde, educação infantil, bem-estar, moda.
- Definir tokens de cor para o modo escolhido.

### O que não fazer
- Nenhuma fonte serifada (regra absoluta)
- Nenhum gradiente decorativo sem propósito
- Nenhuma sombra colorida ou neon
- Nenhuma animação chamativa (bounce, flip, shake) — só transições sutis (fade, slide curto)
- Nenhum emoji no lugar de ícone em UI profissional
- Mais de 2 famílias tipográficas no mesmo app
- Mais de 5 cores semânticas base (fora tons neutros)
- Texto centralizado em blocos longos (só em headers curtos, estados vazios e CTAs)
- Border com cor saturada sem motivo (bordas são neutras por padrão)
- Múltiplas CTAs competindo na mesma tela

## Prompt para o Lovable.dev

[prompt técnico completo — ver Etapa 5]
```

### Etapa 5. Prompt pronto para o Lovable.dev

O prompt deve seguir esta estrutura e ordem:

**Bloco 1. Abertura e stack**

Começar com: "Crie um aplicativo web chamado [nome] com as seguintes características:"

Especificar stack: React + Tailwind + Supabase.

**Bloco 2. Autenticação (incluir sempre este texto literal)**

> "IMPORTANTE sobre autenticação: use Supabase Auth com `signInWithPassword` e `signUp` SEM verificação de email. Ligue o auto-confirm de e-mail nas configurações de autenticação do projeto (no Lovable Cloud: Users > Auth settings > Email). O usuário deve conseguir cadastrar e logar imediatamente, sem nenhum email intermediário. Não implemente magic link. Não implemente 'esqueci minha senha' por email na v1. Use reset manual depois, se necessário.
>
> IMPORTANTE sobre senha: o aluno escolhe a senha que quiser, sem regra de complexidade. Não valide força de senha, não exija maiúscula, número ou caractere especial, não mostre 'medidor de força'. A única regra é o mínimo de 6 caracteres, que já é o padrão do Supabase: não diminua esse mínimo. No frontend, valide só 'campo obrigatório' e 'mínimo de 6 caracteres'. Se o aluno quiser usar '123456', ele pode."

**Bloco 3. Configuração de rotas (incluir sempre este texto literal)**

> "Configuração de rotas (obrigatório para evitar 404):
> 1. Usar `react-router-dom` e configurar TODAS as rotas explicitamente em `App.tsx` ou arquivo de router dedicado.
> 2. A rota `/` DEVE ter um componente renderizado (landing ou dashboard, nunca vazio).
> 3. Adicionar rota catch-all no final: `<Route path='*' element={<NotFound />} />` com um componente NotFound.tsx amigável que tem link para home.
> 4. Para navegação interna, usar SEMPRE `<Link to='...'>` do `react-router-dom`. NUNCA usar `<a href='...'>` para rotas internas.
> 5. Botões que navegam devem usar o hook `useNavigate()`, nunca `window.location`.
> 6. Para rotas protegidas (após login), criar um componente `<ProtectedRoute>` que redireciona para `/login` se não autenticado, em vez de dar 404.
> 7. Rotas do app: [listar aqui todas as rotas do Mapa de rotas preenchido no PRD, com path, componente e tipo pública/protegida]"

**Bloco 4. Segurança (incluir sempre, texto literal)**

Carregar `.claude/rules/seguranca/checklist-seguranca.md` e copiar literal o bloco "Prompt do Lovable para app com login". Ele cobre chave fora do navegador (inclusive variáveis `VITE_`), RLS, validação no banco, consultas seguras, XSS, mensagens de erro genéricas, login que não revela quem tem conta, IA e links externos.

**Bloco 5. Perfis de usuário (admin + usuário comum) — incluir sempre este texto literal**

> "Sistema obrigatório de 2 perfis de acesso (admin e usuário comum). Implementar exatamente assim:
>
> 1. Criar tabela `profiles` no Supabase com os seguintes campos:
>    - `id` (uuid, primary key, referencia `auth.users(id)` com `on delete cascade`)
>    - `email` (text, not null, unique)
>    - `nome` (text)
>    - `role` (text, not null, default `'user'`, check constraint aceitando apenas `'admin'` ou `'user'`)
>    - `ativo` (boolean, not null, default true)
>    - `created_at` (timestamp with time zone, default now())
>
> 2. Criar trigger no Supabase que insere automaticamente um registro em `profiles` quando um novo usuário é criado em `auth.users` (via signup). O `role` default é `'user'`. Exemplo:
>    ```
>    create or replace function public.handle_new_user()
>    returns trigger as $$
>    begin
>      insert into public.profiles (id, email, nome, role)
>      values (new.id, new.email, coalesce(new.raw_user_meta_data->>'nome', ''), 'user');
>      return new;
>    end;
>    $$ language plpgsql security definer set search_path = public;
>
>    create trigger on_auth_user_created
>      after insert on auth.users
>      for each row execute procedure public.handle_new_user();
>    ```
>
> 3. Ninguém vira admin automaticamente. O trigger cria todo perfil com `role = 'user'`, inclusive o primeiro. O primeiro admin é promovido depois pelo próprio criador do app, que pede neste chat para mudar o `role` da conta dele para `'admin'`. Os admins seguintes são promovidos pelo painel administrativo.
>
> 4. Após o login, buscar o `role` do usuário em `profiles` e armazenar em um Context global (`AuthContext`) acessível por toda a aplicação. Esse role decide:
>    - Quais rotas o usuário pode acessar
>    - Quais itens aparecem no menu lateral
>    - Quais ações ficam visíveis na interface
>
> 5. Criar dois componentes de proteção de rota:
>    - `<ProtectedRoute>`: permite acesso a qualquer usuário autenticado. Redireciona para `/login` se não estiver logado.
>    - `<AdminRoute>`: permite acesso apenas se `role === 'admin'`. Se um usuário comum tentar acessar, redirecionar para `/dashboard` com toast de erro: 'Você não tem permissão para acessar esta área.'
>
> 6. Estrutura de rotas obrigatória (incluir todas):
>    - Rotas públicas: `/`, `/login`, `/cadastro`
>    - Rotas do usuário (envolvidas por `<ProtectedRoute>`): `/dashboard`, e demais rotas do fluxo do usuário
>    - Rotas do admin (envolvidas por `<AdminRoute>`, todas com prefixo `/admin/`): `/admin` (dashboard), `/admin/usuarios` (lista), `/admin/usuarios/:id` (detalhe), e demais rotas administrativas específicas do app
>
> 7. Telas obrigatórias da área admin (sempre criar, mesmo que o app seja simples):
>    - Dashboard admin: cards com total de usuários, usuários ativos, novos no último mês, atividade recente.
>    - Lista de usuários: tabela com nome, email, role, status (ativo/inativo), data de cadastro. Busca por nome/email, filtro por role, paginação (20 por página). Ações por linha: promover a admin, rebaixar para usuário, ativar/desativar, excluir.
>    - Detalhe do usuário: dados completos, atividade no app, histórico de ações. Botões para editar role, ativar/desativar e excluir.
>
> 8. Políticas de RLS (Row Level Security) refletem os 2 perfis. Para não haver recursão (uma política de `profiles` consultando a própria `profiles` dá erro no Postgres), criar a função abaixo e usá-la em todas as políticas de admin:
>    ```
>    create or replace function public.is_admin()
>    returns boolean
>    language sql
>    stable
>    security definer
>    set search_path = public
>    as $$
>      select exists (
>        select 1 from public.profiles
>        where id = auth.uid() and role = 'admin' and ativo
>      );
>    $$;
>    ```
>    Em todas as tabelas:
>    - Admin tem acesso total. Política exemplo: `USING (public.is_admin())`.
>    - Usuário comum acessa apenas registros próprios. Política exemplo: `USING (user_id = auth.uid())`.
>    - A tabela `profiles` tem RLS específica: usuário comum lê apenas o próprio perfil (e, se houver tela de editar perfil, altera só o próprio nome); admin lê e edita todos.
>    - Usuário comum nunca muda o próprio `role` nem o próprio `ativo`. Garantir no banco, além da interface:
>    ```
>    create or replace function public.proteger_role()
>    returns trigger
>    language plpgsql
>    security definer
>    set search_path = public
>    as $$
>    begin
>      if (new.role is distinct from old.role or new.ativo is distinct from old.ativo)
>         and auth.uid() is not null
>         and not public.is_admin() then
>        raise exception 'Sem permissão para alterar o perfil de acesso';
>      end if;
>      return new;
>    end;
>    $$;
>
>    create trigger proteger_role_profiles
>      before update on public.profiles
>      for each row execute procedure public.proteger_role();
>    ```
>
> 9. Diferenciação visual da área admin:
>    - Quando o usuário com role admin estiver logado, exibir um badge 'Admin' no header (ao lado do nome ou avatar).
>    - O menu lateral tem uma seção 'Administração' separada, que só aparece para admins, com link para `/admin`.
>    - Dentro de `/admin/*`, mudar a cor de destaque do header ou da sidebar para indicar visualmente que está em modo admin (ex: faixa superior com cor secundária do design system).
>
> 10. Cadastro: na tela de cadastro pública, NUNCA permitir o usuário escolher o role. O role é sempre `'user'` por default e só muda via promoção feita por outro admin no painel.
>
> 11. Excluir usuário apaga a conta em `auth.users`, o que exige a `service_role` key. Fazer essa ação numa Edge Function `admin-excluir-usuario`, que confere `public.is_admin()` de quem chamou antes de agir. Nenhuma ação administrativa depende só de esconder botão na interface."

**Bloco 6. Direção de design (incluir antes das telas)**

> "Siga esta direção de design desde a primeira tela. Configure os tokens de cor e tipografia no `tailwind.config.ts`. Importe as fontes via Google Fonts no `index.html`. Proibido usar fontes serifadas. Use apenas [fonte de títulos] para títulos e [fonte de corpo] para corpo. Paleta: primary [hex], background [hex], surface [hex], text-primary [hex] — conforme tokens definidos abaixo. Referência visual: [app de referência definido no PRD]. Use Lucide React para todos os ícones (nenhuma outra biblioteca de ícones). Implemente estados de loading (skeleton), empty (ícone + CTA), error (mensagem + retry) e success (toast) em todas as telas que carregam dados."

**Bloco 7. Telas**

Descrever cada tela na ordem de navegação, com o que contém e as ações principais.

**Bloco 8. Schema do banco**

Descrever o schema de forma que o Lovable entenda e crie as tabelas no Supabase.

**Bloco 9. Regras de negócio**

Listar as regras de negócio definidas no PRD.

**Bloco 10. Padrões de UX**

> "Padrões de UX obrigatórios: menu lateral em desktop, bottom tab bar em mobile, tabelas com paginação (máximo 20 itens por página), formulários com validação inline após blur, mensagens de erro específicas (nunca 'campo inválido'), botão de submit full-width em mobile, interface 100% em português do Brasil, sem emojis na UI (usar apenas ícones Lucide)."

**Bloco 11. Imagens (incluir sempre este texto literal)**

> "Imagens do app: o Lovable pode gerar imagens para ilustrar o app. Use esse recurso para as seguintes situações, quando fizerem sentido para o app:
>
> - Ilustração na tela de estado vazio (empty state): uma imagem temática que represente o nicho ou a ação esperada, em estilo flat ou minimalista, combinando com a paleta de cores do app.
> - Imagem de capa ou banner na tela de boas-vindas ou dashboard, se houver, representando o tema do app (ex: para um tracker de leitura de tarô, uma imagem abstrata de cartas; para um planner de estudos, uma imagem de organização).
> - Avatar ou ícone padrão para perfis de usuário quando não há foto cadastrada.
> - Ilustrações de onboarding se o app tiver um fluxo de primeiro acesso com mais de 1 passo.
>
> Regras para as imagens geradas:
> 1. Estilo consistente com o tom visual definido no design system (minimalista, flat, clean — sem realismo fotográfico a não ser que o tom peça).
> 2. Paleta alinhada com as cores do app (não gerar imagem com cores que colidam com a identidade visual).
> 3. Sem texto dentro das imagens (texto vai no código, não na imagem).
> 4. Sem rostos humanos realistas em imagens geradas por IA (evita problema de uncanny valley), a não ser no estilo com fotos do material (ver exceção abaixo).
> 5. Tamanho e proporção adequados ao espaço onde a imagem vai aparecer (ex: banner 16:9, avatar 1:1, ilustração de empty state com proporção livre mas sem ser muito alta).
> 6. Não gerar imagem onde um ícone Lucide já resolve (ex: não gerar imagem de lupa para campo de busca)."

**Exceção das regras 1 e 4 (só no modo App do material com estilo "realista com fotos"):** quando o bloco IDENTIDADE VISUAL do material diz "Estilo: realista com fotos", troque as regras 1 e 4 do texto literal por estas:

> "1. Estilo fotográfico realista, igual ao material do produto, com a paleta do app. A foto é apoio (capa de seção, miniatura no card, foto de referência no diário), nunca fundo de tela inteira.
> 4. Rostos humanos realistas são permitidos, sempre críveis: a pessoa representa o público real, a evolução mostrada é compatível com o período do material e nunca há transformação exagerada, com cara de anúncio enganoso."

Nos outros estilos, o Bloco 11 fica literal, sem exceção.

**Bloco 12. Fechamento (incluir sempre este texto literal)**

> "Ao finalizar, mostre o preview e me diga quais passos ainda faltam para eu começar a usar."

### Etapa 6. Aprovação e entrega

Mostrar o PRD completo com o prompt e pedir:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Após aprovação:

- Salvar em `meus-produtos/{slug}/entregas/apps/{slug-do-epic}.md`.
- Informar o caminho do arquivo.
- Mostrar os próximos passos:

```
Pronto. PRD salvo.

Arquivo: meus-produtos/{slug}/entregas/apps/{slug-do-epic}.md

Próximos passos:
1. Acesse lovable.dev e faça login
2. Clique em "New Project"
3. Cole o conteúdo da seção "Prompt para o Lovable.dev"
4. Aguarde a geração (normalmente menos de 2 minutos)
5. Confira se a confirmação de e-mail ficou desligada: no Lovable, More > Cloud > Users > Auth settings > Email, com "Auto-confirm email" ligado. Na mesma tela, ligue "Password HIBP check", que recusa senhas que já vazaram na internet. Se preferir, peça as duas coisas no chat do Lovable
6. Crie sua conta no app e peça no chat do Lovable: "Mude o role do usuário com e-mail SEU_EMAIL para admin". Faça isso antes de divulgar o link
7. Antes de publicar, o Lovable mostra uma verificação rápida de segurança. Se aparecer alerta, peça no chat para corrigir
8. Ajuste o que precisar pedindo em linguagem natural dentro do Lovable
9. Quando publicar, volte aqui para conectar com /pagina-vercel se quiser domínio próprio
```

---

## Modo App do material

O app é onde o comprador **executa** o que leu no e-book, no dia a dia. O app e o material são o mesmo produto, então têm o mesmo visual e os mesmos nomes de etapas e níveis.

### M1. Leitura

- `meus-produtos/.ativo` e `meus-produtos/{slug}/resumo-produto.md` (nicho, público, nome da Furadeira).
- `meus-produtos/{slug}/entregas/produto/ebook-{slug}.md` (o e-book aprovado). Se não existir, oriente: "Primeiro precisamos do texto do material. Use /lt-criar-produto e escolha a opção 1." e pare.
- `meus-produtos/{slug}/entregas/produto/prompt-imagens-{slug}.md`, só o bloco IDENTIDADE VISUAL. Se não existir, monte o bloco pela seção "Passo D" de `.claude/skills/criacao-produto-low-ticket/references/prompt-imagens-material.md`, perguntando só o estilo (com as 4 opções numeradas), e avise que o mesmo bloco deve ir depois para o prompt das imagens.

**Exceção às Etapas 2 e 3:** neste modo não há 10 ideias nem escolha. O app já está definido pelo material.

### M2. Uma pergunta: área do dono com receita

```
A área do dono do app pode mostrar receita e cancelamentos, mas só se o app for ligado de verdade à sua plataforma de pagamento.

1. Quero ligar à plataforma de pagamento (Hotmart, Kiwify ou outra)
2. Por enquanto, só dados de uso

Digite o número:
```

Se escolher 1, pergunte em seguida qual plataforma (opções numeradas: 1. Hotmart, 2. Kiwify, 3. Outra). Nunca peça chave, token ou senha no chat: a chave é colada pelo próprio aluno na tela de segredos do Lovable Cloud (Secrets), depois que o app existir.

Anuncie: `🔍 Próximo passo: montar o prompt do app do material. Tempo estimado: cerca de 90 segundos.`

### M3. O que o app contém (tudo preenchido com o conteúdo real do e-book, nada genérico)

1. **Painel principal:** barra de progresso geral, nível atual, próxima missão e sequência de dias seguidos.
2. **Missões:** cada passo do "Como fazer" e cada "Exercício" das 3 ações, mais as tarefas do plano (hoje, 7 dias, 30 dias), viram missões com título, o que fazer, tempo estimado e caixa de conclusão. As missões de "hoje" abrem a lista.
3. **Calendário de execução:** a rotina dos próximos 7 dias e os marcos dos 30 dias, em grade semanal e mensal. A pessoa abre e sabe o que fazer hoje.
4. **Hábitos:** os itens de checklist das ações e o checklist final viram hábitos diários marcáveis, com a contagem de dias seguidos.
5. **Níveis e medalhas:** os níveis usam os mesmos nomes dos estágios da linha do tempo do material (se o prompt das imagens existir) ou das etapas da Furadeira. Medalhas por marco real do conteúdo (concluir a Ação 1, completar 7 dias seguidos, chegar ao marco dos 30 dias). Pontos e sequência.
6. **Consulta rápida:** uma tela com a conclusão de cada página do e-book e o erro comum de cada ação. A "cola" para consultar sem voltar ao material.
7. **Diário:** registro com campos estruturados a partir do tema (ex: em cuidados com o cabelo, "como está o cabelo hoje", "o que usei", "quanto tempo de tratamento"), para a pessoa ver a evolução.
8. **Pesquisa de satisfação dentro do app:** nota de 0 a 10, pedida de tempos em tempos, guardada no banco.
9. **PWA:** o app abre no celular como aplicativo instalado (ícone na tela inicial, tela cheia, manifesto e service worker básico).

**Área do dono (admin).** Mantém tudo que o Bloco 5 exige (dashboard admin, lista de usuários, detalhe do usuário, promoção de admin) e acrescenta:
- **Sempre (dados de uso, que o próprio app registra):** clientes ativos e inativos, novos no mês, sequência e percentual de conclusão por cliente, último acesso, satisfação (nota geral, promotores, neutros e detratores, evolução no tempo), clientes em risco (sem acesso há 7 dias ou mais, sequência zerada ou conclusão baixa) com alerta visual, e exportação da lista de clientes e das métricas em CSV.
- **Só com integração real de pagamento (opção 1 do M2):** receita recorrente mensal, cancelamentos no período, valor médio por cliente ao longo do tempo, renovações por data de vencimento. Os números vêm dos eventos reais da plataforma, recebidos por webhook numa Edge Function. As chaves e o código de verificação do webhook ficam nos segredos do backend (Secrets do Lovable Cloud ou do Supabase), nunca no prompt, nunca no código do navegador, nunca em variável `VITE_`. Enquanto não chegar nenhum evento real, o card mostra "Sem dados de pagamento ainda", nunca número de exemplo.
- **Sem integração (opção 2 do M2):** a área mostra só os dados de uso. No lugar da receita, um aviso: "Ligue o app à sua plataforma de pagamento para ver receita e cancelamentos." Nunca número inventado, simulado ou de demonstração.

### M4. Schema (máximo 5 tabelas de negócio, mais `profiles`)

O conteúdo do material (missões, hábitos, níveis, medalhas, consulta rápida) entra fixo no app, preenchido no prompt. As tabelas guardam só o que o usuário faz:
- `missoes_concluidas` (user_id, missao, concluida_em)
- `habitos_registro` (user_id, habito, data)
- `diario` (user_id, data e os campos do tema)
- `avaliacoes` (user_id, nota, comentario, created_at)
- `assinaturas` (só na opção 1 do M2: user_id ou email, plataforma, status, valor, data de início, vencimento e cancelamento, gravada apenas pela Edge Function do webhook; usuário comum não lê nem escreve)

### M5. Design: o mesmo bloco IDENTIDADE VISUAL

- No PRD e no prompt do Lovable, cole o bloco IDENTIDADE VISUAL **palavra por palavra**, sem mudar nada.
- Logo abaixo, acrescente a tradução técnica que esta skill exige: a paleta completa em HEX (os tokens da seção "Paleta de cores" do template, derivados das cores de nome comum do bloco, com contraste AA conferido), a fonte da lista aprovada que corresponde à sensação de tipografia do bloco (sempre sem serifa, com a verificação anti-serifa), o raio dos cantos conforme "Formas" e os ícones Lucide que representam a metáfora do nicho (ex: viagem com `Plane`, `MapPin`, `Luggage`).
- Os nomes de etapas, níveis e seções são os mesmos do material.
- Pode mudar só a estrutura de uso: barra inferior no celular, menu lateral no computador, espaçamento generoso.
- Como cada estilo vira interface: Clean fica igual ao material; Soft mantém a paleta pastel e os cantos, ajustando o contraste do texto; Realista com fotos usa a foto como apoio, nunca de fundo (Bloco 11 com a exceção); Ilustrações e desenhos repete as ilustrações nos estados vazios, nas medalhas e nas telas de conclusão.

### M6. PRD e prompt

Monte o PRD no template da Etapa 4 e o prompt na ordem da Etapa 5, com estas regras:
- Blocos 2 (autenticação), 3 (rotas), 4 (segurança, literal do checklist) e 5 (perfis admin e usuário) entram sem mudança.
- Mapa de rotas com as telas do M3, por exemplo: `/dashboard`, `/missoes`, `/calendario`, `/habitos`, `/progresso`, `/consulta`, `/diario`, e o bloco `/admin/*` com `/admin`, `/admin/usuarios`, `/admin/usuarios/:id`, `/admin/satisfacao`, `/admin/risco` e, só com integração, `/admin/receita`.
- Acrescente um bloco de PWA: "O app funciona como PWA: crie o manifest com nome, ícone e cores do app, um service worker básico para abrir rápido, e mostre ao usuário no celular a opção de adicionar à tela inicial."
- Com integração (opção 1 do M2), acrescente um bloco de pagamento: Edge Function que recebe o webhook da plataforma escolhida, confere o código de verificação guardado nos Secrets, grava em `assinaturas` e nada mais; o frontend nunca chama a plataforma de pagamento diretamente; a chave é cadastrada pelo próprio dono nos Secrets depois da criação.
- Antes de mostrar, confira contra os 10 itens de `.claude/rules/seguranca/checklist-seguranca.md`.

### M7. Aprovação e entrega

Mostre o PRD com o prompt e peça:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Após a aprovação, salve em `meus-produtos/{slug}/entregas/apps/app-material-{slug}.md` e informe o caminho absoluto. Use os próximos passos da Etapa 6, com dois acréscimos:
- No passo 3: "Junto com o prompt, suba no Lovable 1 ou 2 imagens que o ChatGPT gerou do seu material e escreva 'siga essa identidade visual'. Gere as imagens antes."
- Com integração de pagamento: "Depois que o app existir, cadastre a chave da sua plataforma nos Secrets do Lovable Cloud (nunca no chat) e configure, na plataforma de pagamento, o endereço do webhook que o Lovable mostrar."

## Regras

- Nunca pular a Etapa 2 (ideias). O usuário sempre escolhe, nunca recebe um PRD sem ter escolhido. **Exceção única:** o modo App do material, em que o app já foi definido pelo e-book aprovado e as Etapas 2 e 3 não existem.
- No modo App do material, o bloco IDENTIDADE VISUAL vai palavra por palavra para o PRD e o prompt, com a paleta em HEX, a fonte aprovada e os ícones Lucide acrescentados logo abaixo. Receita, cancelamentos, valor por cliente e renovação só aparecem com integração real de pagamento, chaves só nos segredos do backend e nunca número inventado; sem integração, a área do dono mostra só dados de uso.
- Schema simples. Máximo 5 tabelas DE NEGÓCIO, sem contar a tabela `profiles` (que é obrigatória e adicional). Se a ideia exigir mais, simplificar o escopo.
- Todo PRD obrigatoriamente entrega 2 perfis: `admin` (criador do produto) e `user` (aluno ou consumidor). Nunca gerar app com perfil único, mesmo que a ideia pareça simples. O perfil admin sempre tem dashboard administrativo, lista de usuários e gestão básica.
- A tabela `profiles` é sempre incluída no schema, com campos `id`, `email`, `nome`, `role`, `ativo`, `created_at`. Nunca substituir essa estrutura por algo diferente.
- Mapa de rotas sempre inclui o bloco `/admin/*` com pelo menos `/admin`, `/admin/usuarios` e `/admin/usuarios/:id`. Marcar essas rotas como `protegida (admin)`.
- Prompt do Lovable sempre contém o Bloco 5 (Perfis de usuário) literal, com a estrutura de `profiles`, trigger de signup, promoção do primeiro admin pelo criador, função `is_admin()`, trigger que protege o `role`, componentes `<ProtectedRoute>` e `<AdminRoute>`, e políticas de RLS para os 2 perfis.
- Prompt do Lovable sempre contém o Bloco 4 copiado literal do checklist de segurança (`.claude/rules/seguranca/checklist-seguranca.md`). Antes de mostrar o PRD, conferir o PRD e o prompt contra os 10 itens desse checklist e corrigir o que faltar.
- Nunca entregar código. Código é responsabilidade do Lovable. A skill entrega especificação + prompt.
- Prompt para o Lovable sempre em português, direto, sem markdown interno (usar listas numeradas e marcadores comuns).
- Todo PRD deve ter a seção "Mapa de rotas" preenchida com todos os paths reais antes de avançar para a Etapa 5.
- Nenhum PRD pode incluir verificação de email, confirmação por email, magic link ou qualquer fluxo que dependa de email enviado ao usuário. Login sempre direto: email + senha, validação instantânea.
- PROIBIDO sugerir fontes serifadas. Fontes bloqueadas: Playfair Display, Merriweather, Lora, EB Garamond, Georgia, Times, Cormorant, PT Serif, Source Serif, Libre Baskerville, Crimson, Tinos, Roboto Slab, e qualquer nome com "Serif" ou "Slab". Usar apenas fontes da lista aprovada na seção de tipografia do template.
- Ao gerar o PRD, sempre entregar: paleta completa em hex (nunca "a definir"), fonte escolhida da lista aprovada, referência visual real (app ou site existente). Nunca deixar campo de design em aberto.
- Executar a verificação anti-serifa (checklist inline no template) antes de passar para a Etapa 5. Se encontrar qualquer nome proibido, substituir antes de continuar.
- Identidade visual sempre inferida do `resumo-produto.md` (nicho, público, tom). Se o resumo não tiver paleta definida, propor paleta adequada ao nicho. No modo App do material, a identidade vem do bloco IDENTIDADE VISUAL do material.
- Se o problema puder ser resolvido com uma planilha ou com `/criar-agente`, dizer ao aluno antes de gerar o PRD completo (não se aplica ao modo App do material).
- Não usar travessão em nenhum texto exibido.
- Não usar ponto de exclamação.
- Acentuação em português do Brasil correta em todo o texto.
