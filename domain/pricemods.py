from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
import csv
from functools import lru_cache

PRICEMODS_PATH = "./config/pricemods.csv"


@dataclass
class PriceMod:
    name: str
    min_price_mod: Decimal
    max_price_mod: Decimal
    points_mod: Decimal


def _load_pricemods(path: str | Path) -> dict[str, PriceMod]:
    pricemods: dict[str, PriceMod] = {}

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            name = row["name"].strip()

            pricemods[name] = PriceMod(
                name=name,
                min_price_mod=Decimal(row["minmod"]),
                max_price_mod=Decimal(row["maxmod"]),
                points_mod=Decimal(row["pointsmod"]),
            )

    return pricemods


@lru_cache(1)
def get_pricemods() -> dict[str, PriceMod]:
    return _load_pricemods(PRICEMODS_PATH)
