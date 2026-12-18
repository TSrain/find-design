---
name: find-design
description: Recommend quality-ranked design reference websites tailored to what the user wants to create (UI/UX, web landing pages, frontend motion/WebGL, typography, color systems, motion design, AI video, film shots, 3D/CG, or branding). Prioritizes 30 curated core sites in document order and supplements from a 100-site library. Use when the user runs /find-design or asks to find design references, inspiration sites, or visual benchmarks (找设计参考、想做 XX 找参考网站、设计灵感排行).
---

# find-design · 设计参考网站智能排行检索

根据用户「想做什么」，从 100 个实测有效的优质设计网站中筛选最对口的参考站，并按**精选优先 + 优质程度 + 场景贴合度**排出查阅清单。

## 排行与筛选原则

1. **核心优先（★ Tier 1，30 站）**：源自个人精选文档的 30 个高频核心站，在命中用户需求时**优先排在前列**，且同领域内遵循精选文档的优先顺位。
2. **优质补充（✦ Tier 2，70 站）**：在核心站之后，或面对核心库未直接覆盖的细分需求（如 B 端 SaaS、shadcn 换皮、游戏 UI、免费 CC0 3D 资产、品牌换标）时，按行业口碑与贴合度补充。
3. **贴合优先、宁缺毋滥**：只保留与当前创作目标真正相关的网站（默认输出 **5–8 个**），绝不为凑数强塞无关领域的 Tier 1 站点。
4. **链接零编造**：所有推荐网址必须严格来自 `data/sites.json` 或 [references/catalog.md](references/catalog.md)。

## 执行流程

### 第一步：拆解用户创作意图
从用户的描述中提取 4 个关键信息：
- **目标媒介**：App / SaaS 后台 / 官网落地页 / 个人作品集 / 前端动效 / Web 3D / 字体排印 / 配色换皮 / 动态视频 / AI 视频 / 电影镜头 / 3D 渲染 / 品牌平面
- **风格气质**：极简克制 / 深色暗黑 / 电影感 / 先锋实验 / 复古 Y2K / 去 AI 味
- **具体卡点**：定结构、理交互流程、查组件规范、抄代码、查镜头术语还是搭情绪板
- **限制条件**：是否强调「只看免费」或「只要顶级大奖」

若用户只说了一句极宽泛的“找点设计参考”，先给出跨领域高频入门榜，再简短追问具体媒介与风格。

### 第二步：执行检索脚本（优先）
运行本 skill 目录下的零依赖检索脚本，传入提炼后的中英文混合关键词以获得最准确的召回与排序：

```bash
python3 scripts/find_design.py "<提炼后的中英文关键词>" --top 10 --json
```

常用可选参数：
- `--category <id>`：限定领域（运行 `--list-categories` 查看全部 9 个分类 ID）
- `--free-only`：仅保留免费或含免费额度的网站（过滤纯付费站）
- `--core-only`：仅在 30 个 Tier 1 核心精选站中检索
- `--awards-only`：仅筛选国际权威设计奖项
- `--top <N>`：控制返回条数（默认 8）

> 若当前运行环境不支持执行 Python，请直接阅读 [references/catalog.md](references/catalog.md) 按相同两级优先规则人工精选。

### 第三步：结合具体场景整理输出
拿到脚本结果后，不要机械粘贴原始字段。挑选最契合的 **5–8 个** 网站，按下方模板输出，并将推荐理由和检索建议**定制到用户当前的具体项目**：

```markdown
## 为你匹配的设计参考排行

> 需求拆解：[一句话概括本次目标媒介、风格与核心卡点]
> 排序规则：`★ 核心优先`（精选文档优先顺位）→ `✦ 优质补充`（百站库优质补齐）

1. **[网站名](URL)** · `★ 核心优先` · `免费/部分免费/付费`
   - **为什么适合你**：[结合用户具体需求说明核心价值，1 句话]
   - **打开后怎么找**：[给出可直接使用的筛选项、栏目名或英文搜索词]

2. **[网站名](URL)** · `✦ 优质补充` · `...`
   - **为什么适合你**：...
   - **打开后怎么找**：...

### 建议查阅顺序（组合用法）
1. **先定骨架**：去 [站点 A] 看 ...
2. **再定视觉/质感**：去 [站点 B] 挑 ...
3. **最后落地/自查**：用 [站点 C] 拿代码或按规范核查 ...
```

## 示例

**示例 1：产品 + 落地页 + 动效**
- 用户输入：`/find-design 我想做一个暗黑风格的 AI SaaS 官网和定价页，带点克制的微交互，顺便去一下 AI 味`
- 检索命令：`python3 scripts/find_design.py "暗黑 深色模式 AI SaaS 官网 定价页 微交互 去AI味" --top 10 --json`
- 输出重点：优先排入 `★ 核心优先` 的 **Mobbin**（看成熟订阅定价页）、**awesome-design-md**（定品牌级令牌）、**Vercel Web Interface Guidelines**（上线前细节与去 AI 味自查）、**Recent（原 Godly）** / **Minimal Gallery**（校对当下风格与留白克制感）、**Rauno Freiberg** / **Motion 官方示例**（拿克制微交互与代码）；再由 `✦ 优质补充` 补入 **Dark Mode Design**（黑底层次）、**Impeccable**（AI 界面反模式检查）或 **SaaSFrame**。

**示例 2：AI 视频 + 电影感镜头**
- 用户输入：`/find-design 我想用 AI 生成一支赛博雨夜电影感广告短片，不知道怎么定构图和写运镜提示词`
- 检索命令：`python3 scripts/find_design.py "AI视频 电影感 广告 短片 构图 运镜 光影 提示词" --top 10 --json`
- 输出重点：优先排入 `★ 核心优先` 的 **Flim**（自然语言搜雨夜霓虹镜头）、**FILMGRAB**（拉片看经典电影布光）、**EyeCannndy**（运镜转场动图词典）、**StudioBinder 镜头语言指南**（查标准英文运镜词写提示词）、**Runway AI Film Festival**（看 AI 短片上限）、**ManvsMachine**（硬核广告光影质感）；再补充 **StillsLab**（免费细粒度镜头筛选）与 **Ciclope Festival**（分影视工种参考）。

## 参考资源
- 完整 100 站分类索引：[references/catalog.md](references/catalog.md)
- 结构化站点数据库：[data/sites.json](data/sites.json)
- 本地检索排序脚本：[scripts/find_design.py](scripts/find_design.py)
