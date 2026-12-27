# 自然语言更新与回滚

可以直接对有本机文件权限的 Agent 说以下任一句。旧版用户可附上本文件或指定 V0.3.1 及以上的工具目录。

- 检查 product-design-mentor 的本机版本与最新稳定版，告诉我有哪些变化，不要更新。
- 将当前 Agent 的 product-design-mentor 更新到最新稳定版，保留本机配置。
- 更新所有已安装的 product-design-mentor，跳过未安装端。
- 将当前 Agent 的 product-design-mentor 回滚到上一个有校验记录的较低版本。

## DeepSeek Harness 和 ZCode

原 v0.3 发布包中的脚本只识别五端。请解压 v0.3.1 或更新的发布包，进入解压目录使用随包提供的工具。以下命令默认预演，更新或回滚时仅选择所需动作和已授权的端，核对后追加 `--apply`。首次安装没有较低版本备份时无法回滚。管理共享目录需使用支持 shared 的新版工具。

```sh
python3 update.py check dsh zcode
python3 update.py update dsh zcode
python3 update.py rollback dsh zcode
```

## 共享目录与全部副本

主分支新增 `shared`，默认位置为 `~/.agents/skills/product-design-mentor`，可用 DSH_AGENTS_HOME 指定根目录。V0.7 及更早 ZIP 不包含新版工具。仅指定 dsh 不会改动共享副本。

- 安装或登记同版副本用 `python3 sync.py shared`。全新安装八份用 `python3 sync.py all`。从可信的目标版本运行，预演后加 --apply。
- 检查、升级和回滚分别用 `python3 update.py check shared`、`python3 update.py update shared`、`python3 update.py rollback shared`。换成 all 覆盖所有已安装位置，跳过未安装端。各端独立选择上一个可验证的较低版本，版本可能不同。
- 同版完全一致的共享副本可登记。旧版未受管副本请先用对应版本的内容登记。无清单的历史手工备份不参与自动回滚。

## 维护者发布与本机同步

在维护者本机准备干净的发布提交并推送对应标签。运行 `sh publish.sh` 预检。获准发布并同步后运行 `sh publish.sh --apply /绝对路径/发布说明.md`，自动打包、创建 GitHub 正式 Release，再下载对应标签资产，核对摘要及技能文件，一次预检后同步八个位置，缺失时安装。已有副本高于目标版本时停止同步。

已发布或同步中断时不重复发布。切到对应版本的工具目录，运行 `python3 update.py sync-release all` 预演，核对后追加 --apply。仅在 GitHub 网页发布不会触发本机写入。工具不在后台轮询。

## 执行协议

1. 依据 INSTALL.md 确定目标。使用已核对的 V0.3.1+ 仓库或解压包根目录，保留工具方便离线回滚。技能目录本身不包含更新脚本。仅检查运行第一行。当前端示例为 Codex，全部已安装端用 all，多端可列出端名。
2. 仅执行用户要求的动作。先预演，核对版本、路径和范围。已获更新或回滚授权且预演符合要求时追加 --apply 执行。不要同时运行多个写入进程。

```sh
python3 update.py check
python3 update.py update codex
python3 update.py update all
python3 update.py rollback codex
```

3. 更新读取 GitHub 最新稳定发布和同版本 ZIP，核对资产 SHA-256，仅同步技能文件。缺摘要或校验失败时停止。不会自动更新工具本身。开发验证时对 check 或 update 加 --local 使用当前源码，需明确选择本地版。
4. 备份与清单位于 ~/.local/state/product-design-mentor/backups/端名/。回滚选择最近可验证的较低版本，沿用当前 Codex 知识库路径。未受管副本、本地修改、备份损坏均不得强制覆盖。旧版手动恢复见 GUIDE.md。多端先统一预检，写入中断可能部分完成。
5. 用 check --local 复核各端实际版本，报告跳过项、备份路径及风险。新会话单独验证宿主加载。手工复制及 portable.md 的使用者需单独核对替换范围。
