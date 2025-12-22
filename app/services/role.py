from fastapi import HTTPException, status
from app.core.db import SessionDep
from app.schemas.base import BasePageResponse
from app.utils.response import ResponseUtil, ApiResponse
from app.schemas.role import (
    RoleAddRequest,
    RoleEditRequest,
    RoleDetailResponse,
    RoleListPageRequest,
    RoleConfigMenuRequest,
)
from app.models.role import RoleModel
from app.models.role_menu import RoleMenuModel
from app.utils.page import paginate, auto_build_conditions
from app.core.const import StatusEnum
from sqlmodel import select, delete


class RoleService:
    def __init__(self, session: SessionDep):
        self.session = session

    def add(self, data: RoleAddRequest) -> ApiResponse[bool]:
        # 检查角色名称是否已存在
        statement = select(RoleModel).where(RoleModel.name == data.name)
        existing_role = self.session.exec(statement).first()
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称已存在"
            )

        # 创建新角色
        role_data = data.model_dump()
        # 确保不会意外设置is_admin字段
        if "is_admin" in role_data:
            del role_data["is_admin"]

        role = RoleModel(**role_data)
        self.session.add(role)
        self.session.commit()
        self.session.refresh(role)
        return ResponseUtil.success(True)

    def update(self, data: RoleEditRequest) -> ApiResponse[bool]:
        # 查找要更新的角色
        role = self.session.get(RoleModel, data.id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        # 检查是否是管理员角色，如果是则不允许修改
        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="不能修改管理员角色"
            )

        # 检查角色名称是否已存在（排除自己）
        statement = select(RoleModel).where(
            RoleModel.name == data.name, RoleModel.id != data.id
        )
        existing_role = self.session.exec(statement).first()
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称已存在"
            )

        # 更新角色信息
        update_data = data.model_dump()
        # 确保不会更新is_admin字段
        if "is_admin" in update_data:
            del update_data["is_admin"]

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

        # 检查是否是管理员角色，如果是则不允许删除
        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除管理员角色"
            )

        self.session.delete(role)
        self.session.commit()
        return ResponseUtil.success(True)

    def list_page(
        self, page_request: RoleListPageRequest
    ) -> ApiResponse[BasePageResponse[RoleDetailResponse]]:
        # 使用自动构建查询条件的功能
        conditions = auto_build_conditions(RoleModel, page_request)

        # 使用通用分页函数，传入响应模型
        result = paginate(
            self.session, RoleModel, page_request, conditions, RoleDetailResponse
        )

        return ResponseUtil.success(result)

    def list_enabled(self) -> ApiResponse[list[RoleDetailResponse]]:
        # 查询所有已启用的角色
        statement = (
            select(RoleModel)
            .where(RoleModel.status == StatusEnum.enabled)
            .order_by(RoleModel.sort)
        )
        roles = self.session.exec(statement).all()

        # 转换为响应模型
        role_responses = [RoleDetailResponse.model_validate(role) for role in roles]

        return ResponseUtil.success(role_responses)

    def detail(self, id: int) -> ApiResponse[RoleDetailResponse]:
        # 查询指定角色
        role = self.session.get(RoleModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        response = RoleDetailResponse.model_validate(role)
        return ResponseUtil.success(response)

    def config_menu(self, data: RoleConfigMenuRequest) -> ApiResponse[bool]:
        # 先检查角色是否存在
        role = self.session.get(RoleModel, data.id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        # 检查是否是管理员角色，如果是则不允许配置菜单
        if role.is_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="管理员角色禁止修改"
            )

        # 先删除该角色原有的菜单配置
        delete_statement = delete(RoleMenuModel).where(RoleMenuModel.role_id == data.id)
        self.session.exec(delete_statement)

        # 批量添加新的菜单配置
        if data.menu_ids:
            role_menus = [
                RoleMenuModel(role_id=data.id, menu_id=menu_id)
                for menu_id in data.menu_ids
            ]
            self.session.add_all(role_menus)

        self.session.commit()
        return ResponseUtil.success(True)

    def config_detail(self, id: int) -> ApiResponse[list[int]]:
        # 先检查角色是否存在
        role = self.session.get(RoleModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )

        # 查询该角色配置的菜单
        statement = select(RoleMenuModel).where(RoleMenuModel.role_id == id)
        role_menus = self.session.exec(statement).all()

        # 转换为响应格式
        menu_ids = [role_menu.menu_id for role_menu in role_menus]

        return ResponseUtil.success(menu_ids)
