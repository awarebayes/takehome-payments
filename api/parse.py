# Parsing of TransactionRequest

from api.schemas import TransactionRequest, AdditionalItemCourier, AdditionalItemCard, AdditionalItemBank, AdditionalItemCheque

def parse_request(req: TransactionRequest) -> TransactionRequest:
    if req.paymentMethod == "CASH_ON_DELIVERY":
        if not isinstance(req.additionalItem, AdditionalItemCourier):
            raise ValueError("When cash on delivery is set, additional item should be courier info")
    elif req.paymentMethod in ["VISA", "MASTERCARD", "AMEX", "JCB"]: 
        if not isinstance(req.additionalItem, AdditionalItemCard):
            raise ValueError("Card should have additional 4 last digits additional item")
    elif req.paymentMethod == "BANK_TRANSFER":
        if not isinstance(req.additionalItem, AdditionalItemBank):
            raise ValueError("Bank transfer should have bank additional item")
    elif req.paymentMethod == "CHEQUE":
        if not isinstance(req.additionalItem, AdditionalItemCheque):
            raise ValueError("Cheque should have additional item cheque")
    else:
        if req.additionalItem is not None:
            raise ValueError("Additional item should not be present if method is not in CASH_ON_DELIVERY, CARD, BANK_TRANSFER, CHEQUE")
    return req
