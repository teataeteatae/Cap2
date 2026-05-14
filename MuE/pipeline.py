from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR


# =========================
# 기본 설정
# =========================

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

NAVY = RGBColor(5, 38, 82)
BLUE = RGBColor(45, 101, 190)
LIGHT_BLUE = RGBColor(225, 236, 250)
PALE_BLUE = RGBColor(243, 247, 252)
GRAY = RGBColor(100, 100, 100)
LIGHT_GRAY = RGBColor(220, 225, 232)
BLACK = RGBColor(30, 30, 30)
WHITE = RGBColor(255, 255, 255)

FONT = "Malgun Gothic"


# =========================
# 공통 유틸 함수
# =========================

def add_textbox(slide, text, x, y, w, h, font_size=20, color=BLACK,
                bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.TOP

    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align

    run = p.runs[0]
    run.font.name = FONT
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_title(slide, title):
    add_textbox(slide, title, 0.65, 0.55, 6.5, 0.7, 34, NAVY, True)
    # title underline
    slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.67), Inches(1.38), Inches(0.55), Inches(0.05)
    ).fill.solid()
    slide.shapes[-1].fill.fore_color.rgb = BLUE
    slide.shapes[-1].line.fill.background()

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(1.23), Inches(1.40), Inches(1.45), Inches(0.018)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE
    line.line.fill.background()


def add_footer(slide, page_num, lab="연구실명", title="발표 제목"):
    # top bar
    top = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0), Inches(13.333), Inches(0.32)
    )
    top.fill.solid()
    top.fill.fore_color.rgb = NAVY
    top.line.fill.background()

    # footer bar
    footer = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(7.05), Inches(13.333), Inches(0.45)
    )
    footer.fill.solid()
    footer.fill.fore_color.rgb = NAVY
    footer.line.fill.background()

    add_textbox(slide, f"{lab}   |   {title}", 0.5, 7.15, 4.5, 0.25,
                13, WHITE, False)
    add_textbox(slide, page_num, 12.6, 7.15, 0.4, 0.25,
                13, WHITE, False, PP_ALIGN.RIGHT)


def add_background_pattern(slide):
    """
    우측 기술/네트워크 느낌의 배경 장식.
    실제 globe 이미지는 아니지만, 도형으로 은은한 배경 느낌을 구성.
    """
    # pale diagonal shapes
    for i in range(3):
        shape = slide.shapes.add_shape(
            MSO_SHAPE.PARALLELOGRAM,
            Inches(8.6 + i * 0.7), Inches(0.45 + i * 1.3),
            Inches(0.55), Inches(5.8)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(238, 244, 252)
        shape.fill.transparency = 35
        shape.line.fill.background()

    # circle network sphere placeholder
    circle = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(10.25), Inches(0.9), Inches(3.4), Inches(5.2)
    )
    circle.fill.background()
    circle.line.color.rgb = RGBColor(190, 210, 235)
    circle.line.transparency = 35
    circle.line.width = Pt(1)

    # small dots and connecting lines 느낌
    dot_positions = [
        (10.6, 1.4), (11.3, 1.0), (12.1, 1.6), (11.0, 2.2),
        (12.6, 2.7), (10.7, 3.1), (11.8, 3.5), (12.4, 4.3),
        (10.9, 4.8), (11.7, 5.3), (12.8, 5.1)
    ]
    for x, y in dot_positions:
        dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(0.055), Inches(0.055)
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = RGBColor(120, 160, 210)
        dot.fill.transparency = 15
        dot.line.fill.background()

    for i in range(len(dot_positions) - 1):
        x1, y1 = dot_positions[i]
        x2, y2 = dot_positions[i + 1]
        line = slide.shapes.add_connector(
            1,
            Inches(x1 + 0.03), Inches(y1 + 0.03),
            Inches(x2 + 0.03), Inches(y2 + 0.03)
        )
        line.line.color.rgb = RGBColor(190, 210, 235)
        line.line.transparency = 40
        line.line.width = Pt(0.8)


def base_slide(page_num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_background_pattern(slide)
    add_footer(slide, page_num)
    return slide


def add_icon_circle(slide, x, y, text):
    circle = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(0.42), Inches(0.42)
    )
    circle.fill.solid()
    circle.fill.fore_color.rgb = BLUE
    circle.line.fill.background()

    add_textbox(slide, text, x, y + 0.06, 0.42, 0.22,
                12, WHITE, True, PP_ALIGN.CENTER)


