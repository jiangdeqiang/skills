# 产品工作流 Agent Skills

一套基于 Agent Skills 开放格式的产品工作流技能，覆盖项目初始化、需求规划、PRD 编写、需求定稿、工单拆分、开发实施、需求验收、技术栈、设计系统与产品文案优化。

技能统一存放在 `.agents/skills/`，可通过 [Skills CLI](https://github.com/vercel-labs/skills) 安装到 Claude Code、OpenCode、Codex、Cursor 等受支持的 Agent。仓库中的技能只依赖通用的 `SKILL.md` 结构，不需要发布 npm 包，也不需要申请 npm 账号。

## 技能清单

| 技能 | 用途 |
| --- | --- |
| [`project-init`](.agents/skills/project-init/SKILL.md) | 初始化项目目录、需求清单和全局信息文档，或补充、更新既有项目的全局信息。 |
| [`requirements-plan`](.agents/skills/requirements-plan/SKILL.md) | 分析整体目标，完成需求切片、优先级、版本与依赖规划，并维护需求清单。 |
| [`write-prd`](.agents/skills/write-prd/SKILL.md) | 新建或更新 PRD，维护功能需求、验收标准和变更记录。 |
| [`requirements-talk`](.agents/skills/requirements-talk/SKILL.md) | 讨论并定稿需求，将状态从「讨论中」转为「已定稿」。 |
| [`to-ticket`](.agents/skills/to-ticket/SKILL.md) | 将已定稿需求拆分为可执行工单，并维护依赖与状态。 |
| [`implement-ticket`](.agents/skills/implement-ticket/SKILL.md) | 实施单个业务工单，补齐既定基础设施并完成验证。 |
| [`accept-requirement`](.agents/skills/accept-requirement/SKILL.md) | 验收需求及工单，将状态从「开发中」转为「已验收」。 |
| [`tech-stack`](.agents/skills/tech-stack/SKILL.md) | 确定或更新项目采用的技术栈和技术方案。 |
| [`design-sys`](.agents/skills/design-sys/SKILL.md) | 确定项目的前端设计系统，并生成相关文件。 |
| [`optimize-product-copy`](.agents/skills/optimize-product-copy/SKILL.md) | 检查、编写和优化产品界面文案，覆盖 PRD、原型、设计系统、错误提示、空状态等场景。 |
| [`grill-with-brief`](.agents/skills/grill-with-brief/SKILL.md) | 对计划、决策或想法进行层层盘问，在动手前发现假设、遗漏和风险。 |
| [`grilling`](.agents/skills/grilling/SKILL.md) | 对已有方案进行压力测试，通过追问完善决策依据和边界。 |

## 推荐工作流

完整的产品需求流程可以按以下顺序组织：

```text
project-init
    ↓
requirements-plan（整体或多个需求需要规划时）
    ↓
write-prd
    ↓
requirements-talk
    ↓
to-ticket
    ↓
implement-ticket
    ↓
accept-requirement
```

辅助技能可按需使用：

- `tech-stack`、`design-sys`：补充技术与设计约束。
- `grill-with-brief`、`grilling`：在规划或实施前进行压力测试。
- `optimize-product-copy`：在 PRD、原型或设计系统阶段优化产品文案。

单一且边界清晰的中小型需求可以跳过 `requirements-plan`，直接进入 `write-prd`。

## 环境准备

- 安装 Node.js 22.20 或更高版本，确保可以使用 `npx`。
- 准备一个 Skills CLI 支持的 Agent。
- 发布者和使用者都不需要 npm 账号。

检查运行环境：

```bash
node --version
npx --version
```

## 安装方法

### 查看仓库中的技能

```bash
npx skills add jiangdeqiang/skills --list
```

### 交互式安装

在需要使用技能的项目根目录运行：

```bash
npx skills add jiangdeqiang/skills
```

按照提示选择要安装的技能、目标 Agent 和安装范围。默认安装到当前项目。

### 安装单个技能

安装 `project-init` 到当前项目的 Claude Code：

```bash
npx skills add jiangdeqiang/skills \
  --skill project-init -a claude-code
```

安装到 OpenCode：

```bash
npx skills add jiangdeqiang/skills \
  --skill project-init -a opencode
```

其他受支持的 Agent 可替换 `--agent` 值，例如 `codex` 或 `cursor`。

### 安装全部技能

安装全部技能到当前项目的 Claude Code 和 OpenCode：

```bash
npx skills add jiangdeqiang/skills \
  --skill '*' -a claude-code -a opencode
```

### 用户级安装

添加 `--global` 或 `-g`，让技能在当前用户的多个项目中可用：

```bash
npx skills add jiangdeqiang/skills \
  --skill '*' -a claude-code -g
```

### 非交互式安装

添加 `--yes` 或 `-y` 跳过确认提示：

```bash
npx skills add jiangdeqiang/skills \
  --skill project-init -a claude-code -y
```

## 安装后使用

安装完成后，重新启动 Agent，或使用 Agent 提供的技能重新加载功能。随后可以直接用自然语言描述任务，Agent 会根据技能的 `description` 判断是否加载。

示例：

```text
使用 project-init 初始化一个名为 order-center 的项目，并收集项目背景和目标。
```

```text
使用 requirements-plan 规划订单中心的 MVP，拆出需求、优先级和版本。
```

```text
使用 write-prd 为 R001 编写 PRD，补充功能需求和验收标准。
```

```text
使用 optimize-product-copy 检查这个页面的按钮、错误提示和空状态文案。
```

不同 Agent 提供的文件、终端和权限能力可能不同。涉及代码修改或命令执行的技能，需要宿主 Agent 具备相应工具和用户授权。

## 仓库结构

```text
.
├── .agents/
│   └── skills/
│       ├── project-init/
│       │   ├── SKILL.md
│       │   └── references/
│       ├── requirements-plan/
│       │   ├── SKILL.md
│       │   ├── assets/
│       │   └── references/
│       ├── optimize-product-copy/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   └── scripts/
│       └── ...
├── LICENSE
└── README.md
```

每个技能目录至少包含一个 `SKILL.md`。`references/`、`assets/` 和 `scripts/` 等资源会与技能一起安装，技能内部使用相对路径引用这些资源。

## 贡献与更新

1. 在 `.agents/skills/<skill-name>/` 中新增或修改技能。
2. 确保 `SKILL.md` 包含 `name` 和 `description`，且 `name` 与目录名一致。
3. 在仓库根目录运行以下命令，确认安装器能够发现技能：

   ```bash
   npx skills add . --list
   ```

4. 提交并推送到 `main` 分支。
5. 用户重新运行安装命令，按提示更新本地技能。

## 许可证

见 [LICENSE](LICENSE)。
