from fastapi import FastAPI
from fastapi.routing import APIRoute

from sqlalchemy import delete

from app.core.const import StatusEnum
from app.core.db import get_session
from app.models.permission import PermissionModel

from app.main import app as fastapi_app


def sync_app_permissions(app: FastAPI):
    """
    列出应用程序中所有的API路由信息并同步到数据库

    Args:
        app: FastAPI应用实例
    """
    routes = []
    # 遍历应用中的所有路由
    for route in app.routes:
        # 只处理API路由，排除/docs、/redoc等内置文档路由
        if isinstance(route, APIRoute):
            routes.append(
                {
                    "path": route.path,  # 路由路径，如 "/users"
                    "name": route.summary or route.name,  # 路由名称，使用summary或name
                    "status": StatusEnum.enabled,
                }
            )

    # 直接同步到数据库
    _sync_permissions_to_db(routes)

    # return routes
    print(routes)


def _sync_permissions_to_db(routes):
    """
    直接同步权限信息到数据库，覆盖permissions表中的现有数据

    Args:
        routes: 路由信息列表
    """
    # 获取数据库会话
    session_generator = get_session()
    session = next(session_generator)

    try:
        # 清空现有权限数据
        stmt = delete(PermissionModel)
        session.exec(stmt)

        # 创建新的权限对象列表
        permissions = []
        for route in routes:
            permission = PermissionModel(
                name=route["name"], path=route["path"], status=route["status"]
            )
            permissions.append(permission)

        # 批量插入新的权限数据
        session.add_all(permissions)

        # 提交事务
        session.commit()
        print(f"权限数据已同步到数据库，共处理了 {len(routes)} 个路由")

    except Exception as e:
        # 回滚事务
        session.rollback()
        print(f"同步权限数据时出错: {e}")
        raise

    finally:
        # 关闭会话
        session.close()


if __name__ == "__main__":
    sync_app_permissions(fastapi_app)