def add_bullet_list(slide, items, x, y, w, h, font_size=15):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True

    for idx, item in enumerate(items):
        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = FONT
        p.font.size = Pt(font_size)
        p.font.color.rgb = BLACK
        p.space_after = Pt(8)
        p.bullet = True

    return box


def add_section_header(slide, icon_text, title, x, y, w=4.6):
    add_icon_circle(slide, x, y, icon_text)
    add_textbox(slide, title, x + 0.62, y + 0.03, w, 0.35,
                20, NAVY, True)
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y + 0.62), Inches(w), Inches(0.015)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(170, 195, 225)
    line.line.fill.background()


def add_table(slide, x, y, w, h, rows, cols, headers, data):
    table_shape = slide.shapes.add_table(
        rows, cols, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    table = table_shape.table

    for c, header in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLUE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.runs[0].font.name = FONT
        p.runs[0].font.size = Pt(12)
        p.runs[0].font.bold = True
        p.runs[0].font.color.rgb = WHITE

    for r in range(1, rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = data[r - 1][c]
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(248, 250, 253)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c == 0 else PP_ALIGN.LEFT
            p.runs[0].font.name = FONT
            p.runs[0].font.size = Pt(10.5)
            p.runs[0].font.color.rgb = BLACK if c == 0 else GRAY

    return table_shape


# =========================
# 1. 표지
# =========================

slide = base_slide("01")

add_textbox(slide, "발표 제목", 0.85, 1.65, 5.8, 0.9, 44, NAVY, True)
slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.86), Inches(2.85), Inches(1.05), Inches(0.06)
).fill.solid()
slide.shapes[-1].fill.fore_color.rgb = BLUE
slide.shapes[-1].line.fill.background()

line = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(1.92), Inches(2.88), Inches(4.2), Inches(0.02)
)
line.fill.solid()
line.fill.fore_color.rgb = BLUE
line.line.fill.background()

add_textbox(slide, "부제목 또는 연구 주제", 0.85, 3.18, 5.5, 0.45, 22, BLUE)

info_items = [("●", "발표자"), ("■", "소속"), ("▲", "연구실명"), ("◆", "학술대회명"), ("▣", "날짜")]
start_y = 4.25
for i, (icon, label) in enumerate(info_items):
    y = start_y + i * 0.48
    add_icon_circle(slide, 0.9, y, icon)
    add_textbox(slide, "|", 1.38, y + 0.05, 0.12, 0.22, 14, NAVY)
    add_textbox(slide, label, 1.62, y + 0.03, 2.5, 0.25, 14, BLACK)


# =========================
# 2. 목차
# =========================

slide = base_slide("02")
add_title(slide, "목차")

toc_items = [
    ("01", "연구 배경"),
    ("02", "연구 목표"),
    ("03", "제안 방법"),
    ("04", "실험 결과"),
    ("05", "결론"),
]

positions = [
    (0.8, 2.2), (0.8, 3.35), (0.8, 4.5),
    (5.2, 2.2), (5.2, 3.35)
]

for (num, title), (x, y) in zip(toc_items, positions):
    add_textbox(slide, num, x, y, 0.8, 0.5, 28, BLUE, True)
    add_textbox(slide, "|", x + 0.95, y + 0.08, 0.15, 0.35, 24, BLUE)
    add_textbox(slide, title, x + 1.35, y + 0.02, 2.5, 0.35, 22, BLACK, False)
    add_textbox(slide, "내용을 입력하세요", x + 1.35, y + 0.44, 2.5, 0.25, 12, GRAY)


# =========================
# 3. 연구 배경 및 목표
# =========================

slide = base_slide("03")
add_title(slide, "연구 배경 및 목표")

add_section_header(slide, "문", "연구 배경", 0.75, 2.05, 5.3)
add_bullet_list(
    slide,
    [
        "연구 배경에 대한 내용을 입력하세요.",
        "기존 연구의 한계나 문제점을 요약하세요.",
        "본 연구가 필요한 이유를 설명하세요.",
        "연구의 학문적·실무적 중요성을 제시하세요."
    ],
    0.85, 3.1, 5.6, 2.1
)

add_section_header(slide, "목", "연구 목표", 6.7, 2.05, 5.4)
add_bullet_list(
    slide,
    [
        "본 연구의 주요 목표를 입력하세요.",
        "구체적인 연구 질문 또는 가설을 제시하세요.",
        "달성하고자 하는 연구 결과를 요약하세요."
    ],
    6.8, 3.1, 5.6, 1.5
)

box = slide.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE,
    Inches(6.65), Inches(4.75), Inches(5.8), Inches(1.45)
)
box.fill.solid()
box.fill.fore_color.rgb = PALE_BLUE
box.line.fill.background()

