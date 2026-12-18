import uuid
import allure
import pytest
from pydantic import ValidationError
from schemas.record_schema import (
    Product,
    ListRecordsResponse,
    GetRecordResponse,
    CreateRecordResponse,
)


@allure.feature("Products Collection")
@allure.story("Create Record")
def test_create_record_valid(created_record):
    with allure.step("Build valid Product payload"):
        product = Product(
            name="example",
            price=99.9,
            category="example",
            in_stock=True,
        )

    with allure.step("Send POST request to create record"):
        response = created_record(product)
        assert response.ok

    with allure.step("Validate response schema and product name"):
        record = CreateRecordResponse.model_validate(response.json()).data
        assert record.data.name == "example"


@allure.feature("Products Collection")
@allure.story("Create Record")
@pytest.mark.parametrize(
    ["name", "price", "category", "in_stock"],
    [
        ("example", "number", "example", True),
        ("example", "100", "example", "bool"),
        ("example", 100, "example", None),
        ("example", 100, None, True),
        ("example", None, "example", True),
        (None, 100, "example", True),
    ],
)
def test_create_record_invalid(name, price, category, in_stock):
    with allure.step("Attempt to initialize Product with invalid fields"):
        with pytest.raises(ValidationError):
            Product(
                name=name,
                price=price,
                category=category,
                in_stock=in_stock,
            )


@allure.feature("Products Collection")
@allure.story("Get Record")
def test_get_record_valid(reqres_api, created_record):
    with allure.step("Seed a new product record"):
        product = Product(
            name="example",
            price=99.9,
            category="example",
            in_stock=True,
        )
        create_res = created_record(product)
        created = CreateRecordResponse.model_validate(create_res.json()).data

    with allure.step(f"Fetch record {created.id} via GET"):
        get_res = reqres_api.get_record(created.id)
        assert get_res.ok

    with allure.step("Verify fetched record matches created record"):
        fetched = GetRecordResponse.model_validate(get_res.json()).data
        assert fetched.id == created.id
        assert fetched.data == product


@allure.feature("Products Collection")
@allure.story("Get Record")
def test_get_record_not_found(reqres_api):
    random_id = uuid.uuid4()

    with allure.step(f"Request non-existent record {random_id}"):
        get_res = reqres_api.get_record(random_id)

    with allure.step("Verify 404 Not Found status"):
        assert get_res.status_code == 404


@allure.feature("Products Collection")
@allure.story("Update Record")
def test_update_record_valid(reqres_api, created_record):
    with allure.step("Seed initial product record"):
        initial = Product(
            name="Leather Notebook",
            price=24.0,
            category="Stationery",
            in_stock=True,
        )
        create_res = created_record(initial)
        created = CreateRecordResponse.model_validate(create_res.json()).data

    with allure.step(f"Update record {created.id} with new product data"):
        updated_product = Product(
            name="Hardcover Notebook",
            price=35.5,
            category="Office",
            in_stock=False,
        )
        update_res = reqres_api.update_record(created.id, updated_product)
        assert update_res.ok

    with allure.step("Validate update response schema and timestamp"):
        updated = CreateRecordResponse.model_validate(update_res.json()).data
        assert updated.id == created.id
        assert updated.data == updated_product
        assert updated.updated_at >= created.updated_at

    with allure.step("Confirm updated values persist via GET"):
        get_res = reqres_api.get_record(created.id)
        assert get_res.ok
        fetched = CreateRecordResponse.model_validate(get_res.json()).data
        assert fetched.data == updated_product


@allure.feature("Products Collection")
@allure.story("Update Record")
def test_update_record_not_found(reqres_api):
    random_id = uuid.uuid4()
    product = Product(
        name="Ghost Item",
        price=10.0,
        category="None",
        in_stock=False,
    )

    with allure.step(f"Attempt to update non-existent record {random_id}"):
        update_res = reqres_api.update_record(random_id, product)

    with allure.step("Verify 404 Not Found status"):
        assert update_res.status_code == 404


@allure.feature("Products Collection")
@allure.story("Delete Record")
def test_delete_record_valid(reqres_api):
    with allure.step("Create a disposable product record"):
        product = Product(
            name="Disposable Item",
            price=15.0,
            category="Temp",
            in_stock=True,
        )
        create_res = reqres_api.create_record(product)
        assert create_res.ok
        created_id = CreateRecordResponse.model_validate(create_res.json()).data.id

    with allure.step(f"Delete record {created_id}"):
        delete_res = reqres_api.delete_record(created_id)
        assert delete_res.ok

    with allure.step("Verify deleted record returns 404 on GET"):
        get_res = reqres_api.get_record(created_id)
        assert get_res.status_code == 404


@allure.feature("Products Collection")
@allure.story("Delete Record")
def test_delete_record_not_found(reqres_api):
    random_id = uuid.uuid4()

    with allure.step(f"Attempt to delete non-existent record {random_id}"):
        delete_res = reqres_api.delete_record(random_id)

    with allure.step("Verify 404 Not Found status"):
        assert delete_res.status_code == 404


@allure.feature("Products Collection")
@allure.story("List Records")
def test_list_records(reqres_api):
    with allure.step("Fetch all records from collection"):
        response = reqres_api.list_records()
        assert response.ok

    with allure.step("Validate list response schema"):
        ListRecordsResponse.model_validate(response.json())


@allure.feature("Products Collection")
@allure.story("List Records")
def test_list_records_contains_created(created_record, reqres_api):
    with allure.step("Seed a new product record"):
        product = Product(
            name="example",
            price=99.9,
            category="example",
            in_stock=True,
        )
        create_response = created_record(product)
        assert create_response.ok
        created = CreateRecordResponse.model_validate(create_response.json()).data

    with allure.step("Fetch all records and verify created record is present"):
        list_response = reqres_api.list_records()
        assert list_response.ok
        records = ListRecordsResponse.model_validate(list_response.json()).data
        assert created in records


@allure.feature("Products Collection")
@allure.story("Authorization")
def test_unauthorized(reqres_api):
    with allure.step("Request records without an API key"):
        r = reqres_api.list_records_no_api_key()

    with allure.step("Verify 401 Unauthorized status"):
        assert r.status_code == 401
