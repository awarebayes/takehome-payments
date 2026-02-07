from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from typing import Literal, Union, Annotated
from pydantic.types import StringConstraints
from typing import Type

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


class ListTransactionsRequest(BaseModel):
    startDateTime: datetime
    endDateTime: datetime


class ListTransactionsResponseItem(BaseModel):
    datetime: datetime
    sales: Decimal
    points: int


class ListTransactionsResponse(BaseModel):
    sales: list[ListTransactionsResponseItem]


ADDITIONAL_ITEMS: dict[PaymentMethod, Type[BaseModel]] = {
    PaymentMethod.CASH_ON_DELIVERY: AdditionalItemCourier,
    PaymentMethod.VISA: AdditionalItemCard,
    PaymentMethod.MASTERCARD: AdditionalItemCard,
    PaymentMethod.AMEX: AdditionalItemCard,
    PaymentMethod.JCB: AdditionalItemCard,
    PaymentMethod.BANK_TRANSFER: AdditionalItemBank,
    PaymentMethod.CHEQUE: AdditionalItemCheque,
}
