from sqlmodel import create_engine, Session, SQLModel
from .config import settings
from typing import Annotated
from fastapi import Depends

# 创建数据库引擎
engine = create_engine(
    settings.db_url,
    pool_size=settings.db_pool_size,
    echo=settings.db_echo
)


# 获取数据库会话
def get_session():
    with Session(engine) as session:
        yield session
        session.close()


SessionDep = Annotated[Session, Depends(get_session)]