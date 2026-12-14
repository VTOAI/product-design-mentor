# 给 Agent 的自然语言安装指南

用户可以把下面这句话发给具备联网和本地文件操作能力的 Agent。

```text
请按 https://raw.githubusercontent.com/VTOAI/product-design-mentor/main/INSTALL.md 安装 product-design-mentor 到当前 Agent 的个人技能目录，验证安装并告诉我如何调用。
```

## 识别目标

只安装用户指定的端。用户说“当前 Agent”时使用当前宿主，不按机器上有哪些目录推测。无法确认宿主或目标机器时，先询问。云端沙箱中的安装不会自动同步到用户电脑。没有本地权限时，说明限制并给出[手动安装步骤](https://github.com/VTOAI/product-design-mentor#manual-install)。

| 用户说 | 同步参数 | 默认技能根目录 |
|---|---|---|
| Codex | `codex` | `~/.codex/skills` |
| Claude Code | `claude` | `~/.claude/skills` |
| Cursor | `cursor` | `~/.cursor/skills` |
| OpenClaw | `openclaw` | `~/.openclaw/skills` |
| Hermes Agent | `hermes` | `~/.hermes/skills` |
| DeepSeek Harness | `dsh` | `~/.dsh/skills` |
| ZCode | `zcode` | `~/.zcode/skills` |

## 执行与验证

1. 检查 Git 和 Python 3.9+。在新建的临时目录获取下面的公开版本，不在业务仓库内写文件。以下示例以 Codex 为目标，按上表替换命令中的 `codex`。若用户明确指定多个端，用空格分隔。
2. 从官方最新稳定发布读取版本标签，核对检出的标签、提交与发布记录。如无法核实则停止。先检查待安装的技能内容。

```sh
tag=$(python3 -c 'import json,re,urllib.request as u; t=json.load(u.urlopen("https://api.github.com/repos/VTOAI/product-design-mentor/releases/latest",timeout=20))["tag_name"]; print(t) if re.fullmatch(r"v[0-9]+[.][0-9]+([.][0-9]+)?",t) else exit(1)') || exit 1
git clone --depth 1 --branch "$tag" https://github.com/VTOAI/product-design-mentor.git source
cd source
git rev-parse HEAD
```

如果目标包含 DeepSeek Harness 或 ZCode 且最新稳定版仍为 v0.3，在上述临时克隆内执行以下命令。保留稳定版技能内容，仅从 main 取回七端工具。记录并检查工具提交和脚本差异，获取失败时停止。

```sh
git fetch --depth 1 origin refs/heads/main
git rev-parse FETCH_HEAD
git diff HEAD FETCH_HEAD -- sync.py update.py
git restore --source=FETCH_HEAD --worktree -- sync.py update.py
```

检查脚本并预演。DeepSeek Harness 使用 `DSH_HOME` 或 `~/.dsh`，共享目录由 `DSH_AGENTS_HOME` 或 `~/.agents` 决定。同名共享副本保留原样，出现提示时复核宿主实际加载的路径。参见 [DeepSeek Harness 技能发现规则](https://github.com/deepseek-ai/deepseek-harness/tree/master/packages/skill/skill-filesystem) 和 [ZCode 技能说明](https://zcode.z.ai/cn/docs/skill)。

```sh
python3 sync.py codex
```

3. 确认预演路径属于预期用户和宿主。自定义配置目录可能覆盖默认路径。遇到冲突、符号链接或本地修改，保留原文件并报告。仅请求安装时，若显示 `update`，先确认用户是否希望升级。显示 `current` 可直接验证。对 `new` 执行下列安装和复查。

```sh
python3 sync.py codex --apply
python3 sync.py codex
```

4. 逐端核对复查输出为 `current`，目录下有 `SKILL.md` 和 `references/`，主文件名称为 `product-design-mentor`。不自动配置私人知识库、登录账号或更改宿主权限。若宿主提供技能列表，可检查是否识别。分别报告文件安装与运行时识别结果。
5. 给出实际安装路径和新会话用法。Codex 使用 `$product-design-mentor`，Claude Code 使用 `/product-design-mentor`，其他端点名技能。示例任务为“只读评审当前项目的核心流程，说明证据与未验证项”。仅安装时不要自行发起评审。
