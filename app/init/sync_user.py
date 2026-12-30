#!/usr/bin/env python3
"""
初始化脚本，用于创建默认的超级管理员角色和用户账号

用法:
    python -m app.core.init_admin
"""

from sqlmodel import Session, select
from app.core.db import engine
from app.models.role import RoleModel
from app.models.user import UserModel
from app.models.user_role import UserRoleModel
from app.utils.password import get_password_hash
from app.core.const import StatusEnum


def init_and_sync_admin():
    """初始化超级管理员角色和用户"""
    with Session(engine) as session:
        # 检查是否已存在管理员角色
        admin_role_statement = select(RoleModel).where(RoleModel.is_admin)
        admin_role = session.exec(admin_role_statement).first()

        if not admin_role:
            print("创建超级管理员角色...")
            # 创建超级管理员角色
            admin_role = RoleModel(
                name="超级管理员", status=StatusEnum.enabled, sort=1, is_admin=True
            )
            session.add(admin_role)
            session.commit()
            session.refresh(admin_role)
            print(f"超级管理员角色创建成功，ID: {admin_role.id}")
        else:
            print(f"超级管理员角色已存在，ID: {admin_role.id}")

        # 检查是否已存在admin用户
        admin_user_statement = select(UserModel).where(UserModel.username == "admin")
        admin_user = session.exec(admin_user_statement).first()

        if not admin_user:
            print("创建管理员用户...")
            # 创建管理员用户
            admin_user = UserModel(
                username="admin",
                nickname="管理员",
                password=get_password_hash("admin@2027"),
                status=StatusEnum.enabled,
                avatar="",
            )
            session.add(admin_user)
            session.commit()
            session.refresh(admin_user)
            print(f"管理员用户创建成功，ID: {admin_user.id}")
        else:
            print(f"管理员用户已存在，ID: {admin_user.id}")

        # 检查用户是否已关联管理员角色
        user_role_statement = select(UserRoleModel).where(
            UserRoleModel.user_id == admin_user.id,
            UserRoleModel.role_id == admin_role.id,
        )
        user_role = session.exec(user_role_statement).first()

        if not user_role:
            print("关联用户到管理员角色...")
            # 关联用户到管理员角色
            user_role = UserRoleModel(user_id=admin_user.id, role_id=admin_role.id)
            session.add(user_role)
            session.commit()
            print("用户与管理员角色关联成功")
        else:
            print("用户已关联到管理员角色")

        print("初始化完成！")
        print("管理员账号: admin")
        print("管理员密码: admin@2027")


if __name__ == "__main__":
    init_and_sync_admin()
