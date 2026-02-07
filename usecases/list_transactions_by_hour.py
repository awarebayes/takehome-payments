from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas import (
    ListTransactionsRequest,
    ListTransactionsResponse,
    ListTransactionsResponseItem,
)
from api.validate import validate_list_request
from db.repositories.transaction import TransactionRepository


class ListTransactionsByHourUseCase:
    def __init__(self, db: AsyncSession):
        self.repo = TransactionRepository(db)

    async def execute(
        self,
        req: ListTransactionsRequest,
    ) -> ListTransactionsResponse:
        validate_list_request(req)

        rows = await self.repo.aggregate_by_hour(
            req.startDateTime,
            req.endDateTime,
        )

        sales = [
            ListTransactionsResponseItem(
                datetime=hour,
                sales=sales,
                points=points,
            )
            for hour, sales, points in rows
        ]

        return ListTransactionsResponse(sales=sales)
