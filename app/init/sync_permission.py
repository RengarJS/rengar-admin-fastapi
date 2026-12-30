#!/usr/bin/env python3
"""
增量幂等同步接口权限脚本：扫描 FastAPI 应用中挂载了 check_permission 的路由，
按 (method, path) 增量同步到 permissions 表（不删表、不改既有 ID 与手动启停状态）。

用法:
    env=dev uv run sync_permission
    env=dev python -m app.init.sync_permission
"""

from typing import Iterable

from fastapi import FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute
from sqlmodel import Session, select

from app.core.const import StatusEnum
from app.core.db import engine
from app.deps.auth import check_permission
from app.main import app as fastapi_app
from app.models.permission import PermissionModel

IGNORED_HTTP_METHODS = {"HEAD", "OPTIONS"}


def _depends_on_check_permission(dependant: Dependant) -> bool:
    """递归检查路由依赖树是否挂载了 check_permission"""
    if dependant.call is check_permission:
        return True
    return any(
        _depends_on_check_permission(child) for child in dependant.dependencies
    )


def collect_app_permissions(app: FastAPI) -> list[dict[str, str]]:
    """收集应用中所有受 check_permission 保护的路由 (group, method, path, name)"""
    routes: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        if not _depends_on_check_permission(route.dependant):
            continue

        group = str(route.tags[0]) if route.tags else "默认分组"
        name = (route.summary or route.name or route.path)[:50]
        methods: Iterable[str] = sorted(
            m.upper() for m in (route.methods or set()) if m.upper() not in IGNORED_HTTP_METHODS
        )

        for method in methods:
            key = (method, route.path)
            if key in seen:
                continue
            seen.add(key)
            routes.append(
                {
                    "name": name,
                    "group": group[:50],
                    "method": method,
                    "path": route.path,
                }
            )

    routes.sort(key=lambda item: (item["group"], item["path"], item["method"]))
    return routes


def sync_app_permissions(app: FastAPI = fastapi_app) -> dict[str, int]:
    """按 (method, path) 增量幂等同步接口权限到数据库"""
    discovered = collect_app_permissions(app)
    discovered_map = {(item["method"], item["path"]): item for item in discovered}

    created_count = 0
    updated_count = 0
    stale_items: list[tuple[str, str]] = []

    with Session(engine) as session:
        existing_rows = session.exec(select(PermissionModel)).all()
        existing_map = {
            (row.method.upper(), row.path): row for row in existing_rows
        }

        # 1. 新增或更新（保留原 id 与 status，不破坏手动禁用状态）
        for key, item in discovered_map.items():
            existing = existing_map.get(key)
            if existing is None:
                session.add(
                    PermissionModel(
                        name=item["name"],
                        group=item["group"],
                        method=item["method"],
                        path=item["path"],
                        status=StatusEnum.enabled,
                    )
                )
                created_count += 1
            else:
                changed = False
                if existing.name != item["name"]:
                    existing.name = item["name"]
                    changed = True
                if existing.group != item["group"]:
                    existing.group = item["group"]
                    changed = True
                if existing.method != item["method"]:
                    existing.method = item["method"]
                    changed = True
                if changed:
                    session.add(existing)
                    updated_count += 1

        # 2. 检查数据库中已不存在于代码的旧路由（只提示，不自动删除）
        for key in sorted(existing_map.keys()):
            if key not in discovered_map:
                stale_items.append(key)

        session.commit()

    print(
        f"接口权限增量同步完成：扫描 {len(discovered)} 个受控接口，"
        f"新增 {created_count} 条，更新 {updated_count} 条，保留既有记录 ID 与状态。"
    )
    if stale_items:
        print(
            f"⚠️ 检测到 {len(stale_items)} 条数据库权限在当前路由中已不存在（未自动删除，请按需人工清理）："
        )
        for method, path in stale_items:
            print(f"   - {method} {path}")

    return {
        "discovered": len(discovered),
        "created": created_count,
        "updated": updated_count,
        "stale": len(stale_items),
    }


if __name__ == "__main__":
    sync_app_permissions(fastapi_app)
