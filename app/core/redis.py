import logging
from typing import Optional, Set

import redis

from app.core.config import settings

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RedisClient:
    """Redis客户端封装"""

    def __init__(self):
        self.client: Optional[redis.Redis] = None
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
            self.client.ping()
            self.connected = True
            print(f"✅ 成功连接到Redis服务器: {self.host}:{self.port}")
            logger.info(f"成功连接到Redis服务器: {self.host}:{self.port}")
        except Exception as e:
            self.connected = False
            print(f"❌ 连接Redis失败: {self.host}:{self.port}, 错误: {str(e)}")
            logger.error(f"连接Redis失败: {self.host}:{self.port}, 错误: {str(e)}")
            self.client = None

    def _ensure_connection(self) -> redis.Redis:
        """确保Redis连接有效"""
        if not self.connected or self.client is None:
            logger.warning("Redis客户端未初始化或连接已断开，尝试重新连接...")
            self.connect()

        if not self.connected or self.client is None:
            raise RuntimeError("Redis连接未建立")
        return self.client

    def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        """设置键值对"""
        try:
            client = self._ensure_connection()
            return bool(client.set(key, value, ex=expire))
        except Exception as e:
            logger.error(f"Redis SET操作失败: key={key}, error={str(e)}")
            raise

    def set_nx(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        """仅在键不存在时设置键值对（原子 SET NX）"""
        try:
            client = self._ensure_connection()
            return bool(client.set(key, value, ex=expire, nx=True))
        except Exception as e:
            logger.error(f"Redis SET NX操作失败: key={key}, error={str(e)}")
            raise

    def get(self, key: str) -> Optional[str]:
        """获取键值"""
        try:
            client = self._ensure_connection()
            return client.get(key)
        except Exception as e:
            logger.error(f"Redis GET操作失败: key={key}, error={str(e)}")
            raise

    def get_del(self, key: str) -> Optional[str]:
        """原子获取键值并删除（需要 Redis 6.2+）"""
        try:
            client = self._ensure_connection()
            return client.getdel(key)
        except Exception as e:
            logger.error(f"Redis GETDEL操作失败: key={key}, error={str(e)}")
            raise

    def delete(self, *keys: str) -> int:
        """删除一个或多个键"""
        if not keys:
            return 0
        try:
            client = self._ensure_connection()
            return int(client.delete(*keys))
        except Exception as e:
            logger.error(f"Redis DELETE操作失败: keys={keys}, error={str(e)}")
            raise

    def exists(self, key: str) -> bool:
        """检查键是否存在"""
        try:
            client = self._ensure_connection()
            return client.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis EXISTS操作失败: key={key}, error={str(e)}")
            raise

    def sadd(
        self, key: str, *values: str, expire: Optional[int] = None
    ) -> int:
        """向集合添加成员，可选同步设置过期时间"""
        if not values:
            return 0
        try:
            client = self._ensure_connection()
            if expire is not None and expire > 0:
                with client.pipeline() as pipe:
                    pipe.sadd(key, *values)
                    pipe.expire(key, expire)
                    results = pipe.execute()
                return int(results[0])
            return int(client.sadd(key, *values))
        except Exception as e:
            logger.error(f"Redis SADD操作失败: key={key}, error={str(e)}")
            raise

    def sismember(self, key: str, member: str) -> bool:
        return bool(self._ensure_connection().sismember(key, member))

    def smembers(self, key: str) -> Set[str]:
        """获取集合中的所有成员"""
        try:
            client = self._ensure_connection()
            return set(client.smembers(key))
        except Exception as e:
            logger.error(f"Redis SMEMBERS操作失败: key={key}, error={str(e)}")
            raise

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
