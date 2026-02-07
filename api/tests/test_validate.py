from pydantic import ValidationError
import pytest
from decimal import Decimal

from datetime import datetime

from api.schemas import (
    TransactionRequest,
    AdditionalItemBank,
    AdditionalItemCourier,
    AdditionalItem,
    PaymentMethod,
    AdditionalItemCard,
    AdditionalItemCheque,
    ListTransactionsRequest,
)
from api.validate import (
    TransactionValidationError,
    validate_list_request,
    validate_method,
    validate_price_modifier,
)


def new_transaction_request(
    payment_method: PaymentMethod, additional_item: AdditionalItem | None
) -> TransactionRequest:
    return TransactionRequest(
        customerId="1",
        price=Decimal("123"),
        priceModifier=Decimal("1.0"),
        paymentMethod=payment_method,
        datetime=datetime.now(),
        additionalItem=additional_item,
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
        *[(pm, CARD_ITEM, True) for pm in ["VISA", "MASTERCARD", "AMEX", "JCB"]],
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
        ],
    ],
)
def test_validate_request_method(payment_method, additional_item, should_pass):
    if should_pass:
        validate_method(new_transaction_request(payment_method, additional_item))
    else:
        with pytest.raises(TransactionValidationError):
            validate_method(new_transaction_request(payment_method, additional_item))


def new_transaction_with_pricemod(
    payment_method: PaymentMethod, price_modifier: str
) -> TransactionRequest:
    return TransactionRequest(
        customerId="1",
        price=Decimal("100.00"),
        priceModifier=Decimal(price_modifier),
        paymentMethod=payment_method,
        datetime=datetime.now(),
        additionalItem=None,
    )


def generate_range(
    payment_method: PaymentMethod, min_val: Decimal, max_val: Decimal, n: int
):
    if n < 2:
        raise ValueError("n must be >= 2 to span the range")

    cases = []

    # inside range (inclusive)
    step = (max_val - min_val) / (n - 1)
    for i in range(n):
        value = min_val + step * i
        cases.append((payment_method, value, True))

    # outside range
    epsilon = Decimal("0.01")
    cases.append((payment_method, min_val - epsilon, False))
    cases.append((payment_method, max_val + epsilon, False))

    return cases


@pytest.mark.parametrize(
    "payment_method, pricemod, should_pass",
    [
        *generate_range(PaymentMethod.CASH, Decimal("0.9"), Decimal("1.0"), 5),
        *generate_range(
            PaymentMethod.CASH_ON_DELIVERY, Decimal("1.0"), Decimal("1.02"), 5
        ),
        *generate_range(PaymentMethod.VISA, Decimal("0.95"), Decimal("1.0"), 5),
        *generate_range(PaymentMethod.MASTERCARD, Decimal("0.95"), Decimal("1.0"), 5),
        *generate_range(PaymentMethod.AMEX, Decimal("0.98"), Decimal("1.01"), 5),
        *generate_range(PaymentMethod.JCB, Decimal("0.95"), Decimal("1.0"), 5),
        *generate_range(PaymentMethod.LINE_PAY, Decimal("1.0"), Decimal("1.0"), 2),
        *generate_range(PaymentMethod.PAYPAY, Decimal("1.0"), Decimal("1.0"), 2),
        *generate_range(PaymentMethod.POINTS, Decimal("1.0"), Decimal("1.0"), 2),
        *generate_range(PaymentMethod.GRAB_PAY, Decimal("1.0"), Decimal("1.0"), 2),
        *generate_range(PaymentMethod.BANK_TRANSFER, Decimal("1.0"), Decimal("1.0"), 2),
        *generate_range(PaymentMethod.CHEQUE, Decimal("0.9"), Decimal("1.0"), 5),
    ],
)
def test_validate_price_modifier(payment_method, pricemod, should_pass):
    if should_pass:
        validate_price_modifier(new_transaction_with_pricemod(payment_method, pricemod))
    else:
        with pytest.raises(TransactionValidationError):
            validate_price_modifier(
                new_transaction_with_pricemod(payment_method, pricemod)
            )


def new_list_transactions_request(
    start_date: str, end_date: str
) -> ListTransactionsRequest:
    return ListTransactionsRequest(
        startDateTime=datetime.fromisoformat(start_date),
        endDateTime=datetime.fromisoformat(end_date),
    )


@pytest.mark.parametrize(
    "start_date, end_date, should_pass",
    [
        ("2022-09-01T00:00:00Z", "2022-09-01T23:59:59Z", True),
        ("2022-09-01T00:00:00Z", "2022-09-01T00:00:00Z", True),
        ("2022-09-01T01:00:00Z", "2022-09-01T00:00:00Z", False),
    ],
)
def test_list_transactions_request(start_date, end_date, should_pass):
    if should_pass:
        validate_list_request(new_list_transactions_request(start_date, end_date))
    else:
        with pytest.raises(ValueError):
            validate_list_request(new_list_transactions_request(start_date, end_date))
