from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime
from typing import Literal, Union, Annotated
from pydantic.types import StringConstraints

from domain.types import PaymentMethod

Last4 = Annotated[
    str,
    StringConstraints(
        min_length=4,
        max_length=4,
        pattern=r"^\d{4}$",
    ),
]

class AdditionalItemCard(BaseModel):
    last4: Last4

class AdditionalItemBank(BaseModel):
    bank: str
    account_no: str

class AdditionalItemCheque(BaseModel):
    bank: str
    cheque_no: str

class AdditionalItemCourier(BaseModel):
    courier: Literal["YAMATO", "SAGAWA"]

AdditionalItem = Union[
    AdditionalItemCard,
    AdditionalItemCourier,
    AdditionalItemCheque,
    AdditionalItemBank,
]

class TransactionRequest(BaseModel):
    customerId: str
    price: Decimal
    priceModifier: Decimal
    paymentMethod: PaymentMethod
    datetime: datetime
    additionalItem: AdditionalItem | None = None

class TransactionResponse(BaseModel):
    finalPrice: Decimal
    points: int