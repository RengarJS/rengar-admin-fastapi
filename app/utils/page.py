from typing import TypeVar, Generic, List, Optional, Callable, Type
from sqlmodel import SQLModel, select
from app.schemas.base import BasePageRequest, BasePageResponse
from app.core.db import SessionDep
from sqlalchemy.sql.elements import BinaryExpression
from sqlalchemy import and_, func


T = TypeVar("T", bound=SQLModel)
R = TypeVar("R")  # 响应模型类型


def paginate(
    session: SessionDep,
    model: T,
    page_request: BasePageRequest,
    conditions: Optional[List[BinaryExpression]] = None,
    response_model: Optional[Type[R]] = None
) -> BasePageResponse[R]:
    """
    通用分页查询函数
    
    Args:
        session: 数据库会话
        model: 查询的模型类
        page_request: 分页请求参数
        conditions: 查询条件列表（可选）
        response_model: 响应模型类（可选）
    
    Returns:
        BasePageResponse: 分页响应对象
    """
    # 计算偏移量
    offset = (page_request.current - 1) * page_request.size
    
    # 构建查询语句
    statement = select(model)
    count_statement = select(func.count()).select_from(model)
    
    # 添加查询条件
    if conditions:
        combined_conditions = and_(*conditions)
        statement = statement.where(combined_conditions)
        count_statement = count_statement.where(combined_conditions)
    
    # 查询总数
    total = session.exec(count_statement).one()
    
    # 查询当前页数据
    statement = statement.offset(offset).limit(page_request.size).order_by(model.id)
    records = session.exec(statement).all()
    
    # 如果提供了响应模型，则转换记录
    if response_model:
        converted_records = [response_model.model_validate(record) for record in records]
    else:
        converted_records = records
    
    # 计算总页数
    pages = (total + page_request.size - 1) // page_request.size
    
    # 构造响应
    response = BasePageResponse[R](
        current=page_request.current,
        size=page_request.size,
        total=total,
        pages=pages,
        records=converted_records
    )
    
    return response


def auto_build_conditions(model_class: T, page_request: BasePageRequest) -> List[BinaryExpression]:
    """
    自动构建查询条件列表的辅助函数，根据page_request中的非分页字段自动构建查询条件
    
    Args:
        model_class: 模型类
        page_request: 分页请求对象
        
    Returns:
        List[BinaryExpression]: 查询条件列表
    """
    conditions = []
    
    # 获取分页基础字段
    base_fields = {'current', 'size'}
    
    # 获取page_request中的所有字段
    request_fields = page_request.model_dump(exclude_unset=True)
    
    # 遍历所有非分页字段
    for field_name, field_value in request_fields.items():
        # 跳过分页基础字段
        if field_name in base_fields:
            continue
            
        # 只处理非空值
        if field_value is not None:
            # 检查模型中是否存在该字段
            if hasattr(model_class, field_name):
                field = getattr(model_class, field_name)
                # 如果值是字符串且非空，使用模糊查询
                if isinstance(field_value, str) and field_value:
                    conditions.append(field.contains(field_value))
                else:
                    # 其他类型使用精确匹配
                    conditions.append(field == field_value)
    
    return conditions