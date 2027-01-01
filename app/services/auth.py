from fastapi import HTTPException, status
from sqlmodel import select

from app.core.const import StatusEnum
from app.core.db import SessionDep
from app.deps.auth import UserInfo
from app.models import UserModel
from app.models.menu import MenuModel
from app.models.role import RoleModel
from app.models.role_menu import RoleMenuModel
from app.models.user_role import UserRoleModel
from app.schemas.auth import (
    AuthDetailResponse,
    AuthLoginRequest,
    AuthLoginResponse,
    AuthPasswordRequest,
    AuthPublicKeyResponse,
)
from app.services.captcha import CaptchaService
from app.utils.crypto import decrypt_password, get_public_key
from app.utils.token import create_token, invalidate_tokens
from app.utils.password import get_password_hash, verify_password
from app.utils.response import ApiResponse, ResponseUtil


class AuthService:
    def __init__(
        self,
        session: SessionDep,
    ):
        self.session = session

    def get_public_key(self) -> ApiResponse[AuthPublicKeyResponse]:
        return ResponseUtil.success(AuthPublicKeyResponse(public_key=get_public_key()))

    def verify_user(self, username: str, password: str) -> UserModel | None:
        statement = select(UserModel).where(UserModel.username == username)
        user = self.session.exec(statement).first()
        if user is None:
            return None
        if not verify_password(password, user.password):
            return None
        return user

    def login(self, data: AuthLoginRequest) -> ApiResponse[AuthLoginResponse]:
        # 校验一次性滑块验证凭证
        captcha_service = CaptchaService()
        try:
            captcha_service.consume_captcha_token(data.captcha_token)
        except HTTPException:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码已失效，请重新验证",
            )

        plain_password = decrypt_password(
            data.password, min_length=6, max_length=24, field_name="密码"
        )

        user = self.verify_user(data.username, plain_password)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="用户名或密码错误"
            )

        # 检查用户状态，禁用状态的用户不允许登录
        if user.status == StatusEnum.disabled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="用户已被禁用，无法登录"
            )

        token = create_token(user)
        return ResponseUtil.success(AuthLoginResponse(token=token))

    def detail(self, current_user: UserInfo) -> ApiResponse[AuthDetailResponse]:
        user = self.session.get(UserModel, current_user.id)

        # 默认菜单code列表
        menu_codes = []

        # 查询用户关联且处于启用状态的角色
        user_roles = self.session.exec(
            select(UserRoleModel.role_id).where(UserRoleModel.user_id == user.id)
        ).all()

        enabled_roles = []
        if user_roles:
            enabled_roles = self.session.exec(
                select(RoleModel).where(
                    RoleModel.id.in_(user_roles),
                    RoleModel.status == StatusEnum.enabled,
                )
            ).all()

        is_admin = any(role.is_admin for role in enabled_roles)

        if is_admin:
            # 如果是管理员，获取所有已启用的菜单code
            all_menus = self.session.exec(
                select(MenuModel.code).where(MenuModel.status == StatusEnum.enabled)
            ).all()
            menu_codes = list(set(all_menus))  # 去重
        elif enabled_roles:
            enabled_role_ids = [role.id for role in enabled_roles]
            menu_ids = self.session.exec(
                select(RoleMenuModel.menu_id).where(
                    RoleMenuModel.role_id.in_(enabled_role_ids)
                )
            ).all()

            if menu_ids:
                menus = self.session.exec(
                    select(MenuModel.code).where(
                        MenuModel.id.in_(menu_ids),
                        MenuModel.status == StatusEnum.enabled,
                    )
                ).all()
                menu_codes = list(set(menus))

        user_response = AuthDetailResponse(
            id=user.id, username=user.username, codes=menu_codes
        )

        return ResponseUtil.success(user_response)

    def logout(self, current_user: UserInfo) -> ApiResponse[bool]:
        """
        用户登出，使用户的所有token失效
        """
        invalidate_tokens(current_user.id)
        return ResponseUtil.success(True)

    def change_password(
        self, data: AuthPasswordRequest, current_user: UserInfo
    ) -> ApiResponse[bool]:
        # 查找要更新密码的用户
        user = self.session.get(UserModel, current_user.id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
            )

        old_password = decrypt_password(
            data.old_password, min_length=6, max_length=24, field_name="旧密码"
        )
        new_password = decrypt_password(
            data.new_password, min_length=6, max_length=24, field_name="新密码"
        )

        # 验证原密码是否正确
        if not verify_password(old_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误"
            )

        # 更新密码
        user.password = get_password_hash(new_password)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)

        # 使用户的所有token失效
        invalidate_tokens(user.id)

        return ResponseUtil.success(True)
