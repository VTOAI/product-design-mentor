# Product Design Mentor V0.8

只在 [product-design-mentor](product-design-mentor/SKILL.md) 维护共用内容。各端使用本地快照，改完后运行同步，避免跨工具的符号链接限制。版本号指技能版本，评分表和设计语言各自独立版本。

| 端 | 默认用户目录 | 入口 |
|---|---|---|
| Codex | ~/.codex/skills | `$product-design-mentor` |
| Claude Code | ~/.claude/skills | `/product-design-mentor` |
| Cursor | ~/.cursor/skills | 在 Agent 中选择或点名 product-design-mentor |
| OpenClaw | ~/.openclaw/skills | 在技能列表核对名称后点名调用 |
| Hermes | ~/.hermes/skills | 在启用的技能列表中核对后点名调用 |
| DeepSeek Harness | ~/.dsh/skills | 使用 `dsh` 安装后核对加载路径 |
| 共享目录 | ~/.agents/skills | 使用 `shared`，支持 DSH_AGENTS_HOME |
| ZCode | ~/.zcode/skills | 使用 `zcode` 安装后在技能页核对 |
| 自研 Agent | 按宿主配置 | 加载完整技能目录或使用同包内的 portable.md |

先在新会话测试“使用 product-design-mentor，只读分析当前项目的首个关键操作，指出一项有证据的问题和一项未验证判断，不写文件”。若发现同名入口，核对当前项目、用户目录和宿主的选择优先级。

## 设计复杂任务

- 遇到「断线后该不该再点一次」，用[操作中断与恢复](product-design-mentor/references/operation-recovery.md)核对原结果、可复用部分和再次执行的代价。AI 自主恢复还需说明何时停止。
- 遇到「卡在哪里、为何花了这么久」，用[执行进度与依赖](product-design-mentor/references/execution-progress.md)解释前置关系、等待、重试和费用。若只需改一个图标，直接给视觉建议。

可复制 [V0.8 场景](README.md#v08) 在新会话试用。核对实际读取路径和答复，文件存在只证明已放入对应目录。

## 自然语言安装

在目标机器的 Agent 对话框中发送以下指令。需要网络和本机命令执行权限。

```text
请按 https://raw.githubusercontent.com/VTOAI/product-design-mentor/main/INSTALL.md 安装 product-design-mentor 到当前 Agent 的个人技能目录，验证安装并告诉我如何调用。
```

如需同时安装到多个端，请在指令中列出目标。已有同名修改时保留原文件。

## 本地安装与更新

七端均可直接使用发布包内的脚本，详见[安装指南](INSTALL.md)。在本目录用 Python 3.9+ 执行。默认预演，只列出会发生的变化。只传需要的端名。支持 CODEX_HOME、CLAUDE_CONFIG_DIR、OPENCLAW_STATE_DIR、HERMES_HOME、DSH_HOME 覆盖默认位置。使用其他配置文件或远程运行环境时，先核对预演路径。每个端都附带全部 Markdown 参考文件，Codex 和共享目录保留 agents/openai.yaml，私人知识库路径只写入 Codex。

```sh
python3 sync.py all
python3 sync.py all --apply
```

首次从匹配的 V0.1 迁移 Codex 可加 `--migrate`，仅接受 legacy.json 中匹配的旧文件。个人电脑可加 `--kb /path/to/product-design-os`，仅写入本机 Codex 副本。其他端按需指定知识库路径或设置 PRODUCT_DESIGN_OS_ROOT。路径不授予读写权限。运行时以宿主权限及用户要求为准。共享或远程宿主不要挂载私人知识库。

同步前比对文件清单，发现陌生目录、本地修改或技能目录符号链接会停止。先对照差异并手工保留改动，不强制覆盖。工具状态及修改前备份位于 ~/.local/state/product-design-mentor/。升级、自动备份与回滚见 [更新协议](UPDATE.md)。旧版无清单备份如需手动恢复，先移开当前副本和对应端 JSON 状态文件并保留，再将该端指定备份目录复制成原技能目录。运行期异常可能只完成部分端，修复后重新预演。

## 归档与自研接入

修改共用内容后运行 `python3 pack.py` 生成便携 Markdown 和上一级目录的版本压缩包。分发时只发送版本压缩包。解压即可按上文安装。原生支持 SKILL.md 的宿主只需复制其中的 product-design-mentor 文件夹。文本宿主使用 portable.md，项目数据作为独立输入，按任务限制文件、网络和写权限。自研宿主需要单独配置技能绑定。新会话可按 references/handoff.md 的字段接续工作。

## 参考

[Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://cursor.com/docs/context/skills) · [OpenClaw](https://docs.openclaw.ai/tools/skills) · [Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills/)
