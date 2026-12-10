"""Nomes de evento permitidos. Lista fechada para não vazar dado de saúde."""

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
        "account_deleted",
    }
)


def is_allowed(name: str) -> bool:
    return name in EVENT_NAMES
