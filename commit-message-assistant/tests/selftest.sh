#!/usr/bin/env bash
# collect_changes.py 自检脚本：在临时 git 仓库构造各类改动，断言脚本输出关键内容，
# 并验证只读性（脚本运行前后仓库状态一致）。
# 用法: bash tests/selftest.sh   （需要 bash + git + python3/python，可用 PYTHON 环境变量指定解释器）
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCRIPT="$ROOT/scripts/collect_changes.py"

# 定位 python（可用 PYTHON 环境变量覆盖）；逐个验证能真正执行代码，
# 跳过 WindowsApps 的 python3 存根（command -v 找得到，运行却失败）
PYTHON="${PYTHON:-}"
if [ -z "$PYTHON" ]; then
  for cand in python3 python; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" -c pass >/dev/null 2>&1; then
      PYTHON="$cand"
      break
    fi
  done
fi
if [ -z "$PYTHON" ]; then
  echo "FAIL: 找不到可运行的 python3/python，请设置 PYTHON 环境变量"
  exit 1
fi

TMP="$(mktemp -d)"
# Git Bash / MSYS 下 mktemp -d 可能返回 Windows 风格路径（C:\...\Temp\xxx），
# 统一转成 POSIX 路径，避免 bash 重定向与 grep/diff 读取时路径解析不一致。
if command -v cygpath >/dev/null 2>&1; then
  TMP="$(cygpath -u "$TMP")"
fi
trap 'cd / 2>/dev/null; rm -rf "$TMP"' EXIT
FAILED=0
PASSED=0

# Windows 原生 python.exe 不识别 /d/... 风格的 MSYS 路径，传参前转成 Windows 风格。
# Linux/macOS 无 cygpath，保持原路径。
if command -v cygpath >/dev/null 2>&1; then
  SCRIPT_ARG="$(cygpath -w "$SCRIPT")"
else
  SCRIPT_ARG="$SCRIPT"
fi
run_py() { # 统一入口：强制 UTF-8 输出 + 可识别路径
  PYTHONIOENCODING=utf-8 "$PYTHON" "$SCRIPT_ARG" "$@"
}

check() { # $1=描述  $2=要匹配的模式  $3=输出文件
  if grep -q -- "$2" "$3"; then
    echo "PASS: $1"
    PASSED=$((PASSED + 1))
  else
    echo "FAIL: $1  (输出中未找到: $2)"
    FAILED=$((FAILED + 1))
  fi
}

check_not() { # $1=描述  $2=不应出现的模式  $3=输出文件
  if grep -q -- "$2" "$3"; then
    echo "FAIL: $1  (输出中不应出现: $2)"
    FAILED=$((FAILED + 1))
  else
    echo "PASS: $1"
    PASSED=$((PASSED + 1))
  fi
}

# --- 场景 1：常规仓库（修改 / untracked 新增 / 删除 / staged 二进制新增） ---
R1="$TMP/r1"
mkdir -p "$R1" && cd "$R1" || exit 1
git init -q .
printf 'hello\n' > a.txt
git add a.txt && git -c user.name=t -c user.email=t@t commit -qm init
printf 'world\n' >> a.txt                                        # 修改（unstaged）
printf 'def f():\n    return 1\n' > b.py                         # untracked 新增
printf 'old\n' > c.txt && git add c.txt && git -c user.name=t -c user.email=t@t commit -qm 'add c'
rm -f c.txt 2>/dev/null || true   # 沙箱/回收站拦截 rm 时兜底（git rm 更可靠，见下）
git rm -q c.txt                    # staged 删除，绕开 shell 删除拦截
printf '\x00\x01\x02binary' > e.bin && git add -A                # staged 二进制新增
git status --porcelain > "$TMP/status_before1.txt"
run_py . > "$TMP/out1.txt" 2>&1
git status --porcelain > "$TMP/status_after1.txt"

