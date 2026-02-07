# Parsing of TransactionRequest
from typing import Type

from api.schemas import TransactionRequest, ADDITIONAL_ITEMS, ListTransactionsRequest
from domain.price import get_price_mod_min, get_price_mod_max
from domain.pricemods import get_pricemods
from decimal import Decimal


class TransactionValidationError(Exception):
    pass


def validate_method(req: TransactionRequest):
    if req.paymentMethod not in get_pricemods():
        raise TransactionValidationError(f"Unknown payment method: {req.paymentMethod}")

    needs_item_validation = req.paymentMethod in ADDITIONAL_ITEMS
    if needs_item_validation and not isinstance(
        req.additionalItem, ADDITIONAL_ITEMS[req.paymentMethod]
    ):
        raise TransactionValidationError(
            f"{req.paymentMethod} needs additional item in the request"
        )
    if not needs_item_validation and req.additionalItem is not None:
        raise TransactionValidationError(
            f"{req.paymentMethod} needs not additional items"
        )


def validate_price_modifier(req: TransactionRequest):
    if req.priceModifier < get_price_mod_min(req.paymentMethod):
        raise TransactionValidationError("Price modifier too low")

    if req.priceModifier > get_price_mod_max(req.paymentMethod):
        raise TransactionValidationError("Price modifier too high")


def validate_price(req: TransactionRequest):
    if req.price <= Decimal("0"):
        raise TransactionValidationError("Price should be greater or equal to zero")


def validate_post_request(req: TransactionRequest):
    validate_method(req)
    validate_price_modifier(req)
    validate_price(req)


def validate_list_request(req: ListTransactionsRequest):
    if req.startDateTime > req.endDateTime:
        raise ValueError("Start should be before end")
