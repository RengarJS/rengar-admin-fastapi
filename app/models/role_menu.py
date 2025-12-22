# models.py
from sqlmodel import Field
from .base import BaseModel


class RoleMenuModel(BaseModel, table=True):
    __tablename__ = "roles_menus"
    role_id: int = Field(nullable=False)
    menu_id: int = Field(nullable=False)
