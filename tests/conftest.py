import os
import pytest
from requests import Response
from api.api_wrapper import ReqresWrapper
from schemas.record_schema import Product, CreateRecordResponse

@pytest.fixture
def reqres_api():
    return ReqresWrapper(
        url        = os.environ["api_url"],
        api_key    = os.environ["api_key"],
        project_id = os.environ["project_id"]
    )

@pytest.fixture
def created_record(reqres_api: ReqresWrapper):
    created_ids = []

    def _create(product: Product) -> Response:
        response = reqres_api.create_record(product)
        if response.ok:
            created_ids.append(response.json()["data"]["id"])
        return response

    yield _create

    for record_id in created_ids:
        reqres_api.delete_record(record_id)