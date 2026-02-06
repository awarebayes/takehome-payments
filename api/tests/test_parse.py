from pydantic import ValidationError
import pytest
from decimal import Decimal

from datetime import datetime

from api.schemas import TransactionRequest, AdditionalItemBank, AdditionalItemCourier, AdditionalItem, PaymentMethod, AdditionalItemCard, AdditionalItemCheque
from api.parse import parse_request

def new_transaction_request(payment_method: PaymentMethod, additional_item: AdditionalItem | None) -> TransactionRequest:
    return TransactionRequest(
        customerId="1",
        price=Decimal("123"),
        priceModifier=Decimal("1.0"),
        paymentMethod=payment_method,
        datetime=datetime.now(),
        additionalItem=additional_item
    )

CARD_ITEM = AdditionalItemCard(last4="1234")
COURIER_ITEM = AdditionalItemCourier(courier="YAMATO")
CHEQUE_ITEM = AdditionalItemCheque(bank="green", cheque_no="1234")
BANK_ITEM = AdditionalItemBank(bank="green", account_no="1234")

@pytest.mark.parametrize(
    "payment_method, additional_item, should_pass",
    [
        # cash on delivery
        ("CASH_ON_DELIVERY", COURIER_ITEM, True),
        *[
            ("CASH_ON_DELIVERY", additem, False)
            for additem in [None, CARD_ITEM, BANK_ITEM, CHEQUE_ITEM]
        ],

        # credit cards
        *[
            (pm, CARD_ITEM, True)
            for pm in ["VISA", "MASTERCARD", "AMEX", "JCB"]
        ],
        *[
            (pm, additem, False)
            for pm in ["VISA", "MASTERCARD", "AMEX", "JCB"]
            for additem in [CHEQUE_ITEM, None, COURIER_ITEM, BANK_ITEM]
        ],

        # bank transfer
        ("BANK_TRANSFER", BANK_ITEM, True),
        *[
            ("BANK_TRANSFER", additem, False)
            for additem in [None, CARD_ITEM, COURIER_ITEM, CHEQUE_ITEM]
        ],

        # cheque
        ("CHEQUE", CHEQUE_ITEM, True),
        *[
            ("CHEQUE", additem, False)
            for additem in [None, CARD_ITEM, COURIER_ITEM, BANK_ITEM]
        ],

        # other payment methods
        # should have none additional items
        *[
            (pm, None, True)
            for pm in ["CASH", "LINE_PAY", "PAYPAY", "POINTS", "GRAB_PAY"]
        ],
        *[
            (pm, additem, False)
            for pm in ["CASH", "LINE_PAY", "PAYPAY", "POINTS", "GRAB_PAY"]
            for additem in [CHEQUE_ITEM, CARD_ITEM, COURIER_ITEM, BANK_ITEM]
        ]
    ],
)
def test_parse_request(payment_method, additional_item, should_pass):
    if should_pass:
        parse_request(new_transaction_request(payment_method, additional_item))
    else:
        with pytest.raises(ValueError):
            parse_request(new_transaction_request(payment_method, additional_item))
