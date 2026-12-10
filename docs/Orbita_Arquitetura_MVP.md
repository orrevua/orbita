# Órbita — Produto, Arquitetura e Plano de Implementação do MVP

> Documento de referência para o agente que vai implementar o repositório.
> Leia inteiro antes de começar. Siga as decisões marcadas como **Decidido**. Não resolva as **Perguntas em aberto** (seção 12) por conta própria: use placeholder e deixe um `TODO(open-question)`.
>
> **Fontes:**
> - Spec técnica do MVP, escrita pelo França.
> - Case de produto da Gabi: https://www.gabinajm.com.br/projects/orbita
> - Protótipo de referência visual: https://orbita-saude-menstrual-hormonal.vercel.app

---

## 1. Produto

### 1.1 Visão

O Órbita é um app de saúde hormonal **para todas as etapas da vida**, da primeira menstruação ao pós-menopausa, **sem centrar a experiência na maternidade**.

Os apps populares de ciclo (Flo, Clue, Natural Cycles, Meu Calendário, Balance, Apple Health) foram desenhados em torno da gravidez: a janela fértil e a ovulação dominam a tela. Neles, quem tem endometriose ou SOP, quem usa DIU, pessoas trans e pessoas na perimenopausa são tratadas como exceção. Por isso, quem muda de etapa abandona o app.

**Princípios (guiam toda decisão de UI e de dados):**

1. **A etapa da vida guia a experiência, não o calendário.** O app pergunta a etapa no onboarding e adapta a tela inicial, os campos de registro e as previsões.
2. **Fertilidade e gravidez são opcionais e começam desligadas.** A janela fértil só aparece se a pessoa ativar o módulo de fertilidade.
3. **O registro diário vira relatório pra consulta médica.** É a principal promessa de valor: 70% das entrevistadas querem levar o registro de dor ao ginecologista.
4. **Privacidade como produto:** sem anúncios, sem venda e sem compartilhamento de dados com terceiros.
5. **Feito para o Brasil:** PT-BR, mobile-first, funciona bem em Android de entrada e usa linguagem inclusiva (pessoas trans e não-binárias).

### 1.2 Dados da pesquisa (úteis para a landing e para priorizar)

| Dado | Valor |
| --- | --- |
| Pessoas no Brasil em climatério ou pós-menopausa | 29 milhões |
| Tempo médio até o diagnóstico de endometriose no Brasil | ~7 anos |
| Apps de ciclo analisados que compartilham dados com terceiros | 87% |
| Ex-usuárias que pararam por mudança de etapa ou de método | 63% |
| Sentiram que o app não foi feito para elas | 39% |
| Se autocensuram ao registrar | 35% |
| Querem levar o registro de dor às consultas | 70% |

A pesquisa teve 23 participantes com perfis diversos.

**Hipóteses em validação:**

- P1: quem muda de etapa abandona o app.
- P2: medo com dados não leva a trocar de app.
- P3: quem não quer filhos se sente sub-representada.
- P4: falta histórico para levar às consultas.
- N1: as pessoas pagariam a partir de R$ 15/mês.

### 1.3 Papéis

- **Gabi Abinajm:** design, pesquisa e direção de produto.
- **França:** desenvolvimento full-stack.
- **Lu:** entra mais adiante.

### 1.4 Modelo de negócio (**Decidido: híbrido**)

- **Freemium:** todas as etapas da vida e o registro completo são gratuitos.
- **Assinatura "Órbita Plus"** (mensal, valor placeholder ~R$ 15): relatório completo pra consulta sem limite, insights avançados e histórico completo.
- **Relatório avulso:** quem não assina pode comprar um relatório completo de um período específico.
- **Relatório básico gratuito:** um resumo simples pra consulta, que mostra o valor e leva ao upgrade.
- **Fora do modelo, de forma permanente:** anúncios e venda de dados.
- **Futuro, fora do MVP:** benefício corporativo (foco em perimenopausa) e planos de saúde.

### 1.5 Métricas de sucesso (o painel admin precisa responder)

- Retenção em 30 e 90 dias.
- Pessoas que **mudam de etapa sem abandonar** o app.
- Uso além da fertilidade: % de usuárias com o módulo de fertilidade desligado que seguem ativas.
- Relatórios gerados para consulta (básicos, avulsos e via assinatura).
- Conversão do free para o pago (assinatura e avulso).

---

## 2. Escopo do MVP

### 2.1 Dentro do escopo

1. **Onboarding e conta:**
   - E-mail e senha.
   - Consentimento LGPD granular (uso pessoal; pesquisa com dados anonimizados).
   - Perguntas de onboarding: etapa da vida, método contraceptivo, condições conhecidas (opcional), ativar módulo de fertilidade (padrão: não) e como prefere ser chamada (nome ou apelido).
2. **Etapa da vida:** a pessoa troca de etapa a qualquer momento nas configurações. O histórico de etapas é guardado (é a métrica principal). Ao trocar, o app sugere ajustes, como ativar ou desligar previsões.
3. **Registro diário:** sangramento ou fluxo, **dor (intensidade e local)**, sintomas (catálogo filtrado pela etapa), humor, libido, sono, energia, medicação ou remédio tomado e notas.
4. **Hoje / calendário / previsões:** adaptados à etapa (regras na seção 6.6).
5. **Insights:** duração e regularidade dos ciclos (quando há ciclos), frequência e intensidade de sintomas e dor ao longo do tempo, e padrões por fase do ciclo.
6. **Relatório pra consulta:** versão básica gratuita; versão completa paga (assinatura ou avulso). Visual em tela + PDF pra levar ou enviar ao médico.
7. **Pagamentos:** assinatura recorrente + compra avulsa, ambos com checkout hospedado.
8. **Painel admin (Gabi):** métricas da seção 1.5 (agregadas e anonimizadas) e export de pesquisa que respeita o consentimento.
9. **Privacidade da conta:** exportar meus dados e apagar minha conta.
10. **Landing pública:** proposta de valor, dados da pesquisa, planos, privacidade e termos.

