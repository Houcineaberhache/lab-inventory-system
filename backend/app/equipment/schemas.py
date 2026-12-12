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


class EquipmentPatch(BaseModel):
    """PUT body used by the frontend: every field optional (partial update).
    A status-only body is allowed for employees; any other field needs admin."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    description: Optional[str] = Field(default=None, max_length=255)
    serial_number: Optional[str] = Field(default=None, min_length=1, max_length=100)
    status: Optional[Status] = None
    location: Optional[str] = Field(default=None, max_length=100)
    purchase_date: Optional[date] = None

    @field_validator("name", "category", "serial_number")
    @classmethod
    def not_blank(cls, v):
        if v is not None and not v.strip():
            raise ValueError("must not be blank")
        return v.strip() if v is not None else v

    @field_validator("description", "location")
    @classmethod
    def strip_optional(cls, v):
        v = _clean(v)
        return v or None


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
    total: int                # names used by the frontend (Aya)
    available: int
    in_use: int
    maintenance: int
    out_of_service: int
    total_equipment: int      # long names kept for the API docs / compatibility
    under_maintenance: int
    by_category: dict[str, int]
    by_location: dict[str, int]
