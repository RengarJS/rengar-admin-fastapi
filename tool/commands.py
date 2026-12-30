"""与原 PDM 脚本等价的 uv 命令入口。"""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def _run(command: list[str], environment: str | None = None) -> int:
    env = os.environ.copy()
    if environment is not None:
        env["env"] = environment
    return subprocess.call([*command, *sys.argv[1:]], cwd=ROOT, env=env)


def dev() -> int:
    return _run(["fastapi", "dev", "app/main.py"], "dev")


def test() -> int:
    return _run(["fastapi", "run", "app/main.py"], "test")


def prod() -> int:
    return _run(["fastapi", "run", "app/main.py"], "prod")


def sync_user() -> int:
    return _run([sys.executable, "-m", "app.init.sync_user"])


def sync_data() -> int:
    return _run([sys.executable, "-m", "app.init.sync_data"])


def sync_permission() -> int:
    return _run([sys.executable, "-m", "app.init.sync_permission"])