### 2.2 Fora do escopo (não implementar)

- App nativo e modo **local-first** (ver seção 3).
- Módulo de gravidez e acompanhamento de gestação. Deixar só o espaço no modelo de módulos.
- Wearables, IA generativa e modelo próprio de previsão.
- Comunidade e chat.
- Push nativo. Lembrete por e-mail fica para depois.
- Multi-idioma.
- Planos corporativos e de saúde.

---

## 3. Privacidade e dados: decisão e evolução

**Decidido:** no MVP web, os dados ficam **no servidor**, criptografados, sem terceiros. É o que viabiliza o export de pesquisa, o painel admin e o uso em vários aparelhos.

**Direção futura:** no app nativo, os dados **vão ficar no aparelho** (local-first), e o servidor só recebe o que a pessoa autorizar (backup ou pesquisa).

**Para não fechar essa porta, o MVP já segue estas regras:**

- IDs de registros são UUID (v7), **gerados no cliente** quando fizer sentido. Isso permite criar offline e sincronizar depois.
- Toda tabela de dados da usuária tem `created_at`, `updated_at` e `deleted_at` (soft delete para sincronização). O direito de apagar a conta continua sendo **hard delete**.
- As regras de domínio (fases, previsões, insights) ficam em **funções puras e sem IO**, cobertas por testes de tabela (entrada → saída esperada em JSON, em `api/tests/fixtures/domain/`). Quando vier o local-first, essas funções podem ser portadas para TypeScript e validadas com os mesmos fixtures.
- O contrato da API é orientado a recursos simples (CRUD por dia ou registro), sem lógica escondida no endpoint.

**Comunicação de privacidade (para a landing):** "Seus dados não são vendidos, não viram anúncio e não são compartilhados com terceiros." **Não** dizer que "os dados ficam no seu aparelho" enquanto isso não for verdade.

---

## 4. Baseline LGPD (inegociável)

Dado de ciclo, dor, contracepção, condições, orientação ou identidade de gênero é **dado pessoal sensível** (LGPD, art. 5º, II). Todo PR precisa respeitar as regras abaixo.

| Regra | Como aplicar |
| --- | --- |
| HTTPS em tudo | Garantido pelo provedor. Cookies com `Secure`. |
| Hash de senha forte | `argon2id` (`argon2-cffi`). Nunca guardar ou logar senha. |
| Isolamento por usuária | Toda query de dado de usuária filtra por `user_id` da sessão, **no repository**. Nunca aceitar `user_id` vindo do cliente. Cada módulo tem teste de acesso cruzado. |
| Criptografia em repouso | O disco é criptografado pelo provedor do Postgres. Texto livre (`notes`) e o campo de condições ficam criptografados na aplicação (AES-GCM, chave em env `FIELD_ENCRYPTION_KEY`). |
| Consentimento registrado e revogável | Tabela append-only `consents`, com finalidade, versão do termo e timestamp. |
| Direitos do titular | `GET /me/export` (JSON completo) e `DELETE /me` (hard delete em cascata, revoga sessões e cancela assinatura no gateway). |
| Pagamento | Só checkout hospedado. Nunca trafegar nem guardar dado de cartão. |
| Logs | Sem corpo de request ou response e sem dados de saúde. Logar só `user_id`, rota, status e duração. |
| Sem terceiros | Sem SDK de anúncio, sem pixel de marketing, sem analytics de terceiros no app logado. As métricas de produto saem da tabela própria `product_events` (seção 5.5), sem payload de saúde. A landing pública pode usar analytics sem cookies (ex.: Plausible), sem nada no app. |
| Front | Nenhum dado de saúde em `localStorage`, `sessionStorage`, IndexedDB ou URL no MVP. O service worker **não** cacheia `/api/*`. |
| Região | Preferir hospedagem no Brasil (ex.: São Paulo). |
| Aviso médico | Toda tela de previsão e o relatório mostram: "As previsões são estimativas e **não** servem como método contraceptivo nem substituem acompanhamento profissional." |

A política de privacidade e os termos de uso entram como páginas públicas com texto placeholder, para validação jurídica depois.

---

## 5. Linguagem, conteúdo e design

### 5.1 Linguagem inclusiva (regra de copy)

- Falar com **"você"**. Evitar marcar gênero: "Bem-vinde" não; prefira "Que bom ter você aqui".
- Não presumir que quem usa é mulher cis, nem que quer engravidar.
- Usar "pessoas que menstruam", "quem passa pela menopausa" e "sua etapa".
- Não usar "ciclo feminino" nem "saúde da mulher" como rótulo do app.
- Fertilidade e gravidez só aparecem quando o módulo estiver ativo.
- Evitar tom alarmista. Quando algo pedir atenção, sugerir conversar com uma profissional de saúde.
- Usar a palavra "**etapa**" para etapa da vida e "**fase**" para fase do ciclo, sem misturar as duas.
- Todos os textos de UI ficam em `web/src/shared/copy/` (um arquivo por feature, objetos TS) para a Gabi revisar sem caçar strings no código. Não é i18n, é só organização.

