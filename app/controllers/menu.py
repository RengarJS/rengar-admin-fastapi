from app.services import MenuService
from fastapi import APIRouter, Depends

from app.services import get_menu_service
from app.schemas.menu import (
    MenuAddRequest,
    MenuEditRequest,
    MenuButtonListRequest,
    MenuTreeResponse,
    MenuDetailResponse,
    MenuButtonListResponse,
)
from app.deps.auth import check_permission, UserInfo
from app.schemas.base import BasePrimaryKeyRequest
from app.utils.response import ApiResponse

router = APIRouter(
    prefix="/menu",
    tags=["菜单"],
)


@router.post("/add", summary="新增菜单", response_model=ApiResponse[bool])
async def add(
    data: MenuAddRequest,
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.add(data)


@router.post(
    "/tree", summary="菜单树", response_model=ApiResponse[list[MenuTreeResponse]]
)
async def tree(
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.tree()


@router.post("/edit", summary="更新菜单", response_model=ApiResponse[bool])
async def update(
    data: MenuEditRequest,
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.update(data)


@router.post(
    "/detail", summary="菜单详情", response_model=ApiResponse[MenuDetailResponse]
)
async def detail(
    data: BasePrimaryKeyRequest,
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.detail(data.id)


@router.post("/delete", summary="删除菜单", response_model=ApiResponse[bool])
async def remove(
    data: BasePrimaryKeyRequest,
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.remove(data.id)


@router.post(
    "/button/list",
    summary="根据菜单ID查询子按钮",
    response_model=ApiResponse[list[MenuButtonListResponse]],
)
async def button_list(
    data: MenuButtonListRequest,
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.buttons(data)


@router.post(
    "/button/tree/enabled",
    summary="获取已启用的菜单按钮树",
    response_model=ApiResponse[list[MenuTreeResponse]],
)
async def button_tree_enabled(
    menu_service: MenuService = Depends(get_menu_service),
    current_user: UserInfo = Depends(check_permission),
):
    return menu_service.enabled_tree()
