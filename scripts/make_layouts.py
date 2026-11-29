"""Build the topic-neutral editable layout masters. Usage: python make_layouts.py OUTPUT.pptx"""
import argparse
from figures import GRAY, INK, LIGHT, WHITE, add_page, label, line, mark, new_deck, schematic_curve


def build():
    deck = new_deck()
    slide = add_page(deck, "[State the observation and who showed it]",
                     "[Cohort or model]   ·   [independent units and sampling window]",
                     "[Primary study]   ·   [dataset or figure]   ·   [analysis credit]", "01",
                     "指向图中的实际观察，解释每个点和分母，再提出可检验的问题。")
    label(slide, "Outcome", "[Measured outcome · units]", 115, 204, 630, 38, bold=True)
    line(slide, "Vertical axis", 115, 254, 115, 531)
    line(slide, "Horizontal axis", 115, 531, 766, 531)
    label(slide, "Input", "[Observed variable · units]", 115, 565, 650, 40, bold=True, align="center")
    label(slide, "Population", "[Population within the\ncomparison]", 824, 237, 380, 75, 20)
    label(slide, "Key observation", "[Observed count / total]", 824, 332, 380, 72, 21, True, "743D74")
    label(slide, "Key", "[Explain point coding]", 824, 438, 380, 55, 17, ink=GRAY)
    slide = add_page(deck, "[State the direction and scope of the comparison]",
                     "[What is measured]   ·   [what is paired or independent]",
                     "[Source table or study]   ·   [analysis credit]", "02",
                     "说明差值方向、指向反向单位，再读汇总值与区间。")
    label(slide, "Plot slot", "[Draw unit-level differences here]", 110, 300, 720, 60, 20, ink=GRAY, align="center")
    line(slide, "Axis guide", 155, 537, 858, 537, LIGHT)
    label(slide, "Axis title", "[Direction of difference · units]", 110, 570, 748, 45, bold=True, align="center")
    label(slide, "Main estimate", "[Estimate]", 910, 245, 300, 75, 34, True)
    label(slide, "Uncertainty", "[Interval and method]", 910, 340, 301, 80, 18)
    label(slide, "Sensitivity", "[Relevant sensitivity]", 910, 455, 301, 75, 16, ink=GRAY)
    slide = add_page(deck, "[Name the competing explanations for the observed result]",
                     "Illustrative predictions", "[Evidence or model motivating these alternatives]", "03",
                     "指出两种解释共有的观察，逐一解释各自的可检验预测。")
    for heading, x in [("A", 68), ("B", 666)]:
        label(slide, "Hypothesis "+heading, f"[Explanation {heading}]", x, 215, 545, 60, 21, True)
        left, baseline = x+64, 495
        label(slide, "Output "+heading, "[Response]", left, 276, 210, 31)
        line(slide, "Output axis "+heading, left, 321, left, baseline)
        line(slide, "Input axis "+heading, left, baseline, left+383, baseline)
        label(slide, "Input "+heading, "[Input]", left, 499, 383, 32, align="center")
        def point(u, k):
            return left+360*u, baseline-160*u/(k+u)
        schematic_curve(slide, "Reference relationship "+heading,
                        [point(i/50, .6) for i in range(51)])
        if heading == "A":
            start, end = point(.18, .6), point(.8, .6)
        else:
            schematic_curve(slide, "Alternative relationship",
                            [point(i/50, .18) for i in range(51)], INK)
            start, end = point(.48, .6), point(.48, .18)
            line(slide, "Difference at fixed input", *start, *end, INK)
        mark(slide, "Reference state "+heading, *start, fill=WHITE)
        mark(slide, "Alternative state "+heading, *end)
        label(slide, "Distinguishing readout "+heading, "[Discriminating measurement]", x, 550, 545, 72, 20)
    return deck


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    build().save(parser.parse_args().output)
