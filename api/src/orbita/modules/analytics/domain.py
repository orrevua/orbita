"""Nomes de evento permitidos. Lista fechada para não vazar dado de saúde.

A exclusão de conta não entra aqui: o evento cairia junto no delete em cascata.
Ela fica no `audit_log`, que não tem FK para `users`.
"""

EVENT_NAMES: frozenset[str] = frozenset(
    {
        "account_created",
        "onboarding_completed",
        "life_stage_changed",
        "fertility_toggled",
        "daily_log_saved",
        "report_generated",
        "report_pdf_downloaded",
        "subscription_started",
        "subscription_canceled",
        "one_off_report_purchased",
        "data_exported",
    }
)


def is_allowed(name: str) -> bool:
    return name in EVENT_NAMES
