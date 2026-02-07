from decimal import Decimal
import pytest

from domain.price import calculate_transaction
from domain.types import PaymentMethod


@pytest.mark.parametrize(
    "price, modifier, expected",
    [
        ("100.00", "1.00", "100.00"),
        ("100.00", "0.90", "90.00"),
        ("0.00", "1.00", "0.00"),
    ],
)
def test_calculate_transaction_boundaries(price, modifier, expected):
    result = calculate_transaction(
        price=Decimal(price),
        price_modifier=Decimal(modifier),
        payment_method=PaymentMethod.CASH,
    )

    assert result.final_price == Decimal(expected)
