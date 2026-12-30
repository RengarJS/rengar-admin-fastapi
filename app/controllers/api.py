from fastapi import APIRouter, Depends

from app.core.const import StatusEnum
from app.deps.auth import UserInfo, check_api
from app.schemas.api import (
    ApiAddRequest,
    ApiDetailResponse,
    ApiEditRequest,
    ApiListEnabledRequest,
    ApiListPageRequest,
)
from app.schemas.base import BasePageResponse, BasePrimaryKeyRequest
from app.services import ApiService, get_api_service
from app.utils.response import ApiResponse

router = APIRouter(
    prefix="/api",
    tags=["接口"],
)


@router.post("/add", summary="新增接口", response_model=ApiResponse[bool])
async def add(
    data: ApiAddRequest,
    api_service: ApiService = Depends(get_api_service),
    current_user: UserInfo = Depends(check_api),
):
    return api_service.create(data)


@router.post(
    "/list/page",
    summary="接口列表",
    response_model=ApiResponse[BasePageResponse[ApiDetailResponse]],
)
async def list_page(
    data: ApiListPageRequest,
    api_service: ApiService = Depends(get_api_service),
    current_user: UserInfo = Depends(check_api),
):
    return api_service.list_page(data)


@router.post(
    "/detail", summary="接口详情", response_model=ApiResponse[ApiDetailResponse]
)
async def detail(
    data: BasePrimaryKeyRequest,
    api_service: ApiService = Depends(get_api_service),
    current_user: UserInfo = Depends(check_api),
):
    return api_service.detail(data.id)


@router.post("/edit", summary="更新接口", response_model=ApiResponse[bool])
async def update(
    data: ApiEditRequest,
    api_service: ApiService = Depends(get_api_service),
    current_user: UserInfo = Depends(check_api),
):
    return api_service.update(data)


@router.post("/delete", summary="删除接口", response_model=ApiResponse[bool])
async def remove(
    data: BasePrimaryKeyRequest,
    api_service: ApiService = Depends(get_api_service),
    current_user: UserInfo = Depends(check_api),
):
    return api_service.remove(data.id)


@router.post(
    "/list/enabled",
    summary="获取启用的接口",
    response_model=ApiResponse[list[ApiDetailResponse]],
)
def enabled_list(
    api_service: ApiService = Depends(get_api_service),
    current_user: UserInfo = Depends(check_api),
):
    return api_service.list(query=ApiListEnabledRequest(status=StatusEnum.enabled))
