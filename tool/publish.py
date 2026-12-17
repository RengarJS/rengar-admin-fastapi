"""选择版本并将应用部署到服务器。"""

import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / ".env.prod"
VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)\Z")


def choose_version(current: str) -> str:
    match = VERSION.fullmatch(current)
    if not match:
        raise ValueError("项目版本必须为 X.Y.Z 格式")
    major, minor, patch = map(int, match.groups())
    choices = {
        "0": ("当前版本", current),
        "1": ("补丁版本", f"{major}.{minor}.{patch + 1}"),
        "2": ("次版本", f"{major}.{minor + 1}.0"),
        "3": ("主版本", f"{major + 1}.0.0"),
    }
    print(f"当前版本：{current}")
    for number, (label, version) in choices.items():
        print(f"  {number}. {label}  {version}")
    while True:
        choice = input("请选择发布版本 [0-3]：").strip()
        if choice in choices:
            return choices[choice][1]
        print("请输入 0 到 3 之间的编号。")


def main() -> int:
    try:
        if not CONFIG.is_file():
            raise ValueError("缺少 .env.prod，请参考 .env.example 配置生产环境。")
        config = dotenv_values(CONFIG, interpolate=False)
        host = config.get("DEPLOY_SSH_HOST") or ""
        user = config.get("DEPLOY_SSH_USER") or ""
        port = config.get("DEPLOY_SSH_PORT") or "22"
        password = config.get("DEPLOY_SSH_PASSWORD") or ""
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", host) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", user):
            raise ValueError("请在 .env.prod 配置有效的 DEPLOY_SSH_HOST 和 DEPLOY_SSH_USER。")
        if not port.isdecimal() or not 1 <= int(port) <= 65535 or not password:
            raise ValueError("请在 .env.prod 配置有效的 SSH 端口和密码。")
        pyproject = ROOT / "pyproject.toml"
        lockfile = ROOT / "uv.lock"
        original_project = pyproject.read_bytes()
        original_lock = lockfile.read_bytes()
        current = tomllib.loads(original_project.decode())["project"]["version"]
        version = choose_version(current)
        with tempfile.TemporaryDirectory(prefix="rengar-publish-") as directory:
            secret = Path(directory) / "password"
            secret.write_text(password, encoding="utf-8")
            secret.chmod(0o600)
            askpass = Path(directory) / "askpass"
            askpass.write_text('#!/bin/sh\nexec cat "$RENGAR_PASSWORD_FILE"\n', encoding="utf-8")
            askpass.chmod(0o700)
            env = os.environ.copy()
            env.update(SSH_ASKPASS=str(askpass), SSH_ASKPASS_REQUIRE="force", DISPLAY=env.get("DISPLAY", ":0"), RENGAR_PASSWORD_FILE=str(secret))
            try:
                if version != current:
                    subprocess.run(["uv", "version", version, "--no-sync"], cwd=ROOT, check=True, env=env)
                print(f"开始部署版本 {version}...", flush=True)
                subprocess.run(["bash", str(ROOT / "deploy.sh"), f"{user}@{host}", port, version], cwd=ROOT, check=True, env=env)
            except BaseException:
                pyproject.write_bytes(original_project)
                lockfile.write_bytes(original_lock)
                raise
        print(f"版本 {version} 部署完成。")
        return 0
    except (EOFError, KeyboardInterrupt):
        print("\n已取消发布。", file=sys.stderr)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"发布失败：{error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
