from strawberry.fastapi import GraphQLRouter
import strawberry
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from api.graphql.schema import Query, Mutation

async def get_context(
    db: AsyncSession = Depends(get_db),
):
    return {
        "db": db,
    }
    
schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema, context_getter=get_context)