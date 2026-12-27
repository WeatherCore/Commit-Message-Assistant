#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""审批后代为提交（commit-message-assistant 的可执行安全边界）。

把 SKILL.md Workflow 第 9 步的审批提交协议从"散文指令"变成机械可验证的脚本。
默认拒绝一切写操作，只有同时满足双要件才允许 add + commit：
  1. 明确审批语义：--approve 由 agent 在用户明确说"已经审批，帮我提交"后传入；
  2. 明确目标：--group 指定建议提交组编号（可多个），或 --path 显式点名文件路径
     （需同时给 --message）；--all 表示用户说了"全部"（配 --groups-json 使用）。

安全不变量（执行前/执行中由脚本自己核对，任一不满足即 ABORT 停手，退出码 2）：
  - 只 add 显式点名路径（改名时自动补其旧路径）；永不执行 `git add -A` / `git add .`；
  - add 前检查暂存区：若已有授权集之外的暂存改动 → 可能被连带提交，停手报告，
    不代 reset；授权集之外的路径绝不碰；
  - add 后核对暂存集 == 授权集；不一致 → 停手报告；
  - 提交失败（如 pre-commit hook 拒绝）→ 原样转述 git stderr，停手，不重试，
    不 --no-verify；
  - 多组逐组串行，某组失败即停，后续组不执行；
  - 永不 push / tag / amend / reset / checkout / stash / rebase / merge。

用法示例：
  python apply_commits.py --approve --group 1 --groups-json plan.json <仓库路径>
  python apply_commits.py --approve --all --groups-json plan.json <仓库路径>
  python apply_commits.py --approve --path "src/a.py" --path "src/b.py" \
      --message "feat(auth): 新增邮箱登录校验" <仓库路径>

输出（UTF-8）：
  OK: <短hash> <oneline>  [<组名>]    每组提交成功一行
  REMAIN: <剩余未提交文件数>
  ABORT: <原因>                        中止（退出码 2）
