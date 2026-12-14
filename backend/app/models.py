from typing import Optional
from sqlmodel import SQLModel, Field

class Phone(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    brand: str
    model: str
    model_code: str = ""
    notes: str = ""

class Part(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    part_code: str = ""
    category: str = ""
    quantity: int = 0
    unit_price: float = 0

class Compatibility(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    part_id: int
    phone_id: int
    evidence: str = ""
    confidence: str = "unverified"

class RepairJob(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer: str
    phone_model: str
    issue: str
    status: str = "جديد"
