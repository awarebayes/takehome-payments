# Parsing of TransactionRequest

from api.schemas import TransactionRequest, AdditionalItemCourier, AdditionalItemCard, AdditionalItemBank, AdditionalItemCheque
from domain.price import get_price_mod_min, get_price_mod_max

class TransactionValidationError(Exception):
    pass

def validate_request_method(req: TransactionRequest):
    if req.paymentMethod == "CASH_ON_DELIVERY":
        if not isinstance(req.additionalItem, AdditionalItemCourier):
            raise TransactionValidationError("When cash on delivery is set, additional item should be courier info")
    elif req.paymentMethod in ["VISA", "MASTERCARD", "AMEX", "JCB"]: 
        if not isinstance(req.additionalItem, AdditionalItemCard):
            raise TransactionValidationError("Card should have additional 4 last digits additional item")
    elif req.paymentMethod == "BANK_TRANSFER":
        if not isinstance(req.additionalItem, AdditionalItemBank):
            raise TransactionValidationError("Bank transfer should have bank additional item")
    elif req.paymentMethod == "CHEQUE":
        if not isinstance(req.additionalItem, AdditionalItemCheque):
            raise TransactionValidationError("Cheque should have additional item cheque")
    else:
        if req.additionalItem is not None:
            raise TransactionValidationError("Additional item should not be present if method is not in CASH_ON_DELIVERY, CARD, BANK_TRANSFER, CHEQUE")

def validate_price_modifier(req: TransactionRequest):
    if req.priceModifier < get_price_mod_min(req.paymentMethod):
        raise TransactionValidationError("Price modifier too low")
    
    if req.priceModifier > get_price_mod_max(req.paymentMethod):
        raise TransactionValidationError("Price modifier too high")

def validate_request(req: TransactionRequest):
    validate_request_method(req)
    validate_price_modifier(req)
