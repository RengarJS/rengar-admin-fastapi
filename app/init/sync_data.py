#!/usr/bin/env python3
"""
初始化数据脚本，执行 sql/rengar_admin.sql 同步数据库表结构与初始化数据

用法:
    env=dev uv run sync_data
    env=dev python -m app.init.sync_data
"""

import pymysql
from pymysql.constants import CLIENT

from app.core.config import BASE_DIR, settings

SQL_FILE = BASE_DIR / "sql" / "rengar_admin.sql"


def sync_data() -> None:
    """执行 sql/rengar_admin.sql 同步数据库表结构与初始数据"""
    if not SQL_FILE.exists():
        raise FileNotFoundError(f"SQL 文件不存在: {SQL_FILE}")

    sql_content = SQL_FILE.read_text(encoding="utf-8")
    print(f"开始同步初始化 SQL 数据: {SQL_FILE}")

    connection = pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_username,
        password=settings.db_password,
        database=settings.db_database,
        charset="utf8mb4",
        autocommit=True,
        client_flag=CLIENT.MULTI_STATEMENTS,
    )

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(sql_content)
                while cursor.nextset():
                    pass
        print("数据库初始化数据同步完成！")
    except Exception as e:
        print(f"同步初始化数据时出错: {e}")
        raise


if __name__ == "__main__":
    sync_data()
