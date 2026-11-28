#!/usr/bin/env python3
"""把 auto-sync-push 技能同步到本机各 AI 平台。

用法：
    python scripts/install.py                  # 同步到全部已存在的平台
    python scripts/install.py --dry-run        # 只打印计划，不写盘
    python scripts/install.py --platform claude
    python scripts/install.py --list           # 列出平台与检测结果

安全策略：先复制到 <目标>.tmp，校验 MD5 与源一致后才替换旧目录；
校验失败则清理临时目录并保留旧版本，绝不半删半留。
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys

SKILL_NAME = "auto-sync-push"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 只同步技能运行时需要的文件，仓库资料（README / LICENSE 等）不装进技能目录
PAYLOAD_FILES = ["SKILL.md"]
PAYLOAD_DIRS = ["references", "scripts"]

PLATFORMS = {
    "workbuddy": "~/.workbuddy/skills",
    "codex": "~/.agents/skills",
    "claude": "~/.claude/skills",
}


def md5(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def source_map() -> dict[str, str]:
    """返回 {相对路径: 源绝对路径}，即要安装的文件集合。"""
    out: dict[str, str] = {}
    for name in PAYLOAD_FILES:
        p = os.path.join(REPO_ROOT, name)
        if not os.path.isfile(p):
            sys.exit(f"[错误] 缺少必需文件：{p}")
        out[name] = p
    for d in PAYLOAD_DIRS:
        root = os.path.join(REPO_ROOT, d)
        if not os.path.isdir(root):
            continue
        for dp, _, fns in os.walk(root):
            for fn in fns:
                if fn == "__pycache__" or fn.endswith(".pyc"):
                    continue
                p = os.path.join(dp, fn)
                out[os.path.relpath(p, REPO_ROOT)] = p
    return out


def dir_hashes(root: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for dp, _, fns in os.walk(root):
        for fn in fns:
            p = os.path.join(dp, fn)
            out[os.path.relpath(p, root)] = md5(p)
    return out


def check_frontmatter() -> None:
    """安装前校验 name 字段与目录名一致、符合规范。"""
    skill = os.path.join(REPO_ROOT, "SKILL.md")
    text = open(skill, encoding="utf-8").read()
    if not text.startswith("---\n"):
        sys.exit("[错误] SKILL.md 缺少 frontmatter")
    fm = text.split("---\n", 2)[1]
    name = ""
    for line in fm.splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip()
            break
    if name != SKILL_NAME:
        sys.exit(f"[错误] frontmatter name={name!r} 与技能名 {SKILL_NAME!r} 不一致")
    allowed = set("abcdefghijklmnopqrstuvwxyz0123456789-")
    if not name or not set(name) <= allowed:
        sys.exit(f"[错误] name={name!r} 只能包含小写字母、数字与连字符")


def install(platform: str, dry_run: bool, force_new: bool) -> bool:
    base = os.path.expanduser(PLATFORMS[platform])
    dest = os.path.join(base, SKILL_NAME)

    if not os.path.isdir(base) and not force_new:
        print(f"[跳过] {platform}: 平台目录不存在（{base}）")
        return False
    if os.path.isdir(dest) and not dry_run:
        same = dir_hashes(dest) == {k: md5(v) for k, v in source_map().items()}
        if same:
            print(f"[最新] {platform}: 已是最新，无需更新（{dest}）")
            return True

    if dry_run:
        print(f"[计划] {platform}: 将写入 {dest}")
        for rel in sorted(source_map()):
            print(f"         + {rel}")
        return True

    os.makedirs(base, exist_ok=True)
    tmp = dest + ".tmp"
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    src = source_map()
    for rel, sp in src.items():
        tp = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(tp), exist_ok=True)
        shutil.copy2(sp, tp)

    # 校验：临时目录必须与源完全一致
    expected = {rel: md5(sp) for rel, sp in src.items()}
    if dir_hashes(tmp) != expected:
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"[失败] {platform}: 校验不一致，已回滚，旧版本保留")
        return False

    old = dest + ".old"
    if os.path.isdir(old):
        shutil.rmtree(old)
    if os.path.isdir(dest):
        os.rename(dest, old)
    os.rename(tmp, dest)
    if os.path.isdir(old):
        shutil.rmtree(old)
    print(f"[完成] {platform}: {dest}  ({len(expected)} 个文件)")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description="同步 auto-sync-push 技能到本机各平台")
    ap.add_argument("--platform", choices=[*PLATFORMS, "all"], default="all")
    ap.add_argument("--dry-run", action="store_true", help="只打印计划，不写盘")
    ap.add_argument("--list", action="store_true", help="列出平台及检测结果")
    ap.add_argument("--create-missing", action="store_true", help="平台目录不存在时也创建")
    args = ap.parse_args()

    check_frontmatter()

    if args.list:
        for key, base in PLATFORMS.items():
            p = os.path.expanduser(base)
            state = "存在" if os.path.isdir(p) else "不存在"
            installed = os.path.join(p, SKILL_NAME)
            state2 = "已安装" if os.path.isdir(installed) else "未安装"
            print(f"{key:10} {p}  [{state} / {state2}]")
        return

    targets = list(PLATFORMS) if args.platform == "all" else [args.platform]
    ok = 0
    for t in targets:
        if install(t, args.dry_run, args.create_missing):
            ok += 1
    print(f"\n完成 {ok}/{len(targets)} 个平台" + ("（dry-run，未写盘）" if args.dry_run else ""))
    if ok == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
