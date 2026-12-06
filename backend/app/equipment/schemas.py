"""Pydantic schemas = input validation + response shapes."""
from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

Status = Literal["Available", "In Use", "Under Maintenance", "Out of Service"]
Role = Literal["admin", "employee"]


def _clean(v: Optional[str]) -> Optional[str]:
    return v.strip() if isinstance(v, str) else v


# ---------- Equipment ----------
class EquipmentBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    description: Optional[str] = Field(default=None, max_length=255)
    serial_number: str = Field(min_length=1, max_length=100)
    status: Status = "Available"
    location: Optional[str] = Field(default=None, max_length=100)
    purchase_date: Optional[date] = None

    @field_validator("description", "location")
    @classmethod
    def strip_optional(cls, v):
        v = _clean(v)
        return v or None  # empty string -> NULL

    @field_validator("name", "category", "serial_number")
    @classmethod
    def not_blank(cls, v):
        if not v or not v.strip():
            raise ValueError("must not be blank")
        return v.strip()


class EquipmentCreate(EquipmentBase):
    pass


class EquipmentUpdate(EquipmentBase):
    """Full update (PUT): same fields as create."""


class StatusUpdate(BaseModel):
    status: Status


class EquipmentOut(EquipmentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class EquipmentPage(BaseModel):
    items: list[EquipmentOut]
    total: int
    limit: int
    offset: int


class Stats(BaseModel):
    total_equipment: int
    available: int
    in_use: int
    under_maintenance: int
    out_of_service: int
