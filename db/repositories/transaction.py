from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime

from api.schemas import AdditionalItem
from db.models import Transaction
from domain.types import PaymentMethod
from decimal import Decimal

class TransactionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
    
    async def create(
            self,
            *,
            customer_id: str,
            payment_method: PaymentMethod,
            occured_at: datetime,
            price_original: Decimal,
            price_modifier: Decimal,
            final_price: Decimal,
            points: int,
            meta: AdditionalItem | None,
    ) -> Transaction:
        additional_dict = {}
        if meta is not None:
                additional_dict = meta.model_dump()
        txn = Transaction(
            customer_id=customer_id,
            occured_at=occured_at,
            payment_method=payment_method,
            price_original=price_original,
            price_modifier=price_modifier,
            final_price=final_price,
            points=points,
            meta=additional_dict,
        )
        self.db.add(txn)
        await self.db.commit()
        await self.db.refresh(txn)
        return txn

    async def aggregate_by_hour(
        self,
        start: datetime,
        end: datetime,
    ):
        stmt = (
            select(
                func.date_trunc("hour", Transaction.created_at).label("hour"),
                func.sum(Transaction.final_price).label("sales"),
                func.sum(Transaction.points).label("points")
            )
            .where(
                Transaction.occured_at >= start,
                Transaction.occured_at <= end,
            )
            .group_by("hour")
            .order_by("hour")
        )

        result = await self.db.execute(stmt)
        return result.all()