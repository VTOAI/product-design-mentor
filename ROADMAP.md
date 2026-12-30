# 版本路线

- V0.3 覆盖拆解、复盘和版本维护。发布前运行工具测试，按八个场景记录模型表现。
- V0.3.1 覆盖七端安装、升级和回滚。
- V0.4 正式采用“设计关键操作”通用方法，面向不同产品的任务流程提供目标、权限、状态与反馈判断；同步升级、备份、回滚和七端兼容保持不变。
- V0.5.1 补充有限证据下的实现交接和两条行为回归案例。
- V0.5 升级设计评审与实现交接，强调证据等级、用户决定、真实能力映射和实现后的实际验证。
- 后续根据复盘证据筛选通用原则，保留产品特有约束。版本安排以实际验证为准。

## V0.6 · 交付与验收设计

[交付与验收设计](product-design-mentor/references/delivery-acceptance.md)按需使用，覆盖多维进度、逐项证据、变更后的局部复验及可行动的状态提示。行为回归场景见 [E011–E016](tests/cases.md)。

## V0.7 · 信息架构与跨入口体验

按需选读[首页与待办](product-design-mentor/references/workspace-design.md)和[搜索与导航](product-design-mentor/references/search-navigation.md)。扩展交付与验收指南中的 AI 辅助核对和统计口径。普通视觉调整沿用原流程。

## V0.8 · 复杂任务与异常恢复设计

[操作中断与恢复](product-design-mentor/references/operation-recovery.md)回答能否继续、会重做哪些步骤和何时交给人工。[执行进度与依赖](product-design-mentor/references/execution-progress.md)回答谁在等谁、重试耗时和费用如何核对。首页按独立决定组织待办，详情按验收缺口追溯证据。

用 [E017–E022](tests/cases.md) 核对批量邮件、视频合成、付款回执、审批依赖、AI 修复和并行任务。以 E016 复查简单请求能否保持简洁。后续观察用户能否准确预判恢复范围，记录误重试、重复计费风险和找回原操作的路径。
