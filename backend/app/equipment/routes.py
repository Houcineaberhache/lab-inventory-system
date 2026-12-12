"""Equipment CRUD + status management.

Rights (from the spec, "to be confirmed by the team"):
  admin    -> everything
  employee -> read + change status only
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import case, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_admin
from app.database import get_db
from app.models import Equipment, User
from app.equipment.schemas import (EquipmentCreate, EquipmentOut,
                     EquipmentPatch, Stats, StatusUpdate)

router = APIRouter(prefix="/api/equipment", tags=["equipment"])


def _get_or_404(db: Session, equipment_id: int) -> Equipment:
    item = db.get(Equipment, equipment_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Equipment not found")
    return item


def _commit(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Serial number already exists")


@router.get("", response_model=list[EquipmentOut])
def list_equipment(
    response: Response,
    q: str | None = Query(None, description="search in name"),
    category: str | None = None,
    status_: str | None = Query(None, alias="status"),
    limit: int = Query(200, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Plain JSON array (what the frontend expects). Total count is in the
    X-Total-Count response header."""
    stmt = select(Equipment)
    if q:
        stmt = stmt.where(Equipment.name.ilike(f"%{q.strip()}%"))
    if category:
        stmt = stmt.where(Equipment.category == category)
    if status_:
        stmt = stmt.where(Equipment.status == status_)
    response.headers["X-Total-Count"] = str(
        db.scalar(select(func.count()).select_from(stmt.subquery())))
    return db.scalars(stmt.order_by(Equipment.id).limit(limit).offset(offset)).all()


@router.get("/stats", response_model=Stats)
def stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Dashboard counters (computed from `equipment`, so employees can see them too)."""
    counts = dict(db.execute(select(Equipment.status, func.count()).group_by(Equipment.status)).all())
    total = sum(counts.values())
    maint = counts.get("Under Maintenance", 0)
    by_category = dict(
        db.execute(select(Equipment.category, func.count()).group_by(Equipment.category)).all()
    )
    loc_label = case(
        (or_(Equipment.location.is_(None), Equipment.location == ""), "Unknown"),
        else_=Equipment.location,
    )
    by_location = dict(
        db.execute(select(loc_label, func.count()).group_by(loc_label)).all()
    )
    return Stats(
        total=total, total_equipment=total,
        available=counts.get("Available", 0),
        in_use=counts.get("In Use", 0),
        maintenance=maint, under_maintenance=maint,
        out_of_service=counts.get("Out of Service", 0),
        by_category=by_category,
        by_location=by_location,
    )


@router.get("/categories", response_model=list[str])
def categories(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list(db.scalars(select(Equipment.category).distinct().order_by(Equipment.category)))


@router.get("/{equipment_id}", response_model=EquipmentOut)
def get_equipment(equipment_id: int, db: Session = Depends(get_db),
                  _: User = Depends(get_current_user)):
    return _get_or_404(db, equipment_id)


@router.post("", response_model=EquipmentOut, status_code=status.HTTP_201_CREATED)
def create_equipment(data: EquipmentCreate, db: Session = Depends(get_db),
                     _: User = Depends(require_admin)):
    item = Equipment(**data.model_dump())
    db.add(item)
    _commit(db)
    db.refresh(item)
    return item


@router.put("/{equipment_id}", response_model=EquipmentOut)
def update_equipment(equipment_id: int, data: EquipmentPatch,
                     db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Partial update. Admin: any field. Employee: status only (quick status change)."""
    fields = data.model_dump(exclude_unset=True)
    if set(fields) - {"status"} and user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator role required")
    for required in ("name", "category", "serial_number", "status"):
        if required in fields and fields[required] is None:
            raise HTTPException(422, f"{required} cannot be null")
    item = _get_or_404(db, equipment_id)
    for field, value in fields.items():
        setattr(item, field, value)
    _commit(db)
    db.refresh(item)
    return item


@router.patch("/{equipment_id}/status", response_model=EquipmentOut)
def change_status(equipment_id: int, data: StatusUpdate, db: Session = Depends(get_db),
                  _: User = Depends(get_current_user)):
    """Allowed for admin AND employee."""
    item = _get_or_404(db, equipment_id)
    item.status = data.status
    _commit(db)
    db.refresh(item)
    return item


@router.delete("/{equipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment(equipment_id: int, db: Session = Depends(get_db),
                     _: User = Depends(require_admin)):
    db.delete(_get_or_404(db, equipment_id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
