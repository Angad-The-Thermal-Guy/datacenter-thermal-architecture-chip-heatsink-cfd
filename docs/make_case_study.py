"""One-page case study PDF (docs/case_study.pdf). Body text 10.5 pt.

    python docs/make_case_study.py
"""
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
INK, INK2, BLUE = colors.HexColor("#191919"), colors.HexColor("#555555"), colors.HexColor("#1b64be")


def trimmed(path: Path, pad: int = 12, cut_bottom: int = 0) -> str:
    im = Image.open(path).convert("RGB")
    if cut_bottom:
        im = im.crop((0, 0, im.width, im.height - cut_bottom))
    bg = Image.new("RGB", im.size, (255, 255, 255))
    box = ImageChops.difference(im, bg).getbbox()
    if box:
        im = im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width), min(box[3] + pad, im.height)))
    out = Path(tempfile.gettempdir()) / f"cs_{path.stem}.png"
    im.save(out)
    return str(out)


def img(path: Path, width: float, cut_bottom: int = 0) -> RLImage:
    p = trimmed(path, cut_bottom=cut_bottom)
    w, h = Image.open(p).size
    return RLImage(p, width=width, height=width * h / w)


def main() -> None:
    out = ROOT / "docs" / "case_study.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=11 * mm, bottomMargin=10 * mm,
                            title="Datacenter thermal architecture from the chip up: case study", author="Angad")
    H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=16.5, leading=19, textColor=INK)
    SUB = ParagraphStyle("sub", fontName="Helvetica", fontSize=10.5, leading=13, textColor=INK2)
    H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=BLUE, spaceBefore=4, spaceAfter=1)
    B = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=12.8, textColor=INK)
    BL = ParagraphStyle("bl", parent=B, leftIndent=9, bulletIndent=0)
    SM = ParagraphStyle("sm", fontName="Helvetica", fontSize=8.5, leading=10, textColor=INK2)

    s = [Paragraph("Datacenter Thermal Architecture, from the Chip Up", H1),
         Paragraph("CFD design of the liquid cold plate and blade plumbing for a 13.44 MW GPU supercomputer &nbsp;|&nbsp; "
                   "Angad, MEng Mechanical &amp; Industrial Engineering, University of Toronto", SUB),
         Spacer(1, 5)]

    left = [Paragraph("Problem", H2),
            Paragraph("38,400 GPUs at 350 W (56 W/cm<super>2</super>) each. Every decision on one 50 mm cold plate is copied 38,400 times. "
                      "Cooling towers supply 29.4 C water with no chiller, so the cost to minimise is pumping power, "
                      "<b>subject to every chip at or below 73 C</b> (10 K under the 83 C throttle point).", B),
            Paragraph("What I did", H2)]
    for t in ("1-D resistance network: under 1 % of the heat leaves through the board, so the CFD models only the upward path.",
              "Conjugate laminar CFD (Ansys Fluent, ~190 runs): height, width, length, then fins.",
              "Compared <b>8 inlet/outlet manifolds</b> by base-plate temperature, streamlines and pressure; sized the ports.",
              "Fed the CFD maps into a blade-plumbing optimizer; re-ran the loop when the real manifold and TIM pushed "
              "the first answer over 73 C."):
        left.append(Paragraph(t, BL, bulletText="•"))
    right = [img(ROOT / "figures" / "renders" / "hero_cold_plate.png", 66 * mm, cut_bottom=40)]
    top = Table([[left, right]], colWidths=[108 * mm, 76 * mm])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s.append(top)

    s.append(Paragraph("Result", H2))
    rows = [["Blade layout", "4 parallel x 2 series, 9 LPM", "Worst chip (direct CFD)", "71.78 C (limit 73 C)"],
            ["Cold plate", "Cu 50x50 mm, 11 fins, 3 mm gaps", "Blade pressure drop", "323.6 Pa (66 % in QDs)"],
            ["Manifold", "isosceles, 20 mm top-centre ports", "Pumping power", "75.4 mW per blade"],
            ["TIM", "PG150A pad, 0.032 K/W", "Whole machine", "0.36 kW to move 13.44 MW"]]
    tb = Table(rows, colWidths=[25 * mm, 61 * mm, 46 * mm, 52 * mm])
    tb.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 10.5), ("FONT", (0, 0), (0, -1), "Helvetica-Bold", 10.5),
                            ("FONT", (2, 0), (2, -1), "Helvetica-Bold", 10.5), ("TEXTCOLOR", (0, 0), (-1, -1), INK),
                            ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#dddddd")),
                            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                            ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
    s.append(tb)

    s.append(Paragraph("Engineering judgement, in four decisions", H2))
    for t in ("<b>The 15 K I chose not to buy.</b> A 2 mm fin pitch ran 15 K cooler than my 4 mm pitch but needed 4.8x the "
              "pressure drop. Both pass 73 C, so the cooler design only costs money.",
              "<b>Uniform flow is not the goal.</b> Guide vanes gave the most even flow and lowest pressure drop of eight "
              "manifolds, yet ran 4.7 K hotter: the chip sits in the middle, and half the water went past it.",
              "<b>One ratio sizes the ports.</b> N = fin pressure drop / jet dynamic pressure. 10 mm ports: N = 0.08, the jet "
              "decides, 55.5 Pa. 20 mm: N = 1.27, the fins decide, 5.0 Pa (-91 %).",
              "<b>A margin smaller than the uncertainty is not a margin.</b> 8.5 LPM would save 14 % pumping with 0 to 0.3 K "
              "to spare; CFD scatter is 0.68 K and mesh uncertainty 0.45 K. I kept 9 LPM (1.2 K verified)."):
        s.append(Paragraph(t, BL, bulletText="•"))

    charts = Table([[img(ROOT / "figures" / "charts" / "manifold-light.png", 82 * mm),
                     img(ROOT / "figures" / "renders" / "blade_4Px2S.png", 84 * mm, cut_bottom=40)]], colWidths=[90 * mm, 94 * mm])
    charts.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [Spacer(1, 3), charts]

    s.append(Paragraph("How I know it holds", H2))
    s.append(Paragraph("Hand calcs predicted the CFD trends (pressure drop within 3 % at design flows). A Python port of our "
                       "optimizer reproduces the 323.6 Pa budget term by term. ±50 % on every hydraulic assumption never changed "
                       "the layout. 21 unit tests.", B))
    s.append(Spacer(1, 4))
    s.append(Paragraph("Four-person team project, MIE1242, University of Toronto, fall 2025; this summary covers the chip- and blade-level "
                       "design I led. Repository: github.com/Angad-The-Thermal-Guy/datacenter-thermal-architecture-chip-heatsink-cfd", SM))
    doc.build(s)
    print(out)


if __name__ == "__main__":
    main()
