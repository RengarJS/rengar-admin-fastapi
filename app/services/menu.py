from fastapi import HTTPException, status
from app.core.db import SessionDep
from app.utils.response import ResponseUtil, ApiResponse
from app.schemas.menu import (
    MenuAddRequest,
    MenuTreeResponse,
    MenuEditRequest,
    MenuButtonListRequest,
    MenuButtonListResponse,
    MenuDetailResponse,
)
from app.models.menu import MenuModel, TypeEnum
from app.core.const import StatusEnum
from typing import List, Dict
from sqlmodel import select
import re


class MenuService:
    def __init__(self, session: SessionDep):
        self.session = session

    def add(self, data: MenuAddRequest) -> ApiResponse[bool]:
        # 自动生成code字段，完全由系统生成，不依赖用户输入
        code = self._generate_unique_code(data.type, data.parent_id)

        # 检查code是否唯一
        existing_menu = self.session.exec(
            select(MenuModel).where(MenuModel.code == code)
        ).first()
        if existing_menu:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=f"Code '{code}' 已存在"
            )

        # 使用model_dump()方法创建字典，然后通过字典解包创建模型对象
        model_data = data.model_dump()
        model_data["code"] = code  # 添加系统生成的code字段
        model = MenuModel(**model_data)
        self.session.add(model)
        self.session.commit()
        return ResponseUtil.success(True)

    def update(self, data: MenuEditRequest) -> ApiResponse[bool]:
        menu = self.session.exec(
            select(MenuModel).where(MenuModel.id == data.id)
        ).first()
        if menu is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="菜单不存在"
            )

        # 更新时移除code字段，防止被修改
        update_data = data.model_dump()
        update_data.pop("code", None)  # 移除code字段，保护不被修改

        for key, value in update_data.items():
            setattr(menu, key, value)

        self.session.commit()
        self.session.commit()
        self.session.refresh(menu)
        return ResponseUtil.success(True)

    def detail(self, id: int) -> ApiResponse[MenuDetailResponse]:
        # 查询指定角色
        role = self.session.get(MenuModel, id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="菜单不存在"
            )

        response = MenuDetailResponse.model_validate(role)
        return ResponseUtil.success(response)

    def remove(self, id: int) -> ApiResponse[bool]:
        menu = self.session.exec(select(MenuModel).where(MenuModel.id == id)).first()
        if menu is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="菜单不存在"
            )
        sub_menus = self.session.exec(
            select(MenuModel).where(MenuModel.parent_id == id)
        ).all()
        if sub_menus:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="菜单下有子菜单，不能删除",
            )
        self.session.delete(menu)
        self.session.commit()

        return ResponseUtil.success(True)

    def tree(self) -> ApiResponse[List[MenuTreeResponse]]:
        # 一次性查询所有菜单，只查询type为menu的记录，避免N+1查询问题
        statement = (
            select(MenuModel)
            .where(MenuModel.type == TypeEnum.menu)
            .order_by(MenuModel.parent_id, MenuModel.sort)
        )
        all_menus = self.session.exec(statement).all()

        # 构建菜单树
        menu_tree = self._build_menu_tree(all_menus)
        result = ResponseUtil.success(menu_tree)
        return result

    def enabled_tree(self) -> ApiResponse[List[MenuTreeResponse]]:
        # 一次性查询所有已启用的菜单和按钮，避免N+1查询问题
        statement = (
            select(MenuModel)
            .where(MenuModel.status == StatusEnum.enabled)
            .order_by(MenuModel.parent_id, MenuModel.sort)
        )
        all_menus = self.session.exec(statement).all()

        # 构建菜单树
        menu_tree = self._build_menu_tree(all_menus)
        result = ResponseUtil.success(menu_tree)
        return result

    def buttons(
        self, data: MenuButtonListRequest
    ) -> ApiResponse[List[MenuButtonListResponse]]:
        """
        根据父级菜单ID查询子按钮
        """
        # 查询指定父ID且类型为按钮的记录
        statement = (
            select(MenuModel)
            .where(
                MenuModel.parent_id == data.parent_id, MenuModel.type == TypeEnum.button
            )
            .order_by(MenuModel.sort)
        )
        buttons = self.session.exec(statement).all()

        # 转换为响应模型
        button_responses = [
            MenuButtonListResponse.model_validate(button) for button in buttons
        ]

        return ResponseUtil.success(button_responses)

    def _generate_unique_code(self, menu_type: TypeEnum, parent_id: int) -> str:
        """
        自动生成唯一的code
        菜单以menu开头，按钮以btn开头，后面跟4位数字（不足补0）
        """
        prefix = "menu" if menu_type == TypeEnum.menu else "btn"

        # 获取同类型的最大编号
        statement = select(MenuModel.code).where(
            MenuModel.type == menu_type,
            MenuModel.code.like(f"{prefix}%", escape="\\"),
        )
        existing_codes = self.session.exec(statement).all()

        # 提取数字部分并找出最大值
        max_num = 0
        pattern = re.compile(rf"{prefix}(\d{{4}})")
        for code in existing_codes:
            match = pattern.match(code)
            if match:
                num = int(match.group(1))
                max_num = max(max_num, num)

        # 生成新的code，数字部分用0补齐到4位
        new_num = max_num + 1
        return f"{prefix}{new_num:04d}"

    def _build_menu_tree(self, menus: List[MenuModel]) -> List[dict]:

        # 创建一个字典，以menu.id为键，方便查找
        menu_dict: Dict[int, dict] = {}

        # 先将所有菜单转换为字典形式并存储在字典中
        for menu in menus:
            menu_data = {
                "id": menu.id,
                "name": menu.name,
                "sort": menu.sort,
                "status": menu.status,
                "type": menu.type,
                "parent_id": menu.parent_id,
                "code": menu.code,
                "created_at": menu.created_at,
                "updated_at": menu.updated_at,
            }
            menu_dict[menu.id] = {"data": menu_data, "children": []}

        # 构建树形结构
        root_menus = []
        for menu in menus:
            menu_item = menu_dict[menu.id]

            # 如果是根节点（parent_id为0）
            if menu.parent_id == 0:
                root_menus.append(menu_item)
            else:
                # 如果父节点存在，则将当前节点添加到父节点的children中
                if menu.parent_id in menu_dict:
                    menu_dict[menu.parent_id]["children"].append(menu_item)

        # 转换为最终的响应格式
        def convert_to_response(menu_item: dict) -> dict:
            menu_data = menu_item["data"].copy()

            # 如果有子菜单，递归处理
            if menu_item["children"]:
                children_data = [
                    convert_to_response(child) for child in menu_item["children"]
                ]
                menu_data["children"] = children_data

            # 使用MenuTreeResponse模型确保字段正确转换为驼峰命名
            response = MenuTreeResponse(**menu_data)
            response_dict = response.model_dump(
                by_alias=True, mode="json", exclude_unset=True
            )

            return response_dict

        # 对根节点按sort排序
        root_menus.sort(key=lambda x: x["data"]["sort"])

        # 转换所有根节点
        result = [convert_to_response(menu) for menu in root_menus]
        return result