### 5.2 Design

- O design final, os wireframes, as personas e a jornada estão no case da Gabi e no Figma dela. O protótipo no Vercel é a **referência visual e de fluxos**: antes de implementar uma tela, consulte a tela equivalente no protótipo.
- Os tokens (cores, tipografia, raios, espaçamentos) ficam em `web/src/shared/ui/tokens.css` como CSS variables, consumidas pelo Tailwind. Enquanto a Gabi não entrega os valores oficiais, extraia do protótipo e marque `TODO(design-tokens)`.
- Acessibilidade: contraste AA, alvos de toque com pelo menos 44px, foco visível, labels em todos os inputs e escalas (dor, humor) acessíveis por teclado e leitor de tela, não só por ícone ou cor.

### 5.3 Assets do case

> **O agente não baixa imagens.** O França vai colocar os originais em `docs/refs/` com os nomes exatos abaixo. Até lá, o agente segue com placeholders e marca `TODO(asset:<nome-do-arquivo>)`. Quando o arquivo aparecer em `docs/refs/`, o agente gera a versão de produção (se houver uma) e remove o TODO.

**Como as imagens se organizam:**

- `docs/refs/`: **originais**, só referência. Nunca são importados pelo código nem entram no build.
- `web/src/assets/`: **versões de produção**, otimizadas (WebP/AVIF, tamanhos responsivos via `vite-imagetools`), geradas a partir de `docs/refs/`.
- `web/public/`: arquivos que precisam de URL fixa (OG image, ícones do PWA, favicon).
- `docs/refs/README.md`: índice com o que cada imagem mostra. O agente preenche depois de ver cada uma.

#### 5.3.1 Mapa de imagens

| # | Original em `docs/refs/` | O que é | Onde é usada | Versão de produção |
| --- | --- | --- | --- | --- |
| 1 | `ilustracao-hero.webp` | Ilustração de quatro pessoas de idades e estilos diferentes, abraçadas | **Landing:** hero (`features/landing/components/Hero`). **Onboarding:** tela de boas-vindas. **OG image** para compartilhamento. | `web/src/assets/landing/hero.{avif,webp}` (larguras 640, 1024, 1600); `web/src/assets/onboarding/boas-vindas.webp` (crop mobile); `web/public/og-image.png` (1200×630, com o nome e a frase do app) |
| 2 | `tela-01.png` | Tela final (2400×1360, provável mockup em composição) | **Landing:** seção "Conheça o app", candidata principal. Também é referência de UI. | `web/src/assets/landing/app-preview-1.{avif,webp}` (confirmar com a Gabi) |
| 3 | `tela-02.png` | Tela final (1200×1200) | Referência de UI | — |
| 4 | `tela-03.png` | Tela final (1200×1200) | Referência de UI | — |
| 5 | `tela-04.png` | Tela final (1200×1200) | Referência de UI | — |
| 6 | `tela-05.png` | Tela final (1200×1200) | Referência de UI | — |
| 7 | `tela-06.png` | Tela final (2400×1400, provável mockup em composição) | **Landing:** seção "Relatório pra consulta" ou "Para toda etapa", candidata. Também é referência de UI. | `web/src/assets/landing/app-preview-2.{avif,webp}` (confirmar com a Gabi) |
| 8 | `tela-07.png` | Tela final (1790×1630) | Referência de UI | — |
| 9 | `tela-08.png` | Tela final (1786×1316) | Referência de UI | — |
| 10 | `wireframes.webp` | Wireframes | Referência de layout e hierarquia das telas | — |
| 11 | `personas.webp` | Personas | Referência para o onboarding, os textos e os exemplos de seed | — |
| 12 | `jornada-etapas.webp` | Jornada através das etapas da vida | Referência para as regras por etapa (seção 6.6) e para a troca de etapa | — |
| 13 | `concorrentes.webp` | Análise de concorrentes | Referência (a landing compara em texto, não usa a imagem) | — |
| 14 | `processo-double-diamond.png` | Processo de design | Só documentação | — |
| 15 | `modelo-negocio.png` | Modelo de negócio e métricas | Referência para billing (seção 6.7) e para o admin (seção 1.5) | — |

**Ao receber as telas (2 a 9):**

1. Ver cada uma e registrar no `docs/refs/README.md` qual rota ou feature ela representa (ex.: `tela-03.png → routes/(app)/hoje.tsx`).
2. Adicionar no topo do componente de rota correspondente um comentário `// ref: docs/refs/tela-03.png`.

É assim que o agente sabe qual imagem consultar ao mexer em cada tela.

**Fontes originais**, caso seja preciso baixar de novo. Prefixo: `https://cdn.sanity.io/images/9cpziqmm/production/`

