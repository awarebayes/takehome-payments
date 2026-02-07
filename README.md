# Takehome assignment

Design a http + graphql service that given payment method calculates price + points, logs them to db, then aggregates sales/points by hour.

Tech stack:

- Clean architecture with tests (domain, usecases,api)
- [UV](https://docs.astral.sh/uv/) for package management
- FastAPI for REST in /api
- Strawberry for graphql
- SqlAlchemy 2.0 + asyncpg
- Postgres
- Alembic for migrations
- PriceMods configured in `config/pricemods.csv`

```csv
name,minmod,maxmod,pointsmod
CASH,0.9,1.0,0.05
CASH_ON_DELIVERY,1.0,1.02,0.05
VISA,0.95,1.0,0.03
MASTERCARD,0.95,1.0,0.03
AMEX,0.98,1.01,0.02
JCB,0.95,1.0,0.05
LINE_PAY,1.0,1.0,0.01
PAYPAY,1.0,1.0,0.01
POINTS,1.0,1.0,0
GRAB_PAY,1.0,1.0,0.01
BANK_TRANSFER,1.0,1.0,0
CHEQUE,0.9,1.0,0
```

## How to run

```
git clone https://github.com/awarebayes/takehome-payments

uv sync # install uv if not installed: https://docs.astral.sh/uv/#installation
cp .example.env .env
docker compose build

# apply migrations to db
docker compose up db 
DATABASE_URL="postgresql+asyncpg://app_user:app_password@localhost:5432/app_db" uv run alembic upgrade head

# run app
docker compose up -d
```
## Mutation

You can go to `http://127.0.0.1:8000/api/graphql` for a gui or use your favorite client.

<img width="1511" height="869" alt="Image" src="https://github.com/user-attachments/assets/2b800d11-b4a4-4170-ab08-33a32141edad" />

```graphql
mutation {
  createTransaction(
    input: {
      customerId: "12345",
      price: "100.00",
      priceModifier: 0.95,
      paymentMethod: MASTERCARD,
      datetime: "2022-09-01T00:02:00Z",
      additionalItem: {
        last4: "1234"
      }
    } 
  ) {
    finalPrice,
    points
  }
}
```

```json
{
	"data": {
		"createTransaction": {
			"finalPrice": "95.0000",
			"points": 3
		}
	}
}
```

Negative price error

```json
{
	"data": null,
	"errors": [
		{
			"message": "Price should be greater or equal to zero",
			"locations": [
				{
					"line": 2,
					"column": 3
				}
			],
			"path": [
				"createTransaction"
			]
		}
	]
}
```

Bad AdditionalItem error

```json
{
	"data": null,
	"errors": [
		{
			"message": "PaymentMethod.MASTERCARD needs additional item in the request",
			"locations": [
				{
					"line": 2,
					"column": 3
				}
			],
			"path": [
				"createTransaction"
			]
		}
	]
}
```

## Query


```graphql
query {
  transactionsByHour(input: {
    startDateTime: "2022-09-01T00:00:00Z",
    endDateTime: "2022-09-01T23:59:59Z"
  }) {
    sales {
      sales
      points
      datetime
    }
  }
}
```

```json
{
	"data": {
		"transactionsByHour": {
			"sales": [
				{
					"sales": "570.00",
					"points": 18,
					"datetime": "2022-09-01T00:00:00+00:00"
				},
				{
					"sales": "95.00",
					"points": 3,
					"datetime": "2022-09-01T01:00:00+00:00"
				},
				{
					"sales": "95.00",
					"points": 3,
					"datetime": "2022-09-01T02:00:00+00:00"
				},
				{
					"sales": "95.00",
					"points": 3,
					"datetime": "2022-09-01T03:00:00+00:00"
				},
				{
					"sales": "95.00",
					"points": 3,
					"datetime": "2022-09-01T04:00:00+00:00"
				}
			]
		}
	}
}
```

# REST

```sh
curl -X POST "http://127.0.0.1:8000/api/transactions" \
  -H "Content-Type: application/json" \
  -d '{
    "customerId": "12345",
    "price": "100.00",
    "priceModifier": 0.95,
    "paymentMethod": "MASTERCARD",
    "datetime": "2022-09-01T00:00:00Z",
    "additionalItem": {
      "last4": "1234"
    }
  }'


curl -X GET \
  "http://127.0.0.1:8000/api/transactions?startDateTime=2024-09-01T00:00:00Z&endDateTime=2022-09-01T23:59:59Z" \
  -H "Accept: application/json"
```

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

## Testing

```
❯ uv run pytest
platform darwin -- Python 3.13.5, pytest-9.0.2, pluggy-1.6.0
rootdir: /Users/dev/Documents/work/takehome
configfile: pyproject.toml
plugins: anyio-4.12.1
collected 146 items

api/tests/test_schema.py [  7%]
api/tests/test_validate.py [ 74%]
domain/tests/test_price.py [100%]
```