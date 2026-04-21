from __future__ import annotations

LINKEDIN_MESSAGE_BUTTON_NAMES = ["Message"]
SEND_BUTTON_NAMES = ["Send", "Send now"]
PROFILE_TOP_CARD_SELECTOR = "main"

CONNECTION_TEXT_MARKERS = [
    "1st degree connection",
    "1st-degree connection", 
    "connected",
    "mutual connection"
]

NON_CONNECTION_TEXT_MARKERS = [
    "connect",
    "follow", 
    "2nd degree",
    "3rd degree",
    "out of network"
]

SALES_NAV_SEARCH_INPUT_CANDIDATES = [
    "Search",
    "Search by name, company, or title",
]


__all__ = [
    "CONNECTION_TEXT_MARKERS",
    "LINKEDIN_MESSAGE_BUTTON_NAMES",
    "NON_CONNECTION_TEXT_MARKERS",
    "PROFILE_TOP_CARD_SELECTOR",
    "SALES_NAV_SEARCH_INPUT_CANDIDATES",
    "SEND_BUTTON_NAMES",
]
