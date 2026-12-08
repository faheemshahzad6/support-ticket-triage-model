"""The label guide as data: which team owns each intent, its priority, and the keyword rules.

docs/LABEL_GUIDE.md explains the rules in words; its tables are generated from this module.
"""

from __future__ import annotations

PRIORITIES = ("urgent", "normal", "low")

BITEXT_TEAMS: dict[str, list[str]] = {
    "Accounts and access": [
        "create_account", "delete_account", "edit_account", "recover_password",
        "registration_problems", "switch_account", "newsletter_subscription",
    ],
    "Orders and delivery": [
        "cancel_order", "change_order", "place_order", "track_order", "delivery_options",
        "delivery_period", "change_shipping_address", "set_up_shipping_address",
    ],
    "Billing and payments": [
        "check_invoice", "get_invoice", "check_payment_methods", "payment_issue", "check_cancellation_fee",
    ],
    "Refunds": ["check_refund_policy", "get_refund", "track_refund"],
    "Customer care": ["contact_customer_service", "contact_human_agent", "complaint", "review"],
}

# Urgent: the customer cannot pay, cannot get into the account, or asks for a person now.
# Low: general questions that a help page answers. Everything else is normal.
BITEXT_PRIORITY: dict[str, list[str]] = {
    "urgent": ["payment_issue", "recover_password", "registration_problems", "contact_human_agent", "complaint"],
    "low": [
        "newsletter_subscription", "review", "check_payment_methods", "delivery_options",
        "check_refund_policy", "check_cancellation_fee", "delivery_period",
    ],
}

BANKING77_TEAMS: dict[str, list[str]] = {
    "Cards": [
        "activate_my_card", "card_about_to_expire", "card_acceptance", "card_arrival",
        "card_delivery_estimate", "card_linking", "card_not_working", "change_pin",
        "contactless_not_working", "get_physical_card", "getting_spare_card", "order_physical_card",
        "pin_blocked", "visa_or_mastercard", "supported_cards_and_currencies", "apple_pay_or_google_pay",
        "card_swallowed", "virtual_card_not_working", "get_disposable_virtual_card", "getting_virtual_card",
        "disposable_card_limits",
    ],
    "Fraud and security": [
        "compromised_card", "lost_or_stolen_card", "lost_or_stolen_phone", "card_payment_not_recognised",
        "cash_withdrawal_not_recognised", "direct_debit_payment_not_recognised",
    ],
    "Payments and transfers": [
        "beneficiary_not_allowed", "cancel_transfer", "declined_transfer", "failed_transfer",
        "pending_transfer", "transfer_into_account", "transfer_not_received_by_recipient", "transfer_timing",
        "receiving_money", "balance_not_updated_after_bank_transfer", "declined_card_payment",
        "pending_card_payment", "reverted_card_payment?", "transaction_charged_twice",
        "Refund_not_showing_up", "request_refund",
    ],
    "Cash and top-ups": [
        "atm_support", "cash_withdrawal_charge", "declined_cash_withdrawal", "pending_cash_withdrawal",
        "wrong_amount_of_cash_received", "wrong_exchange_rate_for_cash_withdrawal", "automatic_top_up",
        "pending_top_up", "top_up_by_bank_transfer_charge", "top_up_by_card_charge",
        "top_up_by_cash_or_cheque", "top_up_failed", "top_up_limits", "top_up_reverted",
        "topping_up_by_card", "verify_top_up", "balance_not_updated_after_cheque_or_cash_deposit",
    ],
    "Fees and exchange": [
        "card_payment_fee_charged", "card_payment_wrong_exchange_rate", "exchange_charge", "exchange_rate",
        "exchange_via_app", "extra_charge_on_statement", "fiat_currency_support", "transfer_fee_charged",
    ],
    "Account and identity": [
        "age_limit", "country_support", "edit_personal_details", "passcode_forgotten", "terminate_account",
        "unable_to_verify_identity", "verify_my_identity", "verify_source_of_funds", "why_verify_identity",
    ],
}

