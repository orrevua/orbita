#!/usr/bin/env python3
"""Cria um módulo do backend a partir do padrão (`make new-module name=x`).

O padrão de referência é `api/src/orbita/modules/tracking/`.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "api" / "src" / "orbita" / "modules"

FILES: dict[str, str] = {
    "__init__.py": "",
    "schemas.py": '''"""Contrato HTTP do módulo {name}."""

from pydantic import BaseModel


class {klass}Out(BaseModel):
    ok: bool = True
''',
    "domain.py": '''"""Regras puras do módulo {name}: sem IO, sem FastAPI, sem SQLAlchemy."""
''',
    "models.py": '''"""Tabelas do módulo {name}."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from orbita.core.db import Base, TimestampMixin, new_uuid_str


class {klass}(Base, TimestampMixin):
    __tablename__ = "{name}"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
''',
    "repository.py": '''"""Banco do módulo {name}. Toda query recebe user_id e filtra por ele."""

from sqlalchemy.ext.asyncio import AsyncSession


class {klass}Repository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
''',
    "service.py": '''"""Casos de uso do módulo {name}. Única API pública para outros módulos."""

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.{name}.repository import {klass}Repository


class {klass}Service:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = {klass}Repository(db)
''',
    "router.py": '''"""HTTP do módulo {name}: valida, chama o service, devolve o schema."""

from fastapi import APIRouter

from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.{name}.schemas import {klass}Out

router = APIRouter(tags=["{name}"])


@router.get("/me/{name}", response_model={klass}Out, operation_id="get{klass}")
async def get_{name}(db: Db, user: CurrentUserDep) -> {klass}Out:
    _ = (db, user)
    return {klass}Out()
''',
    "tests/__init__.py": "",
    "tests/test_{name}.py": '''"""Testes do módulo {name}, incluindo acesso cruzado entre usuárias."""

from httpx import AsyncClient


async def test_requires_session(client: AsyncClient) -> None:
    assert (await client.get("/me/{name}")).status_code == 401


async def test_is_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    assert (await other_client.get("/me/{name}")).status_code == 200
''',
}


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1]:
        print("uso: make new-module name=<nome>")
        return 1
    name = sys.argv[1].strip().lower()
    klass = "".join(part.capitalize() for part in name.split("_"))
    target = MODULES / name
    if target.exists():
        print(f"módulo {name} já existe")
        return 1

    (target / "tests").mkdir(parents=True)
    for filename, template in FILES.items():
        path = target / filename.format(name=name)
        path.write_text(template.format(name=name, klass=klass))

    print(f"módulo criado em {target}")
    print("agora: registre o router em api/src/orbita/routes.py e os models em orbita/models.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
