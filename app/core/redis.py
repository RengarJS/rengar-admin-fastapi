import redis
import json
import logging
from datetime import datetime, timezone
from typing import Optional, List
from app.core.config import settings

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RedisClient:
    """Redis客户端封装"""

    def __init__(self):
        self.client = None
        self.connected = False
        self.host = settings.redis_host
        self.port = settings.redis_port
        self.db = settings.redis_db
        self.password = settings.redis_password
        self.connect()

    def connect(self):
        """建立Redis连接池并测试连接状态"""
        try:
            print(
                f"🔄 正在连接Redis服务器: {self.host}:{self.port} (数据库: {self.db})"
            )
            # 使用连接池
            pool = redis.ConnectionPool(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True,  # 自动解码响应为字符串
                socket_connect_timeout=5,  # 连接超时时间
                socket_timeout=5,  # 响应超时时间
                retry_on_timeout=True,
                max_connections=20,  # 最大连接数
            )
            self.client = redis.Redis(connection_pool=pool)
            # 测试连接
            self.client.ping()
            self.connected = True
            print(f"✅ 成功连接到Redis服务器: {self.host}:{self.port}")
            logger.info(f"成功连接到Redis服务器: {self.host}:{self.port}")
        except Exception as e:
            self.connected = False
            print(f"❌ 连接Redis失败: {self.host}:{self.port}, 错误: {str(e)}")
            logger.error(f"连接Redis失败: {self.host}:{self.port}, 错误: {str(e)}")
            self.client = None

    def _ensure_connection(self):
        """确保Redis连接有效"""
        if not self.connected or self.client is None:
            logger.warning("Redis客户端未初始化或连接已断开，尝试重新连接...")
            self.connect()

        if not self.connected or self.client is None:
            raise Exception("Redis连接未建立")

    def set(self, key: str, value: str, expire: int = None) -> bool:
        """设置键值对"""
        try:
            self._ensure_connection()
            return self.client.set(key, value, ex=expire)
        except Exception as e:
            logger.error(f"Redis SET操作失败: key={key}, error={str(e)}")
            return False

    def get(self, key: str) -> Optional[str]:
        """获取键值"""
        try:
            self._ensure_connection()
            return self.client.get(key)
        except Exception as e:
            logger.error(f"Redis GET操作失败: key={key}, error={str(e)}")
            return None

    def delete(self, key: str) -> bool:
        """删除键"""
        try:
            self._ensure_connection()
            return self.client.delete(key) > 0
        except Exception as e:
            logger.error(f"Redis DELETE操作失败: key={key}, error={str(e)}")
            return False

    def exists(self, key: str) -> bool:
        """检查键是否存在"""
        try:
            self._ensure_connection()
            return self.client.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis EXISTS操作失败: key={key}, error={str(e)}")
            return False

    def keys(self, pattern: str) -> List[str]:
        """根据模式查找键"""
        try:
            self._ensure_connection()
            return self.client.keys(pattern)
        except Exception as e:
            logger.error(f"Redis KEYS操作失败: pattern={pattern}, error={str(e)}")
            return []

    def flush_db(self) -> bool:
        """清空当前数据库"""
        try:
            self._ensure_connection()
            self.client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis FLUSHDB操作失败: error={str(e)}")
            return False

    def is_connected(self) -> bool:
        """检查Redis连接状态"""
        try:
            if self.client and self.connected:
                self.client.ping()
                return True
        except Exception as e:
            logger.error(f"Redis连接状态检查失败: {str(e)}")
            self.connected = False
        return False


# 创建全局Redis客户端实例
print("🔧 初始化Redis客户端...")
redis_client = RedisClient()
