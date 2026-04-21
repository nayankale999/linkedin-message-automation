from __future__ import annotations

from app.models import OutreachRow


class DecisionEngineError(RuntimeError):
    pass


def choose_message_mode(connection_state: str, row: OutreachRow) -> str:
    # If a Sales Navigator URL is available, always use Sales Nav InMail
    if row.sales_nav_profile_url:
        return "sales_nav_inmail"

    if connection_state == "1st_degree":
        return "linkedin_message"
    if connection_state == "not_connected":
        # For non-connections, use InMail via More button on profile page
        return "profile_inmail"
    if connection_state == "unknown":
        raise DecisionEngineError(
            "Connection state could not be determined. "
            "The profile page may have loaded incompletely or LinkedIn's layout has changed."
        )
    raise DecisionEngineError(f"Unrecognised connection state: {connection_state!r}")


__all__ = ["DecisionEngineError", "choose_message_mode"]
