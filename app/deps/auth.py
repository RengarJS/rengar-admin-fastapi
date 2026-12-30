from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import select

from app.core.const import StatusEnum
from app.core.db import SessionDep
from app.models import UserModel
from app.models.menu import MenuModel
from app.models.permission import PermissionModel
from app.models.role import RoleModel
from app.models.role_menu import RoleMenuModel
from app.models.user_role import UserRoleModel
from app.utils.jwt import TokenPayload, verify_token

# OAuth2 scheme用于从请求头中提取token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


class UserInfo:
    """用户信息"""

    id: int
    username: str
    token: str

    def __init__(self, id: int, username: str, token: str):
        self.id = id
        self.username = username
        self.token = token


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: SessionDep = None,
) -> UserInfo:
    """
    验证JWT令牌并获取用户信息

    Returns:
        UserInfo: 包含用户ID和用户名的对象

    Raises:
        HTTPException: 当用户未认证或已禁用时抛出错误
    """
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库会话未能正确初始化",
        )

    # 验证token并检查Redis有效会话状态
    current_user: Optional[TokenPayload] = verify_token(token)
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )

    # 实时检查用户是否存在且状态正常（主键查询，保证强一致）
    user = session.get(UserModel, current_user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    if user.status == StatusEnum.disabled:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户已被禁用",
        )

    return UserInfo(current_user.id, current_user.username, token)


def check_permission(
    request: Request,
    current_user: UserInfo = Depends(get_current_user),
    session: SessionDep = None,
) -> UserInfo:
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库会话未能正确初始化",
        )

    route = request.scope.get("route")
    if route is None:
        return current_user

    permission_path = route.path

    # 查找用户的角色
    user_roles = session.exec(
        select(UserRoleModel.role_id).where(UserRoleModel.user_id == current_user.id)
    ).all()

    # 检查用户是否为超级管理员(角色设置了is_admin=True)
    if user_roles:
        admin_roles = session.exec(
            select(RoleModel.id).where(
                RoleModel.id.in_(user_roles),
                RoleModel.is_admin == True,  # noqa: E712
            )
        ).all()
        if admin_roles:
            return current_user

    # 查找对应路径的权限
    permission = session.exec(
        select(PermissionModel).where(PermissionModel.path == permission_path)
    ).first()

    # 仅当 permissions 表中存在该路径定义时校验权限
    if permission:
        if permission.status == StatusEnum.disabled:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="该功能已被禁用",
            )

        if not user_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="用户未分配角色，无权限访问",
            )

        role_menus = session.exec(
            select(RoleMenuModel.menu_id).where(RoleMenuModel.role_id.in_(user_roles))
        ).all()

        if not role_menus:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="用户角色未分配菜单权限",
            )

        menus_with_permission = session.exec(
            select(MenuModel).where(
                MenuModel.id.in_(role_menus),
                MenuModel.permission_id == permission.id,
            )
        ).all()

        if not menus_with_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="用户无权限访问该功能",
            )

    return current_user
