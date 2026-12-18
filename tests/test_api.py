import pytest, uuid
from pydantic import ValidationError
from schemas.record_schema import (
    Product, 
    ListRecordsResponse,
    GetRecordResponse,
    CreateRecordResponse
)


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
def test_create_record_invalid(name, price, category, in_stock):
    with pytest.raises(ValidationError):
        product = Product(
            name=name,
            price=price,
            category=category,
            in_stock=in_stock
        )

def test_get_record_valid(reqres_api, created_record):
    product = Product(
        name="example",
        price=99.9,
        category="example",
        in_stock=True,
    )
    create_res = created_record(product)
    created = CreateRecordResponse.model_validate(create_res.json()).data

    get_res = reqres_api.get_record(created.id)
    assert get_res.ok

    fetched = GetRecordRespone.model_validate(get_res.json()).data
    assert fetched.id == created.id
    assert fetched.data == product

def test_get_record_not_found(reqres_api):
    random_id = uuid.uuid4()
    get_res = reqres_api.get_record(random_id)

    assert get_res.status_code == 404

def test_update_record_valid(reqres_api, created_record):
    initial = Product(
        name="Leather Notebook",
        price=24.0,
        category="Stationery",
        in_stock=True,
    )
    create_res = created_record(initial)
    created = CreateRecordResponse.model_validate(create_res.json()).data

    updated_product = Product(
        name="Hardcover Notebook",
        price=35.5,
        category="Office",
        in_stock=False,
    )
    update_res = reqres_api.update_record(created.id, updated_product)
    assert update_res.ok

    updated = CreateRecordResponse.model_validate(update_res.json()).data
    assert updated.id == created.id
    assert updated.data == updated_product
    assert updated.updated_at >= created.updated_at

    get_res = reqres_api.get_record(created.id)
    assert get_res.ok
    fetched = CreateRecordResponse.model_validate(get_res.json()).data
    assert fetched.data == updated_product


def test_update_record_not_found(reqres_api):
    random_id = uuid.uuid4()
    product = Product(
        name="Ghost Item",
        price=10.0,
        category="None",
        in_stock=False,
    )
    update_res = reqres_api.update_record(random_id, product)

    assert update_res.status_code == 404

def test_delete_record_valid(reqres_api):
    product = Product(
        name="Disposable Item",
        price=15.0,
        category="Temp",
        in_stock=True,
    )
    create_res = reqres_api.create_record(product)
    assert create_res.ok
    created_id = CreateRecordResponse.model_validate(create_res.json()).data.id

    delete_res = reqres_api.delete_record(created_id)
    assert delete_res.ok

    get_res = reqres_api.get_record(created_id)
    assert get_res.status_code == 404

def test_delete_record_not_found(reqres_api):
    random_id = uuid.uuid4()
    delete_res = reqres_api.delete_record(random_id)

    assert delete_res.status_code == 404

def test_list_records(reqres_api):
    response = reqres_api.list_records()
    ListRecordsResponse.model_validate(response.json())
    assert response.ok

def test_list_records_contains_created(created_record, reqres_api):
    product = Product(
        name="example",
        price=99.9,
        category="example",
        in_stock="true"
    )
    create_response = created_record(product)
    created = CreateRecordResponse.model_validate(create_response.json()).data
    assert create_response.ok

    list_response = reqres_api.list_records()
    records = ListRecordsResponse.model_validate(list_response.json()).data
    assert created in records

def test_unauthorized(reqres_api):
    r = reqres_api.list_records_no_api_key()
    assert r.status_code == 401