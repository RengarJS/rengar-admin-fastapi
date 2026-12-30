from fastapi import HTTPException, status
from sqlmodel import delete, select

from app.core.const import StatusEnum
from app.core.db import SessionDep
from app.models.role import RoleModel
from app.models.role_menu import RoleMenuModel
from app.models.role_permission import RolePermissionModel
from app.models.user_role import UserRoleModel
from app.schemas.base import BasePageResponse
from app.schemas.role import (
    RoleAddRequest,
    RoleConfigMenuRequest,
    RoleConfigPermissionRequest,
    RoleDetailResponse,
    RoleEditRequest,
    RoleListPageRequest,
    RolePermissionItem,
)
from app.utils.page import auto_build_conditions, paginate
from app.utils.response import ApiResponse, ResponseUtil


class RoleService:
    def __init__(self, session: SessionDep):
        self.session = session

    def add(self, data: RoleAddRequest) -> ApiResponse[bool]:
        statement = select(RoleModel).where(RoleModel.name == data.name)
        existing_role = self.session.exec(statement).first()
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称已存在"
            )

        role_data = data.model_dump()
        role_data.pop("is_admin", None)

        role = RoleModel(**role_data)
        self.session.add(role)
        self.session.commit()
        self.session.refresh(role)
        return ResponseUtil.success(True)

    def update(self, data: RoleEditRequest) -> ApiResponse[bool]:
        role = self.session.get(RoleModel, data.id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="不能修改管理员角色"
            )

        statement = select(RoleModel).where(
            RoleModel.name == data.name, RoleModel.id != data.id
        )
        existing_role = self.session.exec(statement).first()
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称已存在"
            )

        update_data = data.model_dump()
        update_data.pop("is_admin", None)

        for key, value in update_data.items():
            setattr(role, key, value)

        self.session.commit()
        self.session.refresh(role)
        return ResponseUtil.success(True)

    def remove(self, id: int) -> ApiResponse[bool]:
        role = self.session.get(RoleModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除管理员角色"
            )

        self.session.exec(delete(RoleMenuModel).where(RoleMenuModel.role_id == id))
        self.session.exec(
            delete(RolePermissionModel).where(RolePermissionModel.role_id == id)
        )
        self.session.exec(delete(UserRoleModel).where(UserRoleModel.role_id == id))
        self.session.delete(role)
        self.session.commit()
        return ResponseUtil.success(True)

    def list_page(
        self, page_request: RoleListPageRequest
    ) -> ApiResponse[BasePageResponse[RoleDetailResponse]]:
        conditions = auto_build_conditions(RoleModel, page_request)
        result = paginate(
            self.session, RoleModel, page_request, conditions, RoleDetailResponse
        )
        return ResponseUtil.success(result)

    def list_enabled(self) -> ApiResponse[list[RoleDetailResponse]]:
        statement = (
            select(RoleModel)
            .where(RoleModel.status == StatusEnum.enabled)
            .order_by(RoleModel.sort)
        )
        roles = self.session.exec(statement).all()
        role_responses = [RoleDetailResponse.model_validate(role) for role in roles]
        return ResponseUtil.success(role_responses)

    def detail(self, id: int) -> ApiResponse[RoleDetailResponse]:
        role = self.session.get(RoleModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        response = RoleDetailResponse.model_validate(role)
        return ResponseUtil.success(response)

    def config_menu(self, data: RoleConfigMenuRequest) -> ApiResponse[bool]:
        role = self.session.get(RoleModel, data.id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="管理员角色禁止修改"
            )

        self.session.exec(delete(RoleMenuModel).where(RoleMenuModel.role_id == data.id))

        if data.menu_ids:
            unique_menu_ids = list(dict.fromkeys(data.menu_ids))
            role_menus = [
                RoleMenuModel(role_id=data.id, menu_id=menu_id)
                for menu_id in unique_menu_ids
            ]
            self.session.add_all(role_menus)

        self.session.commit()
        return ResponseUtil.success(True)

    def config_detail(self, id: int) -> ApiResponse[list[int]]:
        role = self.session.get(RoleModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        statement = select(RoleMenuModel).where(RoleMenuModel.role_id == id)
        role_menus = self.session.exec(statement).all()
        menu_ids = [role_menu.menu_id for role_menu in role_menus]
        return ResponseUtil.success(menu_ids)

    def config_permissions(
        self, data: RoleConfigPermissionRequest
    ) -> ApiResponse[bool]:
        """为角色配置接口权限（基于 method + path 绑定）"""
        role = self.session.get(RoleModel, data.id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="管理员角色禁止修改"
            )

        self.session.exec(
            delete(RolePermissionModel).where(RolePermissionModel.role_id == data.id)
        )

        if data.permissions:
            seen: set[tuple[str, str]] = set()
            role_permissions: list[RolePermissionModel] = []
            for item in data.permissions:
                key = (item.method, item.path)
                if key in seen:
                    continue
                seen.add(key)
                role_permissions.append(
                    RolePermissionModel(
                        role_id=data.id,
                        permission_method=item.method,
                        permission_path=item.path,
                    )
                )
            self.session.add_all(role_permissions)

        self.session.commit()
        return ResponseUtil.success(True)

    def config_permissions_detail(
        self, id: int
    ) -> ApiResponse[list[RolePermissionItem]]:
        """获取角色已配置的接口权限列表（method + path）"""
        role = self.session.get(RoleModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        statement = (
            select(RolePermissionModel)
            .where(RolePermissionModel.role_id == id)
            .order_by(
                RolePermissionModel.permission_path,
                RolePermissionModel.permission_method,
            )
        )
        rows = self.session.exec(statement).all()
        items = [
            RolePermissionItem(
                method=row.permission_method, path=row.permission_path
            )
            for row in rows
        ]
        return ResponseUtil.success(items)
