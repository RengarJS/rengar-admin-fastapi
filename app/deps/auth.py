from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import select

from app.core.const import StatusEnum
from app.core.db import SessionDep
from app.models import UserModel
from app.models.permission import PermissionModel
from app.models.role import RoleModel
from app.models.role_permission import RolePermissionModel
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

    current_user: Optional[TokenPayload] = verify_token(token)
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )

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
    """
    基于「角色 -> 接口 (method + path)」的 RBAC 鉴权依赖。
    - 仅统计已启用的角色；
    - 超级管理员直接放行；
    - 挂了本依赖但尚未同步到 permissions 表的接口，默认拒绝（403）；
    - permissions 表中已禁用的接口拒绝访问（403）；
    - 校验角色是否通过 roles_permissions 显式绑定了该 (method, path)。
    """
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库会话未能正确初始化",
        )

    route = request.scope.get("route")
    if route is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="接口未纳入权限管理，拒绝访问",
        )

    permission_path = route.path
    permission_method = request.method.upper()

    # 查询用户关联且处于启用状态的角色
    user_role_ids = session.exec(
        select(UserRoleModel.role_id).where(UserRoleModel.user_id == current_user.id)
    ).all()

    if not user_role_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户未分配角色，无权限访问",
        )

    enabled_roles = session.exec(
        select(RoleModel).where(
            RoleModel.id.in_(user_role_ids),
            RoleModel.status == StatusEnum.enabled,
        )
    ).all()

    if not enabled_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户未分配可用角色，无权限访问",
        )

    # 超级管理员拥有所有接口权限，直接放行
    if any(role.is_admin for role in enabled_roles):
        return current_user

    # 按 (method, path) 查找接口权限定义：未入表默认拒绝（403）
    permission = session.exec(
        select(PermissionModel).where(
            PermissionModel.method == permission_method,
            PermissionModel.path == permission_path,
        )
    ).first()

    if permission is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="接口未纳入权限管理，拒绝访问",
        )

    if permission.status == StatusEnum.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="该功能已被禁用",
        )

    enabled_role_ids = [role.id for role in enabled_roles]
    has_permission = session.exec(
        select(RolePermissionModel.id).where(
            RolePermissionModel.role_id.in_(enabled_role_ids),
            RolePermissionModel.permission_method == permission_method,
            RolePermissionModel.permission_path == permission_path,
        )
    ).first()

    if has_permission is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户无权限访问该功能",
        )

    return current_user
