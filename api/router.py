from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.validate import validate_list_request, validate_post_request, TransactionValidationError
from domain.price import get_points_mod
from db.session import get_db
from db.repositories.transaction import TransactionRepository
from api.graphql.router import graphql_app

from api.schemas import (
    ListTransactionsResponseItem,
    TransactionRequest,
    TransactionResponse,
    ListTransactionsRequest,
    ListTransactionsResponse,
)

router = APIRouter()
router.include_router(graphql_app, prefix="/graphql")

@router.post(
    "/transactions",
    response_model=TransactionResponse
)
async def create_transaction(
        req: TransactionRequest,
        db: AsyncSession = Depends(get_db),
    ):
    try:
        validate_post_request(req)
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
    
@router.get(
    "/transactions",
    response_model=ListTransactionsResponse
)
async def list_transactions(
        req: ListTransactionsRequest = Depends(),
        db: AsyncSession = Depends(get_db),
    ):

    try:
        validate_list_request(req)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    repo = TransactionRepository(db)
    rows = await repo.aggregate_by_hour(req.startDateTime, req.endDateTime)
    sales = [
        ListTransactionsResponseItem(
            datetime=hour,
            sales=sales,
            points=points,
        )
        for hour, sales, points in rows
    ]

    return ListTransactionsResponse(sales=sales)

