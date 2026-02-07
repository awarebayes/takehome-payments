from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas import TransactionRequest
from api.validate import validate_post_request
from db.repositories.transaction import TransactionRepository
from domain.price import TransactionResult, calculate_transaction


class CreateTransactionUseCase:
    def __init__(self, db: AsyncSession):
        self.repo = TransactionRepository(db)

    async def execute(self, req: TransactionRequest) -> TransactionResult:
        # business validation
        validate_post_request(req)

        # domain logic
        result = calculate_transaction(
            price=req.price,
            price_modifier=req.priceModifier,
            payment_method=req.paymentMethod,
        )

        # persistence
        await self.repo.create(
            customer_id=req.customerId,
            payment_method=req.paymentMethod,
            occured_at=req.datetime,
            price_original=req.price,
            price_modifier=req.priceModifier,
            final_price=result.final_price,
            points=result.points,
            meta=req.additionalItem,
        )

        return result
