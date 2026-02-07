from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.validate import (
    TransactionValidationError,
)
from db.session import get_db
from api.graphql.router import graphql_app

from api.schemas import (
    TransactionRequest,
    TransactionResponse,
    ListTransactionsRequest,
    ListTransactionsResponse,
)
from usecases.create_transaction import CreateTransactionUseCase
from usecases.list_transactions_by_hour import ListTransactionsByHourUseCase

router = APIRouter()
router.include_router(graphql_app, prefix="/graphql")


@router.post("/transactions", response_model=TransactionResponse)
async def create_transaction(
    req: TransactionRequest,
    db: AsyncSession = Depends(get_db),
):
    usecase = CreateTransactionUseCase(db)
    try:
        result = await usecase.execute(req)
    except TransactionValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return TransactionResponse(finalPrice=result.final_price, points=result.points)


@router.get("/transactions", response_model=ListTransactionsResponse)
async def list_transactions(
    req: ListTransactionsRequest = Depends(),
    db: AsyncSession = Depends(get_db),
):
    usecase = ListTransactionsByHourUseCase(db)
    try:
        result = await usecase.execute(req)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return result
