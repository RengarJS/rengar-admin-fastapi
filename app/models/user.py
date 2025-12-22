# models.py
from sqlmodel import Field

from app.core.const import StatusEnum
from .base import BaseModel


class UserModel(BaseModel, table=True):
    __tablename__ = "users"
    username: str = Field(unique=True, nullable=False, min_length=3, max_length=20)
    password: str = Field(nullable=False, min_length=6, max_length=128)
    status: StatusEnum = Field(nullable=False, default=StatusEnum.enabled)