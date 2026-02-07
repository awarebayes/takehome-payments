from fastapi import FastAPI
from api.router import router as transactions_router

app = FastAPI(title="REST + GraphQL API")
app.include_router(
    transactions_router,
    prefix="/api",
)