| # | Arquivo no CDN |
| --- | --- |
| 1 | `4512916a348a8157c01dee3d19249a9826698ada-1600x784.webp` |
| 2 | `7c7c9443ec0acce02f631a1de1666a50ec9336e9-2400x1360.png` |
| 3 | `3ad7a07edf8e186c0d1261c686a43be8c2a3d8e1-1200x1200.png` |
| 4 | `7db59952ca20fbe3bc1ba364614e7e5096fa56d4-1200x1200.png` |
| 5 | `05d95dab83f0a8122cfb1d49e4f088047d21f09d-1200x1200.png` |
| 6 | `0fa1eb3f5aa762ab6ddeae9ea15261510d4144a3-1200x1200.png` |
| 7 | `418423a129474508bb1d12de5c75f330f2476b4c-2400x1400.png` |
| 8 | `121000ba8ca68cf5a991e70e08469061de7ba5bc-1790x1630.png` |
| 9 | `c502ede177f0b86794b44ae6b399a3f8980f579c-1786x1316.png` |
| 10 | `9cc574ee0c13425eb8b0dab9d7761b34609449c5-1596x1204.webp` |
| 11 | `fab41b6cd75780ec3420ca61613a5363ea253801-1890x1204.webp` |
| 12 | `92c70771838705af715a9558e7f0c32b759290fe-1968x222.webp` |
| 13 | `efee3e3340ed3927b021c27a250954e3f8863045-1880x1652.webp` |
| 14 | `19b3a18bd33b9cb1b56ed1b17decc9fd10465253-1878x667.png` |
| 15 | `6cafb0cd52d96f497b61954909cd18d88f9a0e0e-4800x3858.png` |

#### 5.3.2 Assets que faltam (pedir à Gabi)

| Original em `docs/refs/marca/` | Onde é usada | Versão de produção | Placeholder até chegar |
| --- | --- | --- | --- |
| `logo.svg` (positivo) | Header da landing e do app, relatório PDF | `web/src/assets/brand/logo.svg`; cópia em `api/src/orbita/modules/reports/templates/logo.svg` | Texto "Órbita" na fonte do app |
| `logo-negativo.svg` | Fundos escuros (footer, splash) | `web/src/assets/brand/logo-negativo.svg` | Idem |
| `simbolo.svg` | Favicon e ícones | `web/public/favicon.svg`, `web/public/pwa-192.png`, `pwa-512.png`, `pwa-maskable-512.png`, `apple-touch-icon.png` (180) | Círculo com a cor primária |
| `tokens.json` (ou export do Figma) | `web/src/shared/ui/tokens.css` | — | Valores extraídos do protótipo, com `TODO(design-tokens)` |
| Ilustrações extras (SVG), se existirem | Estados vazios (sem registros, sem relatórios), etapas no onboarding | `web/src/assets/illustrations/` | Sem ilustração, só texto |

**Regras:**

- Todo `<img>` tem `alt` descritivo em PT-BR, e as imagens decorativas usam `alt=""`.
- Imagens da landing usam `loading="lazy"`, menos o hero.
- Nenhum original acima de 1 MB dentro de `web/`.

---

## 6. Arquitetura

### 6.1 Visão geral

```
┌───────────────────────────┐        ┌──────────────────────────────┐
│ web (Vite + React, PWA)   │ HTTPS  │ api (FastAPI, monólito       │
│ SPA + rotas públicas      │──────▶ │ modular)                     │
│ pré-renderizadas          │ cookie │                              │
└───────────────────────────┘        └──────────────┬───────────────┘
                                                    │
                          ┌─────────────────────────┼──────────────────┐
                          ▼                         ▼                  ▼
                     PostgreSQL          Gateway de pagamento     E-mail (futuro)
                                         (checkout, assinatura,
                                          webhook)
```

**Decidido:**

- Monorepo com `web/` e `api/`.
- Backend em FastAPI (Python 3.12+), com o OpenAPI alimentando os tipos do front.
- Frontend em Vite + React + TS + TanStack Router/Query, PWA via `vite-plugin-pwa`.
- Landing, privacidade, termos e planos no mesmo projeto Vite, como rotas públicas pré-renderizadas.
- Toda lógica de domínio no backend, em funções puras. O front só exibe.

### 6.2 Estrutura do repositório

```
orbita/
├── AGENTS.md                 # regras curtas para agentes (gerar a partir da seção 10)
├── README.md                 # setup local
├── docs/refs/                # imagens originais de referência (não vão para o build; ver seção 5.3)
├── docker-compose.yml        # postgres local
├── Makefile                  # dev, check, gen-api, migrate, new-module, new-feature
├── .github/workflows/ci.yml
├── api/
└── web/
```

### 6.3 Backend — monólito modular com camadas leves

**Por que esta arquitetura:**

- **MVC puro** mistura regra com HTTP e ORM e escala mal.
- **Clean Architecture ou Hexagonal completa** gera muitas camadas e arquivos para um time de uma pessoa com agentes, o que custa tempo e tokens sem ganho real.
- **Escolha:** monólito modular por domínio (vertical slices), com `router → service → repository` e `domain.py` puro. Ports e adapters **só** em dependências externas trocáveis: pagamento, PDF e e-mail.
- Cada módulo pode virar um serviço separado no futuro, e o agente lê só a pasta do módulo para trabalhar nele.

**Stack:**

| Item | Escolha |
| --- | --- |
| Gerenciador | `uv` |
| Web | FastAPI + Pydantic v2 |
| ORM e migrações | SQLAlchemy 2.x async (`asyncpg`) + Alembic |
| Senha e cripto | `argon2-cffi`, `cryptography` |
| PDF | Jinja2 + WeasyPrint |
| Lint e tipos | `ruff` + `mypy` strict |
| Testes | `pytest`, `pytest-asyncio`, `httpx`, com Postgres real no CI |

**Pastas:**

