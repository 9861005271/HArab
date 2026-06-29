from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models import ActionType, UnitStatus, UnitType, UserRole, VersionStatus


# ---- Auth ----
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    entity_id: Optional[int] = None

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.specialist
    entity_id: Optional[int] = None


# ---- Entity ----
class EntityCreate(BaseModel):
    name: str
    code: str


class EntityOut(BaseModel):
    id: int
    name: str
    code: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- StructureVersion ----
class StructureVersionCreate(BaseModel):
    entity_id: int
    version_label: str


class StructureVersionOut(BaseModel):
    id: int
    entity_id: int
    version_label: str
    status: VersionStatus
    created_at: datetime

    class Config:
        from_attributes = True


# ---- OrgUnit ----
class OrgUnitCreate(BaseModel):
    entity_id: int
    version_id: int
    parent_id: Optional[int] = None
    name: str
    unit_type: UnitType
    code: Optional[str] = None
    job_count: int = 0
    description: Optional[str] = None
    status: UnitStatus = UnitStatus.current


class OrgUnitUpdate(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None
    unit_type: Optional[UnitType] = None
    code: Optional[str] = None
    job_count: Optional[int] = None
    description: Optional[str] = None
    status: Optional[UnitStatus] = None


class OrgUnitOut(BaseModel):
    id: int
    entity_id: int
    version_id: int
    parent_id: Optional[int]
    name: str
    unit_type: UnitType
    code: Optional[str]
    job_count: int
    description: Optional[str]
    status: UnitStatus

    class Config:
        from_attributes = True


class OrgUnitTreeNode(OrgUnitOut):
    children: list["OrgUnitTreeNode"] = Field(default_factory=list)


OrgUnitTreeNode.model_rebuild()


# ---- UnitAction ----
class UnitActionCreate(BaseModel):
    org_unit_id: int
    version_id: int
    action_type: ActionType
    related_unit_ids: Optional[list[int]] = None
    justification: Optional[str] = None


class UnitActionOut(BaseModel):
    id: int
    org_unit_id: int
    version_id: int
    action_type: ActionType
    related_unit_ids: Optional[list[int]]
    justification: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
