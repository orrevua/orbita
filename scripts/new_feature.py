#!/usr/bin/env python3
"""Cria uma feature do front a partir do padrão (`make new-feature name=x`).

O padrão de referência é `web/src/features/daily-log/`.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ROOT / "web" / "src" / "features"

FILES: dict[str, str] = {
    "index.ts": """export {{ {klass}Panel }} from './components/{klass}Panel'
export {{ use{klass} }} from './hooks'
""",
    "hooks.ts": """/** Hooks da feature {name}. O cálculo de domínio fica sempre na API. */
export function use{klass}() {{
  return {{ isPending: false }}
}}
""",
    "schemas.ts": """import {{ z }} from 'zod'

export const {camel}Schema = z.object({{}})

export type {klass}Values = z.infer<typeof {camel}Schema>
""",
    "components/{klass}Panel.tsx": """import {{ Card, CardTitle }} from '@/shared/ui'

export function {klass}Panel() {{
  return (
    <Card>
      <CardTitle>{klass}</CardTitle>
    </Card>
  )
}}
""",
    "components/{klass}Panel.test.tsx": """import {{ render, screen }} from '@testing-library/react'
import {{ describe, expect, it }} from 'vitest'
import {{ {klass}Panel }} from './{klass}Panel'

describe('{klass}Panel', () => {{
  it('renderiza o título', () => {{
    render(<{klass}Panel />)
    expect(screen.getByText('{klass}')).toBeInTheDocument()
  }})
}})
""",
}


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1]:
        print("uso: make new-feature name=<nome>")
        return 1
    name = sys.argv[1].strip().lower()
    parts = name.replace("_", "-").split("-")
    klass = "".join(part.capitalize() for part in parts)
    camel = parts[0] + "".join(part.capitalize() for part in parts[1:])
    target = FEATURES / name
    if target.exists():
        print(f"feature {name} já existe")
        return 1

    (target / "components").mkdir(parents=True)
    for filename, template in FILES.items():
        path = target / filename.format(klass=klass)
        path.write_text(template.format(name=name, klass=klass, camel=camel))

    print(f"feature criada em {target}")
    print("agora: componha a feature em uma rota de web/src/routes/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