check "场景1 修改 diff"              '## \[修改\] a\.txt'            "$TMP/out1.txt"
check "场景1 untracked 新增"        '## \[新增\] b\.py'             "$TMP/out1.txt"
check "场景1 二进制跳过内容"         '## \[新增\] e\.bin  (binary)'  "$TMP/out1.txt"
check "场景1 删除+HEAD行数"          '## \[删除\] c\.txt  (HEAD 中 1 行)' "$TMP/out1.txt"

# --- 场景 2：全新仓库（无 HEAD，fallback 到 --cached） ---
R2="$TMP/r2"
mkdir -p "$R2" && cd "$R2" || exit 1
git init -q .
printf 'x\n' > f1.py && git add f1.py
run_py . > "$TMP/out2.txt" 2>&1
check "场景2 全新仓库 fallback"      '## \[新增\] f1\.py'            "$TMP/out2.txt"

# --- 场景 3：改名（脚本带 -M，不依赖全局 diff.renames 配置） ---
git -c user.name=t -c user.email=t@t commit -qm init
git mv f1.py f2.py
run_py . > "$TMP/out3.txt" 2>&1
check "场景3 改名分组"               '## \[改名\] f1\.py -> f2\.py' "$TMP/out3.txt"

# --- 场景 4：相似组（≥3 个同模式文件聚合标记；2 个不触发；新增/修改组离群详列）---
#              + 字节帽（单行超大文件）。
# data/*.json 为 untracked 新增组；cfg/v*.py 先提交再改动，构成 tracked 修改组；
# big/oneline.json 为单行 >16KB 文件，验证行数截断防不住的字节帽。
R4="$TMP/r4"
mkdir -p "$R4/data" "$R4/misc" "$R4/cfg" "$R4/big" && cd "$R4" || exit 1
git init -q .
git -c user.name=t -c user.email=t@t commit -q --allow-empty -m init
for y in 2015 2016 2017; do printf '{"year": %s}\n' "$y" > "data/$y.json"; done
{ echo '{'; for i in 1 2 3 4 5 6 7 8; do echo "  \"row_$i\": $i,"; done; \
  echo '"year": 2018'; echo '}'; } > data/2018.json               # 12 行，与代表相差悬殊
printf 'x1\n' > misc/x1.txt
printf 'x2\n' > misc/x2.txt
for v in 1 2 3; do printf 'x = %s\n' "$v" > "cfg/v$v.py"; done
git add cfg && git -c user.name=t -c user.email=t@t commit -qm 'cfg base'  # 仅提交 cfg，data/misc 保持 untracked
printf '# tweak 1\n' >> cfg/v1.py                                 # 小 diff（代表）
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 \
         21 22 23 24 25 26 27 28 29 30; do printf '# pad %s\n' "$i" >> cfg/v2.py; done
printf '# tweak 3\n' >> cfg/v3.py                                 # 小 diff（非离群）
printf '{"blob":"%s"}\n' "$(head -c 20000 /dev/zero | tr '\0' 'a')" > big/oneline.json  # 单行 ~20KB
git status --porcelain > "$TMP/status_before4.txt"
run_py . > "$TMP/out4.txt" 2>&1
git status --porcelain > "$TMP/status_after4.txt"

check     "场景4 相似组标记"          '>> SIMILAR_GROUP: data/#\.json ×4'                     "$TMP/out4.txt"
check     "场景4 代表详列"            '## \[新增\] data/2015\.json  (共 1 行)'                 "$TMP/out4.txt"
check     "场景4 成员内容略"          '## \[新增\] data/2016\.json  (共 1 行)  \[相似组，内容略\]' "$TMP/out4.txt"
check     "场景4 离群成员详列"        '\[相似组，离群，已详列\]'                                "$TMP/out4.txt"
check_not "场景4 两个文件不聚合"      '>> SIMILAR_GROUP: misc'                                  "$TMP/out4.txt"
check     "场景4 修改组相似标记"      '>> SIMILAR_GROUP: cfg/v#\.py ×3'                        "$TMP/out4.txt"
check     "场景4 修改组离群详列"      '## \[修改\] cfg/v2\.py  \[相似组，离群，已详列\]'        "$TMP/out4.txt"
check     "场景4 修改组非离群略"      '## \[修改\] cfg/v3\.py  \[相似组，diff 略\]'             "$TMP/out4.txt"
check     "场景4 单行大文件字节帽"    '超 16KB 已截断'                                          "$TMP/out4.txt"