add_icon_circle(slide, 6.9, 5.02, "핵")
add_textbox(slide, "핵심 기여", 7.55, 5.05, 2.2, 0.35, 20, NAVY, True)
add_bullet_list(
    slide,
    [
        "본 연구의 핵심 기여를 요약하세요.",
        "이론적 기여를 간단히 설명하세요.",
        "실무적/사회적 기여를 간단히 설명하세요."
    ],
    7.55, 5.48, 4.3, 0.8, 11.5
)


# =========================
# 4. 제안 방법
# =========================

slide = base_slide("04")
add_title(slide, "제안 방법")
add_textbox(slide, "연구의 전체 흐름을 단계별로 구성합니다.", 0.75, 1.65, 5.5, 0.35, 16, BLUE)

steps = [
    ("01", "입력", "DB"),
    ("02", "전처리", "⚙"),
    ("03", "모델", "AI"),
    ("04", "추론/분석", "분"),
    ("05", "출력", "문")
]

x0 = 0.85
y0 = 3.1
box_w = 1.95
box_h = 1.25
gap = 0.55

for i, (num, label, icon) in enumerate(steps):
    x = x0 + i * (box_w + gap)
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y0), Inches(box_w), Inches(box_h)
    )
    rect.fill.solid()
    rect.fill.fore_color.rgb = WHITE
    rect.line.color.rgb = BLUE
    rect.line.width = Pt(1.2)

    badge = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(x + box_w / 2 - 0.2), Inches(y0 - 0.22),
        Inches(0.42), Inches(0.42)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = BLUE
    badge.line.fill.background()

    add_textbox(slide, num, x + box_w / 2 - 0.18, y0 - 0.15, 0.38, 0.2,
                11, WHITE, True, PP_ALIGN.CENTER)
    add_textbox(slide, icon, x + 0.67, y0 + 0.25, 0.6, 0.25,
                18, BLUE, True, PP_ALIGN.CENTER)
    add_textbox(slide, label, x + 0.2, y0 + 0.75, box_w - 0.4, 0.25,
                16, BLACK, True, PP_ALIGN.CENTER)

    if i < len(steps) - 1:
        add_textbox(slide, "▶", x + box_w + 0.13, y0 + 0.47, 0.3, 0.25,
                    18, BLUE, True, PP_ALIGN.CENTER)

add_textbox(slide, "설명", 0.85, 5.25, 1.0, 0.3, 17, BLUE, True)
add_bullet_list(
    slide,
    [
        "이곳에 제안 방법에 대한 핵심 내용을 요약합니다.",
        "각 단계의 역할과 흐름을 간단히 설명합니다.",
        "데이터와 모델이 어떻게 연결되는지 강조합니다.",
        "목표 성능 및 기대 효과를 간단히 언급할 수 있습니다."
    ],
    0.85, 5.65, 6.2, 0.9, 11.5
)


# =========================
# 5. 실험 설정
# =========================

slide = base_slide("05")
add_title(slide, "실험 설정")

add_section_header(slide, "D", "데이터셋", 0.65, 1.75, 5.5)
dataset_rows = [
    ["데이터셋 이름", "내용을 입력하세요"],
    ["출처", "내용을 입력하세요"],
    ["데이터 유형", "내용을 입력하세요"],
    ["샘플 수", "내용을 입력하세요"],
    ["특징", "내용을 입력하세요"],
    ["전처리", "내용을 입력하세요"],
]
add_table(slide, 0.65, 2.45, 5.75, 2.25, 7, 2, ["항목", "내용"], dataset_rows)

add_section_header(slide, "⚙", "모델 및 환경", 6.95, 1.75, 5.5)
model_rows = [
    ["모델", "내용을 입력하세요"],
    ["학습 알고리즘", "내용을 입력하세요"],
    ["하이퍼파라미터", "내용을 입력하세요"],
    ["학습 환경", "내용을 입력하세요"],
    ["프레임워크", "내용을 입력하세요"],
    ["기타 설정", "내용을 입력하세요"],
]
add_table(slide, 6.95, 2.45, 5.75, 2.25, 7, 2, ["항목", "내용"], model_rows)

add_section_header(slide, "평", "평가 지표", 0.65, 5.05, 11.9)
metric_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(0.65), Inches(5.7), Inches(12.05), Inches(1.05)
)
metric_box.fill.solid()
metric_box.fill.fore_color.rgb = WHITE
metric_box.line.color.rgb = LIGHT_GRAY

