# Deploy — Vercel (front) + Render (API) + Supabase (banco)

> **O Supabase não roda a API.** Ele entrega Postgres gerenciado (e auth, storage,
> edge functions em Deno). Este backend é FastAPI com WeasyPrint, que precisa de
> libs de sistema: vai num host de container. `api/Dockerfile` e `api/fly.toml`
> estão prontos; Railway, Render ou Cloud Run usam a mesma imagem.

## 1. Banco (Supabase)

1. Crie o projeto e guarde a senha do Postgres.
2. Connection string: **use o Session pooler (porta 5432)**, não o Transaction
   pooler (6543). O pooler de transação quebra os prepared statements do
   `asyncpg`; a conexão direta costuma ser só IPv6, que nem todo host alcança.
   O formato fica assim, com `+asyncpg` no esquema:

   ```
   postgresql+asyncpg://postgres.<ref>:<senha>@aws-0-<regiao>.pooler.supabase.com:5432/postgres
   ```

3. A migração `0001` roda `CREATE EXTENSION IF NOT EXISTS citext`. Se o papel não
   tiver permissão, rode antes pelo SQL Editor do painel.

## 2. API (Render)

O Supabase não roda este processo; o Render pega o `api/Dockerfile` direto do
GitHub, sem instalar nada na sua máquina.

1. **New > Web Service** e conecte o repositório.
2. **Root Directory:** `api` — é assim que ele acha o `Dockerfile`.
3. **Runtime:** Docker. **Health check path:** `/health`.
4. Variáveis de ambiente (aba *Environment*):

   | Variável | Valor |
   | --- | --- |
   | `ORBITA_ENV` | `production` |
   | `DATABASE_URL` | a string do Supabase, com `+asyncpg` |
   | `FIELD_ENCRYPTION_KEY` | gerada com `make secret` |
   | `RESEARCH_SALT` | qualquer string aleatória longa |
   | `SESSION_COOKIE_SAMESITE` | `none` sem domínio próprio, `lax` com |
   | `CORS_ORIGINS` | a URL do front na Vercel |
   | `PUBLIC_API_URL` | a URL deste serviço no Render |
   | `CHECKOUT_RETURN_URL` | `<url do front>/plano` |
   | `PAYMENT_PROVIDER` | `fake` até ter as credenciais do Mercado Pago |

   As três últimas dependem da URL da Vercel, que só existe depois do passo 3:
   suba a API primeiro, faça a Vercel, e volte para preencher.

5. **Migrações e seed.** O plano gratuito do Render não dá shell, então rode da
   sua máquina, apontando para o Supabase (a imagem já está construída):

   ```bash
   docker compose run --rm --no-deps -e DATABASE_URL='<string do supabase>' \
     api uv run alembic upgrade head
   docker compose run --rm --no-deps -e DATABASE_URL='<string do supabase>' \
     api uv run python -m orbita.seed
   ```

> **A `FIELD_ENCRYPTION_KEY` cifra notas e condições de saúde.** Perder ou trocar
> essa chave torna esses dados ilegíveis para sempre. Guarde fora do painel.

> O plano gratuito hiberna sem uso: a primeira requisição depois disso leva uns
> 30 segundos. Para Fly.io (sem hibernar, região de São Paulo) o `api/fly.toml`
> está pronto: `fly launch --no-deploy`, `fly secrets set ...` com as mesmas
> variáveis, `fly deploy`.

## 3. Front (Vercel)

- **Root directory:** `web` (o `vercel.json` já está lá).
- **Variável de build:** `VITE_API_URL` com a URL da API (Render ou domínio
  próprio). É lida no build, então mudar exige novo deploy.
- Depois do primeiro deploy, volte no Render e preencha `CORS_ORIGINS`,
  `PUBLIC_API_URL` e `CHECKOUT_RETURN_URL` com a URL que a Vercel deu.

## 4. Domínio: o detalhe que quebra o login

O cookie de sessão é `httpOnly` + `SameSite=Lax` por padrão. Com o front em
`orbita.vercel.app` e a API em `orbita.onrender.com` os dois são **sites
diferentes**, o navegador não manda o cookie, e tudo depois do login responde
401.

Use subdomínios do mesmo domínio: `app.seudominio.com.br` e
`api.seudominio.com.br`. Aí é same-site e o `Lax` funciona.

Sem domínio próprio, use `SESSION_COOKIE_SAMESITE=none` na API. O cookie passa a
sair com `SameSite=None; Secure` e funciona entre domínios diferentes
(`*.vercel.app` + o host da API). Em troca, a proteção de CSRF passa a depender
só do header `X-Requested-With` que a API exige em toda mutação. Funciona, mas
com domínio próprio e `lax` a defesa é melhor — trate como etapa de teste.

## 5. Mercado Pago

No painel, em **Suas integrações > a aplicação > Webhooks**:

- URL: `https://api.seudominio.com.br/api/v1/billing/webhook`
- Eventos: **Pagamentos** e **Planos e assinaturas**.
- Copie a **chave secreta** para `PAYMENT_WEBHOOK_SECRET`.

O que o adapter faz (`modules/billing/adapters/mercadopago.py`):

| Fluxo | API do MP | Idempotência |
| --- | --- | --- |
| Relatório avulso | `/checkout/preferences` | `mp_payment_<id>` |
| Assinatura | `/preapproval` | `mp_preapproval_<id>` |
| Cancelamento | `PUT /preapproval/<id>` | — |

O aviso do MP traz só um id. O adapter consulta a API com o access token e só
libera acesso pelo que ela responde — nunca pelo corpo do webhook nem pelo
redirect de sucesso. O `external_reference` (`sub|<user_id>` e
`one|<user_id>|<report_id>`) é o que liga o pagamento à pessoa.

> A suíte cobre o adapter com a API do MP simulada. **Nada foi testado contra o
> Mercado Pago real** — valide em sandbox antes de abrir para o público,
> especialmente a assinatura do webhook e a renovação mensal.

## 6. PDF do relatório

A imagem do `api/Dockerfile` já instala as libs de render do WeasyPrint
(Pango/Cairo) e fontes. Em outro host, garanta esses pacotes: sem eles a rota do
PDF responde 503 `pdf_indisponivel` e o resto do app segue funcionando.

## 7. Primeiro admin

Não há tela. Depois de criar a conta pelo app, rode no SQL Editor do Supabase:

```sql
UPDATE users SET role = 'admin' WHERE email = 'gabi@exemplo.com';
```