```
api/src/orbita/
├── main.py
├── core/            # config, db, security (sessão/current_user), crypto, errors, deps
├── modules/
│   ├── auth/        # cadastro, login, logout, sessões
│   ├── profile/     # nome preferido, etapa da vida (+ histórico), contracepção,
│   │                # condições, módulos ativos (fertilidade...)
│   ├── consent/     # finalidades, versões do termo, histórico
│   ├── tracking/    # períodos, registros diários, catálogo de sintomas, dor
│   ├── cycles/      # domínio: fases, previsões e regras por etapa (lê de tracking)
│   ├── insights/    # estatísticas de sintomas, dor e ciclos
│   ├── billing/     # planos, assinatura, compra avulsa, entitlements, webhooks
│   ├── reports/     # relatório básico e completo, PDF
│   ├── privacy/     # export e delete da conta
│   ├── analytics/   # product_events próprios (sem dados de saúde)
│   └── admin/       # métricas agregadas e export de pesquisa
└── shared/          # utilitários sem regra de negócio
```

**Anatomia de um módulo** (só crie os arquivos necessários):

```
modules/<nome>/
├── router.py        # HTTP fino: valida, chama o service, devolve o schema
├── schemas.py       # Pydantic in/out (contrato da API)
├── service.py       # casos de uso. É a ÚNICA API pública do módulo para outros módulos.
├── repository.py    # SQLAlchemy. Sempre recebe user_id e filtra.
├── models.py        # tabelas
├── domain.py        # regras puras (sem IO)
├── ports.py / adapters/   # só se houver dependência externa
└── tests/
```

**Regras de dependência:**

1. `router → service → (repository | domain | ports)`. O router nunca acessa repository ou ORM.
2. `domain.py` não importa FastAPI, SQLAlchemy nem faz IO.
3. Entre módulos, importar **só** de `<outro>/service.py`. Nunca de `repository` ou `models` de outro módulo.
4. Services lançam exceções de domínio (`core/errors.py`), e o handler global converte para HTTP.
5. Configuração só via `core/config.py`.

### 6.4 Modelo de dados

> Os campos de registro vão evoluir com a pesquisa. Sintomas e locais de dor ficam em **catálogo** (seed), não em colunas, para não exigir migração a cada novo item. Toda tabela de dado de usuária tem `created_at`, `updated_at`, `deleted_at` e FK com `ON DELETE CASCADE` a partir de `users`.

| Tabela | Campos principais |
| --- | --- |
| `users` | `id (uuid v7)`, `email (unique, citext)`, `password_hash`, `role (user/admin)`, `display_name`, `birth_year (nullable)`, `timezone (default America/Sao_Paulo)`, `last_active_at` |
| `sessions` | `id (hash do token)`, `user_id`, `expires_at`, `user_agent` |
| `consents` | `user_id`, `purpose (personal_use/research)`, `granted`, `terms_version`, `created_at`. Append-only. |
| `profiles` | `user_id (pk)`, `life_stage`, `contraception`, `conditions_encrypted (lista: endometriose, sop, adenomiose, mioma, outra…)`, `fertility_enabled (default false)`, `pregnancy_enabled (default false, sem UI no MVP)` |
| `life_stage_history` | `user_id`, `life_stage`, `started_at`, `ended_at (nullable)` |
| `periods` | `id`, `user_id`, `start_date`, `end_date (nullable)` |
| `daily_logs` | `id`, `user_id`, `date (unique por user)`, `bleeding (none/spotting/light/medium/heavy)`, `pain_level (0–10, nullable)`, `mood`, `energy (1–5)`, `libido (1–5)`, `sleep_hours`, `sleep_quality (1–5)`, `notes_encrypted` |
| `symptoms` | `id`, `slug`, `label_pt`, `category`, `life_stages[]` (etapas onde aparece), `active`. Seed. |
| `daily_log_symptoms` | `daily_log_id`, `symptom_id`, `intensity (1–3)` |
| `pain_locations` | `id`, `slug`, `label_pt` (pelve, lombar, cabeça, mamas, pernas, durante relação, ao evacuar, ao urinar…). Seed. |
| `daily_log_pain_locations` | `daily_log_id`, `pain_location_id` |
| `daily_log_medications` | `daily_log_id`, `name`, `note`. Texto curto, sem catálogo no MVP. |
| `plans` | `id`, `code (plus_monthly)`, `price_cents`, `active`. Seed via env. |
| `subscriptions` | `id`, `user_id`, `plan_id`, `provider`, `provider_ref (unique)`, `status (active/past_due/canceled)`, `current_period_end` |
| `reports` | `id`, `user_id`, `kind (basic/full)`, `period_start`, `period_end`, `access (free/subscription/one_off)`, `status (pending_payment/ready)` |
| `payments` | `id`, `user_id`, `report_id (nullable)`, `subscription_id (nullable)`, `provider`, `provider_ref (unique)`, `status`, `amount_cents` |
| `product_events` | `id`, `user_id`, `name`, `created_at`. Só o **nome** do evento (ex.: `report_generated`, `life_stage_changed`, `fertility_toggled`, `subscription_started`), **sem payload de saúde**. |
| `audit_log` | `actor_id`, `action`, `target`, `created_at`. Exports, deletes e acessos admin. |

**Etapas da vida (`life_stage`, enum):**

| Código | Etapa |
| --- | --- |
| `first_cycles` | primeiros ciclos (até ~2 anos da primeira menstruação) |
| `cycling` | ciclos regulares ou irregulares, sem método hormonal |
| `hormonal_contraception` | pílula, anel, adesivo, injeção, implante, DIU hormonal |
| `perimenopause` | perimenopausa |
| `menopause` | pós-menopausa (12+ meses sem menstruar) |
| `other` | outra situação, por exemplo uso de hormônios em transição de gênero ou amenorreia |

