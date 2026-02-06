from pydantic import ValidationError
import pytest

from api.schemas import AdditionalItemCard, AdditionalItemCourier, AdditionalItemBank, AdditionalItemCheque

@pytest.mark.parametrize(
    "last4, should_pass",
    [
        ("1234", True),
        ("12", False),
        ("12345", False),
        ("biba", False),
        ("", False),
    ],
)
def test_additional_item_card_validation(last4, should_pass):
    if should_pass:
        AdditionalItemCard(last4=last4)
    else:
        with pytest.raises(ValidationError):
            AdditionalItemCard(last4=last4)

@pytest.mark.parametrize(
    "courier, should_pass",
    [
        ("YAMATO", True),
        ("SAGAWA", True),
        ("OTHER", False),
        ("", False),
    ],
)
def test_additional_item_courier(courier, should_pass):
    if should_pass:
        AdditionalItemCourier(courier=courier)
    else:
        with pytest.raises(ValidationError):
            AdditionalItemCourier(courier=courier)

def test_additional_item_bank():
    _ = AdditionalItemBank(
        bank="KRUNG THAI",
        account_no="1234567890"
    )

def test_additional_item_cheque():
    _ = AdditionalItemCheque(
        bank="KRUNG THAI",
        cheque_no="1234567890"
    )