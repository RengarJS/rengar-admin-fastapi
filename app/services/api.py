from typing import Optional

from fastapi import HTTPException, status
from sqlmodel import select

from app.core.db import SessionDep
from app.models.api import ApiModel
from app.schemas.api import (
    ApiAddRequest,
    ApiDetailResponse,
    ApiEditRequest,
    ApiListEnabledRequest,
    ApiListPageRequest,
)
from app.schemas.base import BasePageResponse
from app.utils.page import auto_build_conditions, paginate
from app.utils.response import ApiResponse, ResponseUtil


class ApiService:
    def __init__(self, session: SessionDep):
        self.session = session

    def create(self, data: ApiAddRequest) -> ApiResponse[bool]:
        """创建接口"""
        existing = self.session.exec(
            select(ApiModel).where(
                ApiModel.method == data.method,
                ApiModel.path == data.path,
            )
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"接口 '{data.method} {data.path}' 已存在",
            )

        api_record = ApiModel(**data.model_dump())
        self.session.add(api_record)
        self.session.commit()
        self.session.refresh(api_record)
        return ResponseUtil.success(True)

    def update(self, data: ApiEditRequest) -> ApiResponse[bool]:
        """更新接口"""
        api_record = self.session.get(ApiModel, data.id)
        if not api_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="接口不存在"
            )

        existing = self.session.exec(
            select(ApiModel).where(
                ApiModel.method == data.method,
                ApiModel.path == data.path,
                ApiModel.id != data.id,
            )
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"接口 '{data.method} {data.path}' 已存在",
            )

        update_data = data.model_dump()
        for key, value in update_data.items():
            setattr(api_record, key, value)

        self.session.commit()
        self.session.refresh(api_record)
        return ResponseUtil.success(True)

    def remove(self, id: int) -> ApiResponse[bool]:
        """删除接口"""
        api_record = self.session.get(ApiModel, id)
        if not api_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="接口不存在"
            )

        self.session.delete(api_record)
        self.session.commit()
        return ResponseUtil.success(True)

    def detail(self, id: int) -> ApiResponse[ApiDetailResponse]:
        """获取接口详情"""
        api_record = self.session.get(ApiModel, id)
        if not api_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="接口不存在"
            )

        return ResponseUtil.success(api_record)

    def list_page(
        self, page_request: ApiListPageRequest
    ) -> ApiResponse[BasePageResponse[ApiDetailResponse]]:
        """分页获取接口列表"""
        conditions = auto_build_conditions(ApiModel, page_request)
        result = paginate(
            self.session,
            ApiModel,
            page_request,
            conditions,
        )
        return ResponseUtil.success(result)

    def list(self, query: Optional[ApiListEnabledRequest] = None):
        stmt = select(ApiModel)
        if query:
            for field, value in query.model_dump(exclude_none=True).items():
                if hasattr(ApiModel, field):
                    stmt = stmt.where(getattr(ApiModel, field) == value)
        stmt = stmt.order_by(ApiModel.group, ApiModel.path, ApiModel.method)
        data = self.session.exec(stmt).all()
        return ResponseUtil.success(data)