"""
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

_GIT_ENV = dict(os.environ)
_GIT_ENV.setdefault("GIT_EDITOR", "true")
# 路径一律按字面量解释：文件名含 * ? [ ] 时不被 pathspec 当通配
_GIT_ENV["GIT_LITERAL_PATHSPECS"] = "1"
if sys.platform == "win32":
    _GIT_ENV["LC_ALL"] = "C.UTF-8"
    _GIT_ENV.setdefault("LANG", "en_US.UTF-8")


class Abort(Exception):
    """可预期的中止（授权 / 暂存集 / 提交失败），打印 ABORT 并以退出码 2 结束。"""


def git(args, cwd):
    return subprocess.run(
        ["git", "--literal-pathspecs"] + args,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_GIT_ENV,
    )


def resolve_target(arg):
    """Windows 下把 Git Bash 风格路径（/d/1/repo）转成原生路径（D:/1/repo）。"""
    if sys.platform == "win32" and re.match(r"^/[A-Za-z]/", arg):
        return arg[1].upper() + ":/" + arg[3:]
    return arg


def repo_root(cwd):
    if not os.path.isdir(cwd):
        raise Abort(f"目标目录不存在: {cwd}")
    p = git(["rev-parse", "--show-toplevel"], cwd)
    if p.returncode != 0 or not p.stdout.strip():
        raise Abort("当前目录不是 git 仓库")
    return os.path.abspath(p.stdout.strip())


def has_head(cwd):
    return git(["rev-parse", "--verify", "--quiet", "HEAD"], cwd).returncode == 0


def parse_name_status_z(out):
    """解析 --name-status -z 输出，返回 [(letter, path1, path2_or_None)]。"""
    entries = []
    parts = out.split("\0")
    i, n = 0, len(parts)
    while i < n:
        s = parts[i]
        if not s:
            i += 1
            continue
        letter = s[0]
        if letter in ("R", "C"):
            if i + 2 < n:
                entries.append((letter, parts[i + 1], parts[i + 2]))
                i += 3
            else:
                i += 1
        else:
            if i + 1 < n:
                entries.append((letter, parts[i + 1], None))
                i += 2
            else:
                i += 1
    return entries


def staged_paths(cwd):
    """暂存区（index）相对 HEAD 的路径集合（-M 检测改名时含新旧两路径）。"""
    p = git(["diff", "--cached", "--name-status", "-M", "-z"], cwd)
    paths = set()
    if p.returncode == 0:
        for _, p1, p2 in parse_name_status_z(p.stdout):
            paths.add(p1)
            if p2:
                paths.add(p2)
    return paths


def staged_deleted_no_rename(cwd):
    """暂存区中已处于"删除"状态的路径（--no-renames 视角，改名旧路径也计入）。
    这些路径 `git add -- <path>` 会报 pathspec 不匹配，属于已暂存，无需再 add。"""
    p = git(["diff", "--cached", "--name-status", "--no-renames", "-z"], cwd)
    deleted = set()
    if p.returncode == 0:
        for letter, p1, _ in parse_name_status_z(p.stdout):
            if letter == "D":
                deleted.add(p1)
    return deleted


def working_changed_paths(cwd):
    """工作区相对 HEAD 的全部未提交改动路径（含改名新旧路径 + untracked）。"""
    changed = set()
    p = git(["diff", "-M", "HEAD", "--name-status", "-z"], cwd)
    if p.returncode != 0:
        # 无 HEAD（全新仓库）：staged 视角
        p = git(["diff", "-M", "--cached", "--name-status", "-z"], cwd)
    if p.returncode == 0:
        for _, p1, p2 in parse_name_status_z(p.stdout):
            changed.add(p1)
            if p2:
                changed.add(p2)
    q = git(["ls-files", "--others", "--exclude-standard", "-z"], cwd)
    if q.returncode == 0:
        changed.update(x for x in q.stdout.split("\0") if x)
    return changed


def expand_rename_targets(cwd, paths):
    """改名授权扩展：用户只点名了改名一侧的路径（新路径或旧路径），把另一侧一并补入
    授权集。否则 `git add -- 新路径` 不暂存旧路径的删除，会退化成"新增 + 未暂存删除"。
    只读查询：配对的另一侧在 HEAD 中存在，且 `diff -M HEAD` 确认两路径构成 R 对。"""
    expanded = set(paths)
    added_old = set()
    if not paths or not has_head(cwd):
        return expanded, added_old
    p = git(["diff", "-M", "HEAD", "--name-status", "-z"], cwd)
    if p.returncode == 0:
        for letter, p1, p2 in parse_name_status_z(p.stdout):
            if letter != "R" or not p2:
                continue
            if p2 in paths and p1 not in expanded:
                if git(["cat-file", "-e", f"HEAD:./{p1}"], cwd).returncode == 0:
                    expanded.add(p1)
                    added_old.add(p1)
            elif p1 in paths and p2 not in expanded:
                expanded.add(p2)
    return expanded, added_old


def normalize_repo_path(raw):
    p = raw.replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    if not p or p.startswith("/") or ".." in p.split("/"):
        raise Abort(f"非法路径（必须为仓库相对路径）: {raw}")
    return p


def load_groups(spec_path):
    if not spec_path:
        return []
    try:
        with open(spec_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        raise Abort(f"读取提交计划失败: {e}")
    if isinstance(data, dict) and "groups" in data:
        data = data["groups"]
    if not isinstance(data, list):
        raise Abort("提交计划必须是数组或含 groups 数组的对象")
    groups = []
    for i, g in enumerate(data):
        if not isinstance(g, dict):
            raise Abort(f"提交计划第 {i + 1} 项不是对象")
        paths = g.get("paths")
        message = g.get("message")
        if not isinstance(paths, list) or not paths or not all(isinstance(x, str) and x for x in paths):
            raise Abort(f"提交计划第 {i + 1} 项 paths 必须是非空字符串数组")
        if not isinstance(message, str) or not message.strip():
            raise Abort(f"提交计划第 {i + 1} 项 message 必须是非空字符串")
        groups.append({"name": g.get("name") or f"建议提交 {i + 1}", "message": message.strip(), "paths": paths})
    return groups


def stage_explicit(cwd, auth_set):
    """仅按显式路径逐个 add；已暂存删除的路径跳过；绝不 add 目录 / -A / ."""
    already_deleted = staged_deleted_no_rename(cwd)
    for p in sorted(auth_set):
        full = os.path.join(cwd, p)
        if not os.path.exists(full) and p in already_deleted:
            continue  # 删除已暂存（含改名旧路径），无需也无法再 add
        r = git(["add", "--", p], cwd)
        if r.returncode != 0:
            raise Abort(f"git add 失败 ({p}): {(r.stderr or r.stdout).strip()}")


def verify_staged_equals(cwd, auth_set):
    staged = staged_paths(cwd)
    if staged != auth_set:
        missing = sorted(auth_set - staged)
        extra = sorted(staged - auth_set)
        detail = []
        if missing:
            detail.append("授权但未暂存: " + ", ".join(missing))
        if extra:
            detail.append("暂存但未授权: " + ", ".join(extra))
        raise Abort("暂存集与授权集不一致 → " + "；".join(detail) + "（停手，不代 reset）")


def commit_one(cwd, message):
    p = git(["commit", "-m", message], cwd)
    if p.returncode != 0:
        raise Abort(f"git commit 失败（不重试、不 --no-verify）: {(p.stderr or p.stdout).strip()}")
    q = git(["log", "-1", "--oneline"], cwd)
    return q.stdout.strip() if q.returncode == 0 else ""


def remaining_count(cwd):
    p = git(["status", "--porcelain"], cwd)
    if p.returncode != 0:
        return -1
    return sum(1 for ln in p.stdout.splitlines() if ln.strip())


def build_plan(argv):
    approve = False
    all_flag = False
    groups_json = None
    message = None
    target_paths = []
    target_groups = []
    cwd_arg = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--approve":
            approve = True
        elif a == "--all":
            all_flag = True
        elif a in ("--groups-json", "--message", "--path", "--group"):
            i += 1
            if i >= len(argv):
                raise Abort(f"{a} 缺少参数值")
            v = argv[i]
            if a == "--groups-json":
                groups_json = v
            elif a == "--message":
                message = v
            elif a == "--path":
                target_paths.append(v)
            else:
                target_groups.append(v)
        elif a in ("-h", "--help"):
            print(__doc__)
            raise SystemExit(0)
        elif a.startswith("--"):
            raise Abort(f"未知选项: {a}")
        else:
            if cwd_arg is not None:
                raise Abort(f"多余的位置参数: {a}")
            cwd_arg = a
        i += 1
    return approve, all_flag, groups_json, message, target_paths, target_groups, cwd_arg


def main(argv):
    approve, all_flag, groups_json, message, target_paths, target_groups, cwd_arg = build_plan(argv)
    cwd = os.path.abspath(resolve_target(cwd_arg) if cwd_arg else os.getcwd())
    root = repo_root(cwd)

    # 要件①：审批语义
    if not approve:
        raise Abort("缺少要件①：未带 --approve（用户必须明确审批语义，如'已经仔细审批了，帮我提交吧'）")

    groups = load_groups(groups_json)

    # 要件②：明确目标 → 组装执行计划 [(标签, message, 点名路径列表)]
    plan = []
    if target_groups or all_flag:
        if not groups:
            raise Abort("使用 --group / --all 时必须提供 --groups-json 提交计划")
        if target_paths:
            raise Abort("不能同时指定 --group/--all 与 --path")
        if all_flag:
            chosen = list(enumerate(groups, 1))
        else:
            chosen, seen = [], set()
            for gid in target_groups:
                if not gid.isdigit() or not (1 <= int(gid) <= len(groups)):
                    raise Abort(f"建议组编号无效: {gid}（有效范围 1–{len(groups)}）")
                idx = int(gid)
                if idx not in seen:
                    seen.add(idx)
                    chosen.append((idx, groups[idx - 1]))
            chosen.sort(key=lambda x: x[0])
        for idx, g in chosen:
            plan.append((f"建议提交 {idx}", g["message"], g["paths"]))
    elif target_paths:
        if not message or not message.strip():
            raise Abort("按 --path 提交时必须同时提供 --message")
        plan.append(("显式路径", message.strip(), target_paths))
    else:
        raise Abort("缺少要件②：需用 --group <编号> / --all / --path <显式路径> 点名提交目标")

    for gi, (label, msg, named_paths) in enumerate(plan, 1):
        named = [normalize_repo_path(x) for x in named_paths]

        # 点名的每个路径都必须确有未提交改动（防误点名/空组）
        changed = working_changed_paths(root)
        expanded, added_old = expand_rename_targets(root, set(named))
        for p in named:
            if p not in changed:
                raise Abort(f"点名路径 {p} 当前没有未提交改动")
        if added_old:
            print(f"NOTE: 改名配对自动补入旧路径: {', '.join(sorted(added_old))}")
        auth_set = expanded
        # 安全预检：执行第 1 组前，暂存区不得已有授权集之外的改动（否则可能被连带提交）
        if gi == 1:
            unrelated = sorted(p for p in staged_paths(root) if p not in auth_set)
            if unrelated:
                raise Abort(
                    "暂存区已有授权集之外的改动，可能被连带提交: "
                    + ", ".join(unrelated)
                    + "（请先手动 git reset 这些路径后再执行；脚本不代 reset）"
                )

        stage_explicit(root, auth_set)
        verify_staged_equals(root, auth_set)
        oneline = commit_one(root, msg)
        print(f"OK: {oneline}  [{label}]")

        # 提交后暂存区应只剩授权之外的东西（本组已清空），下一组前再校验一次
        leftover = staged_paths(root)
        if leftover:
            raise Abort("提交后暂存区仍有未提交内容: " + ", ".join(sorted(leftover)))

    print(f"REMAIN: {remaining_count(root)}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Abort as e:
        print(f"ABORT: {e}")
        sys.exit(2)