# --- 场景 5：子目录调用（自动定位仓库根，路径以根为基准） ---
run_py data > "$TMP/out5.txt" 2>&1
check "场景5 REPO 指向仓库根"        'REPO:.*r4'                     "$TMP/out5.txt"
check "场景5 路径根相对"             '## \[新增\] data/2015\.json'   "$TMP/out5.txt"

# --- 场景 6：合并冲突（U 状态检测与提醒） ---
R6="$TMP/r6"
mkdir -p "$R6" && cd "$R6" || exit 1
git init -q .
printf 'base\n' > conflict.txt
git add conflict.txt && git -c user.name=t -c user.email=t@t commit -qm base
BASE_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
git checkout -qb feature
printf 'feature line\n' >> conflict.txt
git -c user.name=t -c user.email=t@t commit -qam feature
git checkout -q "$BASE_BRANCH"
printf 'main line\n' >> conflict.txt
git -c user.name=t -c user.email=t@t commit -qam main
git merge feature >/dev/null 2>&1 || true                          # 制造未解决冲突
run_py . > "$TMP/out6.txt" 2>&1

check "场景6 冲突分组"               '=== 合并冲突 ==='                        "$TMP/out6.txt"
check "场景6 冲突文件标记"           '## \[冲突\] conflict\.txt'               "$TMP/out6.txt"
check "场景6 WARN 提醒"              'WARN: 1 个文件存在未解决的合并冲突'        "$TMP/out6.txt"
check_not "场景6 冲突文件不进修改组"  '## \[修改\] conflict\.txt'               "$TMP/out6.txt"

# --- 场景 7：改名 + 内容改动（-M 紧凑 diff，不得整份重贴成 new file） ---
R7="$TMP/r7"
mkdir -p "$R7" && cd "$R7" || exit 1
git init -q .
for i in $(seq 1 30); do echo "line $i"; done > old.py
git add old.py && git -c user.name=t -c user.email=t@t commit -qm init
git mv old.py new.py
printf '# added\n' >> new.py
run_py . > "$TMP/out7.txt" 2>&1
check     "场景7 改名紧凑 diff"        'rename from old\.py'                 "$TMP/out7.txt"
check     "场景7 改名带改动行"         '^\+# added'                          "$TMP/out7.txt"
check_not "场景7 不再整份 new file"     'new file mode'                      "$TMP/out7.txt"

# --- 场景 7B：文件名含 [ ] 等 pathspec 元字符时按字面量匹配，不串到别的文件 ---
R7B="$TMP/r7b"
mkdir -p "$R7B" && cd "$R7B" || exit 1
git init -q .
printf 'x\n' > 'a[b].txt'; printf 'x\n' > ab.txt
git add . && git -c user.name=t -c user.email=t@t commit -qm init
printf 'from-bracket\n' >> 'a[b].txt'; printf 'from-plain\n' >> ab.txt
run_py . > "$TMP/out7b.txt" 2>&1
# a[b].txt 的 diff 区块不得串进 ab.txt 的改动内容
awk '/^## \[修改\] a\[b\]\.txt/{f=1;next}/^## /{f=0}f' "$TMP/out7b.txt" > "$TMP/out7b_bracket.txt"
check     "场景7B 字面路径自身改动"   'from-bracket'                        "$TMP/out7b_bracket.txt"
check_not "场景7B 不串入通配匹配文件"  'from-plain'                          "$TMP/out7b_bracket.txt"