# Urgent: possible fraud, money missing or taken twice, or a card the customer cannot get back.
BANKING77_PRIORITY: dict[str, list[str]] = {
    "urgent": [
        "compromised_card", "lost_or_stolen_card", "lost_or_stolen_phone", "card_payment_not_recognised",
        "cash_withdrawal_not_recognised", "direct_debit_payment_not_recognised", "card_swallowed",
        "transaction_charged_twice", "wrong_amount_of_cash_received", "transfer_not_received_by_recipient",
    ],
    "low": [
        "age_limit", "country_support", "exchange_rate", "fiat_currency_support",
        "supported_cards_and_currencies", "visa_or_mastercard", "card_delivery_estimate", "top_up_limits",
        "disposable_card_limits", "why_verify_identity", "apple_pay_or_google_pay", "exchange_via_app",
        "atm_support", "card_acceptance", "transfer_timing", "getting_virtual_card", "getting_spare_card",
    ],
}

# Keyword rules for the rule baseline, written from the guide before any model was run.
# A ticket goes to the team with the most keyword hits; ties and no hits go to the largest team.
BITEXT_KEYWORDS: dict[str, list[str]] = {
    "Accounts and access": ["account", "password", "sign up", "signup", "register", "profile", "newsletter",
                            "log in", "login", "subscribe"],
    "Orders and delivery": ["order", "deliver", "shipping", "address", "parcel", "package", "ship",
                            "purchase", "buy"],
    "Billing and payments": ["invoice", "bill", "pay", "payment", "card", "cancellation fee", "charge"],
    "Refunds": ["refund", "money back", "reimburse", "rebate"],
    "Customer care": ["complaint", "complain", "review", "feedback", "agent", "human", "customer service",
                      "speak", "talk", "opinion"],
}
BANKING77_KEYWORDS: dict[str, list[str]] = {
    "Cards": ["card", "pin", "contactless", "apple pay", "google pay", "visa", "mastercard", "expire"],
    "Fraud and security": ["stolen", "lost", "fraud", "don't recognise", "dont recognise", "not recognise",
                           "didn't make", "did not make", "hacked", "compromised", "unauthori"],
    "Payments and transfers": ["transfer", "refund", "payment", "declined", "pending", "beneficiary",
                               "charged twice", "send money", "receive money"],
    "Cash and top-ups": ["top up", "top-up", "topup", "atm", "cash", "withdraw", "cheque"],
    "Fees and exchange": ["fee", "exchange", "rate", "currency", "currencies", "extra charge"],
    "Account and identity": ["verify", "identity", "identification", "passcode", "personal details",
                             "close my account", "age", "country", "countries", "source of funds"],
}
URGENT_KEYWORDS: dict[str, list[str]] = {
    "bitext": ["urgent", "asap", "immediately", "can't pay", "cannot pay", "payment issue", "problem with",
               "password", "can't log", "cannot log", "complain", "human", "agent", "error"],
    "banking77": ["stolen", "lost", "fraud", "not recognise", "don't recognise", "dont recognise", "twice",
                  "swallowed", "hacked", "compromised", "didn't make", "did not make", "wrong amount",
                  "hasn't arrived", "not received", "urgent"],
}
LOW_KEYWORDS: dict[str, list[str]] = {
    "bitext": ["newsletter", "review", "opinion", "feedback", "what payment methods", "how long",
               "delivery options", "refund policy", "cancellation fee"],
    "banking77": ["how old", "age", "which countries", "what currencies", "exchange rate", "visa or mastercard",
                  "how long", "limit", "apple pay", "google pay", "atm"],
}


def _invert(groups: dict[str, list[str]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for name, intents in groups.items():
        for intent in intents:
            if intent in out:
                raise ValueError(f"intent {intent} assigned twice")
            out[intent] = name
    return out


def team_map(dataset: str) -> dict[str, str]:
    return _invert(BITEXT_TEAMS if dataset == "bitext" else BANKING77_TEAMS)


def priority_map(dataset: str, intents: list[str]) -> dict[str, str]:
    rules = _invert(BITEXT_PRIORITY if dataset == "bitext" else BANKING77_PRIORITY)
    return {i: rules.get(i, "normal") for i in intents}


def team_keywords(dataset: str) -> dict[str, list[str]]:
    return BITEXT_KEYWORDS if dataset == "bitext" else BANKING77_KEYWORDS
