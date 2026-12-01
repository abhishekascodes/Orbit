"""A3 orthographic drawing from the chassis B-reps."""

from html import escape
from math import cos, radians, sin
from pathlib import Path

import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.gp import gp_Ax2, gp_Dir, gp_Pln, gp_Pnt

import chassis as d


INK = "#1f2b32"
MID = "#53646e"
ACCENT = "#235d73"


def point(x, y):
    return f"{x:.2f},{y:.2f}"


def line(x1, y1, x2, y2, color=MID, width=0.8, extra=""):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"'
            f' stroke="{color}" stroke-width="{width}" {extra}/>')


def label(x, y, value, size=12, color=INK, weight=400, extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}"'
            f' font-weight="{weight}" {extra}>{escape(value)}</text>')


def rectangle(x, y, w, h, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>'


def dim_h(x1, x2, y1, y2, at_y, value):
    return [
        line(x1, y1, x1, at_y + (4 if at_y > y1 else -4)),
        line(x2, y2, x2, at_y + (4 if at_y > y2 else -4)),
        line(x1, at_y, x2, at_y, ACCENT, 0.85, 'marker-start="url(#arrow)" marker-end="url(#arrow)"'),
        label((x1 + x2) / 2, at_y - 5, value, 11, ACCENT,
              extra='text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3"'),
    ]


def dim_v(y1, y2, x1, x2, at_x, value):
    return [
        line(x1, y1, at_x, y1),
        line(x2, y2, at_x, y2),
        line(at_x, y1, at_x, y2, ACCENT, 0.85, 'marker-start="url(#arrow)" marker-end="url(#arrow)"'),
        label(at_x - 5, (y1 + y2) / 2, value, 11, ACCENT,
              extra=(f'transform="rotate(-90 {at_x - 5:.2f} {(y1 + y2) / 2:.2f})"'
                     ' text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3"')),
    ]


def polyline(coords, color=INK, width=0.9, extra=""):
    points = " ".join(point(x, y) for x, y in coords)
    return (f'<polyline points="{points}" fill="none" stroke="{color}"'
            f' stroke-width="{width}" {extra}/>')


def render_edge(edge, transform, color=INK, width=0.78):
    if edge.Length() < 0.045:
        return ""
    count = 1 if edge.geomType() == "LINE" else max(10, min(96, int(edge.Length() / 2)))
    coords = [transform(edge.positionAt(i / count)) for i in range(count + 1)]
    return polyline(coords, color, width)


def projection(shapes, direction, right, map_point):
    projector = HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*direction), gp_Dir(*right)))
    algo = HLRBRep_Algo()
    for shape in shapes:
        algo.Add(shape.wrapped)
    algo.Projector(projector)
    algo.Update()
    algo.Hide()
    visible = HLRBRep_HLRToShape(algo)
    result = []
    for geometry in (visible.VCompound(), visible.Rg1LineVCompound(), visible.OutLineVCompound()):
        if not geometry.IsNull():
            edges = cq.Shape.cast(geometry).Edges()
            result.extend(render_edge(edge, lambda p: map_point(p.x, p.y)) for edge in edges)
    return result


def section(shapes, map_point, color=INK, width=1.25):
    plane = gp_Pln(gp_Pnt(d.SECTION_X, 0, 0), gp_Dir(1, 0, 0))
    result = []
    for shape in shapes:
        cut = BRepAlgoAPI_Section(shape.wrapped, plane, False)
        cut.Build()
        if cut.IsDone() and not cut.Shape().IsNull():
            result.extend(render_edge(edge, lambda p: map_point(p.y, p.z), color, width)
                          for edge in cq.Shape.cast(cut.Shape()).Edges())
    return result


def leader(start, elbow, end, text):
    x, y = end
    return [polyline([start, elbow, end], ACCENT, 0.8),
            label(x + 4, y + 4, text, 10.6, ACCENT)]


