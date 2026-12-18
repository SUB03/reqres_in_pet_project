import os
from typing import Optional, Tuple
from schemas.record_schema import Product, CreateRecordResponse

import requests

class ReqresWrapper:
    def __init__(self, url, api_key, project_id):
        self.url=url
        self.api_key=api_key
        self.project_id=project_id
        self.headers={"x-api-key": self.api_key}

    def list_records(self) -> requests.Response:
        r = requests.get(
            f"{self.url}/collections/products/records?project_id={self.project_id}",
            headers=self.headers
        )
        return r

    def get_record(self, record_id) -> requests.Response:
        r = requests.get(
            f"{self.url}/collections/products/records/{record_id}?project_id={self.project_id}",
            headers=self.headers
        )
        return r

    def create_record(
            self,
            product: Product
        ) -> requests.Response:

        r = requests.post(
            f"{self.url}/collections/products/records?project_id={self.project_id}",
            headers=self.headers,
            json={"data": product.model_dump(exclude_none=True)}
        )
        return r

    def update_record(
            self,
            record_id: str | int,
            name: Optional[str] = None,
            price: Optional[float] = None,
            category: Optional[str] = None,
            in_stock: Optional[bool] = None
        ) -> requests.Response:

        data = {
            "data": {
                k: v for k, v in {
                    "name": name,
                    "price": price,
                    "category": category,
                    "in_stock": in_stock,
                }.items() if v is not None
            }
        }

        r = requests.put(
            f"{self.url}/collections/products/records/{record_id}?project_id={self.project_id}",
            headers=self.headers,
            json=data
        )
        return r

    def delete_record(self, record_id) -> requests.Response:
        r = requests.delete(
            f"{self.url}/collections/products/records/{record_id}?project_id={self.project_id}",
            headers=self.headers
        )
        return r
        


if __name__ == "__main__":
    w = ReqresWrapper(
        url        = os.environ["api_url"],
        api_key    = os.environ["api_key"],
        project_id = os.environ["project_id"]
    )
    print(w.list_records())
