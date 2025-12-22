from fastapi import FastAPI
from app.controllers import router
from app.utils.exception import register_exception_handlers
from contextlib import asynccontextmanager

from app.middleware import register_middleware
from app.core.redis import redis_client
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    # ===== 启动事件 =====
    print("🚀 Starting up...")
    print("ℹ️  Database tables should be managed via Alembic migrations.")
    print("ℹ️  Run 'alembic upgrade head' to apply database migrations.")
    
    # 检查Redis连接
    print("🔍 Checking Redis connection...")
    if redis_client.is_connected():
        print("✅ Redis connection successful")
        logger.info("Redis连接成功")
    else:
        print("❌ Redis connection failed")
        logger.error("Redis连接失败，请检查Redis服务是否正常运行")
    
    yield
    # ===== 关闭事件 =====
    print("🛑 Shutting down...")


app = FastAPI(lifespan=app_lifespan)

register_exception_handlers(app)
register_middleware(app)
app.include_router(router)