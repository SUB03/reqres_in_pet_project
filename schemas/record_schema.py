from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import List, Optional, Union

class Product(BaseModel):
    name: str
    price: Union[float, int]
    category: str
    in_stock: bool

class Record(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    data: Product

class CreateRecordResponse(BaseModel):
    data: Record

class GetRecordResponse(BaseModel):
    data: Record

class ListRecordsResponse(BaseModel):
    data: List[Record]
