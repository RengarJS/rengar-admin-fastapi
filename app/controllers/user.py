from fastapi import APIRouter, Depends
from app.services import UserService, get_user_service
from app.schemas.user import (
    UserAddRequest,
    UserEditRequest,
    UserListPageRequest,
    UserPasswordRequest,
    UserDetailResponse,
    UserPageListItem,
)

from app.schemas.base import BasePrimaryKeyRequest, BasePageResponse

from app.deps.auth import check_permission, UserInfo
from app.utils.response import ApiResponse


router = APIRouter(
    prefix="/user",
    tags=["用户"],
)


@router.post("/add", summary="新增用户", response_model=ApiResponse[bool])
async def add(
    data: UserAddRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserInfo = Depends(check_permission),
):
    return user_service.create(data)


@router.post(
    "/list/page",
    summary="用户列表",
    response_model=ApiResponse[BasePageResponse[UserPageListItem]],
)
async def list_page(
    data: UserListPageRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserInfo = Depends(check_permission),
):
    return user_service.list_page(data)


@router.post(
    "/detail", summary="用户详情", response_model=ApiResponse[UserDetailResponse]
)
async def detail(
    data: BasePrimaryKeyRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserInfo = Depends(check_permission),
):
    return user_service.detail(data.id)


@router.post("/edit", summary="更新用户", response_model=ApiResponse[bool])
async def update(
    data: UserEditRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserInfo = Depends(check_permission),
):
    return user_service.update(data)


@router.post("/password", summary="修改密码", response_model=ApiResponse[bool])
async def change_password(
    data: UserPasswordRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserInfo = Depends(check_permission),
):
    return user_service.change_password(data)


@router.post("/delete", summary="删除用户", response_model=ApiResponse[bool])
async def remove(
    data: BasePrimaryKeyRequest,
    user_service: UserService = Depends(get_user_service),
    current_user: UserInfo = Depends(check_permission),
):
    return user_service.remove(data.id)