A lista final será validada com a Gabi. `contraception` é um campo separado (none, pill, ring, patch, injection, implant, iud_hormonal, iud_copper, condom, other), porque o DIU de cobre não muda a etapa.

### 6.5 Convenções da API

- Prefixo `/api/v1`. Recursos da usuária sob `/me/...`:
  - `/me`, `/me/profile`, `/me/life-stage`
  - `/me/daily-logs/{date}`, `/me/periods`
  - `/me/today`, `/me/calendar?month=`, `/me/insights`
  - `/me/reports`, `/me/subscription`, `/me/entitlements`
  - `/me/consents`, `/me/export`
- Catálogos públicos: `/catalog/symptoms?life_stage=`, `/catalog/pain-locations`, `/plans`.
- Admin sob `/admin/...` (`role=admin`), com cada acesso registrado em `audit_log`.
- **Sessão em cookie** `httpOnly`, `Secure`, `SameSite=Lax`. Hash do token no banco. Sem JWT no navegador. Para CSRF, exigir header `X-Requested-With` nas mutações.
- CORS só para a origem do web. Rate limit em login, cadastro e webhooks.
- Datas: `date` para dias e ISO 8601 com timezone para timestamps. Formato de erro: `{ "error": { "code": "snake_case", "message": "PT-BR" } }`.
- Todo endpoint tem `response_model` e `operation_id` legível, porque os nomes dos hooks no front dependem disso.

### 6.6 Regras de domínio por etapa (`cycles/domain.py`)

**Constantes nomeadas no topo do arquivo.** Os testes de tabela ficam em `api/tests/fixtures/domain/*.json`.

**Cálculos base, quando há ciclos:**

- **Duração do ciclo:** média dos últimos até 6 ciclos completos. Com menos de 2 ciclos, usar 28 dias e `confidence: "low"`.
- **Duração da menstruação:** média dos registros. O padrão é 5 dias.
- **Próxima menstruação:** último início + duração média do ciclo.
- **Regularidade:** desvio padrão das durações. Até 3 dias = regular. Ciclos fora de 21–45 dias geram um flag de insight.
- **Fases do ciclo:** menstrual, folicular, ovulatória (ovulação estimada ± 1 dia) e lútea.
- **Ovulação e janela fértil:** ovulação = próxima menstruação − 14 dias. Janela fértil = ovulação − 5 até ovulação + 1. **Só são retornadas se `fertility_enabled`.** Sem o módulo, a API não envia esses campos; não basta esconder no front.

**O que `/me/today` e `/me/calendar` retornam por etapa:**

| Etapa | Previsão de menstruação | Fases do ciclo | Foco da tela "Hoje" |
| --- | --- | --- | --- |
| `first_cycles` | sim, sempre com `confidence: "low"` e texto explicando que irregularidade é esperada | sim | registro, aprendizado sobre o corpo |
| `cycling` | sim | sim | fase atual, próxima menstruação, registro |
| `hormonal_contraception` | só para pílula, anel ou adesivo com pausa (sangramento de privação). Para DIU hormonal, implante e injeção: não. | não | registro de sangramento inesperado, dor e humor |
| `perimenopause` | sim, com `confidence: "low"`, mais a variabilidade dos ciclos | sim, se houver ciclos recentes | sintomas (fogachos, sono, humor), variação de ciclos |
| `menopause` | não | não | sintomas, meses desde a última menstruação. Qualquer sangramento registrado gera aviso gentil para procurar avaliação profissional. |
| `other` | só se a pessoa ativar nas configurações | idem | registro livre |

**Ao trocar de etapa:**

1. Fechar o registro atual em `life_stage_history` e abrir um novo.
2. Gravar o evento `life_stage_changed`.
3. Nunca apagar o histórico de registros.

### 6.7 Billing: assinatura, avulso e entitlements

- O port `PaymentGateway` expõe `create_subscription_checkout`, `create_one_off_checkout`, `cancel_subscription` e `parse_webhook`. Há um adapter `fake` (dev e testes) e o adapter real (ver perguntas em aberto).
- **Entitlements** são calculados em `billing/service.py → get_entitlements(user_id)`. É a **única** fonte para decidir acesso, e o front consome `/me/entitlements`.

```
{ "plan": "free" | "plus",
  "full_reports": "unlimited" | ["report_id", ...],
  "advanced_insights": bool }
```

- A liberação acontece **só por webhook** (validado e idempotente por `provider_ref`) ou por consulta ao gateway. Nunca pelo redirect de sucesso.
- Assinatura `past_due`: manter acesso até `current_period_end` e então cair para free.
- O relatório avulso fica vinculado a um período específico e não expira.
- Preços via env: `PLUS_MONTHLY_PRICE_CENTS`, `FULL_REPORT_PRICE_CENTS`.

### 6.8 Relatório pra consulta

- **Básico (gratuito):** período, datas das menstruações, duração média do ciclo e top 3 sintomas.
- **Completo (pago):**
  - Tudo do básico.
  - Curva de dor (intensidade × dia), locais de dor mais frequentes e relação dor × fase do ciclo.
  - Frequência e intensidade de cada sintoma, medicações registradas.
  - Etapa e contracepção no período.
  - Notas, **apenas se a pessoa marcar para incluir**.
  - Espaço "perguntas para levar à consulta", preenchido pela usuária.
