"""Testes de tabela do domínio de ciclos: entrada → saída esperada, em JSON.

Os fixtures de `api/tests/fixtures/domain/` são o contrato do domínio. Quando o
app nativo portar estas regras para TypeScript, usará exatamente estes casos.
"""

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from orbita.modules.cycles import domain

FIXTURES = Path(__file__).resolve().parents[4].parent / "tests" / "fixtures" / "domain"


def load(name: str) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = json.loads((FIXTURES / name).read_text())
    return cases


def spans(raw: list[list[str | None]]) -> list[domain.PeriodSpan]:
    return [
        domain.PeriodSpan(
            id=str(index),
            start_date=date.fromisoformat(str(item[0])),
            end_date=date.fromisoformat(item[1]) if item[1] else None,
        )
        for index, item in enumerate(raw)
    ]


@pytest.mark.parametrize("case", load("cycle_stats.json"), ids=lambda c: c["name"])
def test_cycle_stats(case: dict[str, Any]) -> None:
    stats = domain.compute_stats(spans(case["periods"]), case["life_stage"])
    expected = case["expected"]
    assert stats.cycle_length_days == expected["cycle_length_days"]
    assert stats.period_length_days == expected["period_length_days"]
    assert stats.completed_cycles == expected["completed_cycles"]
    assert stats.stdev_days == expected["stdev_days"]
    assert stats.is_regular == expected["is_regular"]
    assert stats.confidence == expected["confidence"]
    assert stats.out_of_typical_range == expected["out_of_typical_range"]


@pytest.mark.parametrize("case", load("predictions.json"), ids=lambda c: c["name"])
def test_predictions(case: dict[str, Any]) -> None:
    periods = spans(case["periods"])
    stats = domain.compute_stats(periods, case["life_stage"])
    prediction = domain.predict(
        periods,
        stats,
        life_stage=case["life_stage"],
        contraception=case["contraception"],
        fertility_enabled=case["fertility_enabled"],
        predictions_enabled=case["predictions_enabled"],
    )
    expected = case["expected"]
    if expected is None:
        assert prediction is None
        return

    assert prediction is not None
    assert prediction.next_period_start.isoformat() == expected["next_period_start"]
    assert prediction.next_period_end.isoformat() == expected["next_period_end"]
    assert prediction.confidence == expected["confidence"]
    for field in ("ovulation_date", "fertile_window_start", "fertile_window_end"):
        value = getattr(prediction, field)
        assert (value.isoformat() if value else None) == expected[field]


@pytest.mark.parametrize("case", load("phases.json"), ids=lambda c: c["name"])
def test_phases(case: dict[str, Any]) -> None:
    periods = spans(case["periods"])
    stats = domain.compute_stats(periods, case["life_stage"])
    phase = domain.phase_for(date.fromisoformat(case["day"]), periods, stats)
    expected = case["expected"]
    if expected is None:
        assert phase is None
        return
    assert phase is not None
    assert phase.phase == expected["phase"]
    assert phase.cycle_day == expected["cycle_day"]


def test_menopause_bleeding_triggers_gentle_warning() -> None:
    assert domain.warns_about_bleeding("menopause", "spotting") is True
    assert domain.warns_about_bleeding("menopause", "none") is False
    assert domain.warns_about_bleeding("cycling", "heavy") is False


def test_phases_by_life_stage() -> None:
    assert domain.shows_phases("cycling", False, True) is True
    assert domain.shows_phases("hormonal_contraception", False, True) is False
    assert domain.shows_phases("menopause", True, True) is False
    assert domain.shows_phases("perimenopause", False, True) is True
    assert domain.shows_phases("perimenopause", False, False) is False
    assert domain.shows_phases("other", False, True) is False
    assert domain.shows_phases("other", True, True) is True