def draw_sheet(folder: Path, places, references):
    solids = [shape for _, shape, _ in places]
    cosmetic = [shape for name, shape, _ in places if name != "camera_shutter_slider"]
    skin = [shape for name, shape, _ in references
            if name.startswith(("REF_display", "REF_DMA45", "REF_EC11_knob"))]
    parts = ["<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"420mm\" height=\"297mm\" viewBox=\"0 0 1188 840\">",
             '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="0.6" refY="3.5"'
             ' orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
             '<path d="M0 3.5 L7 0 L7 7 Z" fill="#235d73"/></marker></defs>',
             rectangle(0, 0, 1188, 840, 'fill="white"'),
             rectangle(20, 20, 1148, 800, 'fill="none" stroke="#1f2b32" stroke-width="1"'),
             '<g font-family="Arial, Liberation Sans, sans-serif" stroke-linejoin="round">',
             label(43, 58, "ORBIT-10  /  CHASSIS", 27, weight=700),
             label(44, 80, "fit prototype     |     millimetres     |     dimensions govern", 12, MID),
             line(42, 92, 1145, 92, INK, 1.2),
             line(740, 109, 740, 777, INK, 0.8)]

    # Front is a true view normal to the glass, so the bezel is dimensioned in-plane.
    f = lambda x, u: (196 + x * 0.87, 338 - u * 0.87)
    parts.append(label(46, 120, "FRONT  /  NORMAL TO GLASS", 12, weight=700))
    parts.extend(projection(cosmetic + skin, (0, -d.S, d.C), (1, 0, 0),
                            lambda x, u: f(x, u - d.S * d.LIP_Z)))
    parts.extend(dim_h(f(-125, 185)[0], f(125, 185)[0], f(0, 185)[1], f(0, 185)[1], 144, "250.0"))
    parts.extend(dim_v(f(0, 185)[1], f(0, 0)[1], f(-125, 0)[0], f(-125, 0)[0], 53, "185.0"))
    x, y = f(-115, 162.5)
    parts.append(rectangle(x, y, 230 * 0.87, 145 * 0.87,
                           'fill="none" stroke="#235d73" stroke-width="0.8" stroke-dasharray="4 3"'))
    parts.extend(leader(f(115, 156), (314, 203), (333, 203), "230 x 145 pocket"))
    parts.extend(leader(f(0, 174.4), (229, 185), (246, 185), "Ø9 camera"))
    parts.append(label(73, 402, "7.5 seat depth. Rear-loaded glass with retaining tabs.", 10.7, MID))
    parts.append(label(73, 420, "Baffle cutouts Ø41.5    |    slotted Ø48 - Ø50.2 PCD", 10.7, MID))

    # Desk side view shows the actual angle and positions of the lip and feet.
    s = lambda y, z: (492 + y * 0.95, 338 - z * 0.95)
    parts.append(label(462, 121, "RIGHT SIDE", 12, weight=700))
    parts.extend(projection(solids, (1, 0, 0), (0, 1, 0), s))
    parts.extend(dim_h(s(0, 0)[0], s(d.REAR_Y, 0)[0], 343, 343, 359, "132.0 lip to rear"))
    parts.extend(dim_v(s(0, d.LIP_Z)[1], s(0, -4)[1], s(0, 0)[0], s(0, 0)[0], 476, "67.0 to desk"))
    parts.append(line(*s(0, d.LIP_Z), *s(57, d.LIP_Z), ACCENT))
    p0 = s(0, d.LIP_Z)
    p1 = s(35, d.LIP_Z)
    p2 = s(35 * cos(radians(65)), d.LIP_Z + 35 * sin(radians(65)))
    parts.append(f'<path d="M{point(*p1)} A33.25 33.25 0 0 0 {point(*p2)}"'
                 ' fill="none" stroke="#235d73" />')
    parts.append(label(p0[0] + 39, p0[1] - 17, "65.0°", 11.5, ACCENT))
    parts.append(label(486, 384, "Bezel 16.0 thick, excluding rear bosses.", 10.7, MID))
    parts.append(label(486, 402, "Rear panel 3.2 thick. Feet raise the intake 4.0.", 10.7, MID))

    t = lambda x, y: (196 + x * 0.98, 648 - y * 0.98)
    parts.append(label(46, 440, "TOP", 12, weight=700))
    parts.extend(projection(solids + skin, (0, 0, 1), (1, 0, 0), t))
    parts.extend(dim_h(t(-123, 116)[0], t(123, 116)[0], 516, 516, 490, "246.0 main deck"))
    parts.extend(dim_v(t(122, d.DECK_Y + 38)[1], t(122, d.DECK_Y)[1],
                       t(122, 0)[0], t(122, 0)[0], 334, "38.0"))
    cx, cy = t(0, d.MIC_Y)
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{26 * .98}" fill="none"'
                 ' stroke="#235d73" stroke-width="0.8" stroke-dasharray="4 3"/>')
    parts.extend(leader(t(20, d.MIC_Y + 18), (259, 464), (273, 464), "6 x Ø2.5 on Ø52 PCD"))
    section_x = t(d.SECTION_X, 0)[0]
    parts.append(line(section_x, 506, section_x, 652, ACCENT, 0.75, 'stroke-dasharray="8 4 2 4"'))
    parts.append(label(section_x + 4, 506, "A", 10.5, ACCENT))
    parts.append(label(section_x + 4, 660, "A", 10.5, ACCENT))
    parts.append(label(73, 674, "Main plate 4.0 thick. Raised pod clears Ø70 PCB.", 10.7, MID))
    parts.append(label(73, 692, "EC11 bore Ø7.2. Physical privacy switch opening 12 x 6.", 10.7, MID))
    parts.append(label(73, 710, "Full depth including mic pod: 134.4.", 10.7, MID))

    u = lambda y, z: (492 + y * 0.95, 700 - z * 0.95)
    parts.append(label(462, 440, "SECTION A-A  /  X = -48.2", 12, weight=700))
    parts.extend(section(solids, u))
    selected = [shape for key, shape, _ in references
                if key.startswith(("REF_display", "REF_DMA45", "REF_50mm"))]
    parts.extend(section(selected, u, "#8a7966", 0.8))
    parts.extend(leader(u(30, 30), (579, 674), (630, 674), "speaker chamber"))
    parts.extend(leader(u(51, 30), (579, 644), (630, 644), "rear radiator"))
    parts.extend(leader(u(88, 2), (606, 717), (632, 717), "lower intake"))
    parts.extend(leader(u(129, d.DECK_Z - 16), (628, 485), (641, 485), "rear exhaust"))
    parts.extend(leader(u(65, 188), (583, 533), (613, 533), "DSI glass"))
    parts.append(label(474, 753, "Brown linework shows reference part envelopes.", 10.4, MID))

    notes = [
        ("DISPLAY", [
            "230 x 145 pocket for 228 x 143 glass.",
            "centered glass gets 1.0 clearance per side.",
            "4 rear tabs. insert pilot dia 4.6 x 5.7 deep.",
            "use foam pads to set final front gap.",
        ]),
        ("SPEAKER CARTRIDGE", [
            "3.2 walls and center partition.",
            "EVA groove 1.2 deep, around both chambers.",
            "Rear radiator plate uses a 50.5 flange pocket.",
            "The working air volume depends on fitted hardware.",
        ]),
        ("REAR PANEL", [
            "11 slots, 4 x 14 on 16 centers.",
            "USB-C opening 14 x 7 at the lower center.",
            "Pi bosses 58 x 49, M2.5 fixing.",
            "Small boards use removable or strap-fit sleds.",
        ]),
        ("PART FIT", [
            "Check glass outline, flex exit and camera image",
            "corners on a sample before printing the big pieces.",
            "Verify the radiator flange against the clamp plate.",
            "The PCB outlines in STEP are fit references.",
        ]),
    ]
    y = 136
    for header, lines in notes:
        parts.append(label(768, y, header, 12, weight=700))
        y += 23
        for value in lines:
            parts.append(label(768, y, value, 11.5, MID))
            y += 18
        y += 25
    parts.append(line(42, 779, 1145, 779, INK, 0.8))
    parts.append(label(44, 802, "ORBIT-10  /  mechanical assembly and fit", 11, MID))
    parts.append(label(923, 802, "REV A    |    A3    |    1 OF 1", 11, weight=700))
    parts.extend(["</g>", "</svg>"])
    (folder / "orbit-10-drawings.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
