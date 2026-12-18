#!/usr/bin/env python3
"""
find-design: Quality-ranked design reference search engine.

Prioritizes Tier-1 curated core sites (preserving document priority order)
and supplements with Tier-2 sites from the 100-site design reference library.
Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sites.json"

# Domain-aware bilingual intent & synonym expansions
SYNONYM_GROUPS: list[tuple[list[str], list[str]]] = [
    (["app", "移动", "手机", "ios", "android", "小程序", "移动端"], ["app", "ios", "android", "移动端", "ui", "ux"]),
    (["saas", "tob", "b端", "后台", "管理后台", "工作台", "仪表盘", "看板", "dashboard", "企业软件"], ["saas", "tob", "b端", "后台", "仪表盘", "dashboard", "工作台", "web应用", "ui"]),
    (["定价", "定价页", "pricing", "付费墙", "订阅", "paywall", "支付"], ["定价页", "付费墙", "订阅", "支付", "ui", "落地页"]),
    (["注册", "登录", "引导", "onboarding", "流程", "交互流程", "动线", "flow", "退订"], ["注册", "登录注册", "引导页", "onboarding", "交互流程", "用户流程", "flow", "ux"]),
    (["组件", "组件库", "设计系统", "规范", "design system", "按钮", "弹窗", "开关", "表单", "figma", "令牌", "token"], ["组件库", "设计系统", "基础组件", "组件规范", "design system", "figma", "设计令牌", "ui"]),
    (["官网", "品牌官网", "落地页", "landing", "首页", "首屏", "hero", "单页", "网页设计", "做网页", "做网站"], ["网页", "官网", "落地页", "landing page", "版式", "web"]),
    (["作品集", "个人主页", "个人网站", "简历", "portfolio"], ["作品集", "个人主页", "portfolio", "网页", "极简"]),
    (["极简", "留白", "简约", "克制", "高级感", "干净", "minimal"], ["极简", "留白", "克制", "minimal", "排版", "高级感"]),
    (["暗黑", "深色", "黑底", "dark", "dark mode", "深色模式"], ["深色模式", "暗黑模式", "暗黑风", "dark mode", "黑底"]),
    (["复古", "怀旧", "y2k", "千禧", "拟物"], ["复古", "y2k", "千禧风", "怀旧", "拟物化"]),
    (["去ai味", "ai味", "防ai", "廉价感", "自查", "清单", "checklist", "design.md"], ["去ai味", "ai味", "design.md", "设计令牌", "规范", "checklist", "反模式", "克制"]),
    (["ai界面", "ai前端", "ai网页", "ai产品", "ai saas", "喂给ai"], ["ai界面", "ai前端", "ai产品", "design.md", "设计令牌", "去ai味"]),
    (["动效", "动画", "微交互", "交互", "手感", "缓动", "弹簧", "滚动", "转场", "motion", "animation", "gsap", "framer"], ["动效", "微交互", "ui动效", "交互细节", "交互手感", "motion", "滚动动画", "弹簧", "转场", "前端"]),
    (["前端", "react", "vue", "nextjs", "tailwind", "shadcn", "css", "源码", "代码", "换皮"], ["前端", "react", "tailwind", "shadcn", "css", "源码", "动效", "组件库"]),
    (["webgl", "web3d", "three", "threejs", "three.js", "shader", "glsl", "着色器", "粒子", "流体", "3d网页"], ["webgl", "web3d", "three.js", "3d网页", "shader", "着色器", "粒子", "创意前端"]),
    (["字体", "排版", "排印", "字库", "字号", "字阶", "行高", "无衬线", "衬线", "混排", "font", "typography", "type", "字体搭配"], ["字体", "排版", "排印", "字库", "字体搭配", "typography", "font"]),
    (["配色", "颜色", "色卡", "调色板", "主题色", "色阶", "主题换皮", "网站配色", "color", "palette", "theme"], ["配色", "色彩系统", "色阶", "色卡", "调色", "主题", "color", "palette"]),
    (["视频", "短片", "宣传片", "广告", "tvc", "mv", "片头", "动态", "mg", "包装", "品牌片", "剪辑", "video"], ["动态设计", "视频", "短片", "广告", "宣传片", "motion", "mg动画", "片头", "mv"]),
    (["ai视频", "ai影像", "aigc", "生成视频", "runway", "sora", "可灵", "即梦", "seedance"], ["ai视频", "ai影像", "生成式视频", "镜头语言", "运镜", "电影感", "分镜"]),
    (["电影", "电影感", "镜头", "运镜", "景别", "机位", "分镜", "剧照", "拉片", "布光", "打光", "光影", "构图", "摄影", "调色", "film", "cinema"], ["电影", "电影感", "镜头", "运镜", "镜头语言", "剧照", "影视截图", "分镜", "构图", "布光", "光影", "摄影", "调色"]),
    (["3d", "三维", "渲染", "材质", "建模", "cg", "原画", "概念", "blender", "c4d", "unreal", "hdri", "pbr", "贴图", "视效", "vfx", "特效"], ["3d", "三维", "渲染", "材质", "cg", "原画", "概念设计", "建模", "灯光", "视效", "vfx", "hdri", "pbr"]),
    (["游戏", "游戏ui", "游戏界面", "游戏美术", "hud", "背包", "技能树"], ["游戏ui", "游戏界面", "游戏美术", "原画", "概念设计", "cg", "hud"]),
    (["品牌", "logo", "vi", "换标", "平面", "海报", "包装", "插画", "书籍", "brand", "branding", "graphic", "poster"], ["品牌", "logo", "换标", "平面", "海报", "包装", "插画", "视觉识别", "branding"]),
    (["情绪板", "moodboard", "灵感", "找图", "搜图", "发散", "收藏", "审美", "日常"], ["情绪板", "moodboard", "灵感", "搜图", "收藏夹", "视觉"]),
    (["奖项", "大奖", "评奖", "获奖", "天花板", "最高标准", "标杆", "award", "awards"], ["奖项", "评奖", "awards", "标杆", "天花板"]),
]

# Compound terms that should be matched before shorter substrings
COMPOUND_CJK_TERMS = [
    "ai视频", "ai影像", "ai界面", "ai前端", "ai网页", "ai产品", "去ai味", "ai味",
    "网站配色", "网页字体", "主题换皮", "字体搭配", "品牌换标", "镜头语言", "交互流程",
    "深色模式", "暗黑模式", "暗黑风格", "3d网页", "游戏ui", "游戏界面", "游戏美术",
    "品牌官网", "个人主页", "个人网站", "管理后台", "数据看板", "动态设计", "平面海报",
]

KNOWN_CJK_TERMS = sorted(
    {
        *COMPOUND_CJK_TERMS,
        *(
            term
            for triggers, targets in SYNONYM_GROUPS
            for term in (triggers + targets)
            if any("\u4e00" <= ch <= "\u9fff" for ch in term)
        ),
    },
    key=len,
    reverse=True,
)


def load_data() -> dict[str, Any]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Catalog file not found: {DATA_PATH}")
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_terms(query: str) -> tuple[list[str], list[str]]:
    """Extract raw query terms and domain-expanded terms."""
    q = query.strip().lower()
    if not q:
        return [], []

    raw_terms: list[str] = []

    # 1. Match compound terms first and mask them so sub-parts don't bleed across domains
    q_masked = q
    for compound in sorted(COMPOUND_CJK_TERMS, key=len, reverse=True):
        if compound in q_masked:
            raw_terms.append(compound)
            q_masked = q_masked.replace(compound, " ")

    # 2. English / numeric tokens from unmasked text (avoid bare "ai" if consumed by "ai视频" etc.)
    for tok in re.findall(r"[a-z0-9][a-z0-9.+_-]*", q_masked):
        if len(tok) >= 2 or tok in {"ui", "ux", "3d", "2d", "vi", "mv", "cg"}:
            if tok == "ai" and any(c in raw_terms for c in ("ai视频", "ai影像", "去ai味", "ai味")):
                continue
            raw_terms.append(tok)

    # 3. Match remaining known CJK domain terms
    for term in KNOWN_CJK_TERMS:
        if term in q_masked and term not in raw_terms:
            raw_terms.append(term)

    # 4. Also split whitespace / punctuation chunks for short exact Chinese phrases
    for chunk in re.split(r"[\s,，。、/|+；;：:！？!?（）()\[\]「」『』“”\"']+", q):
        if 2 <= len(chunk) <= 6 and chunk not in raw_terms:
            raw_terms.append(chunk)

    raw_terms = list(dict.fromkeys(raw_terms))

    # Expand synonyms tightly from matched raw_terms
    expanded: list[str] = []
    for triggers, targets in SYNONYM_GROUPS:
        if any(t in raw_terms for t in triggers):
            expanded.extend(targets)
    expanded = [t for t in dict.fromkeys(expanded) if t not in raw_terms]

    return raw_terms, expanded


def is_free_accessible(pricing: str) -> bool:
    return "免费" in pricing.lower()


def score_site(
    site: dict[str, Any],
    cat_map: dict[str, dict[str, Any]],
    query: str,
    raw_terms: list[str],
    expanded_terms: list[str],
) -> tuple[float, float, list[str]]:
    """
    Returns (final_score, relevance_score, matched_reasons).
    Tier-1 curated sites that directly match the user's intent take priority in
    document order, while Tier-2 sites from the 100-site library supplement cleanly.
    """
    if not query.strip():
        if site["tier"] == 1:
            base = 200.0 - float(site["docOrder"] or 99)
        else:
            base = float(site["qualityScore"])
        return base, 1.0, []

    q_lower = query.strip().lower()
    name_l = site["name"].lower()
    tags_l = [t.lower() for t in site.get("tags", [])]
    summary_l = site.get("summary", "").lower()
    best_for_l = site.get("bestFor", "").lower()
    how_l = site.get("howToUse", "").lower()
    cat_info = cat_map.get(site["category"], {})
    cat_text = f"{cat_info.get('name', '')} {cat_info.get('description', '')}".lower()

    direct_relevance = 0.0
    matched: list[str] = []

    # Direct name hit
    if q_lower in name_l or (len(name_l) >= 3 and name_l in q_lower):
        direct_relevance += 30.0
        matched.append(f"站名直达:{site['name']}")

    # Award intent bonus
    award_triggers = ("奖", "大奖", "评奖", "获奖", "award")
    if site.get("isAward") and any(a in q_lower for a in award_triggers):
        direct_relevance += 14.0
        matched.append("权威奖项")

    # Raw term scoring (strongest signal)
    raw_hits = 0
    for term in raw_terms:
        hit = False
        if term == name_l or (len(term) >= 3 and term in name_l):
            direct_relevance += 16.0
            hit = True
        if term in tags_l:
            direct_relevance += 12.0
            hit = True
        elif any(
            (len(term) >= 2 and term in tag) or (len(tag) >= 2 and tag in term)
            for tag in tags_l
        ):
            direct_relevance += 6.5
            hit = True
        if term in best_for_l:
            direct_relevance += 4.5
            hit = True
        elif term in summary_l or term in how_l:
            direct_relevance += 3.0
            hit = True
        if term in cat_text:
            direct_relevance += 2.0
            hit = True
        if hit:
            raw_hits += 1
            matched.append(term)

    # Expanded synonym scoring (secondary recall signal, capped)
    exp_score = 0.0
    for term in expanded_terms:
        if term in tags_l:
            exp_score += 4.5
            if term not in matched:
                matched.append(term)
        elif term in best_for_l or term in summary_l:
            exp_score += 2.0
    exp_score = min(exp_score, 15.0)

    relevance = direct_relevance + exp_score
    if raw_hits >= 2:
        relevance += min((raw_hits - 1) * 3.0, 12.0)

    # Require meaningful relevance to prevent incidental noise
    if relevance < 6.0:
        return 0.0, 0.0, []

    # Priority ranking:
    # - Tier 1 sites with a direct match (direct_relevance >= 10) get strong priority
    #   and preserve document priority order (docOrder).
    # - Tier 1 sites with only weak/synonym match do NOT jump over strong Tier 2 matches.
    if site["tier"] == 1:
        doc_bonus = (31.0 - float(site["docOrder"] or 30)) * 0.35
        if direct_relevance >= 12.0:
            tier_boost = 34.0
        elif direct_relevance >= 6.0:
            tier_boost = 16.0
        else:
            tier_boost = 2.0
        final_score = relevance + tier_boost + doc_bonus
    else:
        quality_bonus = (float(site["qualityScore"]) - 72.0) * 0.4
        final_score = relevance + quality_bonus

    return round(final_score, 2), round(relevance, 2), matched[:6]


def format_markdown(
    results: list[dict[str, Any]],
    query: str,
    cat_map: dict[str, dict[str, Any]],
) -> str:
    if not results:
        return (
            f"未在 100 个设计参考站中找到与「{query}」直接匹配的条目。\n"
            "建议换用更具体的创作媒介或场景关键词（如 UI、落地页、深色模式、动效、字体、配色、运镜、3D、品牌）。"
        )

    lines: list[str] = []
    header = f"## 设计参考推荐排行（关键词：{query}）" if query else "## 设计参考推荐排行"
    lines.append(header)
    lines.append("")
    lines.append("> 排序规则：优先展示精选文档核心站点（★ 核心优先，按文档顺位），并结合扩展百站库（✦ 优质补充）按优质程度与场景贴合度综合排行。")
    lines.append("")

    for idx, item in enumerate(results, start=1):
        site = item["site"]
        badge = "★ 核心优先" if site["tier"] == 1 else "✦ 优质补充"
        cat_name = cat_map.get(site["category"], {}).get("name", site["category"])
        lines.append(f"### {idx}. [{site['name']}]({site['url']}) `{badge}` · `{site['pricing']}`")
        lines.append(f"- **分类**：{cat_name}")
        lines.append(f"- **定位**：{site['summary']}")
        lines.append(f"- **适合场景**：{site['bestFor']}")
        lines.append(f"- **怎么用**：{site['howToUse']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find and rank design reference websites by quality and curated priority."
    )
    parser.add_argument("query", nargs="*", help="What you want to design or look up")
    parser.add_argument("--category", "-c", help="Filter by category ID")
    parser.add_argument("--top", "-n", type=int, default=8, help="Max results to return (default: 8)")
    parser.add_argument("--free-only", action="store_true", help="Only include free or freemium sites")
    parser.add_argument("--core-only", action="store_true", help="Only include Tier-1 core curated sites")
    parser.add_argument("--awards-only", action="store_true", help="Only include award platforms")
    parser.add_argument("--list-categories", action="store_true", help="List available categories")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")

    args = parser.parse_args()
    data = load_data()
    categories = data["categories"]
    cat_map = {c["id"]: c for c in categories}
    sites = data["sites"]

    if args.list_categories:
        counts: dict[str, tuple[int, int]] = {}
        for s in sites:
            t1, t2 = counts.get(s["category"], (0, 0))
            if s["tier"] == 1:
                t1 += 1
            else:
                t2 += 1
            counts[s["category"]] = (t1, t2)
        if args.json:
            out = [
                {
                    **c,
                    "tier1Count": counts.get(c["id"], (0, 0))[0],
                    "tier2Count": counts.get(c["id"], (0, 0))[1],
                    "totalCount": sum(counts.get(c["id"], (0, 0))),
                }
                for c in categories
            ]
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            print("可用分类（核心优先 + 扩展补充）：")
            for c in categories:
                t1, t2 = counts.get(c["id"], (0, 0))
                print(f"- {c['id']:16s} | {c['name']}（核心 {t1} + 补充 {t2} = 共 {t1 + t2} 站）")
        return 0

    if args.category and args.category not in cat_map:
        valid = ", ".join(cat_map.keys())
        print(f"Error: unknown category '{args.category}'. Valid categories: {valid}", file=sys.stderr)
        return 2

    query = " ".join(args.query).strip()
    raw_terms, expanded_terms = extract_terms(query)

    candidates = sites
    if args.category:
        candidates = [s for s in candidates if s["category"] == args.category]
    if args.core_only:
        candidates = [s for s in candidates if s["tier"] == 1]
    if args.awards_only:
        candidates = [s for s in candidates if s.get("isAward")]
    if args.free_only:
        candidates = [s for s in candidates if is_free_accessible(s["pricing"])]

    scored: list[dict[str, Any]] = []
    for s in candidates:
        final_score, relevance, matched = score_site(s, cat_map, query, raw_terms, expanded_terms)
        if final_score > 0:
            scored.append(
                {
                    "score": final_score,
                    "relevance": relevance,
                    "matched": matched,
                    "site": s,
                }
            )

    scored.sort(
        key=lambda x: (
            -x["score"],
            x["site"]["tier"],
            x["site"]["docOrder"] if x["site"]["docOrder"] is not None else 999,
            -x["site"]["qualityScore"],
        )
    )

    top_n = max(1, min(args.top, 100))
    results = scored[:top_n]

    if args.json:
        payload = {
            "query": query,
            "totalMatched": len(scored),
            "returned": len(results),
            "results": [
                {
                    "rank": i,
                    "score": r["score"],
                    "relevance": r["relevance"],
                    "matched": r["matched"],
                    "tier": r["site"]["tier"],
                    "tierLabel": "核心优先" if r["site"]["tier"] == 1 else "优质补充",
                    "docOrder": r["site"]["docOrder"],
                    "qualityScore": r["site"]["qualityScore"],
                    "category": r["site"]["category"],
                    "categoryName": cat_map.get(r["site"]["category"], {}).get("name", ""),
                    "name": r["site"]["name"],
                    "url": r["site"]["url"],
                    "pricing": r["site"]["pricing"],
                    "summary": r["site"]["summary"],
                    "bestFor": r["site"]["bestFor"],
                    "howToUse": r["site"]["howToUse"],
                }
                for i, r in enumerate(results, start=1)
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(results, query, cat_map))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
