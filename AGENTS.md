# AGENTS.md — Órbita

Referência completa: `docs/Orbita_Arquitetura_MVP.md`. Este arquivo é o resumo operacional.

## Comandos

`make dev` · `make check` · `make gen-api` · `make migrate` · `make seed` ·
`make new-module name=x` · `make new-feature name=x`

Toda tarefa termina com `make check` verde e um commit semântico de uma linha:
`<tipo>(contexto): <mensagem>`.

## Mapa de pastas

**Backend** (`api/src/orbita/`): `core/` (config, db, security, crypto, errors, deps) e
`modules/<nome>/` com `router.py`, `schemas.py`, `service.py`, `repository.py`,
`models.py`, `domain.py`, `ports.py`/`adapters/` e `tests/`.
Módulos: auth, profile, consent, tracking, cycles, insights, billing, reports,
privacy, analytics, admin.

**Frontend** (`web/src/`): `routes/` (finas) → `features/<nome>/` → `shared/`
(`ui/`, `copy/`, `api/generated/`, `api/fetcher.ts`, `lib/`).

## Regras de import

Backend:
1. `router → service → (repository | domain | ports)`. Router nunca toca repository nem ORM.
2. `domain.py` não importa FastAPI nem SQLAlchemy e não faz IO.
3. Entre módulos, importar só de `<outro>/service.py`.
4. Services lançam erros de `core/errors.py`; o handler global converte para HTTP.
5. Configuração só por `core/config.py`.

Frontend:
1. `routes → features → shared`. Uma feature não importa outra; a rota compõe.
2. Fora da feature, importar só do `index.ts` dela.
3. Sem cálculo de domínio no front.
4. Paywall consulta `/me/entitlements`, nunca o plano "na mão".
5. Guards no `beforeLoad` do grupo de rota, a partir de `GET /me`.

## Padrões de referência

- Backend: siga `api/src/orbita/modules/tracking/` e `modules/cycles/domain.py`.
- Front: siga `web/src/features/daily-log/`.
- Copie o padrão, não invente.

## Telas

Antes de implementar uma tela, consulte o protótipo
(https://orbita-saude-menstrual-hormonal.vercel.app) e a ref do comentário
`// ref:` no topo da rota (índice em `docs/refs/README.md`).
Nunca importe nada de `docs/refs/` no código.

## Checklist LGPD (obrigatório em todo PR)

- Toda query de dado de usuária filtra por `user_id` da sessão, **no repository**.
  Nunca aceitar `user_id` do cliente. Cada módulo tem teste de acesso cruzado.
- Senha com `argon2id`. Nunca guardar nem logar senha.
- Texto livre (`notes`) e condições criptografados na aplicação (AES-GCM, `FIELD_ENCRYPTION_KEY`).
- Consentimento em tabela append-only, com finalidade, versão do termo e timestamp.
- Logs sem corpo de request/response e sem dado de saúde: só `user_id`, rota, status, duração.
- Pagamento só com checkout hospedado; nunca trafegar dado de cartão.
- Nenhum dado de saúde em `localStorage`, `sessionStorage`, IndexedDB ou URL.
  O service worker não cacheia `/api/*`.
- Toda tela de previsão e o relatório mostram o aviso médico.

## Linguagem

- Falar com "você", sem marcar gênero. Não presumir mulher cis nem desejo de engravidar.
- "pessoas que menstruam", "quem passa pela menopausa", "sua etapa".
- Nunca "ciclo feminino" nem "saúde da mulher".
- **etapa** = etapa da vida; **fase** = fase do ciclo. Não misturar.
- Fertilidade e gravidez só aparecem com o módulo ativo.
- Sem tom alarmista; sugerir conversar com profissional de saúde.
- Todo texto de UI em `web/src/shared/copy/`.

## Proibições

- Editar `web/src/shared/api/generated/`.
- Lógica de domínio no front.
- Importar `repository` ou `models` de outro módulo.
- Dado de saúde no navegador, em log ou em evento de produto.
- Analytics ou SDK de terceiros no app logado.
- Mostrar fertilidade com o módulo desligado.
- Abstração genérica sem dois usos reais.

## Estilo

Arquivos de até ~200 linhas, nomes previsíveis, código direto.
Comentários só para o "porquê". Perguntas em aberto viram `TODO(open-question)`.
