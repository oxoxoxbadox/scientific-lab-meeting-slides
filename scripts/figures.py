"""Editable marks on a 1280 × 720 design grid. Requires python-pptx."""
from math import isfinite
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

INK, GRAY, LIGHT, WHITE = "16282F", "4F6267", "AAB6B9", "FFFFFF"


def px(value):
    return Inches(value / 96)


def color(value):
    return RGBColor.from_string(value)


def new_deck():
    deck = Presentation()
    deck.slide_width, deck.slide_height = px(1280), px(720)
    # Keynote requires the notes master to be declared in the presentation
    # as well as reachable by relationship when a deck includes speaker notes.
    root = deck.part._element
    if root.find(qn("p:notesMasterIdLst")) is None:
        rel_id = deck.part.relate_to(deck.notes_master.part, RT.NOTES_MASTER)
        master_ids = OxmlElement("p:notesMasterIdLst")
        ref = OxmlElement("p:notesMasterId")
        ref.set(qn("r:id"), rel_id)
        master_ids.append(ref)
        root.insert_element_before(master_ids, "p:handoutMasterIdLst", "p:sldIdLst", "p:sldSz")
    deck.core_properties.last_modified_by = ""
    return deck


def label(slide, name, text, x, y, w, h, pt=16, bold=False, ink=INK, align="left"):
    box = slide.shapes.add_textbox(px(x), px(y), px(w), px(h))
    box.name = name
    frame = box.text_frame
    frame.margin_top = frame.margin_bottom = frame.margin_left = frame.margin_right = 0
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.text = text
    for p in frame.paragraphs:
        p.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT,
                       "center": PP_ALIGN.CENTER}[align]
        p.font.name, p.font.size, p.font.bold = "Arial", Pt(pt), bold
        p.font.color.rgb = color(ink)
    return box


def remove_theme_effects(shape):
    shape.shadow.inherit = False
    # Some importers still apply the theme's effectRef despite an empty effectLst.
    for ref in shape._element.iter(qn("a:effectRef")):
        ref.set("idx", "0")


def line(slide, name, x1, y1, x2, y2, ink=GRAY, width=1.2):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2))
    shape.name = name
    remove_theme_effects(shape)
    shape.line.color.rgb, shape.line.width = color(ink), Pt(width)
    return shape


def mark(slide, name, x, y, r=5, fill=INK, edge=INK, kind=MSO_SHAPE.OVAL):
    shape = slide.shapes.add_shape(kind, px(x-r), px(y-r), px(2*r), px(2*r))
    shape.name = name
    remove_theme_effects(shape)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.color.rgb, shape.line.width = color(edge), Pt(1.2)
    return shape


def add_page(deck, title, subtitle, source, number, notes):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = color(WHITE)
    label(slide, "Assertion", title, 58, 27, 1164, 112, 32, True)
    label(slide, "Reading cue", subtitle, 60, 148, 1160, 45, 20)
    label(slide, "Source", source, 59, 666, 1110, 40, 13, ink=GRAY)
    label(slide, "Page", str(number), 1173, 666, 50, 40, 13, ink=GRAY, align="right")
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def scale(value, domain, extent):
    low, high = domain
    if not all(isfinite(v) for v in (value, low, high)) or not low <= value <= high or low == high:
        raise ValueError(f"Invalid value or axis limits: {value}, {domain}")
    return extent[0] + (extent[1] - extent[0]) * (value - low) / (high - low)


def scatter(slide, rows, x_domain, y_domain, box=(115, 250, 765, 540)):
    """Rows: (unique unit label, x, y, fill, edge). Add axis titles, ticks and key."""
    left, top, right, bottom = box
    line(slide, "X axis", left, bottom, right, bottom)
    line(slide, "Y axis", left, top, left, bottom)
    if x_domain[0] < 0 < x_domain[1]:
        x = scale(0, x_domain, (left, right))
        line(slide, "X reference", x, top, x, bottom, LIGHT)
    if y_domain[0] < 0 < y_domain[1]:
        y = scale(0, y_domain, (bottom, top))
        line(slide, "Y reference", left, y, right, y, LIGHT)
    seen = set()
    for unit, x, y, fill, edge in rows:
        if not unit or unit in seen:
            raise ValueError(f"Duplicate or missing unit label: {unit}")
        seen.add(unit)
        mark(slide, str(unit), scale(x, x_domain, (left, right)),
             scale(y, y_domain, (bottom, top)), fill=fill, edge=edge)


def difference_plot(slide, rows, domain, ticks, summary=None, box=(250, 245, 870, 540)):
    """Rows: (short unit label, signed difference). Summary: (estimate, low, high, caption)."""
    if not rows or len({unit for unit, _ in rows}) != len(rows):
        raise ValueError("Expected at least one row and unique unit labels")
    left, top, right, bottom = box
    def x(value):
        return scale(value, domain, (left, right))
    axis = bottom + 20
    step = (bottom-top) / (len(rows) if summary else max(1, len(rows)-1))
    if step < 26:
        raise ValueError("Increase plot height or paginate rows to keep labels readable")
    line(slide, "Equal effects", x(0), top-12, x(0), axis, LIGHT)
    for i, (unit, value) in enumerate(rows):
        y = top + step*i
        label(slide, f"Unit {unit}", str(unit), 58, y-16, left-80, 32, align="right")
        line(slide, f"Difference {unit}", x(0), y, x(value), y, LIGHT)
        mark(slide, f"Estimate {unit}", x(value), y)
    if summary:
        estimate, low, high, caption = summary
        if low > high:
            raise ValueError("Reversed interval")
        label(slide, "Summary label", caption, 50, bottom-16, left-67, 32, bold=True, align="right")
        line(slide, "Interval", x(low), bottom, x(high), bottom, INK, 2.2)
        for value in (low, high):
            line(slide, "Interval end", x(value), bottom-6, x(value), bottom+6, INK)
        mark(slide, "Summary estimate", x(estimate), bottom, 7, kind=MSO_SHAPE.DIAMOND)
    line(slide, "Axis", left, axis, right, axis)
    for value in ticks:
        line(slide, "Tick", x(value), axis, x(value), axis+5)
        label(slide, "Tick value", f"{value:g}", x(value)-32, axis+7, 64, 27, align="center")


def schematic_curve(slide, name, points, ink=GRAY, width=2):
    """One editable open path through ordered (x, y) pixel coordinates."""
    if len(points) < 2:
        raise ValueError("A curve needs at least two points")
    start, *tail = points
    path = slide.shapes.build_freeform(*start, scale=px(1))
    path.add_line_segments(tail, close=False)
    shape = path.convert_to_shape()
    shape.name = name
    remove_theme_effects(shape)
    shape.fill.background()
    shape.line.color.rgb, shape.line.width = color(ink), Pt(width)
    return shape
