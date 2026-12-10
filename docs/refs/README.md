# docs/refs — imagens originais de referência

**Regras**

- Os arquivos desta pasta são **só referência**. Nunca são importados pelo código
  e nunca entram no build.
- As versões de produção ficam em `web/src/assets/` (otimizadas) e `web/public/`
  (quando precisam de URL fixa).
- Nenhum original acima de 1 MB dentro de `web/`.
- Enquanto um arquivo não chegar aqui, o código usa placeholder e marca
  `TODO(asset:<nome-do-arquivo>)`.

O França coloca os originais aqui com os nomes exatos da tabela abaixo.
Quando um arquivo aparecer, o agente gera a versão de produção (quando houver)
e remove o TODO correspondente.

## Mapa de imagens

| # | Arquivo | O que é | Onde é usada | Versão de produção | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | `ilustracao-hero.webp` | Quatro pessoas de idades e estilos diferentes, abraçadas | Landing (hero), onboarding (boas-vindas), OG image | `web/src/assets/landing/hero.{avif,webp}` (640/1024/1600); `web/src/assets/onboarding/boas-vindas.webp`; `web/public/og-image.png` (1200×630) | falta |
| 2 | `tela-01.png` | Tela final (2400×1360, mockup em composição) | Landing, seção "Conheça o app" | `web/src/assets/landing/app-preview-1.{avif,webp}` (confirmar com a Gabi) | falta |
| 3 | `tela-02.png` | Tela final (1200×1200) | Referência de UI | — | falta |
| 4 | `tela-03.png` | Tela final (1200×1200) | Referência de UI | — | falta |
| 5 | `tela-04.png` | Tela final (1200×1200) | Referência de UI | — | falta |
| 6 | `tela-05.png` | Tela final (1200×1200) | Referência de UI | — | falta |
| 7 | `tela-06.png` | Tela final (2400×1400, mockup em composição) | Landing, "Relatório pra consulta" ou "Para toda etapa" | `web/src/assets/landing/app-preview-2.{avif,webp}` (confirmar com a Gabi) | falta |
| 8 | `tela-07.png` | Tela final (1790×1630) | Referência de UI | — | falta |
| 9 | `tela-08.png` | Tela final (1786×1316) | Referência de UI | — | falta |
| 10 | `wireframes.webp` | Wireframes | Layout e hierarquia das telas | — | falta |
| 11 | `personas.webp` | Personas | Onboarding, textos e exemplos de seed | — | falta |
| 12 | `jornada-etapas.webp` | Jornada pelas etapas da vida | Regras por etapa e troca de etapa | — | falta |
| 13 | `concorrentes.webp` | Análise de concorrentes | Referência (a landing compara em texto) | — | falta |
| 14 | `processo-double-diamond.png` | Processo de design | Só documentação | — | falta |
| 15 | `modelo-negocio.png` | Modelo de negócio e métricas | Billing e admin | — | falta |

## Ao receber as telas (2 a 9)

1. Ver cada uma e anotar aqui qual rota ou feature ela representa
   (ex.: `tela-03.png → routes/(app)/hoje.tsx`).
2. Adicionar no topo do componente de rota um comentário `// ref: docs/refs/tela-03.png`.

## Marca (pedir à Gabi) — `docs/refs/marca/`

| Arquivo | Onde é usada | Versão de produção | Placeholder atual |
| --- | --- | --- | --- |
| `logo.svg` | Header da landing e do app, PDF do relatório | `web/src/assets/brand/logo.svg`; cópia em `api/src/orbita/modules/reports/templates/logo.svg` | palavra "Órbita" na fonte de título |
| `logo-negativo.svg` | Fundos escuros (footer, splash) | `web/src/assets/brand/logo-negativo.svg` | idem |
| `simbolo.svg` | Favicon e ícones do PWA | `web/public/favicon.svg`, `pwa-192.png`, `pwa-512.png`, `pwa-maskable-512.png`, `apple-touch-icon.png` | círculo na cor primária |
| `tokens.json` | `web/src/shared/ui/tokens.css` | — | valores extraídos do protótipo, com `TODO(design-tokens)` |
| Ilustrações extras (SVG) | Estados vazios e etapas no onboarding | `web/src/assets/illustrations/` | sem ilustração, só texto |

## Protótipo

https://orbita-saude-menstrual-hormonal.vercel.app — referência visual e de fluxos.
Antes de implementar uma tela, abra a tela equivalente no protótipo.

Telas do protótipo e as rotas correspondentes neste repositório:

| Tela do protótipo | Rota |
| --- | --- |
| Onboarding: "Em que etapa você está?" | `routes/(onboarding)/etapa.tsx` |
| Onboarding: módulos | `routes/(onboarding)/modulos.tsx` |
| Início | `routes/(app)/hoje.tsx` |
| Registros (calendário + lista) | `routes/(app)/calendario.tsx` |
| Registro do dia (bottom sheet) | `routes/(app)/registro.$date.tsx` |
| Relatório / "Seu histórico" | `routes/(app)/relatorios.tsx` |
| Você (configurações) | `routes/(app)/conta.tsx` |

Observação de linguagem: o protótipo usa "fase da vida". Neste repositório o
termo é **etapa** da vida; "fase" fica só para a fase do ciclo (seção 5.1 da spec).
