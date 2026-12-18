# find-design

一个可跨 Agent 复用的设计参考网站检索 Skill：告诉 AI **“我想做什么”**，它就会从 100 个实测有效的优质设计参考站中匹配最对口的资源，并按 **核心精选优先 + 优质程度 + 场景贴合度** 排出查阅榜单与组合使用顺序。

兼容 **Antigravity / Codex / Claude Code / Cursor** 等支持 Agent Skills 规范的工具，自带零依赖本地检索脚本（Python 3 标准库，无需安装任何第三方包）。

---

## 核心特性

- **按意图找参考**：支持直接用自然语言描述目标（如“我想做暗黑风格的 AI SaaS 定价页”“我想写赛博雨夜 AI 视频运镜提示词”“我想给 shadcn 换皮配色”）。
- **两级优质排行**：
  - `★ 核心优先`（30 站）：覆盖全部 9 大领域的高频核心精选站，命中场景时优先排在前列，并保持精选顺位。
  - `✦ 优质补充`（70 站）：覆盖 B 端 SaaS、shadcn 换皮、Shader、免费 CC0 3D 资产、游戏 UI、品牌换标与国际大奖，按质量与贴合度精准补位。
- **9 大创作领域全覆盖**：产品 UI / 网页落地页 / 前端动效与 Web 3D / 字体排印 / 配色主题 / 动态与 AI 影像 / 影视镜头 / 3D 与 CG / 情绪板与品牌平面。
- **不止给链接**：同时输出适合场景、打开后的具体检索技巧，以及 2–3 步组合查阅顺序。

---

## 安装方式

### 方式一：使用 Agent Skills CLI 一键安装（推荐）

```bash
npx skills add TSrain/find-design -g -y
```

### 方式二：手动克隆到各 Agent 的全局 Skills 目录

按你使用的工具任选一行执行：

```bash
# Antigravity / Codex / 通用 Agent Skills 目录
git clone https://github.com/TSrain/find-design.git ~/.agents/skills/find-design

# Claude Code
git clone https://github.com/TSrain/find-design.git ~/.claude/skills/find-design

# Cursor
git clone https://github.com/TSrain/find-design.git ~/.cursor/skills/find-design
```

> 仅需在单个项目内启用时，将目标路径改为当前仓库下的 `.agents/skills/find-design` 或 `.cursor/skills/find-design`。

### 方式三：本地命令行直接使用（不依赖 Agent 也可跑）

```bash
python3 scripts/find_design.py "暗黑风格 SaaS 定价页 微交互" --top 8
python3 scripts/find_design.py "AI视频 电影感 运镜 光影" --free-only
python3 scripts/find_design.py --category ui-ux --core-only
python3 scripts/find_design.py --list-categories
```

---

## 使用示例

安装完成后，在对话中直接输入 `/find-design` 或用自然语言提问即可：

- `/find-design 我想做一个极简暗黑风格的 AI SaaS 官网和定价页，顺便去一下 AI 味`
- `/find-design 我想用 AI 生成电影感广告短片，不知道怎么定构图和写运镜提示词`
- `/find-design 我在做 React + shadcn 后台，想要高级感配色方案和丝滑微交互代码`
- `/find-design 我想做 3D 产品渲染大片，需要免费可商用的 HDRI 贴图和顶级材质光影参考`
- `/find-design 我要给品牌做 Logo 升级和平面海报，只看免费的高审美参考站`

---

## 目录结构

```text
find-design/
├── SKILL.md                 # Skill 主指令与输出模板（Agent 读取入口）
├── README.md                # 项目说明与安装文档
├── LICENSE                  # MIT 开源协议
├── data/
│   └── sites.json           # 100 个设计参考站结构化数据库（30 核心 + 70 补充）
├── references/
│   └── catalog.md           # 按 9 大领域整理的完整 Markdown 参考目录
└── scripts/
    └── find_design.py       # 零依赖中英文双语意图检索与质量排行脚本
```

---

## 自定义扩展

想要加入自己私藏的设计网站或调整优先级：

1. 编辑 `data/sites.json`，新增或修改站点条目：
   - `"tier": 1` 与 `"docOrder"` 控制核心优先梯队与顺位；
   - `"tier": 2` 与 `"qualityScore"` 控制扩展补充梯队的排行权重；
   - `"tags"` 支持中英文关键词，直接影响召回准确度。
2. 同步更新 `references/catalog.md` 即可生效。

---

## 致谢与协议

- 扩展百站索引的初始选题灵感参考自 EianLu 的设计网站整理清单，所有条目均已按创作场景重新归类并重写说明。
- 本项目采用 [MIT License](./LICENSE) 开源，欢迎 Fork、定制与分享。
