from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import require_roles
from app.database import get_db
from app.models import OrgUnit, User, UserRole
from app.schemas import OrgUnitCreate, OrgUnitOut, OrgUnitTreeNode, OrgUnitUpdate

router = APIRouter(prefix="/org-units", tags=["org-units"])


def _build_tree(units: list[OrgUnit]) -> list[OrgUnitTreeNode]:
    # Build each node from OrgUnitOut's own fields only, bypassing the ORM
    # `OrgUnit.children` backref (which would otherwise auto-populate the
    # Pydantic `children` field via from_attributes and cause duplicates).
    nodes: dict[int, OrgUnitTreeNode] = {
        unit.id: OrgUnitTreeNode(**OrgUnitOut.model_validate(unit).model_dump())
        for unit in units
    }
    roots: list[OrgUnitTreeNode] = []
    for unit in units:
        node = nodes[unit.id]
        if unit.parent_id and unit.parent_id in nodes:
            nodes[unit.parent_id].children.append(node)
        else:
            roots.append(node)
    return roots


@router.get("", response_model=list[OrgUnitOut])
def list_org_units(
    version_id: int | None = None,
    parent_id: int | None = None,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(*UserRole)),
):
    query = db.query(OrgUnit)
    if version_id is not None:
        query = query.filter(OrgUnit.version_id == version_id)
    if parent_id is not None:
        query = query.filter(OrgUnit.parent_id == parent_id)
    return query.order_by(OrgUnit.name).all()


@router.get("/tree", response_model=list[OrgUnitTreeNode])
def get_tree(
    version_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(*UserRole)),
):
    units = db.query(OrgUnit).filter(OrgUnit.version_id == version_id).all()
    return _build_tree(units)


@router.post("", response_model=OrgUnitOut)
def create_org_unit(
    payload: OrgUnitCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.specialist, UserRole.admin)),
):
    if payload.parent_id is not None:
        parent = db.query(OrgUnit).filter(OrgUnit.id == payload.parent_id).first()
        if not parent:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="المكون الأعلى غير موجود")
    unit = OrgUnit(**payload.model_dump(), created_by=user.id)
    db.add(unit)
    db.commit()
    db.refresh(unit)
    return unit


@router.patch("/{unit_id}", response_model=OrgUnitOut)
def update_org_unit(
    unit_id: int,
    payload: OrgUnitUpdate,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(UserRole.specialist, UserRole.admin)),
):
    unit = db.query(OrgUnit).filter(OrgUnit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="المكون غير موجود")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(unit, field, value)
    db.commit()
    db.refresh(unit)
    return unit


@router.delete("/{unit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_org_unit(
    unit_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(UserRole.specialist, UserRole.admin)),
):
    unit = db.query(OrgUnit).filter(OrgUnit.id == unit_id).first()
    if not unit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="المكون غير موجود")
    if unit.children:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="لا يمكن حذف مكون يحتوي على مكونات فرعية")
    db.delete(unit)
    db.commit()
