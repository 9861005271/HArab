import enum
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class UserRole(str, enum.Enum):
    specialist = "specialist"
    analyst = "analyst"
    approver = "approver"
    admin = "admin"


class UnitType(str, enum.Enum):
    department = "إدارة"
    directorate = "مديرية"
    division = "قسم"


class UnitStatus(str, enum.Enum):
    current = "current"
    proposed = "proposed"
    archived = "archived"


class VersionStatus(str, enum.Enum):
    draft = "draft"
    submitted = "submitted"
    approved = "approved"


class ActionType(str, enum.Enum):
    merge = "merge"
    dissolve = "dissolve"
    create = "create"
    rename = "rename"
    modify = "modify"


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="entity")
    versions = relationship("StructureVersion", back_populates="entity")
    org_units = relationship("OrgUnit", back_populates="entity")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.specialist)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    entity = relationship("Entity", back_populates="users")


class StructureVersion(Base):
    __tablename__ = "structure_versions"

    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=False)
    version_label = Column(String(255), nullable=False)
    status = Column(Enum(VersionStatus), nullable=False, default=VersionStatus.draft)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    entity = relationship("Entity", back_populates="versions")
    org_units = relationship("OrgUnit", back_populates="version")
    actions = relationship("UnitAction", back_populates="version")


class OrgUnit(Base):
    __tablename__ = "org_units"

    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=False)
    version_id = Column(Integer, ForeignKey("structure_versions.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("org_units.id"), nullable=True)
    name = Column(String(255), nullable=False)
    unit_type = Column(Enum(UnitType), nullable=False)
    code = Column(String(50), nullable=True)
    job_count = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    status = Column(Enum(UnitStatus), nullable=False, default=UnitStatus.current)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    entity = relationship("Entity", back_populates="org_units")
    version = relationship("StructureVersion", back_populates="org_units")
    parent = relationship("OrgUnit", remote_side=[id], backref="children")
    actions = relationship("UnitAction", back_populates="org_unit")


class UnitAction(Base):
    __tablename__ = "unit_actions"

    id = Column(Integer, primary_key=True)
    org_unit_id = Column(Integer, ForeignKey("org_units.id"), nullable=False)
    version_id = Column(Integer, ForeignKey("structure_versions.id"), nullable=False)
    action_type = Column(Enum(ActionType), nullable=False)
    related_unit_ids = Column(JSON, nullable=True)
    justification = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    org_unit = relationship("OrgUnit", back_populates="actions")
    version = relationship("StructureVersion", back_populates="actions")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=False)
    entity_id = Column(Integer, nullable=True)
    payload = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
