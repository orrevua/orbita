"""Popula catálogos e planos. Idempotente: pode rodar quantas vezes precisar."""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.db import get_sessionmaker, new_uuid_str
from orbita.modules.tracking.catalog_seed import PAIN_LOCATIONS, SYMPTOMS
from orbita.modules.tracking.models import PainLocation, Symptom


async def seed_symptoms(db: AsyncSession) -> int:
    existing = {row.slug: row for row in (await db.execute(select(Symptom))).scalars().all()}
    changed = 0
    for order, (slug, label, category, stages) in enumerate(SYMPTOMS):
        row = existing.get(slug)
        if row is None:
            db.add(
                Symptom(
                    id=new_uuid_str(),
                    slug=slug,
                    label_pt=label,
                    category=category,
                    life_stages=stages,
                    sort_order=order,
                )
            )
            changed += 1
        elif (row.label_pt, row.category, list(row.life_stages), row.sort_order) != (
            label,
            category,
            stages,
            order,
        ):
            row.label_pt, row.category, row.life_stages, row.sort_order = (
                label,
                category,
                stages,
                order,
            )
            changed += 1
    return changed


async def seed_pain_locations(db: AsyncSession) -> int:
    existing = {row.slug for row in (await db.execute(select(PainLocation))).scalars().all()}
    changed = 0
    for order, (slug, label) in enumerate(PAIN_LOCATIONS):
        if slug not in existing:
            db.add(PainLocation(id=new_uuid_str(), slug=slug, label_pt=label, sort_order=order))
            changed += 1
    return changed


async def seed() -> None:
    async with get_sessionmaker()() as db:
        total = await seed_symptoms(db) + await seed_pain_locations(db)
        await db.commit()
        print(f"seed: {total} registros criados ou atualizados")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
