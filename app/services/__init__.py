from app.core.db import SessionDep
from .user import UserService
from .auth import AuthService
from .menu import MenuService
from .role import RoleService
from .permission import PermissionService
from .captcha import CaptchaService


def get_user_service(session: SessionDep) -> UserService:
    return UserService(session)


def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(session)


def get_menu_service(session: SessionDep) -> MenuService:
    return MenuService(session)


def get_role_service(session: SessionDep) -> RoleService:
    return RoleService(session)


def get_permission_service(session: SessionDep) -> PermissionService:
    return PermissionService(session)


def get_captcha_service() -> CaptchaService:
    return CaptchaService()