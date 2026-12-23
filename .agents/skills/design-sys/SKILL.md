---
name: design-sys
description: 确定项目所采用的前端设计系统，并生成设计系统的相关文件
---

1. 读取 `docs/project-info.md` 和 `docs/tech-stack.md`，获取相关上下文。
2. 询问用户是指定设计系统还是由 AI 给出整体建议。如果由 AI 给出建议，则提供 4 个方案及对应示例页面供用户选择，相关页面存放到 `prototype/` 目录。
3. 反复沟通直到达成一致。
4. 依据沟通结论，将设计系统主文档写入 `designsystem/design-system.md`，相关资源文件存放到 `designsystem/` 目录。


