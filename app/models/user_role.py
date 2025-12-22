# models.py
from sqlmodel import Field
from .base import BaseModel


class UserRoleModel(BaseModel, table=True):
    __tablename__ = "users_roles"
    user_id: int = Field(nullable=False)
    role_id: int = Field(nullable=False)
