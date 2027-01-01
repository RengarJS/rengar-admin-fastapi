from fastapi import HTTPException, status
from app.core.db import SessionDep
from app.utils.response import ResponseUtil, ApiResponse
from app.schemas.user import (
    UserAddRequest,
    UserEditRequest,
    UserListPageRequest,
    UserDetailResponse,
    UserPasswordRequest,
)

from app.schemas.base import BasePageResponse

from app.models.user import UserModel
from app.models.user_role import UserRoleModel
from app.utils.crypto import decrypt_password
from app.utils.password import get_password_hash
from app.utils.page import paginate, auto_build_conditions
from app.utils.token import invalidate_tokens
from sqlmodel import select, delete


class UserService:
    def __init__(self, session: SessionDep):
        self.session = session

    def create(self, data: UserAddRequest) -> ApiResponse[bool]:
        # 开始事务
        try:
            # 检查用户名是否已存在
            statement = select(UserModel).where(UserModel.username == data.username)
            existing_user = self.session.exec(statement).first()
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在"
                )

            # 解密并对密码进行哈希处理
            plain_password = decrypt_password(
                data.password, min_length=6, max_length=128, field_name="密码"
            )
            hashed_password = get_password_hash(plain_password)

            # 创建新用户
            user_model = UserModel(
                username=data.username, password=hashed_password, status=data.status
            )
            self.session.add(user_model)
            self.session.flush()  # 刷新以获取user_model.id

            # 处理用户角色关联
            if data.role_ids:
                user_roles = [
                    UserRoleModel(user_id=user_model.id, role_id=role_id)
                    for role_id in data.role_ids
                ]
                self.session.add_all(user_roles)

            self.session.commit()
            self.session.refresh(user_model)
            return ResponseUtil.success(True)
        except Exception as e:
            self.session.rollback()
            raise e

    def update(self, data: UserEditRequest) -> ApiResponse[bool]:
        # 开始事务
        try:
            # 查找要更新的用户
            user = self.session.get(UserModel, data.id)
            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
                )

            # 如果用户状态从启用改为禁用，则使其token过期
            if user.status == 1 and data.status == 0:
                invalidate_tokens(user.id)

            # 更新用户信息（不包括用户名和密码）
            user.status = data.status

            # 先删除用户原有的角色关联
            delete_statement = delete(UserRoleModel).where(
                UserRoleModel.user_id == data.id
            )
            self.session.exec(delete_statement)

            # 添加新的角色关联
            if data.role_ids:
                user_roles = [
                    UserRoleModel(user_id=user.id, role_id=role_id)
                    for role_id in data.role_ids
                ]
                self.session.add_all(user_roles)

            self.session.commit()
            self.session.refresh(user)
            return ResponseUtil.success(True)
        except Exception as e:
            self.session.rollback()
            raise e

    def change_password(self, data: UserPasswordRequest) -> ApiResponse[bool]:
        # 查找要更新密码的用户
        user = self.session.get(UserModel, data.id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
            )

        new_password = decrypt_password(
            data.new_password, min_length=6, max_length=128, field_name="新密码"
        )
        confirm_password = decrypt_password(
            data.confirm_password, min_length=6, max_length=128, field_name="确认密码"
        )
        if new_password != confirm_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="两次输入的密码不一致",
            )

        # 更新用户密码
        user.password = get_password_hash(new_password)

        self.session.commit()
        self.session.refresh(user)

        # 使用户的所有token过期
        invalidate_tokens(user.id)

        return ResponseUtil.success(True)

    def remove(self, id: int) -> ApiResponse[bool]:
        user = self.session.get(UserModel, id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
            )

        self.session.delete(user)
        self.session.commit()

        # 使用户的所有token过期
        invalidate_tokens(id)

        return ResponseUtil.success(True)

    def list_page(
        self, page_request: UserListPageRequest
    ) -> ApiResponse[BasePageResponse[UserDetailResponse]]:
        # 使用自动构建查询条件的功能
        conditions = auto_build_conditions(UserModel, page_request)

        # 使用通用分页函数
        result = paginate(
            self.session, UserModel, page_request, conditions, UserDetailResponse
        )

        return ResponseUtil.success(result)

    def detail(self, id: int) -> ApiResponse[UserDetailResponse]:
        # 查询指定用户
        user = self.session.get(UserModel, id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
            )

        # 查询用户绑定的角色
        statement = select(UserRoleModel.role_id).where(UserRoleModel.user_id == id)
        role_ids = self.session.exec(statement).all()

        # 构造响应数据
        response_data = user.model_dump()
        response_data["role_ids"] = role_ids
        
        response = UserDetailResponse.model_validate(response_data)
        return ResponseUtil.success(response)
