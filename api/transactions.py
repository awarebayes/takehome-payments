from fastapi import APIRouter
from decimal import Decimal, ROUND_HALF_UP

from api.schemas import (
    TransactionRequest,
    TransactionResponse,
)

router = APIRouter()

@router.post(
    "/transactions",
    response_model=TransactionResponse
)
async def create_transaction(req: TransactionRequest):
    pass