- Formato: tela responsiva + PDF (WeasyPrint), linguagem clara para profissional de saúde, com o aviso médico. Gerado sob demanda e não armazenado.
- O conteúdo final ainda está em validação com a Gabi. Implementar com template, para mudar sem mexer na lógica.

### 6.9 Admin e pesquisa

- **Métricas** da seção 1.5, calculadas a partir de `users.last_active_at`, `life_stage_history`, `profiles`, `reports`, `subscriptions` e `product_events`. Mais distribuição por etapa e por contracepção. Suprimir grupos com menos de 5 pessoas.
- **Export de pesquisa (CSV):**
  - Só pessoas com consentimento `research` vigente.
  - ID pseudônimo `HMAC(user_id, RESEARCH_SALT)` e faixa etária no lugar do ano.
  - Sem e-mail, sem nome e sem notas.
  - Condições só se incluídas no termo de consentimento de pesquisa (`TODO(open-question)`).

### 6.10 Frontend — feature-based (Feature-Sliced leve)

**Stack:**

| Item | Escolha |
| --- | --- |
| Gerenciador | `pnpm` |
| Build | Vite + React + TypeScript strict |
| Rotas | TanStack Router (file-based, tipado) |
| Server state | TanStack Query |
| Client da API | **Orval**, gerando tipos e hooks a partir do OpenAPI. Não editar `generated/`. |
| Formulários | React Hook Form + Zod |
| UI | Tailwind + shadcn/ui com os tokens da seção 5.2 |
| Estado global | Evitar. Zustand pequeno só para estado de UI, se precisar. |
| PWA | `vite-plugin-pwa`. Cacheia só o shell. `NetworkOnly` em `/api/*`. |
| Pré-render | Rotas públicas pré-renderizadas no build |
| Testes | Vitest + Testing Library |
| Lint | ESLint + `eslint-plugin-boundaries` + Prettier |

**Pastas:**

```
web/src/
├── routes/                       # só rotas e layouts, finos
│   ├── (public)/                 # pré-renderizadas: index, planos, privacidade, termos
│   ├── (auth)/                   # login, cadastro
│   ├── (onboarding)/             # consentimento → etapa → contracepção → condições → fertilidade
│   ├── (app)/                    # guard: sessão + consentimento + onboarding completo
│   │   ├── hoje.tsx
│   │   ├── calendario.tsx
│   │   ├── registro.$date.tsx
│   │   ├── insights.tsx
│   │   ├── relatorios.tsx
│   │   ├── relatorios.$id.tsx
│   │   ├── plano.tsx             # assinatura / upgrade
│   │   └── conta.tsx             # perfil, etapa, módulos, privacidade
│   └── (admin)/admin.tsx
├── features/
│   ├── auth/  onboarding/  consent/  profile/   # profile = etapa, contracepção, módulos
│   ├── daily-log/            # ★ FEATURE-MODELO: implementar primeiro, com capricho
│   ├── today/  calendar/  insights/
│   ├── reports/  billing/  privacy/  admin/  landing/
├── shared/
│   ├── ui/                   # design system + tokens.css
│   ├── copy/                 # textos de UI por feature (revisáveis pela Gabi)
│   ├── api/generated/        # Orval
│   ├── api/fetcher.ts        # credentials: 'include', header CSRF, erro padrão
│   └── lib/                  # datas (date-fns pt-BR), formatação
└── assets/                   # imagens de produção otimizadas
```

**Anatomia de uma feature:** `components/`, `hooks.ts`, `schemas.ts`, `index.ts` (API pública) e testes ao lado.

**Regras:**

1. `routes → features → shared`. Uma feature não importa outra; a composição é feita na rota.
2. Fora da feature, importar só do `index.ts` dela (`eslint-plugin-boundaries`).
3. Sem cálculo de domínio no front.
4. Componentes de paywall consultam `/me/entitlements`, nunca o plano "na mão".
5. Os guards ficam no `beforeLoad` de cada grupo de rota, a partir de `GET /me` (cacheado).

---

## 7. Infra, ambientes e CI

| Item | Escolha |
| --- | --- |
| Web | Vercel (já usado pela Gabi) ou Cloudflare Pages, estático |
| API | Railway, Render ou Fly (região Brasil se disponível), via Dockerfile |
| Banco | Postgres gerenciado com backup automático e acesso restrito |
| Ambientes | `local` e `production` (`staging` opcional) |
| Segredos | Só em env do provedor. Manter `.env.example` atualizado. |
| CI por PR | `ruff`, `mypy`, `pytest` (Postgres de serviço), `eslint`, `tsc --noEmit`, `vitest` e checagem de client gerado em dia (`make gen-api` sem diff) |

Custos de infra e taxas do gateway são custos recorrentes do negócio, não do desenvolvimento.

---

## 8. Plano de execução (ordem para o agente)

Cada passo termina com `make check` verde e um PR pequeno.

### Fase 1 — Fundação

1. Monorepo, docker-compose, Makefile, CI, `AGENTS.md`, `.env.example` e `docs/refs/README.md` com o mapa da seção 5.3 (as imagens chegam depois; usar placeholders).
2. API: `core/`, Alembic e healthcheck.
3. Módulo `auth` (cadastro, login, logout, `GET /me`, sessões, rate limit).
4. Módulos `consent` e `profile` (etapa + histórico, contracepção, condições, módulos).
5. Web: Vite, Tailwind, shadcn, tokens (extraídos do protótipo), TanStack Router e Query, Orval, fetcher, PWA (só o shell) e `shared/copy/`.
6. Web: features `auth`, `consent`, `onboarding` e `profile`, mais os guards.
7. Rotas públicas (landing com dados da pesquisa e a ilustração, planos, privacidade, termos) com pré-render.
8. Geradores `make new-module` e `make new-feature`.

