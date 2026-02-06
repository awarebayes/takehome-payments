from fastapi import Depends
import strawberry
from datetime import datetime
from decimal import Decimal
from strawberry.fastapi import GraphQLRouter
from strawberry.experimental.pydantic import (
    type as pydantic_type,
    input as pydantic_input,
)
from api.schemas import ListTransactionsResponseItem, TransactionRequest, TransactionResponse, ListTransactionsRequest, ListTransactionsResponse
from typing import Union

from api.validate import validate_list_request, validate_post_request
from db.repositories.transaction import TransactionRepository
from db.session import get_db
from domain.price import get_points_mod
from strawberry.types import Info
from sqlalchemy.ext.asyncio import AsyncSession


@pydantic_type(model=ListTransactionsResponseItem, all_fields=True)
class ListTransactionsResponseItemGQL:
    pass

@strawberry.input
class AdditionalItemInputGQL:
    last4: str | None = None
    bank: str | None = None
    account_no: str | None = None
    cheque_no: str | None = None
    courier: str | None = None

@pydantic_input(model=TransactionRequest, fields=["customerId", "price", "priceModifier", "paymentMethod", "datetime"])
class TransactionRequestGQL:
    additionalItem: AdditionalItemInputGQL | None = None

@pydantic_type(model=TransactionResponse, all_fields=True)
class TransactionResponseGQL:
    pass

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_transaction(
        self,
        info: Info,
        input: TransactionRequestGQL
    ) -> TransactionResponseGQL:
        req = input.to_pydantic()

        validate_post_request(req)

        new_price = req.priceModifier * req.price
        points = int(req.price * get_points_mod(req.paymentMethod))
        db: AsyncSession = info.context["db"]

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

        return TransactionResponseGQL.from_pydantic(
            TransactionResponse(finalPrice=new_price, points=points)
        )

@pydantic_input(model=ListTransactionsRequest, all_fields=True)
class ListTransactionRequestGQL:
    pass

@pydantic_type(model=ListTransactionsResponse, all_fields=True)
class ListTransactionResponseGQL:
    pass
    
@strawberry.type
class Query:
    @strawberry.field
    async def transactions_by_hour(
        self,
        info: Info,
        input: ListTransactionRequestGQL
    ) -> ListTransactionResponseGQL:
        req = input.to_pydantic()
        validate_list_request(req)
        
        db: AsyncSession = info.context["db"]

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

        return ListTransactionResponseGQL.from_pydantic(
            ListTransactionsResponse(sales=sales)
        )
    
async def get_context(
    db: AsyncSession = Depends(get_db),
):
    return {
        "db": db,
    }
    
schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema, context_getter=get_context)
