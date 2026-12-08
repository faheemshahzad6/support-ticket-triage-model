# Label guide

This guide says which team owns a support ticket and how urgent it is. In a real deployment it is written with the support leads before any labelling starts, and both the people and any labelling model follow it. Here it maps the intents that the two public datasets already carry onto teams and priority levels, so every ticket gets its team and priority from its intent by a fixed rule. The tables below are generated from `src/support_ticket_triage_model/guide.py` by `scripts/make_tables.py`, so this page and the code cannot disagree.

## Teams

A ticket goes to the team that can act on it without handing it on. When a ticket touches two areas, the team that owns the customer's actual problem wins over the team that owns the product it mentions. For example, in Banking77 a card payment the customer does not recognise goes to Fraud and security, not to Cards, because the work is a fraud check. A refund that has not arrived goes to Payments and transfers, because the work is tracing money, while a question about exchange fees goes to Fees and exchange.

The Bitext set has five teams: Accounts and access, Orders and delivery, Billing and payments, Refunds, and Customer care. The Banking77 set has six: Cards, Fraud and security, Payments and transfers, Cash and top-ups, Fees and exchange, and Account and identity.

## Priority

There are three levels, and the level follows from what is at stake for the customer.

- Urgent: money may be lost or taken without consent, the customer cannot pay or cannot get into the account, or a card is gone. In Banking77 that is a lost, stolen or compromised card or phone, any payment, withdrawal or direct debit the customer does not recognise, a swallowed card, a payment taken twice, the wrong amount of cash from a machine, and a transfer the recipient never got. In Bitext it is a payment problem, a lost password, a failed registration, a complaint, and an explicit request to speak to a person.
- Low: a general question that a help page answers, such as limits, supported countries and currencies, delivery options or the refund policy.
- Normal: everything else.

Priority is decided per intent, so it is only as fine as the intents. A ticket that says "my card was stolen, but there is no hurry" is still urgent under this guide. The datasets have no separate priority field, so this is the closest rule the data supports; see "What this does not show" in the README.

## Hard cases

- Banking77 `card_payment_not_recognised` and `direct_debit_payment_not_recognised` sit next to `card_payment_fee_charged` and `extra_charge_on_statement` in wording ("there is a payment on my statement I don't understand"). The first two are fraud checks and urgent; the last two are fee questions and normal. Mixing them up moves a possible fraud case into a normal queue, which is why the README reports urgent tickets marked not urgent as its own number.
- Banking77 `transfer_not_received_by_recipient` (urgent: money may be lost) reads much like `transfer_timing` and `failed_transfer` (normal). The guide keeps it urgent because the customer is reporting money that has not arrived, not asking how long a transfer takes.
- Banking77 `Refund_not_showing_up` and `request_refund` both go to Payments and transfers, because the refund is a payment the team traces.
- Bitext `check_cancellation_fee` goes to Billing and payments, not to Orders and delivery, because the question is about a charge.
- Bitext `newsletter_subscription` goes to Accounts and access, because the change is made in the customer's profile.

## Intent to team and priority

<!-- guide:start -->
### Banking77

| Team | Priority | Intents |
|---|---|---|
| Cards | urgent | `card_swallowed` |
| Cards | normal | `activate_my_card`, `card_about_to_expire`, `card_arrival`, `card_linking`, `card_not_working`, `change_pin`, `contactless_not_working`, `get_physical_card`, `order_physical_card`, `pin_blocked`, `virtual_card_not_working`, `get_disposable_virtual_card` |
| Cards | low | `card_acceptance`, `card_delivery_estimate`, `getting_spare_card`, `visa_or_mastercard`, `supported_cards_and_currencies`, `apple_pay_or_google_pay`, `getting_virtual_card`, `disposable_card_limits` |
| Fraud and security | urgent | `compromised_card`, `lost_or_stolen_card`, `lost_or_stolen_phone`, `card_payment_not_recognised`, `cash_withdrawal_not_recognised`, `direct_debit_payment_not_recognised` |
| Payments and transfers | urgent | `transfer_not_received_by_recipient`, `transaction_charged_twice` |
| Payments and transfers | normal | `beneficiary_not_allowed`, `cancel_transfer`, `declined_transfer`, `failed_transfer`, `pending_transfer`, `transfer_into_account`, `receiving_money`, `balance_not_updated_after_bank_transfer`, `declined_card_payment`, `pending_card_payment`, `reverted_card_payment?`, `Refund_not_showing_up`, `request_refund` |
| Payments and transfers | low | `transfer_timing` |
| Cash and top-ups | urgent | `wrong_amount_of_cash_received` |
| Cash and top-ups | normal | `cash_withdrawal_charge`, `declined_cash_withdrawal`, `pending_cash_withdrawal`, `wrong_exchange_rate_for_cash_withdrawal`, `automatic_top_up`, `pending_top_up`, `top_up_by_bank_transfer_charge`, `top_up_by_card_charge`, `top_up_by_cash_or_cheque`, `top_up_failed`, `top_up_reverted`, `topping_up_by_card`, `verify_top_up`, `balance_not_updated_after_cheque_or_cash_deposit` |
| Cash and top-ups | low | `atm_support`, `top_up_limits` |
| Fees and exchange | normal | `card_payment_fee_charged`, `card_payment_wrong_exchange_rate`, `exchange_charge`, `extra_charge_on_statement`, `transfer_fee_charged` |
| Fees and exchange | low | `exchange_rate`, `exchange_via_app`, `fiat_currency_support` |
| Account and identity | normal | `edit_personal_details`, `passcode_forgotten`, `terminate_account`, `unable_to_verify_identity`, `verify_my_identity`, `verify_source_of_funds` |
| Account and identity | low | `age_limit`, `country_support`, `why_verify_identity` |