# --- 场景 8：文本 diff 含 Binary files 字样不得误判为二进制 ---
R8="$TMP/r8"
mkdir -p "$R8" && cd "$R8" || exit 1
git init -q .
git -c user.name=t -c user.email=t@t commit -q --allow-empty -m init
printf 'Binary files a/x and b/x differ\n' > notes.txt
git add notes.txt && git -c user.name=t -c user.email=t@t commit -qm notes
printf 'GIT binary patch\n' >> notes.txt
run_py . > "$TMP/out8.txt" 2>&1
check     "场景8 文本含二进制字样不误判" '## \[修改\] notes\.txt'             "$TMP/out8.txt"
check_not "场景8 不标 binary"           'notes\.txt  (binary)'               "$TMP/out8.txt"

# --- 场景 9：审批提交（apply_commits.py）双要件与安全不变量 ---
APPLY="$ROOT/scripts/apply_commits.py"
if command -v cygpath >/dev/null 2>&1; then APPLY_ARG="$(cygpath -w "$APPLY")"; else APPLY_ARG="$APPLY"; fi
run_apply() { PYTHONIOENCODING=utf-8 "$PYTHON" "$APPLY_ARG" "$@"; }
R9="$TMP/r9"
mkdir -p "$R9" && cd "$R9" || exit 1
git init -q .
printf 'one\n' > a.txt; printf 'two\n' > b.txt
git add . && git -c user.name=t -c user.email=t@t commit -qm init
printf 'a2\n' >> a.txt; printf 'b2\n' >> b.txt; printf 'new\n' > c.txt
HEAD_BEFORE="$(git rev-parse HEAD)"

run_apply --path a.txt --message "fix: 改 a" . > "$TMP/apply_noapprove.txt" 2>&1
check "场景9 无审批语义拒绝"          'ABORT: 缺少要件①'                    "$TMP/apply_noapprove.txt"
if [ "$(git rev-parse HEAD)" = "$HEAD_BEFORE" ] && [ -z "$(git diff --cached --name-only)" ]; then
  echo "PASS: 场景9 无审批零写操作"; PASSED=$((PASSED + 1))
else
  echo "FAIL: 场景9 无审批却改了仓库"; FAILED=$((FAILED + 1))
fi

run_apply --approve . > "$TMP/apply_notarget.txt" 2>&1
check "场景9 无明确目标拒绝"          'ABORT: 缺少要件②'                    "$TMP/apply_notarget.txt"

run_apply --approve --path a.txt --message "fix: 改 a" . > "$TMP/apply_ok.txt" 2>&1
check "场景9 显式路径提交成功"        '^OK: .*fix: 改 a'                    "$TMP/apply_ok.txt"
check "场景9 报告剩余未提交"          'REMAIN: 2'                          "$TMP/apply_ok.txt"
if [ "$(git log -1 --format=%s)" = "fix: 改 a" ] && git show --name-only --format='' HEAD | grep -qx 'a.txt' && ! git show --name-only --format='' HEAD | grep -qx 'b.txt'; then
  echo "PASS: 场景9 只提交点名文件"; PASSED=$((PASSED + 1))
else
  echo "FAIL: 场景9 提交范围不对"; FAILED=$((FAILED + 1))
fi

# 已有未授权暂存改动 → 停手不连带提交
printf 'dirty\n' >> b.txt; git add b.txt
run_apply --approve --path c.txt --message "feat: 加 c" . > "$TMP/apply_unrelated.txt" 2>&1
check "场景9 未授权暂存即停手"        'ABORT: 暂存区已有授权集之外'          "$TMP/apply_unrelated.txt"
if ! git show --name-only --format='' HEAD | grep -qx 'c.txt'; then
  echo "PASS: 场景9 未授权时未提交 c"; PASSED=$((PASSED + 1))
else
  echo "FAIL: 场景9 未授权却提交了 c"; FAILED=$((FAILED + 1))
fi
git reset -q HEAD -- b.txt

