from domain.types import PaymentMethod
from decimal import Decimal

def get_price_mod_min(method: PaymentMethod) -> Decimal:
    match method:
        case "CASH":
            return Decimal("0.9")
        case "CASH_ON_DELIVERY":
            return Decimal("1.0")
        case "VISA" | "MASTERCARD" | "JCB":
            return Decimal("0.95")
        case "AMEX":
            return Decimal("0.98")
        case "LINE_PAY" | "PAYPAY" | "POINTS" | "GRAB_PAY" | "BANK_TRANSFER":
            return Decimal("1.0")
        case "CHEQUE":
            return Decimal("0.9")
        case _:
            raise ValueError("Unknown payment method")

def get_price_mod_max(method: PaymentMethod) -> Decimal:
    match method:
        case "CASH":
            return Decimal("1.0")
        case "CASH_ON_DELIVERY":
            return Decimal("1.02")
        case "VISA" | "MASTERCARD" | "JCB":
            return Decimal("1.0")
        case "AMEX":
            return Decimal("1.01")
        case "LINE_PAY" | "PAYPAY" | "POINTS" | "GRAB_PAY" | "BANK_TRANSFER":
            return Decimal("1.0")
        case "CHEQUE":
            return Decimal("1.0")
        case _:
            raise ValueError("Unknown payment method")

def get_points_mod(method: PaymentMethod) -> Decimal:
    match method:
        case "CASH":
            return Decimal("0.05")
        case "CASH_ON_DELIVERY":
            return Decimal("0.05")
        case "VISA" | "MASTERCARD":
            return Decimal("0.03")
        case "AMEX":
            return Decimal("0.02")
        case "JCB":
            return Decimal("0.05")
        case "LINE_PAY" | "PAYPAY":
            return Decimal("0.01")
        case "POINTS":
            return Decimal("0")
        case "GRAB_PAY":
            return Decimal("0.01")
        case "BANK_TRANSFER" | "CHEQUE":
            return Decimal("0")
        case _:
            raise ValueError("Unknown payment method")