add_bullet_list(
    slide,
    [
        "내용을 입력하세요",
        "내용을 입력하세요",
        "내용을 입력하세요",
        "내용을 입력하세요",
        "내용을 입력하세요",
    ],
    0.85, 5.85, 11.6, 0.8, 11.5
)


# =========================
# 6. 실험 결과
# =========================

slide = base_slide("06")
add_title(slide, "실험 결과")


def add_chart_box(slide, x, y, title, chart_type="bar"):
    outer = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y), Inches(6.9), Inches(2.35)
    )
    outer.fill.solid()
    outer.fill.fore_color.rgb = WHITE
    outer.line.color.rgb = RGBColor(160, 185, 220)

    add_textbox(slide, title, x + 0.4, y + 0.18, 3.3, 0.25, 14, NAVY, True)

    # axes
    slide.shapes.add_connector(1, Inches(x + 0.6), Inches(y + 1.95),
                               Inches(x + 6.5), Inches(y + 1.95)).line.color.rgb = LIGHT_GRAY
    slide.shapes.add_connector(1, Inches(x + 0.6), Inches(y + 0.65),
                               Inches(x + 0.6), Inches(y + 1.95)).line.color.rgb = LIGHT_GRAY

    for i, val in enumerate([0, 25, 50, 75, 100]):
        yy = y + 1.95 - i * 0.32
        slide.shapes.add_connector(1, Inches(x + 0.6), Inches(yy),
                                   Inches(x + 6.5), Inches(yy)).line.color.rgb = RGBColor(235, 238, 242)

    if chart_type == "bar":
        vals = [0.45, 0.65, 0.9, 0.75, 1.2]
        for i, v in enumerate(vals):
            bx = x + 1.15 + i * 1.05
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(bx), Inches(y + 1.95 - v),
                Inches(0.38), Inches(v)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = RGBColor(145, 170, 210)
            bar.line.fill.background()
            add_textbox(slide, f"항목 {i+1}", bx - 0.18, y + 2.02, 0.8, 0.2,
                        8.5, GRAY, False, PP_ALIGN.CENTER)
    else:
        pts = [(1.1, 1.55), (2.2, 1.25), (3.3, 0.95), (4.4, 1.12), (5.5, 0.65)]
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            line = slide.shapes.add_connector(
                1,
                Inches(x + x1), Inches(y + y1),
                Inches(x + x2), Inches(y + y2)
            )
            line.line.color.rgb = BLUE
            line.line.width = Pt(1.3)

        for i, (px, py) in enumerate(pts):
            dot = slide.shapes.add_shape(
                MSO_SHAPE.OVAL,
                Inches(x + px - 0.04), Inches(y + py - 0.04),
                Inches(0.08), Inches(0.08)
            )
            dot.fill.solid()
            dot.fill.fore_color.rgb = BLUE
            dot.line.fill.background()
            add_textbox(slide, f"항목 {i+1}", x + px - 0.32, y + 2.02, 0.7, 0.2,
                        8.5, GRAY, False, PP_ALIGN.CENTER)


add_chart_box(slide, 0.65, 1.65, "그래프 제목 (막대그래프)", "bar")
add_chart_box(slide, 0.65, 4.15, "그래프 제목 (선그래프)", "line")

# right result boxes
box1 = slide.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE,
    Inches(7.75), Inches(1.65), Inches(4.9), Inches(2.8)
)
box1.fill.solid()
box1.fill.fore_color.rgb = WHITE
box1.line.color.rgb = RGBColor(160, 185, 220)

header1 = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(7.75), Inches(1.65), Inches(4.9), Inches(0.5)
)
header1.fill.solid()
header1.fill.fore_color.rgb = NAVY
header1.line.fill.background()
add_textbox(slide, "주요 결과", 8.05, 1.76, 2.2, 0.25, 15, WHITE, True)

add_bullet_list(
    slide,
    [
        "주요 결과를 입력하세요.",
        "주요 결과를 입력하세요.",
        "주요 결과를 입력하세요.",
        "주요 결과를 입력하세요.",
        "주요 결과를 입력하세요."
    ],
    7.95, 2.35, 4.4, 1.75, 11.5
)

box2 = slide.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE,
    Inches(7.75), Inches(4.65), Inches(4.9), Inches(1.85)
)
box2.fill.solid()
box2.fill.fore_color.rgb = WHITE
box2.line.color.rgb = RGBColor(160, 185, 220)

header2 = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(7.75), Inches(4.65), Inches(4.9), Inches(0.5)
)
header2.fill.solid()
header2.fill.fore_color.rgb = BLUE
header2.line.fill.background()
add_textbox(slide, "해석", 8.05, 4.76, 2.2, 0.25, 15, WHITE, True)