# 多组串行 + hook 拒绝即停（不重试、不 --no-verify、后续组不执行）
printf '#!/bin/sh\necho "blocked by hook" >&2\nexit 1\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
printf '[{"name":"组一","message":"fix: 改 b","paths":["b.txt"]},{"name":"组二","message":"feat: 加 c","paths":["c.txt"]}]' > "$TMP/plan.json"
PLAN_ARG="$(cygpath -w "$TMP/plan.json" 2>/dev/null || echo "$TMP/plan.json")"
run_apply --approve --all --groups-json "$PLAN_ARG" . > "$TMP/apply_hook.txt" 2>&1
check "场景9 hook 拒绝即停"           'ABORT: git commit 失败'               "$TMP/apply_hook.txt"
check "场景9 转述 git 报错"           'blocked by hook'                    "$TMP/apply_hook.txt"
if ! git show --name-only --format='' HEAD | grep -qx 'c.txt'; then
  echo "PASS: 场景9 失败后后续组不执行"; PASSED=$((PASSED + 1))
else
  echo "FAIL: 场景9 失败后仍执行了后续组"; FAILED=$((FAILED + 1))
fi
rm -f .git/hooks/pre-commit

# 去掉 hook，逐组提交成功（--group 只提交指定组）
git reset -q -- b.txt 2>/dev/null || true
run_apply --approve --group 2 --groups-json "$PLAN_ARG" . > "$TMP/apply_group2.txt" 2>&1
check "场景9 按组提交成功"            'OK: .*feat: 加 c  \[建议提交 2\]'     "$TMP/apply_group2.txt"
if [ "$(git log -1 --format=%s)" = "feat: 加 c" ] && [ -n "$(git status --porcelain | grep b.txt)" ]; then
  echo "PASS: 场景9 组2提交且组1未动"; PASSED=$((PASSED + 1))
else
  echo "FAIL: 场景9 按组提交范围不对"; FAILED=$((FAILED + 1))
fi

# 改名配对：只点名新路径也能提交为纯改名（旧路径删除被自动补入）
R9B="$TMP/r9b"
mkdir -p "$R9B" && cd "$R9B" || exit 1
git init -q .
for i in $(seq 1 30); do echo "line $i"; done > old.py
git add old.py && git -c user.name=t -c user.email=t@t commit -qm init
git mv old.py new.py && printf '# e\n' >> new.py
run_apply --approve --path new.py --message "refactor: 重命名 old -> new" . > "$TMP/apply_rename.txt" 2>&1
check "场景9 改名提交成功"            'OK: .*重命名 old'                    "$TMP/apply_rename.txt"
if git show --name-status --format='' HEAD | grep -q '^R.*old\.py.*new\.py'; then
  echo "PASS: 场景9 改名提交为 R 而非 A+D"; PASSED=$((PASSED + 1))
else
  echo "FAIL: 场景9 改名提交退化"; FAILED=$((FAILED + 1))
fi

# --- 只读性断言：脚本运行前后 git 状态必须一致 ---
if diff -q "$TMP/status_before1.txt" "$TMP/status_after1.txt" > /dev/null 2>&1; then
  echo "PASS: 只读性（场景1 运行前后 git status 一致）"
  PASSED=$((PASSED + 1))
else
  echo "FAIL: 只读性（场景1 脚本运行改变了仓库状态！）"
  diff "$TMP/status_before1.txt" "$TMP/status_after1.txt"
  FAILED=$((FAILED + 1))
fi
if diff -q "$TMP/status_before4.txt" "$TMP/status_after4.txt" > /dev/null 2>&1; then
  echo "PASS: 只读性（场景4 运行前后 git status 一致）"
  PASSED=$((PASSED + 1))
else
  echo "FAIL: 只读性（场景4 脚本运行改变了仓库状态！）"
  diff "$TMP/status_before4.txt" "$TMP/status_after4.txt"
  FAILED=$((FAILED + 1))
fi

echo "----"
echo "通过 $PASSED / $((PASSED + FAILED))"
if [ "$FAILED" -eq 0 ]; then
  echo "SELFTEST OK"
else
  echo "SELFTEST FAILED"
  exit 1
fi
