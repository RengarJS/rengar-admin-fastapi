from fastapi import APIRouter, Depends
from app.core.const import StatusEnum
from app.services import PermissionService, get_permission_service
from app.schemas.permission import (
    PermissionAddRequest,
    PermissionEditRequest,
    PermissionListPageRequest,
    PermissionDetailResponse,
    PermissionListEnabledRequest,
)

from app.schemas.base import BasePrimaryKeyRequest, BasePageResponse

from app.deps.auth import check_permission, UserInfo

from app.utils.response import ApiResponse


router = APIRouter(
    prefix="/permission",
    tags=["权限"],
)


@router.post("/add", summary="新增权限", response_model=ApiResponse[bool])
async def add(
    data: PermissionAddRequest,
    permission_service: PermissionService = Depends(get_permission_service),
    current_user: UserInfo = Depends(check_permission),
):
    return permission_service.create(data)


@router.post(
    "/list/page",
    summary="权限列表",
    response_model=ApiResponse[BasePageResponse[PermissionDetailResponse]],
)
async def list_page(
    data: PermissionListPageRequest,
    permission_service: PermissionService = Depends(get_permission_service),
    current_user: UserInfo = Depends(check_permission),
):
    return permission_service.list_page(data)


@router.post(
    "/detail", summary="权限详情", response_model=ApiResponse[PermissionDetailResponse]
)
async def detail(
    data: BasePrimaryKeyRequest,
    permission_service: PermissionService = Depends(get_permission_service),
    current_user: UserInfo = Depends(check_permission),
):
    return permission_service.detail(data.id)


@router.post("/edit", summary="更新权限", response_model=ApiResponse[bool])
async def update(
    data: PermissionEditRequest,
    permission_service: PermissionService = Depends(get_permission_service),
    current_user: UserInfo = Depends(check_permission),
):
    return permission_service.update(data)


@router.post("/delete", summary="删除权限", response_model=ApiResponse[bool])
async def remove(
    data: BasePrimaryKeyRequest,
    permission_service: PermissionService = Depends(get_permission_service),
    current_user: UserInfo = Depends(check_permission),
):
    return permission_service.remove(data.id)


@router.post(
    "/list/enabled",
    summary="获取启用的权限",
    response_model=ApiResponse[list[PermissionDetailResponse]],
)
def enabled_list(
    permission_service: PermissionService = Depends(get_permission_service),
    current_user: UserInfo = Depends(check_permission),
):
    return permission_service.list(
        query=PermissionListEnabledRequest(status=StatusEnum.enabled)
    )
