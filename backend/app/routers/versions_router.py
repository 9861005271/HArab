from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import require_roles
from app.database import get_db
from app.models import StructureVersion, User, UserRole, VersionStatus
from app.schemas import StructureVersionCreate, StructureVersionOut

router = APIRouter(prefix="/structure-versions", tags=["structure-versions"])


@router.get("", response_model=list[StructureVersionOut])
def list_versions(
    entity_id: int | None = None,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles(*UserRole)),
):
    query = db.query(StructureVersion)
    if entity_id is not None:
        query = query.filter(StructureVersion.entity_id == entity_id)
    return query.order_by(StructureVersion.created_at.desc()).all()


@router.post("", response_model=StructureVersionOut)
def create_version(
    payload: StructureVersionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.specialist, UserRole.admin)),
):
    version = StructureVersion(
        entity_id=payload.entity_id,
        version_label=payload.version_label,
        created_by=user.id,
    )
    db.add(version)
    db.commit()
    db.refresh(version)
    return version


@router.patch("/{version_id}/submit", response_model=StructureVersionOut)
def submit_version(
    version_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.specialist, UserRole.admin)),
):
    version = db.query(StructureVersion).filter(StructureVersion.id == version_id).first()
    if not version:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="النسخة غير موجودة")
    version.status = VersionStatus.submitted
    db.commit()
    db.refresh(version)
    return version
