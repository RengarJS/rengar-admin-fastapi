from sqlalchemy import Index, UniqueConstraint
from sqlmodel import Field

from .base import BaseModel


class RoleApiModel(BaseModel, table=True):
    __tablename__ = "roles_apis"
    __table_args__ = (
        UniqueConstraint(
            "role_id",
            "api_method",
            "api_path",
            name="uq_roles_apis_role_method_path",
        ),
        Index("idx_roles_apis_role_id", "role_id"),
    )

    role_id: int = Field(nullable=False)
    api_method: str = Field(nullable=False, default="POST", max_length=16)
    api_path: str = Field(nullable=False, max_length=200)
