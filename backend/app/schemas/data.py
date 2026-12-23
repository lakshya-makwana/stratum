from datetime import date
from uuid import UUID

from pydantic import BaseModel


class Summary(BaseModel):
    id: UUID
    name: str
    source: str
    row_count: int
    date_min: date
    date_max: date


class Listing(BaseModel):
    items: list[Summary]


class Check(BaseModel):
    label: str
    severity: str
    count: int
    examples: list[int]


class Quality(BaseModel):
    checks: list[Check]
    rejected: list[int]
    accepted: int
    merges: dict[str, str]


class Preview(BaseModel):
    columns: list[str]
    sample: list[list[str]]
    mapping: dict[str, str]


class Detail(Summary):
    quality: Quality
    capabilities: dict[str, int | bool]
    categories: dict[str, str]
    revenue_categories: list[str]