Keyword rules for the Banking77 baseline:

| Label | Keywords |
|---|---|
| Cards | `card`, `pin`, `contactless`, `apple pay`, `google pay`, `visa`, `mastercard`, `expire` |
| Fraud and security | `stolen`, `lost`, `fraud`, `don't recognise`, `dont recognise`, `not recognise`, `didn't make`, `did not make`, `hacked`, `compromised`, `unauthori` |
| Payments and transfers | `transfer`, `refund`, `payment`, `declined`, `pending`, `beneficiary`, `charged twice`, `send money`, `receive money` |
| Cash and top-ups | `top up`, `top-up`, `topup`, `atm`, `cash`, `withdraw`, `cheque` |
| Fees and exchange | `fee`, `exchange`, `rate`, `currency`, `currencies`, `extra charge` |
| Account and identity | `verify`, `identity`, `identification`, `passcode`, `personal details`, `close my account`, `age`, `country`, `countries`, `source of funds` |
| Priority urgent | `stolen`, `lost`, `fraud`, `not recognise`, `don't recognise`, `dont recognise`, `twice`, `swallowed`, `hacked`, `compromised`, `didn't make`, `did not make`, `wrong amount`, `hasn't arrived`, `not received`, `urgent` |
| Priority low | `how old`, `age`, `which countries`, `what currencies`, `exchange rate`, `visa or mastercard`, `how long`, `limit`, `apple pay`, `google pay`, `atm` |

### Bitext customer support

| Team | Priority | Intents |
|---|---|---|
| Accounts and access | urgent | `recover_password`, `registration_problems` |
| Accounts and access | normal | `create_account`, `delete_account`, `edit_account`, `switch_account` |
| Accounts and access | low | `newsletter_subscription` |
| Orders and delivery | normal | `cancel_order`, `change_order`, `place_order`, `track_order`, `change_shipping_address`, `set_up_shipping_address` |
| Orders and delivery | low | `delivery_options`, `delivery_period` |
| Billing and payments | urgent | `payment_issue` |
| Billing and payments | normal | `check_invoice`, `get_invoice` |
| Billing and payments | low | `check_payment_methods`, `check_cancellation_fee` |
| Refunds | normal | `get_refund`, `track_refund` |
| Refunds | low | `check_refund_policy` |
| Customer care | urgent | `contact_human_agent`, `complaint` |
| Customer care | normal | `contact_customer_service` |
| Customer care | low | `review` |

Keyword rules for the Bitext customer support baseline:

| Label | Keywords |
|---|---|
| Accounts and access | `account`, `password`, `sign up`, `signup`, `register`, `profile`, `newsletter`, `log in`, `login`, `subscribe` |
| Orders and delivery | `order`, `deliver`, `shipping`, `address`, `parcel`, `package`, `ship`, `purchase`, `buy` |
| Billing and payments | `invoice`, `bill`, `pay`, `payment`, `card`, `cancellation fee`, `charge` |
| Refunds | `refund`, `money back`, `reimburse`, `rebate` |
| Customer care | `complaint`, `complain`, `review`, `feedback`, `agent`, `human`, `customer service`, `speak`, `talk`, `opinion` |
| Priority urgent | `urgent`, `asap`, `immediately`, `can't pay`, `cannot pay`, `payment issue`, `problem with`, `password`, `can't log`, `cannot log`, `complain`, `human`, `agent`, `error` |
| Priority low | `newsletter`, `review`, `opinion`, `feedback`, `what payment methods`, `how long`, `delivery options`, `refund policy`, `cancellation fee` |
<!-- guide:end -->