### Fase 2 — Registro, ciclo e previsões

9. Módulo `tracking`: períodos, registros diários, catálogos com seed (sintomas por etapa, locais de dor) e criptografia de notas.
10. `cycles/domain.py` com as regras da seção 6.6 e testes de tabela com fixtures JSON.
11. Web: **`daily-log` como feature-modelo**, depois `today` e `calendar`, adaptados à etapa.

### Fase 3 — Insights, relatório e billing

12. `insights` (API + feature), incluindo `advanced_insights` atrás de entitlement.
13. `billing`: port + adapter `fake`, plans, subscriptions, avulso, entitlements e webhooks. Depois o adapter real.
14. `reports`: básico e completo, template e PDF, mais o fluxo de upgrade e compra avulsa no front.

### Fase 4 — Privacidade, admin e polimento

15. `privacy`: export JSON e delete em cascata, cancelando a assinatura.
16. `analytics` (`product_events`) e `admin` (métricas da seção 1.5 + export de pesquisa).
17. Revisão final: checklist LGPD (seção 4), linguagem inclusiva (seção 5.1) e acessibilidade (seção 5.2).

**Definition of Done de qualquer tarefa:**

- Testes passando, incluindo acesso cruzado em endpoints de usuária.
- Tipos estritos.
- Client regenerado se o contrato mudou.
- Textos em `shared/copy/`.
- Nenhum dado de saúde em log, evento ou storage do navegador.
- Fertilidade invisível com o módulo desligado.

---

## 9. Testes que não podem faltar

- **Domínio:** tabela de casos por etapa:
  - sem histórico, 1 ciclo, período aberto, ciclos irregulares
  - perimenopausa com ciclos longos
  - menopausa com sangramento
  - DIU hormonal sem previsões
  - fertilidade desligada sem campos de ovulação na resposta
- **Segurança:** a usuária A não lê nem altera nada da usuária B, em cada módulo.
- **Billing:** webhook duplicado (idempotência), assinatura `past_due` → free após o fim do período, avulso libera só o relatório comprado.
- **Privacidade:** `DELETE /me` remove todas as tabelas da usuária; o export contém todas.

---

## 10. Diretrizes para agentes (base do `AGENTS.md`)

Mantenha o `AGENTS.md` com **menos de 100 linhas**. Conteúdo:

- **Comandos:** `make dev`, `make check`, `make gen-api`, `make migrate`, `make new-module name=x`, `make new-feature name=x`.
- **Mapa de pastas:** as seções 6.3 e 6.10, resumidas.
- **Regras de import:** backend (seção 6.3) e frontend (seção 6.10).
- **Padrões de referência:**
  - Backend: siga `api/src/orbita/modules/tracking/` e `cycles/domain.py`.
  - Front: siga `web/src/features/daily-log/`.
  - Copie o padrão, não invente.
- **Telas:** antes de implementar uma tela, consulte o protótipo e a ref indicada no comentário `// ref:` da rota (índice em `docs/refs/README.md`). Nunca importe nada de `docs/refs/` no código.
- **Checklist LGPD** (seção 4) e **linguagem** (seção 5.1) em bullets.
- **Proibições:**
  - Editar `generated/`.
  - Lógica de domínio no front.
  - Importar `repository` ou `models` de outro módulo.
  - Dado de saúde no navegador, em log ou em evento.
  - Analytics ou SDK de terceiros no app.
  - Mostrar fertilidade com o módulo desligado.
  - Abstração genérica sem dois usos reais.
- **Estilo:** arquivos de até ~200 linhas, nomes previsíveis, código direto, comentários só para o "porquê".

---

## 11. Próximos passos de produto (fora do código, para contexto)

- Nova rodada de pesquisa com pessoas trans, não-binárias e com 40 anos ou mais.
- Teste de usabilidade do app.
- Teste de preço Van Westendorp, que define os valores de `PLUS_MONTHLY_PRICE_CENTS` e `FULL_REPORT_PRICE_CENTS`.

---

## 12. Perguntas em aberto (não decidir: usar placeholder + `TODO(open-question)`)

- **Gateway:** Mercado Pago, Asaas, Stripe ou Pagar.me? Ele precisa suportar assinatura recorrente + avulso. Começar pelo adapter `fake`.
- **Preços** do Plus e do relatório avulso (depende do Van Westendorp).
- **O que exatamente diferencia free × Plus** além do relatório completo (insights avançados? histórico ilimitado?).
- **Lista final de etapas, sintomas por etapa e locais de dor.** O seed inicial é uma proposta.
- **Conteúdo final dos relatórios** básico e completo.
- **Pesquisa:** o export pode incluir condições (endometriose, SOP) e contracepção? Depende do texto do termo de consentimento.
- **Assets de marca** (logo SVG, ícones do PWA, tokens oficiais).
- **Login social ou magic link:** fora do MVP inicial; a sessão precisa permitir adicionar depois.
- **Volume esperado de usuárias** e prazo.
- **Texto final da política de privacidade e dos termos** (validação jurídica).
