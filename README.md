# Takehome assignment

Design a http + graphql service that given payment method calculates price + points, logs them to db, then aggregates sales/points by hour.

Tech stack:

- FastAPI for REST in /api
- Strawberry for graphql
- SqlAlchemy 2.0 + asyncpg
- Postgres
- Alembic for migrations
- PriceMods configured in `config/pricemods.csv`

## How to add a new payment option

1. edit `config/pricemods.csv`

```csv
name,minmod,maxmod,pointsmod
...
BANK_TRANSFER,1.0,1.0,0
CHEQUE,0.9,1.0,0
NEW_METHOD,1.0,1.0,0
```

2. edit `domain/types.py` 

```py
class PaymentMethod(str, Enum):
    ...
    BANK_TRANSFER = "BANK_TRANSFER"
    CHEQUE = "CHEQUE"
    NEW_METHOD = "NEW_METHOD"
```

3. if your payment option needs to have `Additional items` in request

Modify `api/schemas.py`

```py
# define what the field should look like
class NewAdditionalItemCourier(BaseModel):
    new_field: Literal["Courier1", "Courier2"]

AdditionalItem = Union[
    ...
    AdditionalItemCheque,
    AdditionalItemBank,
    NewAdditionalItemCourier, # add in AdditionalItem type
]

# enforce NEW_METHOD to validate
ADDITIONAL_ITEMS: dict[PaymentMethod, Type[BaseModel]] = {
    "BANK_TRANSFER": AdditionalItemBank,
    "NEW_METHOD": NewAdditionalItemCourier
}
```

Modify `api/graphql/schema.py`

```py
@strawberry.input
class AdditionalItemInputGQL:
    ...
    cheque_no: str | None = None
    courier: str | None = None
    new_field: str | None = None
```

Your additional item will be serialized in postgres as JSON.

# TODO:
1. remove creds from compose
2. Add indexes on dates in postgres