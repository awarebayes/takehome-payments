from fastapi import APIRouter, HTTPException
from decimal import Decimal, ROUND_HALF_UP
from api.validate import validate_request, TransactionValidationError
from domain.price import get_points_mod
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from db.repositories.transaction import TransactionRepository
from fastapi import Depends

from api.schemas import (
    TransactionRequest,
    TransactionResponse,
)

router = APIRouter()

@router.post(
    "/transactions",
    response_model=TransactionResponse
)
async def create_transaction(
        req: TransactionRequest,
        db: AsyncSession = Depends(get_db),
    ):
    try:
        validate_request(req)
    except TransactionValidationError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    
    
    new_price = req.priceModifier * req.price
    points = int(req.price * get_points_mod(req.paymentMethod))

    repo = TransactionRepository(db)
    await repo.create(
        customer_id=req.customerId,
        payment_method=req.paymentMethod,
        occured_at=req.datetime,
        price_original=req.price,
        price_modifier=req.priceModifier,
        final_price=new_price,
        points=points,
        meta=req.additionalItem
    )

    return TransactionResponse(finalPrice=new_price, points=points)
    
