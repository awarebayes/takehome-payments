from domain.types import PaymentMethod as PaymentMethodKind
from decimal import Decimal
from domain.pricemods import get_pricemods

def get_price_mod_min(method: PaymentMethodKind) -> Decimal:
    return get_pricemods()[method].min_price_mod

def get_price_mod_max(method: PaymentMethodKind) -> Decimal:
    return get_pricemods()[method].max_price_mod

def get_points_mod(method: PaymentMethodKind) -> Decimal:
    return get_pricemods()[method].points_mod