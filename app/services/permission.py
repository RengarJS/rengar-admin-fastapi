from typing import Optional

from fastapi import HTTPException, status
from sqlmodel import select

from app.core.db import SessionDep
from app.models.permission import PermissionModel
from app.schemas.base import BasePageResponse
from app.schemas.permission import (
    PermissionAddRequest,
    PermissionDetailResponse,
    PermissionEditRequest,
    PermissionListEnabledRequest,
    PermissionListPageRequest,
)
from app.utils.page import auto_build_conditions, paginate
from app.utils.response import ApiResponse, ResponseUtil


class PermissionService:
    def __init__(self, session: SessionDep):
        self.session = session

    def create(self, data: PermissionAddRequest) -> ApiResponse[bool]:
        """创建权限"""
        existing = self.session.exec(
            select(PermissionModel).where(
                PermissionModel.method == data.method,
                PermissionModel.path == data.path,
            )
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"接口 '{data.method} {data.path}' 已存在",
            )

        permission = PermissionModel(**data.model_dump())
        self.session.add(permission)
        self.session.commit()
        self.session.refresh(permission)
        return ResponseUtil.success(True)

    def update(self, data: PermissionEditRequest) -> ApiResponse[bool]:
        """更新权限"""
        permission = self.session.get(PermissionModel, data.id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )

        existing = self.session.exec(
            select(PermissionModel).where(
                PermissionModel.method == data.method,
                PermissionModel.path == data.path,
                PermissionModel.id != data.id,
            )
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"接口 '{data.method} {data.path}' 已存在",
            )

        update_data = data.model_dump()
        for key, value in update_data.items():
            setattr(permission, key, value)

        self.session.commit()
        self.session.refresh(permission)
        return ResponseUtil.success(True)

    def remove(self, id: int) -> ApiResponse[bool]:
        """删除权限"""
        permission = self.session.get(PermissionModel, id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )

        self.session.delete(permission)
        self.session.commit()
        return ResponseUtil.success(True)

    def detail(self, id: int) -> ApiResponse[PermissionDetailResponse]:
        """获取权限详情"""
        permission = self.session.get(PermissionModel, id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )

        return ResponseUtil.success(permission)

    def list_page(
        self, page_request: PermissionListPageRequest
    ) -> ApiResponse[BasePageResponse[PermissionDetailResponse]]:
        """分页获取权限列表"""
        conditions = auto_build_conditions(PermissionModel, page_request)
        result = paginate(
            self.session,
            PermissionModel,
            page_request,
            conditions,
        )
        return ResponseUtil.success(result)

    def list(self, query: Optional[PermissionListEnabledRequest] = None):
        stmt = select(PermissionModel)
        if query:
            for field, value in query.model_dump(exclude_none=True).items():
                if hasattr(PermissionModel, field):
                    stmt = stmt.where(getattr(PermissionModel, field) == value)
        stmt = stmt.order_by(
            PermissionModel.group, PermissionModel.path, PermissionModel.method
        )
        data = self.session.exec(stmt).all()
        return ResponseUtil.success(data)
