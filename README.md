# Product Design Mentor

一个面向已有项目的跨 Agent 产品设计 Skill。用真实任务拆解界面，解释设计选择，并把诊断、交互原型和前端实施分开授权。

**V0.5.1** · 中文教学 · Python 3.9+ 同步工具 · 仅使用标准库

## 用一句话安装

把这句话发给可以联网并操作本机文件的 Agent。适用于 Codex、Claude Code、Cursor、OpenClaw、Hermes、DeepSeek Harness 和 ZCode。

```text
请按 https://raw.githubusercontent.com/VTOAI/product-design-mentor/main/INSTALL.md 安装 product-design-mentor 到当前 Agent 的个人技能目录，验证安装并告诉我如何调用。
```

也可以把“当前 Agent”换成“Codex 和 Claude Code”等明确目标。安装前可查看[安装指南](INSTALL.md)，安装目标为最新稳定发布版。

[自然语言更新与回滚](UPDATE.md) · [版本记录](CHANGELOG.md) · [路线](ROADMAP.md) · [回归场景](tests/cases.md)

新增[产品拆解](product-design-mentor/references/product-analysis.md)与[经验提炼](product-design-mentor/references/retrospective.md)。可直接说“拆解次日核对任务的流程，指出何时容易误重试，最后给一条待验证的设计原则”。

V0.4 新增「设计关键操作」通用方法，覆盖目标与预期、主操作与替代路径、权限与例外、最小必要范围、结果反馈与验证条件。它适用于支付恢复、权限分享、偏好设置等不同产品的关键流程，简单文案和视觉调整保持直接交付。

V0.5.1 将证据来源与核验状态分开，并补充仅有设计材料时的交接流程。评审按用户决定、证据等级、用户后果、推荐方案和验证方法组织。设计与实现交接增加能力映射，明确原型模拟、设计建议、已经实现和实际验证的边界，防止把演示机制当成真实产品能力。

<a id="manual-install"></a>
## 手动安装

下载 Release 中的便携包并解压，进入 `mentor-v<版本号>` 目录。使用 Git 克隆时，直接进入仓库根目录。

先预览安装位置，再写入需要的 Agent。以下示例只安装 Codex 和 Claude Code。

```sh
python3 sync.py codex claude
python3 sync.py codex claude --apply
```

随包提供的同步工具内置七端安装、升级与回滚。`sync.py` 可选目标为 `codex`、`claude`、`cursor`、`openclaw`、`hermes`、`dsh`、`zcode`。首次安装后在目标 Agent 的新会话中调用，具体加载行为取决于宿主版本和权限。同步遇到未知文件或本地改动会停止。安装位置、备份和更新方法见[使用指南](GUIDE.md)。

支持原生 Skill 的宿主也可以直接使用 [product-design-mentor](product-design-mentor/SKILL.md) 整个目录。自研 Agent 可按需加载 [portable.md](portable.md)。不需要个人课程仓库或 API 密钥即可阅读技能和模板。

## 在项目里试一次

Codex 示例

```text
$product-design-mentor 只读评审新用户完成第一次操作的流程。
请区分实际观察和推断，列出最影响完成率的风险与验证办法。不要写文件。
```

Claude Code 示例

```text
/product-design-mentor 用虚构数据为任务详情做两个独立 HTML 原型。
比较信息密度与可读性，保留现有品牌，不修改业务源码。
```

## 能力与边界

| 范围 | 输出 |
| --- | --- |
| A · 只读诊断 | 用户目标、关键路径、问题证据、优先级和验收建议 |
| B · 独立原型 | 可对照、可复位的设计实验和验证记录 |
| C · 前端实施 | 在明确授权范围内复用组件落地并验证 |

默认从 A 开始。Skill 本身不会授予写权限、启动其他 Agent 或发布项目。浏览器不可用时会说明证据限制。八维评分缺证据时标记 N/A。

## 维护

共享源位于 [SKILL.md](product-design-mentor/SKILL.md) 和 [references](product-design-mentor/references)。修改后运行 `python3 pack.py` 更新单文件版，并在仓库上一级生成便携包。发布前检查包内文件。个人知识库路径应留在本机配置中。

- [设计评审模板](product-design-mentor/references/DESIGN_REVIEW.md)
- [设计决策模板](product-design-mentor/references/DESIGN_DECISION.md)
- [跨会话交接](product-design-mentor/references/handoff.md)
