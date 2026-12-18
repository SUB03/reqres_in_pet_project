import pytest
from pydantic import ValidationError
from schemas.record_schema import CreateRecordResponse, Product

def test_create_record_valid(created_record):
    product = Product(
        name="example",
        price=99.9,
        category="example",
        in_stock="true"
    )
    response = created_record(product)
    record = CreateRecordResponse.model_validate(response.json()).data
    assert response.ok
    assert record.data.name == "example"

@pytest.mark.parametrize(["name", "price", "category", "in_stock"], [
    ("example", "number", "example", True),
    ("example", "100", "example", "bool"),
    ("example", 100, "example", None),
    ("example", 100, None, True),
    ("example", None, "example", True),
    (None, 100, "example", True)
])
def test_create_record_invalid(created_record, name, price, category, in_stock):
    with pytest.raises(ValidationError):
        product = Product(
            name=name,
            price=price,
            category=category,
            in_stock=in_stock
        )
