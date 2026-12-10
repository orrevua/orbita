"""Regras puras do perfil: etapas, contracepção e o que cada etapa sugere.

Sem IO e sem framework. `TODO(open-question)`: a lista final de etapas e de
métodos será validada com a Gabi.
"""

from typing import Literal, get_args

LifeStage = Literal[
    "first_cycles",
    "cycling",
    "hormonal_contraception",
    "perimenopause",
    "menopause",
    "other",
]

Contraception = Literal[
    "none",
    "pill",
    "ring",
    "patch",
    "injection",
    "implant",
    "iud_hormonal",
    "iud_copper",
    "condom",
    "other",
]

LIFE_STAGES: tuple[str, ...] = get_args(LifeStage)
CONTRACEPTIONS: tuple[str, ...] = get_args(Contraception)

# Métodos hormonais com pausa: há sangramento de privação, então cabe previsão.
WITHDRAWAL_BLEED_METHODS: frozenset[str] = frozenset({"pill", "ring", "patch"})
# Métodos hormonais contínuos: sem previsão de menstruação.
CONTINUOUS_HORMONAL_METHODS: frozenset[str] = frozenset({"iud_hormonal", "implant", "injection"})
HORMONAL_METHODS: frozenset[str] = WITHDRAWAL_BLEED_METHODS | CONTINUOUS_HORMONAL_METHODS


def is_hormonal(contraception: str) -> bool:
    return contraception in HORMONAL_METHODS


def suggested_stage_for_contraception(contraception: str) -> str | None:
    """Sugestão ao trocar de método; a pessoa confirma, o app nunca decide sozinho."""
    if is_hormonal(contraception):
        return "hormonal_contraception"
    return None


def suggests_disabling_fertility(life_stage: str) -> bool:
    """Em etapas sem janela fértil útil, sugerimos desligar o módulo."""
    return life_stage in ("menopause", "hormonal_contraception")
