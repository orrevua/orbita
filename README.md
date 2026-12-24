# Órbita

App de saúde hormonal para todas as etapas da vida, da primeira menstruação ao
pós-menopausa. Monorepo com `api/` (FastAPI) e `web/` (Vite + React).

A referência de produto e arquitetura é `docs/Orbita_Arquitetura_MVP.md`.
As regras curtas para agentes estão em `AGENTS.md`.

## Pré-requisitos

- Python 3.12+ e [`uv`](https://docs.astral.sh/uv/)
- Node 20+ e `pnpm`
- Docker (para o Postgres local) ou um Postgres 16 acessível

## Setup

```bash
cp .env.example .env          # ajuste se precisar
make db-up                    # sobe o Postgres local (docker compose)
make install                  # dependências da api e do web
make migrate                  # aplica as migrações
make seed                     # catálogos (sintomas, locais de dor) e planos
make dev                      # api em :8000 e web em :5173
```

### Sem `make` (Windows, ou macOS sem as command line tools)

`make` não vem instalado nesses sistemas. No Windows, o caminho mais tranquilo é
rodar tudo dentro do WSL (`wsl --install`), porque o `make dev` usa recursos de
bash de verdade. Sem isso, os comandos crus equivalentes:

```bash
python -c "import base64,os;print(base64.b64encode(os.urandom(32)).decode())"  # secret
docker compose up -d db                                                        # db-up
cd api && uv sync --all-extras && cd ../web && pnpm install && cd ..           # install
cd api && uv run alembic upgrade head && uv run python -m orbita.seed && cd .. # migrate + seed
```

Para subir, dois terminais:

```bash
cd api && uv run uvicorn orbita.main:app --reload --port 8000
cd web && pnpm dev
```

`pnpm` vem com o Node 20+: `corepack enable && corepack prepare pnpm@latest --activate`.

### PDF do relatório

O PDF é gerado com WeasyPrint, que carrega as libs de render do Pango/Cairo
(`libgobject-2.0-0` e companhia). Sem elas **só essa rota** responde 503
`pdf_indisponivel`; o resto do app continua de pé.

- **Linux:** `sudo apt install libpango-1.0-0 libpangoft2-1.0-0`
- **macOS:** `brew install pango`
- **Windows:** o Python puro não basta — as libs não existem no sistema. O jeito
  mais simples é rodar a API em container, que já traz tudo:

  ```bash
  docker compose up --build api     # ou: make dev-api-docker
  ```

  A API sobe em `localhost:8000` como antes e o `pnpm dev` continua no host.
  Quem preferir instalar nativo precisa do GTK, pelo MSYS2 — o passo a passo
  oficial está em
  <https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows>.

### Testar o Plus sem pagar

Em desenvolvimento o `PAYMENT_PROVIDER=fake` manda o botão **Assinar o Plus**
para um atalho da própria API, em vez de um gateway. Clicar nele libera o
acesso na hora e volta para `/plano` — dá para gerar relatório completo e ver
os insights avançados sem cartão nenhum.

O atalho assina um webhook e entra pelo mesmo `handle_webhook` da produção, de
modo que o que você testa é o caminho real de liberação. Ele só existe com
`ORBITA_ENV` em `local` ou `test` **e** `PAYMENT_PROVIDER=fake`: fora disso a
rota não chega a ser registrada.

Para voltar a ser grátis, é só cancelar a assinatura em **Você → Plano**.

## Deploy

Vercel (front) + Render (API) + Supabase (banco): ver `docs/deploy.md`.

## Comandos

| Comando | O que faz |
| --- | --- |
| `make dev` | sobe api e web juntos |
| `make check` | ruff + mypy + pytest + eslint + tsc + vitest + client gerado em dia |
| `make gen-api` | regenera o client do front a partir do OpenAPI |
| `make migrate` | aplica migrações (`make migration m="msg"` cria uma) |
| `make seed` | popula catálogos e planos |
| `make new-module name=x` | cria um módulo no backend a partir do padrão |
| `make new-feature name=x` | cria uma feature no front a partir do padrão |

## Estrutura

```
api/src/orbita/     monólito modular: core/ + modules/<nome>/{router,service,repository,domain}
web/src/            routes/ -> features/ -> shared/
docs/refs/          imagens originais de referência (nunca importadas pelo código)
```
