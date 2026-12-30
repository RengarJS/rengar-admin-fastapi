from app.core.db import SessionDep
from .api import ApiService
from .auth import AuthService
from .captcha import CaptchaService
from .menu import MenuService
from .role import RoleService
from .user import UserService


def get_user_service(session: SessionDep) -> UserService:
    return UserService(session)


def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(session)


def get_menu_service(session: SessionDep) -> MenuService:
    return MenuService(session)


def get_role_service(session: SessionDep) -> RoleService:
    return RoleService(session)


def get_api_service(session: SessionDep) -> ApiService:
    return ApiService(session)


def get_captcha_service() -> CaptchaService:
    return CaptchaService()
