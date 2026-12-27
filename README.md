<div align="center">
  <img src="assets/cover.png" alt="Commit Message Assistant — 提交之前，先让改动说清楚" width="100%">
</div>

<div align="center">

# 📝 Commit Message Assistant

**提交之前，先让改动说清楚。**

*Read-only commit message generator · Commits only after explicit approval · Never pushes*

[![Python](https://img.shields.io/badge/Python-3.10%2B-2846E8?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Git](https://img.shields.io/badge/Git-2.33%2B-F0522D?style=flat-square&logo=git&logoColor=white)](https://git-scm.com/)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0-141511?style=flat-square)](https://www.conventionalcommits.org/)
[![License](https://img.shields.io/badge/License-MIT-141511?style=flat-square)](./LICENSE)
[![Version](https://img.shields.io/badge/Version-v1.2.0-2846E8?style=flat-square)](https://github.com/WeatherCore/Commit-Message-Assistant/releases)

[快速开始](#quick-start) · [架构总览](#architecture) · [功能全景](#features) · [安全边界](#safety) · [项目结构](#structure)

</div>

---

## 💭 项目简介

> ### 它不替你提交，只把“该怎么写”摆好

**Commit Message Assistant 是一个由 Markdown 规范与 Python 脚本组成的 Agent Skill。** 在你 `git commit` 之前，它读取仓库里所有未提交改动，为每个文件生成一条可直接粘贴的 Conventional Commits 单行 message 和一行功能级理由；同构批量文件自动聚合为一条；清单末尾再按“同一逻辑变更”给出跨文件提交建议。

它不是一个只会润色句子的提示词。采集全程只读，默认只交付文本；只有你明确审批并点名目标后，它才会经 [`apply_commits.py`](commit-message-assistant/scripts/apply_commits.py) 执行本地 `add + commit`——**push 永远由你手动完成**。

## ✨ 三大设计支柱

| ✍️ 把每个文件写清楚 | 🧩 把一整批改动看明白 | 🛡️ 把提交权留给你 |
| :---: | :---: | :---: |
| 每个改动文件都有独立的 message 和功能级理由。理由只帮你判断和微调，不进入 commit。 | 路径数字归一化后同模式达到 3 个的文件自动归为相似组；跨文件提交建议按同一逻辑变更归组。 | 采集只读；审批提交由“审批语义 + 明确目标”双要件解锁，显式 add、暂存集核对、失败即停。 |

<a id="features"></a>
## 🎯 功能全景

- 📝 **逐文件输出** — 每个改动文件一条单行 message + 一行功能级理由；单文件多变更按主导 type 合并进 subject（`SKILL.md` Workflow §5）
- 🧩 **相似文件聚合** — 同构批量文件达到 3 个自动归组：代表详列、其余留路径；与代表体量相差 >2× 或 <½ 的离群成员转详列（`collect_changes.py` · `find_similar_groups` / `is_outlier`）
- 💡 **跨文件提交建议** — 清单末尾按同一逻辑变更给出提交分组与合并 message；独立的单文件不凑数（`SKILL.md` Workflow §6 + `message-style-guide.md`）
- 🧱 **上下文保护** — 行数截断之外再加 16KB 字节帽；单行压缩 JSON、minified JS 也撑不爆上下文（`collect_changes.py` · `trunc_lines` / `trunc_bytes`）
- ⚔️ **冲突权威判定** — `ls-files --unmerged` 单独枚举冲突文件；不被 `diff HEAD` 伪装成普通修改（`collect_changes.py` · `collect`）
- 🛡️ **机械安全边界** — 双要件校验、显式路径 add、暂存集 == 授权集、未授权暂存即停、失败即停（`apply_commits.py` · `main` / `verify_staged_equals`）
- 🌱 **边缘场景可用** — 无 HEAD 新仓库回退 `--cached`；子目录自动定位仓库根；改名紧凑 diff；兼容 Git Bash 路径（`collect_changes.py` · `collect` / `diff_for`）
- 🧪 **自检可复跑** — `tests/selftest.sh` 用临时仓库覆盖 9 个场景、45 项断言，包括只读性与审批提交安全不变量

<a id="architecture"></a>
## 🏗️ 架构总览

<p align="center">
  <img src="assets/workflow.png" alt="四步工作流：触发、只读采集、按规范生成、决定复制或审批提交" width="100%">
</p>
<p align="center"><sub>图 01 · 一次触发，四步走完；先给清单，再谈是否提交。</sub></p>

```mermaid
flowchart TB
    subgraph TRIGGER["🗣️ 触发层"]
        U["用户：帮我写提交信息"]
    end

    subgraph COLLECT["🧱 只读采集层 · collect_changes.py"]
        R0["git rev-parse --show-toplevel<br/>自动定位仓库根"]
        R1{"是 Git 仓库？"}
        R2["git diff -M HEAD --name-status -z"]
        R3["无 HEAD：git diff -M --cached --name-status -z"]
        R4["git ls-files --others --exclude-standard -z"]
        R5["行数截断 + 16KB 字节帽<br/>跳过二进制 · ls-files --unmerged 判冲突<br/>相似组：数字归一化 ≥3 + 离群详列"]
        R0 --> R1
        R1 -- 否 --> STOP["NOT_A_REPO / BAD_PATH"]
        R1 -- 是 --> R2
        R2 -- 无 HEAD --> R3
        R2 --> R4
        R3 --> R4
        R4 --> R5
    end

    subgraph AGENT["🤖 生成层 · Agent 读规范"]
        S1["SKILL.md<br/>工作流与硬约束"]
        S2["commit-conventions.md<br/>type / scope 规则"]
        S3["message-style-guide.md<br/>措辞 / 聚合 / 理由 / 提交建议"]
        GEN["逐文件 message + 功能级理由<br/>相似组聚合 + 跨文件提交建议"]
        S1 --> GEN
        S2 --> GEN
        S3 --> GEN
    end

    subgraph OUTPUT["📋 文件输出"]
        LIST["可粘贴清单"]
        MANUAL["用户手动 git commit"]
    end

    subgraph GUARD["🛡️ 可选审批层 · apply_commits.py"]
        GATE{"双要件齐备？<br/>审批语义 + 点名目标"}
        SCRIPT["显式路径 add<br/>暂存集 == 授权集<br/>逐组 commit · 失败即停"]
        PUSH["git push / tag / amend<br/>永远手动"]
    end

    U --> R0
    R5 --> S1
    GEN --> LIST
    LIST --> MANUAL
    LIST -. "明确审批 + 点名目标" .-> GATE
    GATE -- 是 --> SCRIPT
    GATE -- 否 --> LIST
    SCRIPT -.-> PUSH
    MANUAL -.-> PUSH
```

**技术栈与依赖**：运行期零第三方依赖，只需要系统里的 `python` 与 `git`。

| 分类 | 组成 |
| --- | --- |
| 形态 | Agent Skill：Markdown 规范 + Python 脚本 + Bash 自检 |
| 只读采集 | Python 标准库（`os` / `re` / `sys` / `subprocess`）+ Git 只读子命令 |
| 审批执行 | Python 标准库（`json` / `os` / `re` / `sys` / `subprocess`）+ Git 显式路径操作 |
| 提交规范 | Conventional Commits 1.0；见 `commit-conventions.md` 与 `message-style-guide.md` |
| 自检 | Bash + 临时 Git 仓库；`commit-message-assistant/tests/selftest.sh` |
| 推广提案 | 独立材料（非运行依赖）：`Promo_DSH/`，13 页 PPTX / PDF / 生成源码 |

<a id="quick-start"></a>
## 🚀 快速开始

### 0️⃣ 环境要求

| 组件 | 要求 | 用途 |
| --- | --- | --- |
| Python | 3.10+ | 运行采集与审批脚本 |
| Git | 2.33+ | 读取未提交改动（采集只读） |
| Agent 运行时 | Claude Code / Codex / Cursor / OpenClaw / Gemini CLI 等，任选其一 | 承载 Skill 并执行工作流 |
| Bash | 可选 | 仅运行自检脚本时需要；Windows 可用 Git 自带的 Git Bash |

### 1️⃣ 安装

告诉正在使用的 Agent：

```text
帮我安装这个 skill：https://github.com/WeatherCore/Commit-Message-Assistant
```

### 2️⃣ 触发

进入任意有未提交改动的 Git 仓库，对 Agent 说：

```text
帮我写提交信息
```

等价说法也认：`commit message` / `这些改动怎么写提交` / `帮我生成提交备注`。

### 3️⃣ 复制粘贴

技能会为每个改动文件输出：

```text
### src/auth/login.py
feat(auth): 增加邮箱登录
*理由：新增邮箱登录后端校验与查重逻辑，供 /login/email 接口使用。*
```

复制第二行（message 行）到 `git commit -m "..."` 即可；第三行理由供你判断和微改，**不进 commit**。

### 4️⃣ 切换规范（可选）

| 你说的话 | 效果 |
| --- | --- |
| *（默认）* | type 英文 + 正文中文 |
| 用英文 | type 与正文都用英文 |
| 自由格式 | 不加 type 前缀，直接中文描述 |

### 5️⃣ 审批后代为提交（可选）

清单核对无误后，可以这样说：

```text
我已经仔细审批了，帮用户提交吧，按提交建议 1 和 3 执行
```

技能会把建议组写成临时计划，并调用 `scripts/apply_commits.py --approve ...` 执行。你只需要用自然语言清楚地点名目标，不需要自己拼 CLI 参数。

> 💡 默认不需要这一步：先复制 message 手动提交最稳妥。审批提交的全部安全边界见下一节。

<a id="safety"></a>
## 🛡️ 安全边界

<p align="center">
  <img src="assets/safety-contract.png" alt="安全契约：默认只读；两把钥匙同时到位，才进入 apply_commits.py" width="100%">
</p>
<p align="center"><sub>图 02 · 默认只读；提交权始终在你手里。</sub></p>

> **缺任一件 → 不猜、不写、回清单问你。**

| 默认允许（只读） | 审批后允许（仅 `apply_commits.py`） | 永久禁止（任何情况） |
| --- | --- | --- |
| `git status` | `git add <显式路径>`（脚本内） | `git add -A` / `git add .` |
| `git diff` | `git commit -m "<message>"`（脚本内） | `git push` |
| `git diff --cached` | 逐组串行、失败即停 | `git commit --no-verify` |
| `git diff --name-status` |  | `git merge` / `git rebase` |
| `git log` |  | `git reset` / `git stash` |
| `git show` |  | `git tag` / `--amend` |
| `git ls-files` |  | `git checkout` |
| `git rev-parse` |  |  |
| `git cat-file` |  |  |

`apply_commits.py` 会机械核对：只 add 显式路径（改名自动补旧路径）→ 暂存区存在授权集之外改动即 `ABORT`（不代 `reset`）→ add 后核对**暂存集 == 授权集** → `git commit -m` → 逐组报告 `OK: <hash> ...` 与 `REMAIN`。commit 失败（如 pre-commit hook）原样转述报错并停手，不重试、不 `--no-verify`。

## 🧬 两个关键机制

### 🧩 同构批量，不逐份凑数

<p align="center">
  <img src="assets/similar-groups.png" alt="十个同构 JSON 文件聚合成一条 commit message：代表详列、其余略、离群转详列" width="100%">
</p>

脚本用 `path_pattern` 将路径中的数字归一化为 `#`，同模式文件达到 `SIMILAR_GROUP_MIN = 3` 就标记为 `SIMILAR_GROUP`。组内按字母序取第一个文件作代表并详列内容；其余成员只保留文件名；若某成员体量与代表相差超过 `2×` 或不足 `½`，`is_outlier` 会把它转为详列并标注 `[相似组，离群，已详列]`。新增、修改、改名三组共用同一判据，清单因此保持短，又不丢异常。

### 💡 从逐文件清单，到提交建议

<p align="center">
  <img src="assets/commit-suggestions.png" alt="逐文件 message 之外，按同一逻辑变更给出提交分组建议；独立的文档不硬凑组" width="100%">
</p>

逐文件 message 解决“每一行怎么写”；清单末尾的“提交建议”回答“哪些改动该在一起”。它优先按同一逻辑变更归组（实现 + 调用点 + 配套测试/配置），其次是同 scope / 同目录且主题一致的改动；`SIMILAR_GROUP` 天然成组。独立的单文件不凑数、不进建议节；无分组价值则整节省略；建议最多收敛到 5 组，只作参考，**最终怎么切由你决定**。

## 📐 规范与约定

<p align="center">
  <img src="assets/conventions.png" alt="Conventional Commits 的 11 种类型与默认语法：feat(auth): 增加邮箱登录" width="100%">
</p>

默认遵循 [Conventional Commits 1.0](https://www.conventionalcommits.org/)：`type(scope): subject` 单行；type 英文小写，subject 中文短句；scope 只在能从目录结构可靠推断时给出，拿不准就省略。默认不写 body——多条变更收进 subject，细节放在独立的“理由”行里。内置 11 个常用 type：`feat` `fix` `docs` `style` `refactor` `perf` `test` `build` `ci` `chore` `revert`。

## 🧪 自检与验证

<p align="center">
  <img src="assets/selftest.png" alt="自检覆盖：9 类场景、45 项断言，覆盖改动类型、双向聚合、只读性与提交安全" width="100%">
</p>

自检脚本 [`tests/selftest.sh`](commit-message-assistant/tests/selftest.sh) 用临时仓库覆盖 **9 个场景、45 项断言**：

- 🗂️ **改动类型** — 新增、修改、删除、改名、合并冲突
- 🧩 **聚合判断** — 相似组聚合与不聚合、修改组离群、离群成员详列
- 📏 **边界处理** — 字节帽、子目录根定位、字面 pathspec、文本含 `Binary files` 字样不误判为二进制
- 🔁 **改名 diff** — 紧凑 rename diff；改名同时带内容修改时输出改动行
- 🛡️ **安全不变量** — 只读性断言、审批双要件、点名目标、暂存集核对、未授权暂存即停、hook 拒绝即停、后续组不执行

```bash
bash commit-message-assistant/tests/selftest.sh
```

脚本需要 bash 环境（Windows 可用 Git Bash）。以上为脚本覆盖范围；实际执行结果以本地运行输出为准。

<a id="structure"></a>
## 📁 项目结构

```text
Commit-Message-Assistant/
├── 📝 README.md
├── 📄 Description.md                       # 项目名片（中英双版）
├── ⚖️ LICENSE                              # MIT License
├── 🎨 assets/                              # README 视觉资源：封面 / 章节图 / 推广 PDF / 预览
├── 🎬 Promo_DSH/                           # 推广提案：13 页 PPTX / PDF / 生成脚本 / 验收
└── 🧠 commit-message-assistant/            # Skill 本体
    ├── 📄 SKILL.md                         # 技能入口：触发、工作流、约束、校验
    ├── 🧰 scripts/
    │   ├── 🔎 collect_changes.py           # 只读采集：改动清单、截断、二进制、相似组
    │   └── 🛡️ apply_commits.py             # 审批提交唯一入口：双要件、暂存集核对、逐组提交
    ├── 📚 references/
    │   ├── 📖 commit-conventions.md        # Conventional Commits type / scope 规则
    │   └── 📖 message-style-guide.md       # 措辞、聚合、理由与提交建议格式
    ├── 🧾 examples/
    │   └── 📄 sample-output.md             # 五种典型场景的示例输出
    └── 🧪 tests/
        └── 🔬 selftest.sh                  # 9 场景 45 断言的自检脚本
```

从 [`SKILL.md`](commit-message-assistant/SKILL.md) 开始读；真实输出样例见 [`sample-output.md`](commit-message-assistant/examples/sample-output.md)，措辞与分组规范见 [`message-style-guide.md`](commit-message-assistant/references/message-style-guide.md)，type / scope 速查见 [`commit-conventions.md`](commit-message-assistant/references/commit-conventions.md)。

<details>
<summary><b>🧱 完整能力矩阵与源码落点</b>（点击展开）</summary>

<br>

| 能力 | 它解决什么 | 源码落点 |
| --- | --- | --- |
| **只读安全** | 采集仅调 `rev-parse` / `diff` / `ls-files` 等只读命令，未经审批零写操作 | `collect_changes.py` 全部 git 调用 |
| **逐文件输出** | 每个改动文件一条单行 message + 一行功能级理由，直接复制粘贴 | `SKILL.md` Workflow §5 |
| **相似文件聚合** | 同构批量文件识别为一组，聚合为一条 message；代表详列、其余略、离群详列 | `collect_changes.py` `find_similar_groups` |
| **字节帽防大文件** | 行数截断之外再加 16KB 字节帽，单行压缩 JSON / minified JS 不会撑爆上下文 | `collect_changes.py` `trunc_bytes` |
| **跨文件提交建议** | 清单末尾按“同一逻辑变更”给出提交分组建议 + 合并 message | `SKILL.md` Workflow §6 + `message-style-guide.md` |
| **冲突权威判定** | `ls-files --unmerged` 枚举冲突文件，避免 `diff HEAD` 把冲突伪装成普通修改 | `collect_changes.py` `collect` |
| **Conventional Commits** | type 英文前缀 + 中文正文；scope 按目录可靠推断，拿不准就省略 | `references/commit-conventions.md` |
| **全类型覆盖** | 新增 / 修改 / 删除 / 改名 / 合并冲突，按类型分组、组内字母序 | `collect_changes.py` `collect` / `parse_name_status` |
| **全新仓库支持** | 无 HEAD 时自动 fallback 到 `git diff --cached`，staged 文件不丢失 | `collect_changes.py` `collect` |
| **子目录调用支持** | 传仓库子目录时自动定位仓库根，路径语义与仓库根调用一致 | `collect_changes.py` `collect`（`--show-toplevel`） |
| **大文件 & 二进制** | diff > 200 行截断前 80 行；新文件 > 300 行截断；二进制先读 8192 字节判定 | `collect_changes.py` `trunc_lines` / `is_binary` |
| **删除文件轻量处理** | 删除文件只输出文件名与 HEAD 中行数，不输出冗长全量 diff | `collect_changes.py` `head_line_count` |
| **审批安全脚本** | 双要件 + 暂存集核对 + 未授权暂存即停，由 `apply_commits.py` 机械执行 | `commit-message-assistant/scripts/apply_commits.py` |

</details>

<details>
<summary><b>🔧 可调参数</b>（点击展开）</summary>

<br>

`collect_changes.py` 顶部的阈值常量可按项目规模调整：

| 常量 | 默认值 | 含义 |
| --- | ---: | --- |
| `LARGE_DIFF_LINES` | 200 | tracked 文件 diff 超过此行数则截断 |
| `KEEP_DIFF_LINES` | 80 | 截断后保留的前 N 行 |
| `UNTRACKED_FULL_LINES` | 300 | 新文件行数 ≤ 此值则读全文 |
| `KEEP_UNTRACKED_LINES` | 80 | 新文件截断后保留的前 N 行 |
| `MAX_BODY_BYTES` | 16384 | 文件体（diff / 新文件内容）字节上限，防单行超大文件 |
| `MANY_FILES` | 50 | 改动文件超过此数则顶部加提醒 |
| `SIMILAR_GROUP_MIN` | 3 | 同模式文件达到此数则标记相似组 |

</details>

<details>
<summary><b>📜 更新日志</b>（点击展开）</summary>

<br>

### v1.2.0

- **16KB 字节帽**：行数截断之外再加字节上限，单行压缩 JSON / minified JS 不再撑爆上下文
- **离群详列对称化**：相似组离群成员判据统一（>2× 或 <½ 代表），新增 / 修改 / 改名三组一致，离群成员转为详列
- **冲突权威判定**：改用 `ls-files --unmerged` 枚举冲突文件，修复 `diff HEAD` 把冲突伪装成普通修改的盲区
- **子目录调用**：传仓库子目录自动定位仓库根，路径语义统一
- **跨文件提交建议**：清单末尾新增“提交建议”节，按同一逻辑变更给出提交分组 + 合并 message
- **审批后代为提交**：双要件（明确审批语义 + 点名目标）齐备后，经 `scripts/apply_commits.py --approve` 逐组 add + commit，暂存集核对、失败即停；push / tag / amend 永久禁止
- **改名紧凑 diff**：改名同时带内容修改时输出 `rename from/to` + 改动行，不再整份重贴成新文件
- **采集加固**：文本 diff 含 `Binary files` 字样不再误判为二进制；兼容 Git Bash 风格 `/d/...` 路径；不存在目录返回 `BAD_PATH` 而非 Traceback；路径按字面量匹配（`[ ]` 等不再当通配）
- 自检扩展到 9 场景 45 断言（新增改名紧凑 diff / 二进制字样不误判 / 字面 pathspec / 冲突不入修改组 / 审批提交双要件与安全不变量）

### v1.1.0

- 相似文件聚合：同构批量文件（年份切割 JSON 等）识别为一条 message，代表详列、其余略

### v1.0.0

- 首个版本：逐文件 Conventional Commits message + 功能级理由

</details>

## 🗺️ Roadmap

- [x] 逐文件 Conventional Commits message + 功能级理由
- [x] 按类型分组（新增 → 修改 → 删除 → 改名）+ 字母序
- [x] 大 diff / untracked 大文件截断
- [x] 二进制文件自动跳内容留文件名
- [x] 只读安全约束（grep 可验证）
- [x] 全新仓库支持（无 HEAD 时 fallback 到 `--cached`）
- [x] 合并冲突检测与提醒
- [x] 删除文件轻量处理（仅文件名 + 行数）
- [x] Windows 编码兼容
- [x] 相似文件聚合（同构批量文件识别为一条 message，v1.1.0）
- [x] 指定子目录生成（自动定位仓库根，v1.2.0）
- [x] 跨文件提交分组建议（v1.2.0）
- [x] 审批后代为提交（双要件豁免，v1.2.0）
- [ ] 支持输出 JSON 机器可读格式

## 🎬 推广提案

这套项目也做成了一份 **13 页、浅色、可编辑的推广提案**，讲清楚它为什么值得出现在你的提交工作流里：

- 📕 [打开 PDF 阅读版](assets/promo-deck.pdf)
- 📊 [下载可编辑 PPTX](Promo_DSH/exports/Commit_Message_Assistant_Promo_DSH_v1.2.0.pptx)
- 🖼️ [查看 1920×1080 封面](assets/cover.png)
- 🧾 [查看制作与验收说明](Promo_DSH/交付说明.md)

<details>
<summary><b>🖼️ 展开查看 13 页全览</b>（点击展开）</summary>

<br>

<p align="center">
  <img src="assets/promo-deck-preview.png" alt="Commit Message Assistant 推广提案 13 页总览" width="100%">
</p>

</details>

---

<div align="center">

## 🤝 参与贡献

**Fork → Branch → PR**。欢迎补充真实使用场景、改进规范文档，或分享你的示例输出。

📜 本项目基于 [MIT License](./LICENSE) 开源

**觉得有用？给个 🌟 Star 吧！** · 也可以把这份提案转给同样在意提交质量的同事。

</div>
