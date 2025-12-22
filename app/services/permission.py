from fastapi import HTTPException, status
from app.core.db import SessionDep
from app.models.permission import PermissionModel
from typing import List, Optional
from sqlmodel import select, text
from app.schemas.base import BasePageResponse
from app.schemas.permission import (
    PermissionAddRequest,
    PermissionEditRequest,
    PermissionListPageRequest,
    PermissionDetailResponse,
    PermissionListEnabledRequest,
)
from app.utils.response import ResponseUtil, ApiResponse
from app.utils.page import paginate, auto_build_conditions


class PermissionService:
    def __init__(self, session: SessionDep):
        self.session = session

    def sync(self, data: List[dict]):
        """
        同步权限数据到数据库。此操作会清空现有权限表并插入新数据。

        Args:
            data: 权限数据列表，每个元素是包含 name, path, code 的字典
        """
        try:
            # 清空现有权限数据
            self.session.exec(text("TRUNCATE TABLE permissions"))
            # 批量插入新数据
            self.session.bulk_insert_mappings(PermissionModel, data)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            raise e

    def create(self, data: PermissionAddRequest) -> ApiResponse[bool]:
        """
        创建权限
        """
        # 检查权限标识是否已存在
        existing = self.session.exec(
            select(PermissionModel).where(PermissionModel.path == data.path)
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"路径 '{data.path}' 已存在",
            )

        permission = PermissionModel(**data.model_dump())
        self.session.add(permission)
        self.session.commit()
        self.session.refresh(permission)
        return ResponseUtil.success(True)

    def update(self, data: PermissionEditRequest) -> ApiResponse[bool]:
        """
        更新权限
        """
        permission = self.session.get(PermissionModel, data.id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )

        # 检查权限标识是否已存在（排除自己）
        existing = self.session.exec(
            select(PermissionModel)
            .where(PermissionModel.path == data.path)
            .where(PermissionModel.id != data.id)
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"路径 '{data.path}' 已存在",
            )

        update_data = data.model_dump()
        for key, value in update_data.items():
            setattr(permission, key, value)

        self.session.commit()
        self.session.refresh(permission)
        return ResponseUtil.success(True)

    def remove(self, id: int) -> ApiResponse[bool]:
        """
        删除权限
        """
        permission = self.session.get(PermissionModel, id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )

        self.session.delete(permission)
        self.session.commit()
        return ResponseUtil.success(True)

    def detail(self, id: int) -> ApiResponse[PermissionDetailResponse]:
        """
        获取权限详情
        """
        permission = self.session.get(PermissionModel, id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )

        return ResponseUtil.success(permission)

    def list_page(
        self, page_request: PermissionListPageRequest
    ) -> ApiResponse[BasePageResponse[PermissionDetailResponse]]:
        """
        分页获取权限列表
        """
        # 使用自动构建查询条件的功能
        conditions = auto_build_conditions(PermissionModel, page_request)

        # 使用通用分页函数
        result = paginate(
            self.session,
            PermissionModel,
            page_request,
            conditions,
        )

        return ResponseUtil.success(result)

    def list(self, query: Optional[PermissionListEnabledRequest] = None):
        stmt = select(PermissionModel)
        # 如果提供了查询参数，则应用过滤条件
        if query:
            # 获取非 None 的字段
            for field, value in query.model_dump(exclude_none=True).items():
                if hasattr(PermissionModel, field):
                    stmt = stmt.where(getattr(PermissionModel, field) == value)
        data = self.session.exec(stmt).all()
        return ResponseUtil.success(data)
