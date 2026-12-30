# 版本记录

## 0.11 · 2026-12-31

- [V0.11 正式版](https://github.com/VTOAI/product-design-mentor/releases/tag/v0.11) 包含下方 V0.10 候选阶段的全部改动。V0.9 用户可直接升级。

- 新增[设计质量与决策可靠性](product-design-mentor/references/decision-quality.md)。同一组输入比较分配规则，核对来源、单位、临界精度、资格与时效。把版式、提示、按钮和实际回执放在一起检查。
- 调整网站首屏、开发交接、设计决策和设计沉淀流程。保留局部请求的简短交付。新增[四个使用场景](README.md#v011)和 [E189–E196](tests/cases.md)。
- 提供[长期对照评测工具](tests/COMPARISON.md)。可对照无技能或指定旧版，保存评测材料，分轮收集答案，交换盲评顺序，区分两位评审的一致选择、持平、未知与分歧。离线工具随完整包提供，真实答卷与评测记录不进入发布包。

## 0.10 · 本地候选，内容并入 0.11

- 新增[公共服务、可读性与无障碍](product-design-mentor/references/public-services.md)。从是否适用、需要什么、哪里求助，走到填写、改答与回执。区分始终可见的后果、原地帮助和离页操作。补充[四个场景](README.md#public-services)和 [E183–E188](tests/cases.md)。

- 新增[课程、练习与学习激励](product-design-mentor/references/learning-experience.md)。按要学会的动作安排示例、练习与复查。分开呈现学习计划、参与、独立表现和正式结果。补充[四个场景](README.md#learning-experience)和 [E177–E182](tests/cases.md)。

- 新增[图片探索、作品集与内容社区](product-design-mentor/references/visual-discovery.md)。区分浏览顺序与作品叙事、单图与原项目、创作者与整理者。让人能沿来路返回，知道收藏和公开各自影响什么。补充[四个场景](README.md#visual-discovery)和 [E171–E176](tests/cases.md)。

- 新增[创意网站与沉浸式交互](product-design-mentor/references/creative-experience.md)。把视觉特征落实为可操作的体验，分别设计发现、操控、脱困与退出。按目的保留直达路径。补充[四个场景](README.md#creative-experience)和 [E165–E170](tests/cases.md)。

- 新增[内容网站与编辑排版](product-design-mentor/references/editorial-reading.md)。用图题关系、体裁和署名组织选文。长文试排要能从证据回到原句，查阅页让人直接得到答案。补充[四个场景](README.md#editorial-reading)和 [E159–E164](tests/cases.md)。

- 新增[电商场景与组合选购](product-design-mentor/references/shopping-and-configuration.md)，覆盖生活方式表达、图片选品、规格交集、个性化预览、套装与单卖、复用已有物品、包装换算和配置联动。补充[八个场景](README.md#shopping)和 [E143–E158](tests/cases.md)。

- 扩展[网站设计指南](product-design-mentor/references/website-design.md)的品牌视觉、内容叙事与消费决策。补充主张与证据、信任范围、条件变化后的可用性、费用比较与有效转化验证。新增[八个场景](README.md#consumer)和 [E127–E142](tests/cases.md)。

- 新增[按需求设计网站](product-design-mentor/references/website-design.md)。从访客目标和访问入口推导页面结构、主操作、视觉语言、手机布局与前端验收。更新技能入口、需求简报、产品拆解和设计沉淀流程，补充[八个网站场景](README.md#websites)与 [E115–E126](tests/cases.md)。

- 新增[任务规划与资源调度](product-design-mentor/references/planning-and-scheduling.md)，覆盖任务分解、里程碑、甘特图、关键路径、时段与资源冲突、改期联动及多 Agent 交接。补充[十个排期场景](README.md#planning)和 [E101–E114](tests/cases.md)。

- 新增[结构化数据与多视图](product-design-mentor/references/structured-data.md)，从一行代表什么到关联解除、历史取值、跨视图编辑、矩形粘贴和低代码按钮的目标。补充[十个表格场景](README.md#tables)和 [E087–E100](tests/cases.md)。

- 新增[工作流编排与配置](product-design-mentor/references/workflow-design.md)，覆盖列表与画布、条件设置、字段映射、分支与汇合、循环次数、试跑影响和版本生效。补充[十个工作流场景](README.md#workflows)和 [E074–E086](tests/cases.md)。

- 新增[数据可视化与实时监控](product-design-mentor/references/monitoring.md)。高密度看板分开优先处理和稳定对照，图表在缩放、联动与换屏后交代实际时段、统计粒度和比较基准。回看与交班时区分画面更新、数据收齐、告警结束和实际恢复。
- 新增[十个使用场景](README.md#v010)和 [E062–E073](tests/cases.md)。保留原有的看板明细核对入口，补充从 V0.9 升级与回滚的脚本测试。

## 0.9 · 2026-12-30

- 新增[AI 上下文与人机协作](product-design-mentor/references/ai-collaboration.md)。从选资料和核对引用，到中途改计划、查看工具进度、接管与交还，再到沿用手改稿和局部撤销。新增[八个 AI 原生产品场景](README.md#ai-sources)和 E053–E061。
- 新增[变更审查与发布排障](product-design-mentor/references/developer-tools.md)，从变更范围、个人进度和合并条件追到部署实例、流量、请求日志与回滚后的发布行为。补充[七个开发者工具场景](README.md#change-range)及 E046–E052。
- 将[设计沉淀](README.md#design-learning)确立为长期迭代机制。项目实践和外部学习共用决策记录，遇到反证可收窄或撤回原判断。补充安装版交接、独立迁移验证和回归案例 E042–E045。
- 新增[编辑器与工作区布局](product-design-mentor/references/editor-workspace.md)，覆盖多选改属性、键盘焦点、临时面板和从速览进入编辑。协作指南补充共享引用、建议采纳、结构锁与跟随退出。新增[六个使用场景](README.md#selection-edit)和回归案例 E036–E041。
- 新增[从外部成熟网站迭代 Skill](README.md#external-learning)的方式，与项目实战并行。补充来源核对、跨场景迁移、反例、旧版对照和回归案例 E029–E031。
- 补充[队列暂缓与报表明细](product-design-mentor/references/workspace-design.md)、共享列表和导出覆盖。区分个人与团队可见范围、固定名单与历史快照、批次归属与事件日期、完整摘要与截断明细。新增[四个使用场景](README.md#queue-scope)和回归案例 E032–E035。
- 新增[协作编辑与草稿保护](product-design-mentor/references/collaborative-editing.md)。区分保存原件和创建恢复副本，覆盖离线冲突、跨窗口重复恢复与确认期间的版本变化。
- [交付与验收设计](product-design-mentor/references/delivery-acceptance.md)补充清单遗漏和当前可用性。[操作中断与恢复](product-design-mentor/references/operation-recovery.md)补充部分恢复后的反馈、未处理项和救援副本。
- [执行进度与依赖](product-design-mentor/references/execution-progress.md)补充版本归属和估算复核。[搜索与导航](product-design-mentor/references/search-navigation.md)补充跨页引用、权限变化及返回编辑。
- 新增 E023–E028 六个脱敏回归案例。升级与回滚检查覆盖 V0.8 各端副本，便携版检查覆盖全部附录。

## 0.8 · 2026-12-30

- 新增[操作中断与恢复](product-design-mentor/references/operation-recovery.md)。区分查回执、继续原操作和重新发起，覆盖部分生效、并发防重、复用中间成果和 AI 自主恢复的授权边界。
- 新增[执行进度与依赖](product-design-mentor/references/execution-progress.md)。从受阻事项定位上游原因，分开说明总历时、实际执行、等待和费用缺口。
- 首页与待办指南补充受影响数量和独立待办的区别。交付与验收指南增加从当前结论追到逐项证据的详情页设计。
- 新增 E017–E022 六个脱敏案例，扩充便携包、指南引用和多端升级回滚检查。本版打包工具包含 V0.7 标签之后加入的共享目录支持。

## 0.7 · 2026-12-27

新增首页与待办、搜索与导航两份按需指南，覆盖信息优先级、独立待办识别、统计口径、查找范围、隐私和返回路径。交付与验收指南补充 AI 推荐依据、人工异议与证据覆盖。便携包保留通用材料，项目案例继续保存在仓库。

## 0.6 · 2026-12-27

新增按需读取的交付与验收设计指南，区分交付进度、逐项验证和确认验收，说明变更后如何复用有效证据和确定复验范围。新增六条跨产品回归场景。发布包补齐 MIT 许可证、试用方案和实战案例。

## 0.5.1 · 2026-12-17

区分评审的证据来源与核验状态。只有设计材料时仍可交付设计规格与能力映射，将真实契约和副作用列为实施前待核实项。新增两条行为回归案例。

## 0.5 · 2026-12-17

升级设计评审模板，加入证据等级、用户预期与实际后果、推荐路径和可观察验收。增强设计与实现交接，增加能力映射、原型与真实契约区分、操作副作用与回执核对，以及实现后的验收和回报要求。核心操作方法与七端同步、升级和回滚工具保持兼容。

## 0.4 · 2026-12-15

新增“设计关键操作”通用方法，把用户目标、界面预期与实际能力落实到主操作、替代路径、状态反馈和验证条件。补充了扩大访问时的权限与最小范围判断、限制来源与例外授权、撤回与数据删除的区别，以及对期限、退款等用户承诺的证据检查。保留既有只读诊断、独立原型、前端实施边界和七端同步、升级与回滚工具。

## 0.3.1 · 2026-12-14

新增 DeepSeek Harness（`dsh`）和 ZCode（`zcode`）的安装、版本检查、升级、备份与回滚。七端工具随包分发。保留 Harness 共享目录中的同名副本，拒绝重复目标路径。

## 0.3 · 2026-12-14

新增产品拆解和复盘流程、自然语言更新、稳定版检查、升级备份与校验回滚。加入八个设计回归场景、反馈模板和自动检查。旧版无校验清单的备份需人工核对。

## 0.2

共用技能、五端安装、单文件版、跨 Agent 交接与自然语言安装。
