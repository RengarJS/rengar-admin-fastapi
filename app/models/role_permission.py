from sqlalchemy import Index, UniqueConstraint
from sqlmodel import Field

from .base import BaseModel


class RolePermissionModel(BaseModel, table=True):
    __tablename__ = "roles_permissions"
    __table_args__ = (
        UniqueConstraint(
            "role_id",
            "permission_method",
            "permission_path",
            name="uq_roles_permissions_role_method_path",
        ),
        Index("idx_roles_permissions_role_id", "role_id"),
    )

    role_id: int = Field(nullable=False)
    permission_method: str = Field(nullable=False, default="POST", max_length=16)
    permission_path: str = Field(nullable=False, max_length=200)
