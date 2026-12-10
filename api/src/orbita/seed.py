"""Popula catálogos e planos. Idempotente: pode rodar quantas vezes precisar."""

import asyncio

from orbita.core.db import get_sessionmaker


async def seed() -> None:
    async with get_sessionmaker()() as db:
        total = 0
        # Os catálogos (sintomas, locais de dor) e os planos entram aqui
        # conforme os módulos tracking e billing forem criados.
        await db.commit()
        print(f"seed: {total} registros criados ou atualizados")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
