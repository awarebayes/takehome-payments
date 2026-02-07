from dataclasses import dataclass
from domain.types import PaymentMethod as PaymentMethodKind
from decimal import Decimal
from domain.pricemods import get_pricemods


def get_price_mod_min(method: PaymentMethodKind) -> Decimal:
    return get_pricemods()[method].min_price_mod


def get_price_mod_max(method: PaymentMethodKind) -> Decimal:
    return get_pricemods()[method].max_price_mod


def get_points_mod(method: PaymentMethodKind) -> Decimal:
    return get_pricemods()[method].points_mod


@dataclass(frozen=True)
class TransactionResult:
    final_price: Decimal
    points: int


def calculate_transaction(
    price: Decimal,
    price_modifier: Decimal,
    payment_method: PaymentMethodKind,
) -> TransactionResult:
    final_price = price * price_modifier
    points = int(price * get_points_mod(payment_method))

    return TransactionResult(
        final_price=final_price,
        points=points,
    )
