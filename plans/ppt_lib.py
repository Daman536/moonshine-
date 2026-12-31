# -*- coding: utf-8 -*-
"""ppt_lib.py -- 中期汇报 PPT 的样式与绘图工具库。"""

from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

NAVY = RGBColor(0x14, 0x2B, 0x4A)
ACCENT = RGBColor(0x1F, 0x7A, 0x8C)
ACCENT2 = RGBColor(0xC0, 0x5A, 0x2E)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
RED = RGBColor(0xB0, 0x2A, 0x2A)
AMBER = RGBColor(0xB8, 0x86, 0x0B)
GREY = RGBColor(0x55, 0x5F, 0x6B)
LIGHT = RGBColor(0xF2, 0xF5, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xDD, 0xE4, 0xEB)
PALE_ORANGE = RGBColor(0xFD, 0xF3, 0xE7)

FONT = "华文中宋"             # 页内正文字体
TITLE_FONT = "方正小标宋简体"   # 每页标题字体


def _apply_font(run, name):
    """同时设置 latin / ea / cs 三个字体槽位，确保中文字符真正套用指定字体。"""
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", name)


class Deck:
    def __init__(self):
        from pptx import Presentation
        self.prs = Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        self.SW = self.prs.slide_width
        self.SH = self.prs.slide_height
        self.blank = self.prs.slide_layouts[6]

    def slide(self):
        return self.prs.slides.add_slide(self.blank)

    def save(self, path):
        self.prs.save(path)


def rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    return shp


def textbox(slide, x, y, w, h, text, size=18, bold=False, color=NAVY,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.25,
            italic=False, font=None):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, ln in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        _apply_font(r, font or FONT)
    return tb


def bullets(slide, x, y, w, h, items, size=16, color=NAVY, gap=10,
            bullet_color=ACCENT, line_spacing=1.3, font=None):
    """items: (level, text[, color]) ; level 0 = 小标题, 1 = 圆点, 2 = 破折号"""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    first = True
    for it in items:
        lvl, txt = it[0], it[1]
        col = it[2] if len(it) > 2 else color
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = line_spacing
        p.space_after = Pt(gap if lvl == 0 else max(2, gap - 5))
        mark = "" if lvl == 0 else ("\u25aa  " if lvl == 1 else "\u2013  ")
        r0 = p.add_run()
        r0.text = mark
        r0.font.size = Pt(size if lvl < 2 else size - 2)
        r0.font.color.rgb = bullet_color
        _apply_font(r0, font or FONT)
        r0.font.bold = True
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size if lvl < 2 else size - 2)
        r.font.color.rgb = col
        _apply_font(r, font or FONT)
        r.font.bold = (lvl == 0)
    return tb


def header(deck, slide, title, kicker=None, num=None):
    rect(slide, 0, 0, deck.SW, Inches(1.05), fill=NAVY)
    rect(slide, 0, Inches(1.05), deck.SW, Inches(0.055), fill=ACCENT)
    textbox(slide, Inches(0.62), Inches(0.18), Inches(10.9), Inches(0.66),
            title, size=30, bold=True, color=WHITE, font=TITLE_FONT)
    if kicker:
        textbox(slide, Inches(0.66), Inches(0.74), Inches(10.6), Inches(0.3),
                kicker, size=14, color=RGBColor(0xA9, 0xC4, 0xD4))
    if num is not None:
        textbox(slide, deck.SW - Inches(1.15), Inches(0.30), Inches(0.7),
                Inches(0.4), str(num), size=16, bold=True,
                color=RGBColor(0x7F, 0x9C, 0xB2), align=PP_ALIGN.RIGHT)


def footer(deck, slide, text="Moonshine \u00d7 Aztec Diamond \u00b7 \u4e2d\u671f\u6c47\u62a5"):
    rect(slide, 0, deck.SH - Inches(0.42), deck.SW, Inches(0.42), fill=LIGHT)
    textbox(slide, Inches(0.62), deck.SH - Inches(0.36), Inches(9),
            Inches(0.28), text, size=11.5, color=GREY)


def table(slide, x, y, w, h, data, col_widths=None, size=12.5,
          header_size=12.5, row_h=None, cell_colors=None):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, x, y, w, h)
    tbl = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Emu(int(w * cw / total))
    for ri in range(rows):
        if row_h:
            tbl.rows[ri].height = row_h
        for ci in range(cols):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if ri == 0 else (
                WHITE if ri % 2 else LIGHT)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(data[ri][ci])
            _apply_font(r, FONT)
            r.font.size = Pt(header_size if ri == 0 else size)
            r.font.bold = (ri == 0) or (ci == 0)
            if ri == 0:
                r.font.color.rgb = WHITE
            elif cell_colors and (ri, ci) in cell_colors:
                r.font.color.rgb = cell_colors[(ri, ci)]
            else:
                r.font.color.rgb = NAVY
    return tbl


def kpi(slide, x, y, w, h, big, label, color=ACCENT, big_size=34):
    rect(slide, x, y, w, h, fill=WHITE, line=BORDER)
    rect(slide, x, y, Inches(0.055), h, fill=color)
    textbox(slide, x + Inches(0.22), y + Inches(0.14), w - Inches(0.35),
            Inches(0.55), big, size=big_size, bold=True, color=color)
    textbox(slide, x + Inches(0.22), y + Inches(0.66), w - Inches(0.35),
            h - Inches(0.75), label, size=13, color=GREY, line_spacing=1.2)


def card(slide, x, y, w, h, tag, title, color, lines, title_size=15.5,
         body_size=12, gap=10):
    rect(slide, x, y, w, h, fill=WHITE, line=BORDER)
    rect(slide, x, y, w, Inches(0.09), fill=color)
    textbox(slide, x + Inches(0.22), y + Inches(0.24), w - Inches(0.44),
            Inches(0.3), tag, size=11.5, bold=True, color=color)
    textbox(slide, x + Inches(0.22), y + Inches(0.58), w - Inches(0.44),
            Inches(0.75), title, size=title_size, bold=True, color=NAVY,
            line_spacing=1.15)
    bullets(slide, x + Inches(0.22), y + Inches(1.42), w - Inches(0.44),
            h - Inches(1.6), [(1, t) for t in lines], size=body_size, gap=gap,
            bullet_color=color, line_spacing=1.28)
