"""Pydantic schemas = input validation + response shapes."""
import re
from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

Status = Literal["Available", "In Use", "Under Maintenance", "Out of Service"]
Role = Literal["admin", "employee"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$|^[^@\s]+@[^@\s]+$")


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


# ---------- Auth / Users ----------
class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=100)  # username OR email
    password: str = Field(min_length=1, max_length=200)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    role: Role
    is_active: bool
    created_at: datetime


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(max_length=100)
    password: str = Field(min_length=8, max_length=128)
    role: Role = "employee"

    @field_validator("username")
    @classmethod
    def v_username(cls, v):
        v = v.strip()
        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,50}", v):
            raise ValueError("letters, digits, _ . - only")
        return v

    @field_validator("email")
    @classmethod
    def v_email(cls, v):
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("invalid email")
        return v


class UserUpdate(BaseModel):
    role: Optional[Role] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(default=None, min_length=8, max_length=128)
