from fastapi import APIRouter, Depends
from app.services import RoleService, get_role_service
from app.schemas.role import (
    RoleAddRequest,
    RoleEditRequest,
    RoleListPageRequest,
    RoleConfigMenuRequest,
    RoleDetailResponse,
)
from app.deps.auth import check_permission, UserInfo
from app.schemas.base import BasePrimaryKeyRequest, BasePageResponse
from app.utils.response import ApiResponse

router = APIRouter(
    prefix="/role",
    tags=["角色"],
)


@router.post("/add", summary="新增角色", response_model=ApiResponse[bool])
async def add(
    data: RoleAddRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.add(data)


@router.post(
    "/list/page",
    summary="角色列表",
    response_model=ApiResponse[BasePageResponse[RoleDetailResponse]],
)
async def list_page(
    data: RoleListPageRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.list_page(data)


@router.post(
    "/list/enabled",
    summary="获取已启用角色列表",
    response_model=ApiResponse[list[RoleDetailResponse]],
)
async def list_enabled_roles(
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.list_enabled()


@router.post("/config", summary="角色配置菜单", response_model=ApiResponse[bool])
async def config_role_menu(
    data: RoleConfigMenuRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.config_menu(data)


@router.post(
    "/config/detail",
    summary="获取角色配置详情",
    response_model=ApiResponse[list[int]],
)
async def get_role_config_detail(
    data: BasePrimaryKeyRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.config_detail(data.id)


@router.post(
    "/detail", summary="角色详情", response_model=ApiResponse[RoleDetailResponse]
)
async def detail(
    data: BasePrimaryKeyRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.detail(data.id)


@router.post("/edit", summary="更新角色", response_model=ApiResponse[bool])
async def update(
    data: RoleEditRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.update(data)


@router.post("/delete", summary="删除角色", response_model=ApiResponse[bool])
async def remove(
    data: BasePrimaryKeyRequest,
    role_service: RoleService = Depends(get_role_service),
    current_user: UserInfo = Depends(check_permission),
):
    return role_service.remove(data.id)
