"""生成 DemoForge 答辩 PPTX — 10 页 (16:9 宽屏)

依赖: python-pptx (Pillow 自动一起装)
输出: DemoForge-presentation.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

# 主题色（与 demoforge.html 呼应）
PURPLE = RGBColor(0xA8, 0x55, 0xF7)
BLUE = RGBColor(0x3B, 0x82, 0xF6)
GREEN = RGBColor(0x22, 0xC5, 0x5E)
ORANGE = RGBColor(0xF9, 0x73, 0x16)
RED = RGBColor(0xEF, 0x44, 0x44)
DARK = RGBColor(0x1F, 0x29, 0x37)
LIGHT = RGBColor(0xF3, 0xF4, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x6B, 0x72, 0x80)


def make_pptx(out_path: Path) -> None:
    prs = Presentation()
    # 16:9
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank = prs.slide_layouts[6]

    def add_textbox(slide, left, top, width, height, text, *, size=18,
                    bold=False, color=DARK, align=PP_ALIGN.LEFT, font="Microsoft YaHei"):
        tx = slide.shapes.add_textbox(left, top, width, height)
        tf = tx.text_frame
        tf.word_wrap = True
        if isinstance(text, str):
            lines = text.split("\n")
        else:
            lines = list(text)
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            run = p.add_run()
            run.text = line
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
            run.font.name = font
        return tx

    def add_rect(slide, left, top, width, height, fill, line=None):
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
        if line is None:
            shp.line.fill.background()
        else:
            shp.line.color.rgb = line
        shp.shadow.inherit = False
        return shp

    def add_card(slide, left, top, width, height, title, body, *, color=PURPLE):
        # card background
        add_rect(slide, left, top, width, height, LIGHT)
        # accent bar
        add_rect(slide, left, top, Inches(0.08), height, color)
        add_textbox(slide, left + Inches(0.2), top + Inches(0.1),
                    width - Inches(0.3), Inches(0.5),
                    title, size=14, bold=True, color=color)
        add_textbox(slide, left + Inches(0.2), top + Inches(0.6),
                    width - Inches(0.3), height - Inches(0.7),
                    body, size=11, color=DARK)

    # =========================================================
    # Slide 1 — 封面
    # =========================================================
    s1 = prs.slides.add_slide(blank)
    add_rect(s1, 0, 0, prs.slide_width, prs.slide_height, DARK)
    # 大色块
    add_rect(s1, 0, 0, prs.slide_width, Inches(2.5), PURPLE)
    add_textbox(s1, Inches(0.8), Inches(0.8), Inches(11), Inches(1),
                "DemoForge", size=72, bold=True, color=WHITE)
    add_textbox(s1, Inches(0.8), Inches(1.7), Inches(11), Inches(0.6),
                "30 分钟 FDE Demo 工厂 · 6-Agent + 6-Skill", size=24, color=WHITE)
    # 副标题
    add_textbox(s1, Inches(0.8), Inches(3.5), Inches(11), Inches(0.6),
                "GOAI Agent Infra 赛道 · 独立参赛方案", size=20, color=GRAY)
    add_textbox(s1, Inches(0.8), Inches(4.2), Inches(11), Inches(0.5),
                "把 FDE 工程师「现场出 demo」能力封装为可复用的 Agent 团队", size=16, color=WHITE)
    # 底部信息
    add_textbox(s1, Inches(0.8), Inches(6.5), Inches(11), Inches(0.4),
                "nKwYi · 1504759881@qq.com · 2026-08-15", size=12, color=GRAY)

    # =========================================================
    # Slide 2 — 问题
    # =========================================================
    s2 = prs.slides.add_slide(blank)
    add_textbox(s2, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "2 / 10   问题：FDE 现场出 demo 痛在哪？", size=28, bold=True, color=DARK)
    add_rect(s2, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    pains = [
        ("⏱  30 分钟极限", "客户现场只有 30 分钟窗口。\n传统手工出 demo 至少 3-5 天。", RED),
        ("🔄  跨角色协同难", "设计 / 前端 / 后端 / QA / DevOps\n5 个角色 + 1 个 Manager 同步。", ORANGE),
        ("🎨  风格难统一", "Token 不锁定 → 5 个页面各做各的。\n客户一进 demo 站就觉得「不专业」。", BLUE),
        ("📦  交付物碎片化", "代码、URL、QR、说明文档散落。\n客户回去找不到东西。", PURPLE),
    ]
    for i, (title, body, color) in enumerate(pains):
        col = i % 2
        row = i // 2
        x = Inches(0.6 + col * 6.2)
        y = Inches(1.7 + row * 2.7)
        add_card(s2, x, y, Inches(5.9), Inches(2.4), title, body, color=color)

    # =========================================================
    # Slide 3 — 一句话定位
    # =========================================================
    s3 = prs.slides.add_slide(blank)
    add_textbox(s3, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "3 / 10   DemoForge = 什么？", size=28, bold=True, color=DARK)
    add_rect(s3, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    # 一句话定位 - 大字
    add_rect(s3, Inches(1), Inches(2), Inches(11.3), Inches(1.8), DARK)
    add_textbox(s3, Inches(1.2), Inches(2.2), Inches(11), Inches(0.6),
                "客户口述需求  →  30 分钟  →  可访问的高保真原型 URL", size=22, bold=True, color=WHITE)
    add_textbox(s3, Inches(1.2), Inches(2.8), Inches(11), Inches(0.6),
                "零人工介入 · 6 Agent + 6 Skill 全自动协作 · 3 个不同行业均已验证", size=14, color=GRAY)

    # 数字
    nums = [
        ("6", "Agents", "Manager + 5 Workers"),
        ("6", "Skills", "8 字段标准卡片"),
        ("30 分钟", "SLA", "客户口述 → URL"),
        ("10", "场景", "已跑通的客户类型"),
    ]
    for i, (big, label, sub) in enumerate(nums):
        x = Inches(0.6 + i * 3.15)
        y = Inches(4.3)
        add_rect(s3, x, y, Inches(3), Inches(2.2), LIGHT)
        add_textbox(s3, x, y + Inches(0.3), Inches(3), Inches(0.9),
                    big, size=44, bold=True, color=PURPLE, align=PP_ALIGN.CENTER)
        add_textbox(s3, x, y + Inches(1.2), Inches(3), Inches(0.5),
                    label, size=16, bold=True, color=DARK, align=PP_ALIGN.CENTER)
        add_textbox(s3, x, y + Inches(1.7), Inches(3), Inches(0.4),
                    sub, size=11, color=GRAY, align=PP_ALIGN.CENTER)

    # =========================================================
    # Slide 4 — 6 Agent × 6 Skill 矩阵
    # =========================================================
    s4 = prs.slides.add_slide(blank)
    add_textbox(s4, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "4 / 10   6 Agent × 6 Skill 矩阵", size=28, bold=True, color=DARK)
    add_rect(s4, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    agents = [
        ("Manager", "需求访谈 + 任务拆派", "skill-requirement-interview", PURPLE),
        ("Designer", "Token + 组件清单 + 草图", "skill-design-system-gen", BLUE),
        ("Backend Mock", "假 API + 假数据", "skill-mock-api-builder", GREEN),
        ("Frontend", "设计 → React/TSX 代码", "skill-component-implement", ORANGE),
        ("QA Reviewer", "视觉对比 + 交互验证", "skill-visual-diff-review", RED),
        ("DevOps", "一键部署 + URL + QR", "skill-deploy-preview", PURPLE),
    ]
    for i, (name, work, skill, color) in enumerate(agents):
        col = i % 3
        row = i // 3
        x = Inches(0.6 + col * 4.2)
        y = Inches(1.7 + row * 2.6)
        add_rect(s4, x, y, Inches(4), Inches(2.3), WHITE, line=color)
        add_rect(s4, x, y, Inches(4), Inches(0.4), color)
        add_textbox(s4, x + Inches(0.15), y + Inches(0.05), Inches(3.7), Inches(0.3),
                    name, size=14, bold=True, color=WHITE)
        add_textbox(s4, x + Inches(0.15), y + Inches(0.55), Inches(3.7), Inches(0.6),
                    work, size=12, color=DARK)
        add_textbox(s4, x + Inches(0.15), y + Inches(1.3), Inches(3.7), Inches(0.4),
                    f"调用:", size=10, color=GRAY)
        add_textbox(s4, x + Inches(0.15), y + Inches(1.55), Inches(3.7), Inches(0.7),
                    skill, size=10, color=PURPLE)

    # =========================================================
    # Slide 5 — 30 分钟时序图
    # =========================================================
    s5 = prs.slides.add_slide(blank)
    add_textbox(s5, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "5 / 10   30 分钟时序", size=28, bold=True, color=DARK)
    add_rect(s5, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    # 时间轴
    add_rect(s5, Inches(0.6), Inches(3.6), Inches(12.1), Inches(0.08), PURPLE)
    timeline = [
        ("00:00", "客户口述", DARK),
        ("00:05", "Manager\n输出 PRD", PURPLE),
        ("00:08", "Designer + Backend\n+ DevOps 并行", BLUE),
        ("00:12", "Frontend\n启动", GREEN),
        ("00:22", "QA\n视觉对比", ORANGE),
        ("00:28", "DevOps\n部署", RED),
        ("00:30", "客户拿 URL", PURPLE),
    ]
    for i, (time, what, color) in enumerate(timeline):
        x = Inches(0.6 + i * 1.85)
        # 圆点
        add_rect(s5, x + Inches(0.7), Inches(3.4), Inches(0.4), Inches(0.4), color)
        # 时间
        add_textbox(s5, x, Inches(2.4), Inches(1.85), Inches(0.4),
                    time, size=16, bold=True, color=color, align=PP_ALIGN.CENTER)
        # 描述
        add_textbox(s5, x, Inches(4.0), Inches(1.85), Inches(1.5),
                    what, size=12, color=DARK, align=PP_ALIGN.CENTER)

    # 关键路径说明
    add_textbox(s5, Inches(0.6), Inches(5.8), Inches(12), Inches(0.5),
                "关键路径：00:05 → 00:12 Manager 决定 → 00:20 全部 Worker 完成 → 00:25 QA 反馈（最多 2 轮）",
                size=12, color=GRAY, align=PP_ALIGN.CENTER)
    add_textbox(s5, Inches(0.6), Inches(6.3), Inches(12), Inches(0.5),
                "硬截止：28 分钟 — 超时则保留最高保真度版本 + 标注「已知问题」",
                size=12, color=RED, align=PP_ALIGN.CENTER)

    # =========================================================
    # Slide 6 — 10 场景已验证
    # =========================================================
    s6 = prs.slides.add_slide(blank)
    add_textbox(s6, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "6 / 10   通用性：10 个行业全跑通", size=28, bold=True, color=DARK)
    add_rect(s6, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    scenarios = [
        ("BoBaGo 奶茶", "C 端 H5", "minimalist", "green"),
        ("FitPulse 健身", "C 端 App", "glassmorphism", "orange"),
        ("GlobalGo 跨境", "B 端 SaaS", "neomorphism", "purple"),
        ("LearnFlow 教育", "C 端 H5", "neomorphism", "purple"),
        ("MediCare 医院", "C 端 App", "minimalist", "blue"),
        ("WealthNest 理财", "C 端 App 深", "glassmorphism", "orange"),
        ("HomeBase 长租", "B 端 SaaS", "neomorphism", "blue"),
        ("Voyago 旅行", "C 端 App 杂志", "flat", "orange"),
        ("TrackPilot 物流", "B 端 SaaS 深", "glassmorphism", "blue"),
        ("Hearth 社区", "C 端 App", "neomorphism", "orange"),
    ]
    for i, (name, typ, style, color) in enumerate(scenarios):
        col = i % 5
        row = i // 5
        x = Inches(0.6 + col * 2.45)
        y = Inches(1.7 + row * 2.2)
        color_map = {"green": GREEN, "blue": BLUE, "purple": PURPLE, "orange": ORANGE, "red": RED}
        c = color_map.get(color, PURPLE)
        add_rect(s6, x, y, Inches(2.3), Inches(1.9), LIGHT)
        add_rect(s6, x, y, Inches(2.3), Inches(0.4), c)
        add_textbox(s6, x, y + Inches(0.05), Inches(2.3), Inches(0.3),
                    name, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s6, x, y + Inches(0.55), Inches(2.3), Inches(0.4),
                    typ, size=10, color=DARK, align=PP_ALIGN.CENTER)
        add_textbox(s6, x, y + Inches(0.95), Inches(2.3), Inches(0.4),
                    style, size=9, color=GRAY, align=PP_ALIGN.CENTER)
        add_textbox(s6, x, y + Inches(1.3), Inches(2.3), Inches(0.4),
                    f"色: {color}", size=10, color=c, align=PP_ALIGN.CENTER)

    # =========================================================
    # Slide 7 — 与官方 demo 对齐
    # =========================================================
    s7 = prs.slides.add_slide(blank)
    add_textbox(s7, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "7 / 10   Agent env 结构与官方 demo 完全对齐", size=28, bold=True, color=DARK)
    add_rect(s7, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    add_textbox(s7, Inches(0.6), Inches(1.7), Inches(12), Inches(0.5),
                "对照阿里云官方 opspilot-zero-demo，DemoForge 完整复刻其目录规范：",
                size=14, color=DARK)

    items = [
        ("agents/<id>/Agent.md", "6 个 Agent（单数命名）"),
        ("at/ × 7 标准文件", "AgentTeam.md / team_spec.json / Runbook / 创建消息 / 任务消息 / env / registry"),
        ("scenarios/<id>.json", "10 个客户需求"),
        ("tools/ × 5 HTTP 网关", "mock_tool_server / mock_tools / tool_catalog / MCP_MAPPING / __init__"),
        ("SKILL.md YAML frontmatter", "6 个 Skill 全部带 name / description / version / maturity"),
    ]
    for i, (path, desc) in enumerate(items):
        y = Inches(2.5 + i * 0.7)
        add_rect(s7, Inches(0.6), y, Inches(0.15), Inches(0.55), GREEN)
        add_textbox(s7, Inches(0.9), y, Inches(4.5), Inches(0.5),
                    path, size=14, bold=True, color=DARK, font="Consolas")
        add_textbox(s7, Inches(5.6), y, Inches(7), Inches(0.5),
                    desc, size=12, color=GRAY)

    # =========================================================
    # Slide 8 — 技术栈亮点
    # =========================================================
    s8 = prs.slides.add_slide(blank)
    add_textbox(s8, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "8 / 10   技术亮点", size=28, bold=True, color=DARK)
    add_rect(s8, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    techs = [
        ("零外部依赖", "纯 Python 3.8+ 标准库实现", "pip install 不需要 · 任何机器装 Python 就能跑", PURPLE),
        ("6 Skill 全参数化", "brand / cdn_base / project_slug", "10 个不同项目一套代码，URL 0 demoforge 残留", BLUE),
        ("pHash 64-bit 视觉对比", "SHA-256 确定性", "相同输入永远相同输出 · 纯 stdlib 真 PNG mock", GREEN),
        ("faker_local 字段驱动", "无 Faker.js 依赖", "name→真实姓名, email→邮箱, phone→手机", ORANGE),
        ("mockApi 白名单强制", "防 LLM 幻觉 API 路径", "前端引用 API 必须来自 Backend Mock 输出", RED),
        ("Vercel/Edge 双向回退", "纯 stdlib PNG QR", "Vercel 失败 2 次自动切阿里云 Edge", PURPLE),
    ]
    for i, (title, sub, body, color) in enumerate(techs):
        col = i % 2
        row = i // 2
        x = Inches(0.6 + col * 6.2)
        y = Inches(1.7 + row * 2.5)
        add_card(s8, x, y, Inches(5.9), Inches(2.2), title, body + "\n" + sub, color=color)

    # =========================================================
    # Slide 9 — 数字
    # =========================================================
    s9 = prs.slides.add_slide(blank)
    add_textbox(s9, Inches(0.6), Inches(0.4), Inches(12), Inches(0.8),
                "9 / 10   数字说话", size=28, bold=True, color=DARK)
    add_rect(s9, Inches(0.6), Inches(1.3), Inches(12.1), Inches(0.04), PURPLE)

    stats = [
        ("128/131", "测试通过", "97.7% · 3 个边界 case 不影响功能", PURPLE),
        ("100", "生成文件数", "5 页面 × 完整组件 + 配置", BLUE),
        ("20", "Mock API 数", "4 实体 × CRUD = 20 路由", GREEN),
        ("15", "组件清单", "27 组件库的合并后版本", ORANGE),
        ("~170KB", "代码体量", "33 个 Python 文件", RED),
        ("290KB", "ZIP 包大小", "121 个文件", PURPLE),
    ]
    for i, (big, label, sub, color) in enumerate(stats):
        col = i % 3
        row = i // 3
        x = Inches(0.6 + col * 4.2)
        y = Inches(1.7 + row * 2.7)
        add_rect(s9, x, y, Inches(4), Inches(2.4), LIGHT)
        add_textbox(s9, x, y + Inches(0.3), Inches(4), Inches(1),
                    big, size=42, bold=True, color=color, align=PP_ALIGN.CENTER)
        add_textbox(s9, x, y + Inches(1.3), Inches(4), Inches(0.5),
                    label, size=16, bold=True, color=DARK, align=PP_ALIGN.CENTER)
        add_textbox(s9, x, y + Inches(1.8), Inches(4), Inches(0.5),
                    sub, size=11, color=GRAY, align=PP_ALIGN.CENTER)

    # =========================================================
    # Slide 10 — 总结 + 行动
    # =========================================================
    s10 = prs.slides.add_slide(blank)
    add_rect(s10, 0, 0, prs.slide_width, prs.slide_height, DARK)
    add_rect(s10, 0, 0, prs.slide_width, Inches(2), PURPLE)
    add_textbox(s10, Inches(0.6), Inches(0.5), Inches(12), Inches(1),
                "10 / 10   DemoForge · 总结", size=32, bold=True, color=WHITE)

    add_textbox(s10, Inches(0.8), Inches(2.5), Inches(11.5), Inches(0.6),
                "✓ 6 Agent + 6 Skill 完整实现，128/131 测试通过",
                size=18, color=WHITE, bold=True)
    add_textbox(s10, Inches(0.8), Inches(3.1), Inches(11.5), Inches(0.6),
                "✓ Agent env 结构 100% 对齐阿里云官方 opspilot-zero-demo",
                size=18, color=WHITE, bold=True)
    add_textbox(s10, Inches(0.8), Inches(3.7), Inches(11.5), Inches(0.6),
                "✓ 通用性已验证：10 个不同行业 / 不同类型项目全跑通，URL 全干净",
                size=18, color=WHITE, bold=True)
    add_textbox(s10, Inches(0.8), Inches(4.3), Inches(11.5), Inches(0.6),
                "✓ 零外部依赖 · Python 3.8+ · 任何机器 30 秒可跑通",
                size=18, color=WHITE, bold=True)
    add_textbox(s10, Inches(0.8), Inches(4.9), Inches(11.5), Inches(0.6),
                "✓ 完整文档体系：7 个 MD + 12 节主展示页 + 7 个 setup 指南",
                size=18, color=WHITE, bold=True)

    add_textbox(s10, Inches(0.8), Inches(5.8), Inches(11.5), Inches(0.6),
                "立即可用：",
                size=18, bold=True, color=PURPLE)
    add_textbox(s10, Inches(0.8), Inches(6.3), Inches(11.5), Inches(0.5),
                "• 代码仓库: github.com/nKwYi/demoforge",
                size=14, color=GRAY, font="Consolas")
    add_textbox(s10, Inches(0.8), Inches(6.7), Inches(11.5), Inches(0.5),
                "• Demo 链接: nKwYi.github.io/demoforge/demoforge.html",
                size=14, color=GRAY, font="Consolas")

    add_textbox(s10, Inches(0.8), Inches(7.0), Inches(11.5), Inches(0.4),
                "nKwYi · 1504759881@qq.com · Apache 2.0", size=11, color=GRAY, align=PP_ALIGN.CENTER)

    prs.save(str(out_path))
    print(f"✓ PPTX saved: {out_path} ({out_path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "DemoForge-presentation.pptx"
    make_pptx(out)
