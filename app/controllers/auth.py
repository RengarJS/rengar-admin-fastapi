from fastapi import APIRouter, Depends
from app.services import AuthService, get_auth_service
from app.schemas.auth import (
    AuthLoginRequest,
    AuthPasswordRequest,
    AuthLoginResponse,
    AuthDetailResponse,
    AuthPublicKeyResponse,
)
from app.deps.auth import get_current_user, UserInfo
from app.utils.response import ApiResponse

router = APIRouter(
    prefix="/auth",
    tags=["授权"],
)


@router.post(
    "/public-key",
    summary="获取密码加密公钥",
    response_model=ApiResponse[AuthPublicKeyResponse],
)
def public_key(auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.get_public_key()


@router.post(
    "/login",
    summary="用户登录",
    response_model=ApiResponse[AuthLoginResponse],
)
def login(
    data: AuthLoginRequest, auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.login(data)


@router.post(
    "/detail",
    summary="根据token获取用户详情",
    response_model=ApiResponse[AuthDetailResponse],
)
def detail(
    auth_service: AuthService = Depends(get_auth_service),
    current_user: UserInfo = Depends(get_current_user),
):
    return auth_service.detail(current_user)


@router.post("/logout", summary="用户登出", response_model=ApiResponse[bool])
async def logout(
    current_user: UserInfo = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
):
    return auth_service.logout(current_user)


@router.post("/password", summary="修改当前用户密码", response_model=ApiResponse[bool])
async def change_password(
    data: AuthPasswordRequest,
    current_user: UserInfo = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
):

    return auth_service.change_password(data=data, current_user=current_user)
