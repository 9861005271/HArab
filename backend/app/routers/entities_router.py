from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import require_roles
from app.database import get_db
from app.models import Entity, User, UserRole
from app.schemas import EntityCreate, EntityOut

router = APIRouter(prefix="/entities", tags=["entities"])


@router.get("", response_model=list[EntityOut])
def list_entities(db: Session = Depends(get_db), _user: User = Depends(require_roles(*UserRole))):
    return db.query(Entity).order_by(Entity.name).all()


@router.post("", response_model=EntityOut)
def create_entity(
    payload: EntityCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(UserRole.admin)),
):
    existing = db.query(Entity).filter(Entity.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="رمز الجهة مستخدم مسبقاً")
    entity = Entity(name=payload.name, code=payload.code)
    db.add(entity)
    db.commit()
    db.refresh(entity)
    return entity
