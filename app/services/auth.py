from app.core.db import SessionDep
from app.core.redis import redis_client
from app.utils.response import ResponseUtil, ApiResponse
from fastapi import HTTPException, status
from app.models import UserModel
from app.schemas.auth import (
    AuthLoginRequest,
    AuthLoginResponse,
    AuthDetailResponse,
    AuthPasswordRequest,
)
from app.core.config import settings
from sqlmodel import select
from app.utils.password import verify_password, get_password_hash
from app.utils.jwt import create_token, invalidate_tokens
from app.deps.auth import UserInfo
from app.models.user_role import UserRoleModel
from app.models.role_menu import RoleMenuModel
from app.models.menu import MenuModel
from app.models.role import RoleModel
from app.core.const import StatusEnum

# 新增导入
from app.services.captcha import CaptchaService

SECRET_KEY = settings.token_secret_key


class AuthService:
    def __init__(
        self,
        session: SessionDep,
    ):
        self.session = session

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

        user = self.verify_user(data.username, data.password)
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

        # 查询用户关联的角色
        user_roles = self.session.exec(
            select(UserRoleModel.role_id).where(UserRoleModel.user_id == user.id)
        ).all()

        # 检查用户是否为管理员
        is_admin = False
        if user_roles:
            admin_roles = self.session.exec(
                select(RoleModel.id).where(
                    RoleModel.is_admin,
                    RoleModel.status == StatusEnum.enabled,
                    RoleModel.id.in_(user_roles),
                )
            ).all()
            is_admin = len(admin_roles) > 0

        if is_admin:
            # 如果是管理员，获取所有已启用的菜单code
            all_menus = self.session.exec(
                select(MenuModel.code).where(MenuModel.status == StatusEnum.enabled)
            ).all()
            menu_codes = list(set(all_menus))  # 去重
        else:
            # 查询角色关联的菜单
            if user_roles:
                menu_ids = self.session.exec(
                    select(RoleMenuModel.menu_id).where(
                        RoleMenuModel.role_id.in_(user_roles)
                    )
                ).all()

                # 查询菜单的code
                if menu_ids:
                    menus = self.session.exec(
                        select(MenuModel.code).where(MenuModel.id.in_(menu_ids))
                    ).all()
                    # 对菜单codes进行去重处理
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

        # 验证原密码是否正确
        if not verify_password(data.old_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误"
            )

        # 更新密码
        user.password = get_password_hash(data.new_password)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)

        # 使用户的所有token失效
        invalidate_tokens(user.id)

        # 清除用户详情缓存
        try:
            redis_client.delete(f"user_detail:{user.id}")
        except Exception:
            pass

        return ResponseUtil.success(True)
