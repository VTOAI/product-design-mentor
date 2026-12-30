# Product Design Mentor V0.9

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

## 选择需要的设计指南

- 遇到「改动看完就能合并吗」「部署全绿为何仍报错」或「回滚后修复版会自动上线吗」，用[变更审查与发布排障](product-design-mentor/references/developer-tools.md)核对比较范围、审批条件、实际承接请求的版本和恢复范围。
- 设计 AI 原生产品时，说明用户指定了哪些资料、工具返回了什么、人工改过哪里。用[AI 上下文与人机协作](product-design-mentor/references/ai-collaboration.md)判断输入旁要显示什么、何时交给人、回来后从哪一步继续。[八个提示词](README.md#ai-sources)可直接试用。
- 遇到「稍后处理影响谁」或「点开看板为什么少了几条」，用[首页与待办](product-design-mentor/references/workspace-design.md)核对队列可见性和指标归属。分享当下选中的名单时参照[搜索与导航](product-design-mentor/references/search-navigation.md)，导出后逐项复核时参照[交付与验收](product-design-mentor/references/delivery-acceptance.md)。
- 遇到「打开工具后选区消失」或「多栏放不下」，用[编辑器与工作区布局](product-design-mentor/references/editor-workspace.md)确定按键交给谁、改哪一部分、哪些区域必须同屏。
- 遇到「只改这份会影响其他人吗」或「跟随演示后怎么接着做」，用[协作编辑与草稿保护](product-design-mentor/references/collaborative-editing.md)核对个人视角、共享原文与建议的范围。多端有更新时区分保留修改、另存副本和删除所见版本。
- 遇到「导出清单全绿，原件能删吗」或「以前试过，今天还能用吗」，用[交付与验收设计](product-design-mentor/references/delivery-acceptance.md)检查覆盖范围和证据时效。
- 遇到「从长文跳到引文，如何继续写」，用[搜索与导航](product-design-mentor/references/search-navigation.md)核对版本、权限和焦点。
- 遇到「断线后该不该再点一次」，用[操作中断与恢复](product-design-mentor/references/operation-recovery.md)核对原结果、可复用部分和再次执行的代价。AI 自主恢复还需说明何时停止。
- 遇到「卡在哪里、为何花了这么久」或「新版更省吗」，用[执行进度与依赖](product-design-mentor/references/execution-progress.md)解释前置关系、等待、重试和费用归属。若只需改一个图标，直接给视觉建议。

可复制 [V0.9 场景](README.md#v09) 在新会话试用。核对实际读取路径和答复，文件存在只证明已放入对应目录。

## 用设计沉淀接续迭代

用[设计沉淀](README.md#design-learning)处理项目反馈、外部学习与旧判断复查。可直接说「从这次项目复盘做设计沉淀，找一条换个条件就会改变推荐的判断」或「继续设计沉淀，按这份上轮记录复查新反例」。

保留[决策记录](product-design-mentor/references/DESIGN_DECISION.md)或其路径，供下次接续。仅有安装版时，读入口所附的[设计沉淀流程](product-design-mentor/references/retrospective.md)，把待核对的指南和可复测题面交给维护者。仅讨论时给草稿。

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
