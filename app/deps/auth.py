from fastapi import HTTPException, status, Depends, Request
from fastapi.security import OAuth2PasswordBearer
from app.utils.jwt import TokenPayload, verify_token
from typing import Optional
from sqlmodel import select
import json

from app.core.db import SessionDep
from app.core.redis import redis_client
from app.models import UserModel
from app.models.user_role import UserRoleModel
from app.models.role_menu import RoleMenuModel
from app.models.menu import MenuModel
from app.models.permission import PermissionModel
from app.models.role import RoleModel
from app.core.const import StatusEnum, ADMIN_ROLE_ID

# OAuth2 scheme用于从请求头中提取token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


class UserInfo:
    """用户信息"""

    id: str
    username: str
    token: str

    def __init__(self, id, username, token):
        self.id = id
        self.username = username
        self.token = token


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: SessionDep = None,
) -> UserInfo:
    """
    验证JWT令牌并获取用户信息，同时检查用户权限

    Returns:
        UserInfo: 包含用户ID和用户名的对象

    Raises:
        HTTPException: 当用户未认证或无权限时抛出错误
    """
    # 如果session没有被正确注入，则抛出异常
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库会话未能正确初始化",
        )

    # 尝试从Redis缓存获取用户信息
    cached_user_info = redis_client.get(f"user_info:{token}")
    if cached_user_info:
        try:
            user_data = json.loads(cached_user_info)
            return UserInfo(
                id=user_data["id"], username=user_data["username"], token=token
            )
        except (json.JSONDecodeError, KeyError):
            # 如果缓存解析失败，继续执行正常流程
            pass

    # 验证token并获取用户信息
    current_user: Optional[TokenPayload] = verify_token(token)
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )

    # 检查用户是否存在且状态正常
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

    user_info = UserInfo(current_user.id, current_user.username, token)

    # 将用户信息缓存到Redis
    try:
        user_data = {"id": current_user.id, "username": current_user.username}
        redis_client.set(
            f"user_info:{token}", json.dumps(user_data), expire=600  # 缓存10分钟
        )
    except Exception:
        # 如果Redis操作失败，不影响主要流程
        pass

    return user_info


def check_permission(
    request: Request,
    current_user: UserInfo = Depends(get_current_user),
    session: SessionDep = None,
) -> UserInfo:
    # 如果session没有被正确注入，则抛出异常
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="数据库会话未能正确初始化",
        )

    # 获取请求路径对应的权限标识
    route = request.scope.get("route")
    if route is None:
        return current_user
    else:
        permission_path = route.path

        # 尝试从Redis缓存获取权限检查结果
        permission_cache_key = f"user_permission:{current_user.id}:{permission_path}"
        cached_permission_result = redis_client.get(permission_cache_key)
        if cached_permission_result == "allowed":
            return current_user
        elif cached_permission_result == "denied":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="用户无权限访问该功能",
            )

        # 查找用户的角色
        user_roles = session.exec(
            select(UserRoleModel.role_id).where(
                UserRoleModel.user_id == current_user.id
            )
        ).all()

        print(user_roles, "用户角色")

        # 检查用户是否为超级管理员(角色设置了is_admin=True)
        admin_roles = session.exec(
            select(RoleModel.id).where(
                RoleModel.id.in_(user_roles),
                RoleModel.is_admin == True
            )
        ).all()
        
        if admin_roles:
            # 超级管理员拥有所有权限，直接通过
            return current_user

        # 查找对应路径的权限
        permission = session.exec(
            select(PermissionModel).where(PermissionModel.path == permission_path)
        ).first()

        # 如果找到了权限定义，则需要检查用户是否有此权限
        if permission:
            if permission.status == StatusEnum.disabled:
                # 缓存权限检查结果
                try:
                    redis_client.set(
                        permission_cache_key, "denied", expire=300
                    )  # 缓存5分钟
                except Exception:
                    pass

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="该功能已被禁用",
                )

            if not user_roles:
                # 缓存权限检查结果
                try:
                    redis_client.set(
                        permission_cache_key, "denied", expire=300
                    )  # 缓存5分钟
                except Exception:
                    pass

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="用户未分配角色，无权限访问",
                )

            # 查找角色关联的菜单
            role_menus = session.exec(
                select(RoleMenuModel.menu_id).where(
                    RoleMenuModel.role_id.in_(user_roles)
                )
            ).all()

            if not role_menus:
                # 缓存权限检查结果
                try:
                    redis_client.set(
                        permission_cache_key, "denied", expire=300
                    )  # 缓存5分钟
                except Exception:
                    pass

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="用户角色未分配菜单权限",
                )

            # 查找菜单中关联了该权限的项
            menus_with_permission = session.exec(
                select(MenuModel).where(
                    MenuModel.id.in_(role_menus),
                    MenuModel.permission_id == permission.id,
                )
            ).all()

            if not menus_with_permission:
                # 缓存权限检查结果
                try:
                    redis_client.set(
                        permission_cache_key, "denied", expire=300
                    )  # 缓存5分钟
                except Exception:
                    pass

                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="用户无权限访问该功能",
                )

            # 缓存权限检查结果
            try:
                redis_client.set(
                    permission_cache_key, "allowed", expire=300
                )  # 缓存5分钟
            except Exception:
                pass

        return current_user
