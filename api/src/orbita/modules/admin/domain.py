"""Regras puras do painel admin: supressão de grupos pequenos e faixa etária."""

from datetime import date

# Nenhum recorte com menos de 5 pessoas aparece: grupo pequeno identifica gente.
MIN_GROUP_SIZE = 5
RETENTION_WINDOWS_DAYS = (30, 90)
ACTIVE_WINDOW_DAYS = 30
AGE_BAND_WIDTH_YEARS = 5
AGE_BAND_FLOOR = 15
AGE_BAND_CEILING = 60


def suppress_small(groups: dict[str, int]) -> dict[str, int]:
    return {key: count for key, count in groups.items() if count >= MIN_GROUP_SIZE}


def percentage(part: int, whole: int) -> float | None:
    """Sem base suficiente, a métrica não é publicada."""
    if whole < MIN_GROUP_SIZE:
        return None
    return round(100 * part / whole, 1)


def age_band(birth_year: int | None, today: date) -> str:
    """Faixa de 5 anos no lugar do ano de nascimento."""
    if birth_year is None:
        return "nao_informado"
    age = today.year - birth_year
    if age < AGE_BAND_FLOOR:
        return f"ate_{AGE_BAND_FLOOR}"
    if age >= AGE_BAND_CEILING:
        return f"{AGE_BAND_CEILING}_ou_mais"
    start = age - (age % AGE_BAND_WIDTH_YEARS)
    return f"{start}_{start + AGE_BAND_WIDTH_YEARS - 1}"
