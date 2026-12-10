"""Catálogo inicial de sintomas e locais de dor.

TODO(open-question): a lista final de sintomas por etapa e de locais de dor
será validada com a Gabi. Esta é a proposta inicial, tirada do protótipo e
das personas.
"""

ALL_STAGES = [
    "first_cycles",
    "cycling",
    "hormonal_contraception",
    "perimenopause",
    "menopause",
    "other",
]
CYCLING_STAGES = ["first_cycles", "cycling", "hormonal_contraception", "perimenopause", "other"]
MENOPAUSE_STAGES = ["perimenopause", "menopause", "other"]

# (slug, label_pt, categoria, etapas)
SYMPTOMS: list[tuple[str, str, str, list[str]]] = [
    ("colica", "Cólica", "dor", CYCLING_STAGES),
    ("dor_de_cabeca", "Dor de cabeça", "dor", ALL_STAGES),
    ("dor_nas_mamas", "Dor nas mamas", "dor", CYCLING_STAGES),
    ("dor_nas_articulacoes", "Dor nas articulações", "dor", MENOPAUSE_STAGES),
    ("inchaco", "Inchaço", "corpo", ALL_STAGES),
    ("acne", "Acne", "pele", ALL_STAGES),
    ("pele_seca", "Pele seca", "pele", ALL_STAGES),
    ("pele_oleosa", "Pele oleosa", "pele", ALL_STAGES),
    ("queda_de_cabelo", "Queda de cabelo", "corpo", ALL_STAGES),
    ("nausea", "Náusea", "corpo", ALL_STAGES),
    ("intestino_alterado", "Intestino alterado", "corpo", ALL_STAGES),
    ("fogachos", "Fogachos (ondas de calor)", "menopausa", MENOPAUSE_STAGES),
    ("suores_noturnos", "Suores noturnos", "menopausa", MENOPAUSE_STAGES),
    ("secura_vaginal", "Secura vaginal", "menopausa", MENOPAUSE_STAGES),
    ("nevoa_mental", "Névoa mental", "mente", MENOPAUSE_STAGES),
    ("oscilacoes_de_humor", "Oscilações de humor", "mente", ALL_STAGES),
    ("ansiedade", "Ansiedade", "mente", ALL_STAGES),
    ("irritabilidade", "Irritabilidade", "mente", ALL_STAGES),
    ("sono_interrompido", "Sono interrompido", "sono", ALL_STAGES),
    ("insonia", "Insônia", "sono", ALL_STAGES),
    ("cansaco", "Cansaço", "energia", ALL_STAGES),
    ("falta_de_libido", "Falta de libido", "libido", ALL_STAGES),
    ("dor_na_relacao", "Dor na relação sexual", "dor", ALL_STAGES),
    ("sangramento_inesperado", "Sangramento inesperado", "fluxo", ALL_STAGES),
]

# (slug, label_pt)
PAIN_LOCATIONS: list[tuple[str, str]] = [
    ("pelve", "Pelve"),
    ("abdomen", "Abdômen"),
    ("lombar", "Lombar"),
    ("cabeca", "Cabeça"),
    ("mamas", "Mamas"),
    ("pernas", "Pernas"),
    ("articulacoes", "Articulações"),
    ("durante_relacao", "Durante a relação"),
    ("ao_evacuar", "Ao evacuar"),
    ("ao_urinar", "Ao urinar"),
]
