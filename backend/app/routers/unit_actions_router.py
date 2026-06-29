from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import require_roles
from app.database import get_db
from app.models import UnitAction, User, UserRole
from app.schemas import UnitActionCreate, UnitActionOut

router = APIRouter(prefix="/unit-actions", tags=["unit-actions"])


@router.get("", response_model=list[UnitActionOut])
def list_actions(
    version_id: int | None = None,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(*UserRole)),
):
    query = db.query(UnitAction)
    if version_id is not None:
        query = query.filter(UnitAction.version_id == version_id)
    return query.order_by(UnitAction.created_at.desc()).all()


@router.post("", response_model=UnitActionOut)
def create_action(
    payload: UnitActionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.specialist, UserRole.admin)),
):
    action = UnitAction(**payload.model_dump(), created_by=user.id)
    db.add(action)
    db.commit()
    db.refresh(action)
    return action
