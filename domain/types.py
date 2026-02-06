from typing import Literal

PaymentMethod = Literal[
    "CASH",
    "CASH_ON_DELIVERY",
    "VISA", 
    "MASTERCARD",
    "AMEX", 
    "JCB",
    "LINE_PAY",
    "PAYPAY",
    "POINTS",
    "GRAB_PAY",
    "BANK_TRANSFER",
    "CHEQUE",
]