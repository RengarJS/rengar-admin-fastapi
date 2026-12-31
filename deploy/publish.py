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
CONFIG = ROOT / "env" / ".env.prod"
VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)\Z")


def choose_version(current: str) -> str:
    match = VERSION.fullmatch(current)
    if not match:
        raise ValueError("项目版本必须为 X.Y.Z 格式")
    major, minor, patch = map(int, match.groups())
    choices = {
        "1": ("补丁版本", f"{major}.{minor}.{patch + 1}"),
        "2": ("次版本", f"{major}.{minor + 1}.0"),
        "3": ("主版本", f"{major + 1}.0.0"),
    }
    print(f"当前版本：{current}")
    for number, (label, version) in choices.items():
        print(f"  {number}. {label}  {version}")
    while True:
        choice = input("请选择发布版本 [1-3]：").strip()
        if choice in choices:
            return choices[choice][1]
        print("请输入 1 到 3 之间的编号。")


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=check)


def prepare_git() -> tuple[str, str]:
    if git("status", "--porcelain", "--untracked-files=normal").stdout.strip():
        raise ValueError("工作区有未提交或未跟踪的文件，请先提交或妥善保存后再发布。")
    branch = git("branch", "--show-current").stdout.strip()
    if not branch:
        raise ValueError("当前处于游离 HEAD 状态，请先切换到发布分支。")
    remote_result = git("config", "--get", f"branch.{branch}.remote", check=False)
    remote = remote_result.stdout.strip() or "origin"
    if remote == "." or git("remote", "get-url", "--push", remote, check=False).returncode:
        raise ValueError(f"Git 远程仓库 {remote} 不可用，请配置分支远程仓库或 origin。")
    git("var", "GIT_AUTHOR_IDENT")
    git("var", "GIT_COMMITTER_IDENT")
    return remote, git("rev-parse", "HEAD").stdout.strip()


def check_tag(remote: str, tag: str) -> None:
    if git("show-ref", "--verify", "--quiet", f"refs/tags/{tag}", check=False).returncode == 0:
        raise ValueError(f"本地标签 {tag} 已存在，请选择其他版本。")
    result = git("ls-remote", "--exit-code", "--tags", remote, f"refs/tags/{tag}", check=False)
    if result.returncode == 0:
        raise ValueError(f"远程标签 {tag} 已存在，请选择其他版本。")
    if result.returncode != 2:
        raise ValueError(f"无法检查远程仓库标签：{result.stderr.strip()}")


def publish_git(remote: str, initial_head: str, tag: str, version_changed: bool) -> None:
    if git("rev-parse", "HEAD").stdout.strip() != initial_head:
        raise ValueError("部署期间 HEAD 发生变化，未创建标签；请检查后手动完成发布。")
    changed = set(git("status", "--porcelain", "--untracked-files=normal").stdout.splitlines())
    allowed = {" M pyproject.toml", " M uv.lock"} if version_changed else set()
    if changed - allowed:
        raise ValueError("部署期间工作区发生额外变化，未创建标签；请检查后手动完成发布。")
    if version_changed:
        git("add", "--", "pyproject.toml", "uv.lock")
        git("commit", "-m", f"chore(release): {tag}")
    git("tag", "-a", tag, "-m", f"Release {tag}")
    print(f"正在推送标签 {tag} 到 {remote}...", flush=True)
    subprocess.run(["git", "push", remote, f"refs/tags/{tag}:refs/tags/{tag}"], cwd=ROOT, check=True)


def main() -> int:
    try:
        if not CONFIG.is_file():
            raise ValueError("缺少 env/.env.prod，请参考 env/.env.example 配置生产环境。")
        config = dotenv_values(CONFIG, interpolate=False)
        host = config.get("DEPLOY_SSH_HOST") or ""
        user = config.get("DEPLOY_SSH_USER") or ""
        port = config.get("DEPLOY_SSH_PORT") or "22"
        password = config.get("DEPLOY_SSH_PASSWORD") or ""
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", host) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", user):
            raise ValueError("请在 env/.env.prod 配置有效的 DEPLOY_SSH_HOST 和 DEPLOY_SSH_USER。")
        if not port.isdecimal() or not 1 <= int(port) <= 65535 or not password:
            raise ValueError("请在 env/.env.prod 配置有效的 SSH 端口和密码。")
        pyproject = ROOT / "pyproject.toml"
        lockfile = ROOT / "uv.lock"
        original_project = pyproject.read_bytes()
        original_lock = lockfile.read_bytes()
        current = tomllib.loads(original_project.decode())["project"]["version"]
        remote, initial_head = prepare_git()
        version = choose_version(current)
        tag = f"v{version}"
        check_tag(remote, tag)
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
                subprocess.run(["bash", str(ROOT / "deploy" / "deploy.sh"), f"{user}@{host}", port, version], cwd=ROOT, check=True, env=env)
            except BaseException:
                pyproject.write_bytes(original_project)
                lockfile.write_bytes(original_lock)
                raise
        print(f"版本 {version} 部署完成，正在创建并推送 Git 标签。", flush=True)
        try:
            publish_git(remote, initial_head, tag, version != current)
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            print(f"部署已成功，但 Git 发布未完成：{error}", file=sys.stderr)
            print(f"请检查 Git 状态、标签 {tag} 和远程 {remote}，确认后手动完成。", file=sys.stderr)
            return 1
        print(f"版本 {version} 部署成功，标签 {tag} 已推送到 {remote}。")
        return 0
    except (EOFError, KeyboardInterrupt):
        print("\n已取消发布。", file=sys.stderr)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"发布失败：{error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
