import strawberry
from strawberry.experimental.pydantic import (
    type as pydantic_type,
    input as pydantic_input,
)
from api.schemas import ListTransactionsResponseItem, TransactionRequest, TransactionResponse, ListTransactionsRequest, ListTransactionsResponse
from strawberry.types import Info
from sqlalchemy.ext.asyncio import AsyncSession

from usecases.create_transaction import CreateTransactionUseCase
from usecases.list_transactions_by_hour import ListTransactionsByHourUseCase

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
        db: AsyncSession = info.context["db"]

        usecase = CreateTransactionUseCase(db)
        result = await usecase.execute(req)

        return TransactionResponseGQL.from_pydantic(
            TransactionResponse(finalPrice=result.final_price, points=result.points)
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
        db: AsyncSession = info.context["db"]
        usecase = ListTransactionsByHourUseCase(db)
        result = await usecase.execute(req)

        return ListTransactionResponseGQL.from_pydantic(
            result
        )