add_bullet_list(
    slide,
    [
        "해석 내용을 입력하세요.",
        "해석 내용을 입력하세요.",
        "해석 내용을 입력하세요."
    ],
    7.95, 5.32, 4.4, 0.85, 11.5
)


# =========================
# 7. 결론 및 향후 연구
# =========================

slide = base_slide("07")
add_title(slide, "결론 및 향후 연구")

# divider
divider = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(6.2), Inches(2.25), Inches(0.015), Inches(4.2)
)
divider.fill.solid()
divider.fill.fore_color.rgb = LIGHT_GRAY
divider.line.fill.background()

add_section_header(slide, "결", "결론", 0.75, 2.05, 4.7)
add_bullet_list(
    slide,
    [
        "결론을 요약하는 내용을 입력하세요.",
        "결론을 요약하는 내용을 입력하세요.",
        "결론을 요약하는 내용을 입력하세요.",
        "결론을 요약하는 내용을 입력하세요."
    ],
    0.85, 3.0, 5.0, 1.7
)

summary_box = slide.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE,
    Inches(0.75), Inches(5.45), Inches(5.15), Inches(0.9)
)
summary_box.fill.solid()
summary_box.fill.fore_color.rgb = PALE_BLUE
summary_box.line.fill.background()
add_textbox(slide, "핵심 요약", 1.55, 5.55, 1.8, 0.3, 16, BLUE, True)
add_textbox(slide, "연구의 주요 결과와 시사점을 한 문장으로 요약하세요.",
            1.55, 5.92, 4.0, 0.25, 11, BLACK)

add_section_header(slide, "향", "향후 연구", 6.7, 2.05, 5.3)
add_bullet_list(
    slide,
    [
        "향후 연구 방향에 대한 내용을 입력하세요.",
        "향후 연구 방향에 대한 내용을 입력하세요.",
        "향후 연구 방향에 대한 내용을 입력하세요.",
        "향후 연구 방향에 대한 내용을 입력하세요."
    ],
    6.8, 3.0, 5.4, 1.55
)

add_textbox(slide, "연구 로드맵", 6.75, 5.05, 2.0, 0.3, 15, BLUE, True)

roadmap = [
    ("1단계", "탐색 및 분석"),
    ("2단계", "모델 고도화"),
    ("3단계", "검증 및 평가"),
    ("4단계", "실용화 및 확산")
]
for i, (step, label) in enumerate(roadmap):
    x = 6.75 + i * 1.35
    box = slide.shapes.add_shape(
        MSO_SHAPE.CHEVRON,
        Inches(x), Inches(5.55), Inches(1.35), Inches(0.65)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = LIGHT_BLUE if i < 3 else RGBColor(205, 220, 240)
    box.line.fill.background()
    add_textbox(slide, step, x + 0.25, 5.63, 0.7, 0.18, 10, NAVY, True, PP_ALIGN.CENTER)
    add_textbox(slide, label, x + 0.16, 5.88, 0.9, 0.18, 8.5, BLACK, False, PP_ALIGN.CENTER)


# =========================
# 8. Q&A
# =========================

slide = base_slide("08")

add_textbox(slide, "감사합니다", 4.0, 2.0, 5.5, 0.8, 44, NAVY, True, PP_ALIGN.CENTER)

line = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(4.55), Inches(3.05), Inches(4.2), Inches(0.02)
)
line.fill.solid()
line.fill.fore_color.rgb = BLUE
line.line.fill.background()

slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(6.15), Inches(3.02), Inches(1.0), Inches(0.06)
).fill.solid()
slide.shapes[-1].fill.fore_color.rgb = BLUE
slide.shapes[-1].line.fill.background()

add_textbox(slide, "Q&A", 5.35, 3.35, 2.6, 0.55, 34, BLUE, True, PP_ALIGN.CENTER)

contact = [("●", "발표자"), ("✉", "이메일"), ("■", "소속")]
for i, (icon, label) in enumerate(contact):
    y = 4.35 + i * 0.52
    add_icon_circle(slide, 5.6, y, icon)
    add_textbox(slide, "|", 6.1, y + 0.05, 0.12, 0.22, 14, NAVY)
    add_textbox(slide, label, 6.38, y + 0.03, 2.5, 0.25, 14, BLACK)


# =========================
# 저장
# =========================

prs.save("research_lab_conference_template_python_pptx.pptx")
print("PPTX 생성 완료: research_lab_conference_template_python_pptx.pptx")