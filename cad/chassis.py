"""ORBIT-10 chassis. Dimensions in millimetres. Run with CadQuery 2.6.1."""

from itertools import combinations
from math import cos, radians, sin
from pathlib import Path
import json
import struct
import sys

import cadquery as cq


ANGLE = 65.0
C, S = cos(radians(ANGLE)), sin(radians(ANGLE))
LIP_Z = 63.0
TOP_Z = LIP_Z + 185 * S
DECK_Z = TOP_Z + 0.5
DECK_Y = 80.2
MIC_Y = 97.5
REAR_Y = 132.0
REAR_INSIDE = 128.8
DISPLAY_CENTER = 90.0
DRIVER_Z = 30.05
DRIVER_X = 48.2
BOX_FRONT = 6.0
BOX_BACK = 51.2
BOX_FLOOR = 4.3
BOX_TOP = 55.8
WALL = 3.2
DRIVER_BOLT_CIRCLE = 50.2
ACOUSTIC_FIX = [(x, z) for x in (-81, -15, 15, 81) for z in (3.35, 55.9)]
PI_HOLES = [(x, z) for x in (-39.5, 18.5) for z in (148, 197)]
REAR_FIX = [(x, z) for x in (-112, 112) for z in (12, 80, 151, 216)]
ROOF_FIX = [(x, y) for x in (-119.8, 119.8) for y in (104, 125)]
DECK_PINS = [(-119.8, 111), (119.8, 111)]
SECTION_X = -48.2


def box(x, y, z, width, depth, height):
    return cq.Solid.makeBox(width, depth, height, cq.Vector(x, y, z))


def cylinder(x, y, z, radius, height, axis=(0, 0, 1)):
    return cq.Solid.makeCylinder(radius, height, cq.Vector(x, y, z), cq.Vector(*axis))


def cone(x, y, z, near, far, height, axis=(0, 0, 1)):
    return cq.Solid.makeCone(near, far, height, cq.Vector(x, y, z), cq.Vector(*axis))


def poly(points, z, height):
    return cq.Workplane("XY").workplane(offset=z).polyline(points).close().extrude(height).val()


def corner_rect(x0, y0, x1, y1, corner):
    return [(x0 + corner, y0), (x1 - corner, y0), (x1, y0 + corner),
            (x1, y1 - corner), (x1 - corner, y1), (x0 + corner, y1),
            (x0, y1 - corner), (x0, y0 + corner)]


def octagon(x0, y0, z, width, depth, height, corner=1.0):
    return poly(corner_rect(x0, y0, x0 + width, y0 + depth, corner), z, height)


def yz_prism(profile, x, width):
    plane = cq.Plane((x, 0, 0), (0, 1, 0), (1, 0, 0))
    return cq.Workplane(plane).polyline(profile).close().extrude(width).val()


def xz_prism(profile, front_y, depth):
    plane = cq.Plane((0, front_y + depth, 0), (1, 0, 0), (0, -1, 0))
    return cq.Workplane(plane).polyline(profile).close().extrude(depth).val()


def at_front(shape):
    return shape.rotate((0, 0, 0), (1, 0, 0), ANGLE).translate((0, 0, LIP_Z))


def to_face_y(shape, plane_y):
    return shape.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, plane_y, 0))


def fused(items):
    first, *rest = items
    return first.fuse(*rest).clean() if rest else first


def cut(shape, tools):
    return shape.cut(*tools).clean() if tools else shape


def bbox_size(shape):
    bb = shape.BoundingBox()
    return (bb.xlen, bb.ylen, bb.zlen)


def print_flat(shape):
    bb = shape.BoundingBox()
    return shape.translate((-bb.xmin, -bb.ymin, -bb.zmin))


def front_bezel():
    body = octagon(-125, 0, -16, 250, 185, 16, 2.4)
    # Tiny edge break on the cosmetic face. Leave the rear seam square.
    body = cq.Workplane(obj=body).faces(">Z").edges().chamfer(0.8).val()
    pockets = [
        octagon(-115, 17.5, -8.51, 230, 145, 7.51, 0.35),
        octagon(-115.35, 17.15, -16.01, 230.7, 145.7, 7.51, 0.4),
        octagon(-111.5, 20.7, -1.1, 223, 138.6, 1.3, 1.0),
        cylinder(0, 174.4, -17, 4.5, 18),
        box(-14.0, 162.35, -16.1, 28.0, 24.8, 15.15),
        box(53.2, 3.0, -16.1, 46.6, 13.0, 14.9),
        # Back channel for the DSI flex, ending above the speaker cartridge.
        box(-25, 13.7, -16.1, 50, 4.3, 4.9),
    ]
    body = cut(body, pockets)
    features, holes = [], []
    for x in (-120.0, 120.0):
        for u in (28, 151):
            holes.extend([cylinder(x, u, -16.1, 2.3, 5.8),
                          cone(x, u, -16.05, 2.6, 2.3, 0.35)])
    for x in (-109, 109):
        for u in (8, 175):
            features.append(cylinder(x, u, -22, 4.2, 6.15))
            holes.append(cylinder(x, u, -22.1, 2.3, 5.8))
    # Separate removable camera bracket mounts. Screws run in from the rear.
    for x in (-18, 18):
        features.append(cylinder(x, 174.4, -19.3, 3.3, 3.5))
        holes.append(cylinder(x, 174.4, -19.4, 1.15, 4.4))
    for x in (50, 102):
        holes.append(cylinder(x, 9.5, -16.1, 1.15, 4.7))
    # Shallow grooves hold the accessory shutter track below the front face.
    for u in (167.4, 181.4):
        holes.append(box(-20, u - 0.8, -1.35, 40, 1.6, 1.55))
    body = cut(fused([body, *features]), holes)
    return body


def retaining_tab():
    deck = octagon(-4.2, -5.7, -3.0, 17.0, 11.4, 3.0, 1.0)
    pad = octagon(6.0, -4.0, -0.15, 6.0, 8.0, 6.6, 0.8)
    return cut(fused([deck, pad]), [cylinder(0, 0, -3.1, 1.65, 3.3)])


def camera_carrier():
    # Center opening lets the PCB and CSI connector face the glass side.
    carrier = octagon(-22, -10.4, -2.7, 44, 20.8, 2.7, 2.3)
    posts = []
    holes = [box(-8.2, -7.1, -2.8, 16.4, 14.2, 3.0)]
    for x in (-18, 18):
        holes.append(cylinder(x, 0, -2.9, 1.35, 3.1))
    # Slots give small positioning adjustment around the nominal 21 mm pitch.
    for x in (-10.5, 10.5):
        for y in (-6.25, 6.25):
            posts.append(cylinder(x, y, -0.14, 2.55, 8.75))
            holes.append(slot_xy(0, 0, 4.45, 3.35, 1.85, 4.3)
                         .rotate((0, 0, 0), (0, 0, 1), 90).translate((x, y, 0)))
    return cut(fused([carrier, *posts]), holes)


def shutter_track():
    upper = box(-19.6, 6.3, 0, 39.2, 1.4, 2.8)
    lower = box(-19.6, -7.7, 0, 39.2, 1.4, 2.8)
    end = box(-11.9, -6.5, 1.35, 1.2, 13.0, 1.4)
    cuts = [box(-10.71, 6.25, 1.43, 30.6, 0.7, 0.87),
            box(-10.71, -6.95, 1.43, 30.6, 0.7, 0.87)]
    return cut(fused([upper, lower, end]), cuts)


def shutter_slider():
    blade = box(-10.4, -6.7, 0, 20.8, 13.4, 0.65)
    pull = octagon(6.1, -3.2, 0.55, 4.0, 6.4, 2.5, 0.7)
    return fused([blade, pull])


def slot_xy(cx, cy, z, length, width, height):
    # Rounded slot along x, using real tangent ends.
    run = (length - width) / 2
    return fused([box(cx - run, cy - width / 2, z, length - width, width, height),
                  cylinder(cx - run, cy, z, width / 2, height),
                  cylinder(cx + run, cy, z, width / 2, height)])


def bezel_clearance():
    return at_front(box(-125.3, -0.3, -16.3, 250.6, 185.6, 16.6))


def top_control_deck():
    z0 = DECK_Z - 4
    y0 = DECK_Y
    body = octagon(-123, y0, z0, 246, 38, 4, 1.4)
    cuts = [box(-44.0, MIC_Y - 4.9, DECK_Z - 2.58, 88.0, 9.8, 2.8),
            box(-9, MIC_Y + 5.2, z0 - 0.2, 18, 9.5, 4.4),
            cylinder(85.5, 101.5, z0 - 0.2, 3.6, 4.4),
            box(-93, 95.8, z0 - 0.2, 12, 6, 4.4),
            bezel_clearance(),
            at_front(box(-13.1, 162.2, -11.1, 26.2, 25.2, 2.15))]
    for x in (-39.2, 39.2):
        cuts.append(cylinder(x, MIC_Y, z0 - 0.1, 1.37, 4.2))
    for x, y in ROOF_FIX:
        if y < y0 + 38:
            cuts.append(cylinder(x, y, z0 - 0.2, 1.65, 4.4))
    for x, y in DECK_PINS:
        cuts.append(cylinder(x, y, z0 - 0.1, 1.65, 2.4))
    return cut(body, cuts)


def microphone_pod():
    # Print grille-down. The pocket opens up, so the large ceiling needs no supports.
    floor = DECK_Z + 0.12
    pod_top = DECK_Z + 8.35
    ring = fused([cylinder(0, MIC_Y, floor, 37.25, pod_top - 1.35 - floor + 0.04),
                  cone(0, MIC_Y, pod_top - 1.35, 37.25, 35.9, 1.35)])
    ears = [cylinder(x, MIC_Y, floor, 4.7, 6.4) for x in (-39.2, 39.2)]
    keepout = at_front(box(-126, -1, -16.7, 252, 186.5, 17.3))
    cuts = [cylinder(0, MIC_Y, floor - 0.15, 35.4, 5.65), keepout]
    for index in range(6):
        a = radians(index * 60)
        cuts.append(cylinder(26 * cos(a), MIC_Y + 26 * sin(a),
                             DECK_Z + 4.8, 1.25, 4.0))
    for x in (-39.2, 39.2):
        cuts.append(cylinder(x, MIC_Y, floor - 0.1, 1.10, 5.6))
    return cut(fused([ring, *ears]), cuts)


def mic_retainer():
    bridge = octagon(-43.8, -4.7, 0, 87.6, 9.4, 2.5, 1.2)
    # Small pads at the PCB rim leave the center open for the connector.
    pads = [octagon(x - 1.8, -3.2, 2.3, 3.6, 6.4, 1.20, 0.7) for x in (-31.5, 31.5)]
    return cut(fused([bridge, *pads]),
               [cylinder(x, 0, -0.1, 1.32, 2.7) for x in (-39.2, 39.2)])


def mount_pin():
    return fused([cylinder(0, 0, 0, 1.47, 4.4), cone(0, 0, 4.39, 1.47, 1.10, 0.7)])


def baffle(center):
    # Front face is locally z=0. Back is locally z=-4.2.
    panel = octagon(center - 48, 1.3, -4.2, 96, 58.1, 4.2, 2.0)
    panel = cq.Workplane(obj=panel).faces(">Z").edges().chamfer(0.65).val()
    tools = [cylinder(center, DRIVER_Z, -4.3, 20.75, 4.6)]
    # radial slots fit both 48mm and dayton 50.2mm bolt circles
    for angle in (45, 135, 225, 315):
        a = radians(angle)
        radial = slot_xy((24.0 + DRIVER_BOLT_CIRCLE / 2) / 2, 0,
                         -4.35, 4.1, 2.8, 4.6)
        tools.append(radial.rotate((0, 0, 0), (0, 0, 1), angle)
                     .translate((center, DRIVER_Z, 0)))
    for x, z in ACOUSTIC_FIX:
        if (x < 0) == (center < 0):
            tools.extend([cylinder(x, z, -4.3, 1.65, 4.5),
                          cone(x, z, -1.06, 1.65, 2.6, 1.12)])
    return cut(panel, tools)


def acoustic_sub_box():
    outer = box(-95, BOX_FRONT, BOX_FLOOR, 190, BOX_BACK - BOX_FRONT, BOX_TOP - BOX_FLOOR)
    volumes = []
    for low, high in ((-95 + WALL, -WALL / 2), (WALL / 2, 95 - WALL)):
        volumes.append(box(low, BOX_FRONT - 0.1, BOX_FLOOR + WALL,
                           high - low, BOX_BACK - BOX_FRONT - WALL + 0.1,
                           BOX_TOP - BOX_FLOOR - 2 * WALL))
    body = cut(outer, volumes)
    pads = []
    for x, z in ACOUSTIC_FIX:
        pads.append(cylinder(x, BOX_FRONT, z, 2.45, 4.0, (0, 1, 0)))
    for x in (-80, 80):
        for y in (20, 43):
            pads.append(cylinder(x, y, BOX_FLOOR, 4.2, 6.7))
    # Blind rear fasteners stand outside the diaphragm openings.
    for center in (-DRIVER_X, DRIVER_X):
        for x, z in ((center - 30, DRIVER_Z), (center + 30, DRIVER_Z)):
            pads.append(cylinder(x, BOX_BACK - 7, z, 3.7, 7, (0, 1, 0)))
    body = fused([body, *pads])
    tools = []
    for x, z in ACOUSTIC_FIX:
        tools.append(cylinder(x, BOX_FRONT - 0.1, z, 1.12, 3.8, (0, 1, 0)))
    for x in (-80, 80):
        for y in (20, 43):
            tools.append(cylinder(x, y, BOX_FLOOR - 0.1, 1.25, 5.9))
    for center in (-DRIVER_X, DRIVER_X):
        tools.append(cylinder(center, BOX_BACK - 4, DRIVER_Z, 22.1, 4.2, (0, 1, 0)))
        for x in (center - 30, center + 30):
            tools.append(cylinder(x, BOX_BACK - 5.5, DRIVER_Z, 1.35, 5.6, (0, 1, 0)))
    # EVA gasket groove. One outer loop plus a divider strip, all 1.2 mm deep.
    ring_outer = box(-94.3, BOX_FRONT - 0.1, 5.12, 188.6, 1.3, 49.86)
    ring_inner = box(-92.7, BOX_FRONT - 0.2, 6.72, 185.4, 1.5, 46.66)
    tools += [ring_outer.cut(ring_inner),
              box(-0.8, BOX_FRONT - 0.1, 5.9, 1.6, 1.3, 48.3)]
    # Small wire bores exit into the open aft plenum. Seal after routing.
    for x in (-12, 12):
        tools.append(cylinder(x, BOX_BACK - 3.4, 12, 1.5, 3.6, (0, 1, 0)))
    return cut(body, tools)


def acoustic_air_volume(cartridge):
    width = (190 - 3 * WALL) / 2
    length = BOX_BACK - BOX_FRONT - WALL
    height = BOX_TOP - BOX_FLOOR - 2 * WALL
    bays = [box(x, BOX_FRONT, BOX_FLOOR + WALL, width, length, height)
            for x in (-95 + WALL, WALL / 2)]
    return [volume.cut(cartridge).Volume() / 1000 for volume in bays]


def radiator_plate():
    # Universal 50 mm nominal flange clamp. Verify basket and rim on the sample.
    face = octagon(-34.1, -25.8, -4, 68.2, 51.6, 4, 1.8)
    holes = [cylinder(0, 0, -4.1, 22.6, 4.3),
             cylinder(0, 0, -1.3, 25.25, 1.4)]
    for x in (-30, 30):
        holes.append(cylinder(x, 0, -4.2, 1.63, 4.4))
    return cut(face, holes)


def shell():
    # Print bottom-down. Both long cheeks grow from the floor without a roof bridge.
    base = octagon(-124, 10.45, 0, 248, 121.15, 4, 1.8)
    cheek = [(8, 3.0), (131.6, 3.0), (131.6, DECK_Z - 4.25),
             (94.5, DECK_Z - 4.25), (16.05, 57.5),
             (7.6, 51), (7.6, 9)]
    wing = [(1.82, 3.25), (13.0, 3.25), (13.0, 55.0), (9.6, 58.0), (1.82, 58.0)]
    body = fused([base, yz_prism(cheek, -124, 3.4), yz_prism(cheek, 120.6, 3.4),
                  yz_prism(wing, -124, 27.5), yz_prism(wing, 96.5, 27.5)])
    ribs = []
    for side in (-1, 1):
        for y in (29, 72, 117):
            profile = [(side * 123, 3), (side * 114.1, 3), (side * 123, 14)]
            plane = cq.Plane((0, y + 3, 0), (1, 0, 0), (0, -1, 0))
            ribs.append(cq.Workplane(plane).polyline(profile).close().extrude(6).val())
        ribs.append(box(-124 if side < 0 else 116.8, 96.4, DECK_Z - 9.6, 7.2, 34.8, 5.55))
    for x, z in REAR_FIX:
        side_x = -124 if x < 0 else 110
        ribs.append(box(side_x, 120.2, z - 4.7, 14, 8.7, 9.4))
        sign = -1 if x < 0 else 1
        if z <= 12:
            ribs.append(box(side_x, 120.2, 3.5, 14, 8.55, 4.0))
        else:
            ramp = [(sign * 122, z - 15.5), (sign * 122, z - 4.55), (sign * 110, z - 4.55)]
            ribs.append(xz_prism(ramp, 120.25, 8.48))
    for x in (-109, 109):
        for u in (8, 175):
            ribs.append(at_front(box(min(x - 5, -123.2 if x < 0 else x - 5),
                                     u - 5, -28, 19.2 if x < 0 else 19.2, 10, 5.7)))
    body = fused([body, *ribs])
    holes = [bezel_clearance(),
             box(-120.45, REAR_INSIDE - 0.05, 4.15, 240.9, 4, DECK_Z - 8.35)]
    # Remove the corner of the rear rail where the panel seats, retaining the side webs.
    for x, z in REAR_FIX:
        holes.append(cylinder(x, REAR_INSIDE - 8.0, z, 1.25, 8.15, (0, 1, 0)))
    for x, y in ROOF_FIX:
        holes.append(cylinder(x, y, DECK_Z - 9.1, 1.25, 5.3))
    for x, y in DECK_PINS:
        holes.append(cylinder(x, y, DECK_Z - 7.5, 1.57, 3.5))
    for x in (-109, 109):
        for u in (8, 175):
            holes.append(at_front(cylinder(x, u, -28.1, 1.7, 5.95)))
    for x in (-120, 120):
        for u in (28, 151):
            holes.append(at_front(box(x - 5, u - 6.1, -22, 10, 12.2, 6.2)))
    for x in (-80, 80):
        for y in (20, 43):
            holes.append(cylinder(x, y, -0.1, 1.7, 4.2))
    for y in (79, 87, 95):
        for x in (-88, -59, -30, 30, 59, 88):
            holes.append(slot_xy(x, y, -0.2, 22, 3.6, 4.4))
    # BME and inlet bracket anchor bores remain blind to the outer bottom.
    for x, y in ((-101, 76), (-77, 76), (-101, 101), (-77, 101),
                 (-19, 111), (19, 111), (-19, 123), (19, 123)):
        holes.append(cylinder(x, y, 1.2, 1.1, 3.05))
    return cut(body, holes)


def rear_roof():
    lid = octagon(-123, 118.5, DECK_Z - 4, 246, 13.3, 4, 0.8)
    return cut(lid, [cylinder(x, y, DECK_Z - 4.1, 1.65, 4.3)
                     for x, y in ROOF_FIX if y > 118])


def rear_panel():
    # Print exterior face down. Keep the fan and cable loom clear of these bosses.
    panel = octagon(-120.2, 4.35, 0, 240.4, DECK_Z - 8.75, 3.2, 1.8)
    pillars = [cylinder(x, z, 3.05, 4.2, 14.95) for x, z in PI_HOLES]
    body = fused([panel, *pillars])
    holes = [cylinder(x, z, 11.5, 1.15, 6.6) for x, z in PI_HOLES]
    holes += [cylinder(x, z, -0.1, 1.65, 3.4) for x, z in REAR_FIX]
    # Shift rail positions inward of the shell screws.
    for x in (-92, -45, 47, 93):
        for z in (101, 136):
            holes.append(cylinder(x, z, -0.1, 1.57, 3.4))
    for i in range(11):
        x = (i - 5) * 16
        holes.append(box(x - 2, DECK_Z - 22.0, -0.2, 4, 14, 3.6))
    holes += [box(-7, 8.5, -0.1, 14, 7, 3.4),
              box(-116.5, 67, -0.2, 6.8, 11.5, 3.6)]
    return cut(body, holes)


def board_sled(width, height, rail_centers, cable_holes):
    xmin, xmax = -width / 2, width / 2
    deck = octagon(xmin, -height / 2, 0, width, height, 3.2, 2)
    edges = [box(xmin, -height / 2 + 3, 3.0, 2, height - 6, 4.5),
             box(xmax - 2, -height / 2 + 3, 3.0, 2, height - 6, 4.5)]
    holes = [cylinder(x, y, -0.2, 1.55, 3.6) for x, y in rail_centers]
    for x, y in cable_holes:
        holes.append(box(x - 1.5, y - 4.5, -0.1, 3, 9, 3.4))
    return cut(fused([deck, *edges]), holes)


def radar_cradle():
    frame = octagon(-29.2, -6.4, -2.3, 57.3, 12.8, 2.3, 1.4)
    corners = [box(x, y, -0.15, 3.7, 2.4, 5.85)
               for x in (-21, 17.3) for y in (-6.1, 3.7)]
    holes = [box(-16.9, -3.7, -2.4, 33.8, 7.4, 2.6)]
    holes += [cylinder(x, 0, -2.4, 1.4, 2.5) for x in (-26.5, 25.5)]
    return cut(fused([frame, *corners]), holes)


def bme_sled():
    # Open-sided tray on the cold side of the bottom intake. Feet raise it 2 mm.
    deck = octagon(-14, -15, 1.8, 28, 30, 2.0, 1.3)
    feet = [cylinder(x, y, 0, 2, 2.05) for x in (-12, 12) for y in (-12.5, 12.5)]
    holes = [cylinder(x, y, -0.1, 1.25, 4.0)
             for x in (-12, 12) for y in (-12.5, 12.5)]
    holes += [slot_xy(0, y, 1.7, 16, 3.2, 2.3) for y in (-9, 0, 9)]
    return cut(fused([deck, *feet]), holes)


def pd_sled():
    deck = octagon(-22, -8.7, 0, 44, 17.4, 3.0, 1.5)
    dam = [box(x, -7.0, 2.85, 2.2, 13.2, 4.3) for x in (-15.8, 13.6)]
    holes = [cylinder(x, y, -0.2, 1.25, 3.4) for x in (-19, 19) for y in (-6, 6)]
    holes += [slot_xy(0, y, -0.1, 14, 3, 3.3) for y in (-4.0, 4.0)]
    return cut(fused([deck, *dam]), holes)


def desk_foot():
    return octagon(-10, -9, 0, 20, 18, 4.0, 2.2)


def assembly_models():
    products = {}
    placements = []

    def add(key, shop_shape, assembled, color):
        products[key] = print_flat(shop_shape)
        for index, shape in enumerate(assembled, 1):
            name = key if len(assembled) == 1 else f"{key}_{index}"
            placements.append((name, shape, color))

    bezel = front_bezel()
    add("front_bezel", bezel, [at_front(bezel)], "#343f48")
    shape = retaining_tab()
    tabs = []
    for x in (-120, 120):
        for u in (28, 151):
            tab = shape if x < 0 else shape.rotate((0, 0, 0), (0, 0, 1), 180)
            tabs.append(at_front(tab.translate((x, u, -16))))
    add("screen_retaining_tab", shape, tabs, "#70858e")
    carrier = camera_carrier()
    add("camera_carrier", carrier, [at_front(carrier.translate((0, 174.4, -19.4)))], "#72848c")
    track = shutter_track()
    add("camera_shutter_track", track, [at_front(track.translate((0, 174.4, -1.33)))], "#49565d")
    slider = shutter_slider()
    add("camera_shutter_slider", slider, [at_front(slider.translate((0, 174.4, 0.16)))], "#a33130")
    deck = top_control_deck()
    add("top_control_deck", deck, [deck], "#394c53")
    pod = microphone_pod()
    add("microphone_pod", pod.rotate((0, 0, 0), (1, 0, 0), 180), [pod], "#394c53")
    retainer = mic_retainer()
    add("mic_retainer", retainer, [retainer.translate((0, MIC_Y, DECK_Z - 2.48))], "#72848c")
    pin = mount_pin()
    add("alignment_dowel", pin, [pin.translate((x, y, DECK_Z - 7.35))
                                for x, y in DECK_PINS], "#72848c")
    shape = acoustic_sub_box()
    # Rear face on the bed. The chambers and the gasket groove open upwards.
    shop = shape.rotate((0, 0, 0), (1, 0, 0), -90)
    add("acoustic_sub_box", shop, [shape], "#637481")
    for key, center in (("speaker_baffle_left", -DRIVER_X), ("speaker_baffle_right", DRIVER_X)):
        shape = baffle(center)
        add(key, shape.rotate((0, 0, 0), (1, 0, 0), 180),
            [to_face_y(shape, 1.8)], "#41515a")
    shape = radiator_plate()
    add("passive_radiator_plate", shape, [to_face_y(shape.translate((x, DRIVER_Z, 0)), BOX_BACK)
          for x in (-DRIVER_X, DRIVER_X)], "#87969a")
    shape = shell()
    add("rear_shell", shape, [shape], "#313d46")
    shape = rear_roof()
    add("rear_roof", shape, [shape], "#3b4c52")
    shape = rear_panel()
    add("rear_service_panel", shape, [to_face_y(shape, REAR_Y)], "#455258")
    shape = board_sled(58, 43, [(x, y) for x in (-23.5, 23.5) for y in (-17.5, 17.5)],
                       [(x, y) for x in (-16, 16) for y in (-9, 9)])
    add("amplifier_sled", shape, [to_face_y(shape.translate((-68.5, 118.5, 0)), REAR_INSIDE)], "#809299")
    shape = board_sled(56, 43, [(x, y) for x in (-23, 23) for y in (-17.5, 17.5)],
                       [(x, y) for x in (-14, 14) for y in (-9, 9)])
    add("buck_sled", shape, [to_face_y(shape.translate((70, 118.5, 0)), REAR_INSIDE)], "#809299")
    shape = radar_cradle()
    add("radar_cradle", shape, [at_front(shape.translate((76.5, 9.5, -16.2)))], "#809299")
    shape = bme_sled()
    add("bme_intake_sled", shape, [shape.translate((-89, 88.5, 4.0))], "#809299")
    shape = pd_sled()
    add("pd_inlet_sled", shape, [shape.translate((0, 117, 4))], "#809299")
    shape = desk_foot()
    add("desk_foot", shape, [shape.translate((x, y, -4)) for x in (-108, 108)
                            for y in (24, 111)], "#222b30")
    return products, placements


def hardware_references():
    green = "#506658"
    # Clearance around the four Pi posts in this envelope stands in for stack hardware.
    hat = cut(box(-43, 114.0, 144.5, 85, 11.2, 56), [
        cylinder(x, 113.9, z, 4.5, 11.6, (0, 1, 0)) for x, z in PI_HOLES
    ])
    hat = max(hat.Solids(), key=lambda solid: solid.Volume())
    return [
        ("REF_display_228x143x6p5", at_front(box(-114, 18.5, -8.2, 228, 143, 6.5)), "#293d47"),
        ("REF_Pi5_board", box(-43, 112.4, 144.5, 85, 1.6, 56), green),
        ("REF_Pi5_HAT_stack_and_heatsink_keepout", hat, "#667565"),
        ("REF_active_cooler_keepout", box(-34, 96.2, 149, 58, 16.2, 44), "#a2a7a7"),
        ("REF_camera_PCB", at_front(box(-12.5, 162.58, -10.6, 25, 23.86, 1.15)), green),
        ("REF_camera_lens", at_front(cylinder(0, 174.4, -9.45, 3.48, 6.45)), "#222c32"),
        ("REF_ReSpeaker_70mm_PCB", cylinder(0, MIC_Y, DECK_Z + 1.1, 35, 1.8), green),
        ("REF_EC11_knob_26x14", cylinder(85.5, 101.5, DECK_Z + 1.5, 13, 14), "#858682"),
        ("REF_EC11_body", box(78.7, 94.7, DECK_Z - 10.0, 13.6, 13.6, 6), "#71746d"),
        ("REF_privacy_switch_body", box(-98, 93.2, DECK_Z - 10.0, 22, 11.2, 6), "#804643"),
        ("REF_HLK_LD2410", at_front(box(59, 6.0, -10.5, 35, 7, 1.4)), green),
        ("REF_BME680_breakout_envelope", box(-98, 80.5, 7.8, 18, 16, 3.5), green),
        ("REF_CH224K_PCB_envelope", box(-10.5, 110, 7.0, 21, 15.6, 1.6), green),
        ("REF_CH224K_USB_C_plug_envelope", box(-4.5, 125.4, 9.5, 9, 6.65, 3.5), "#8d8f89"),
        ("REF_TPA3116D2_envelope", box(-94.5, 108.0, 100.5, 52, 16.8, 36), green),
        ("REF_buck_envelope", box(49, 107.0, 102.5, 42, 17.8, 32), green),
        *[(f"REF_DMA45_4_{side}", cylinder(x, 1.78, DRIVER_Z, 19.9, 27, (0, 1, 0)), "#777a74")
          for x, side in ((-DRIVER_X, "left"), (DRIVER_X, "right"))],
        *[(f"REF_50mm_radiator_{side}", cylinder(x, BOX_BACK - 1.0, DRIVER_Z, 22.0, 8, (0, 1, 0)), "#747a75")
          for x, side in ((-DRIVER_X, "left"), (DRIVER_X, "right"))],
    ]


def verified_stl(path):
    with path.open("rb") as file:
        data = file.read()
    count = struct.unpack_from("<I", data, 80)[0]
    assert len(data) == 84 + 50 * count and count > 0, path
    edges = {}
    for i in range(count):
        values = struct.unpack_from("<12f", data, 84 + 50 * i)
        v = [tuple(round(v, 4) for v in values[j:j + 3]) for j in (3, 6, 9)]
        if len(set(v)) != 3:
            raise ValueError(f"degenerate triangle in {path.name}")
        for p, q in zip(v, v[1:] + v[:1]):
            key = tuple(sorted((p, q)))
            edges[key] = edges.get(key, 0) + 1
    bad = sum(n != 2 for n in edges.values())
    assert not bad, f"{path.name} has {bad} non-manifold mesh edges"
    return count


def check_interference(placements):
    collisions = []
    for (name1, a, _), (name2, b, _) in combinations(placements, 2):
        aa, bb = a.BoundingBox(), b.BoundingBox()
        if (min(aa.xmax, bb.xmax) - max(aa.xmin, bb.xmin) <= 0.01
                or min(aa.ymax, bb.ymax) - max(aa.ymin, bb.ymin) <= 0.01
                or min(aa.zmax, bb.zmax) - max(aa.zmin, bb.zmin) <= 0.01):
            continue
        both = a.intersect(b)
        if both.Volume() > 0.08:
            collisions.append([name1, name2, round(both.Volume(), 3)])
    return collisions


def save_assembly(path, placements, name):
    assembly = cq.Assembly(name=name)
    for label, shape, hex_color in placements:
        rgb = tuple(int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
        assembly.add(shape, name=label, color=cq.Color(*rgb))
    assembly.export(str(path))


def build(folder):
    from drawings import draw_sheet

    products, placements = assembly_models()
    refs = hardware_references()
    folder.mkdir(parents=True, exist_ok=True)
    product_folder = folder / "parts"
    product_folder.mkdir(exist_ok=True)
    records = []
    for key, shape in products.items():
        if not shape.isValid() or len(shape.Solids()) != 1:
            raise ValueError(f"{key} is not a single valid solid: {len(shape.Solids())}")
        size = bbox_size(shape)
        if max(size) > 256 or min(size) <= 0:
            raise ValueError(f"{key} does not fit a 256 mm printer: {size}")
        step, stl = (product_folder / f"{key}.{suffix}" for suffix in ("step", "stl"))
        cq.exporters.export(shape, str(step))
        shape.exportStl(str(stl), 0.035, 0.12, relative=False, ascii=False)
        reread = cq.importers.importStep(str(step)).val()
        if not reread.isValid() or len(reread.Solids()) != 1:
            raise ValueError(f"STEP round trip failed for {key}")
        if abs(shape.Volume() - reread.Volume()) > 0.05:
            raise ValueError(f"STEP volume changed for {key}")
        count = verified_stl(stl)
        qty = sum(label == key or label.startswith(key + "_") for label, _, _ in placements)
        records.append({"part": key, "qty": qty, "print_bbox_mm": [round(v, 3) for v in size],
                        "solid_mm3": round(shape.Volume(), 1), "stl_facets": count})
        print(f"{key}: {qty} x {tuple(round(v, 1) for v in size)}, {count} facets", flush=True)
    clashes = check_interference(placements + refs)
    print("Interference (mm3):", clashes, flush=True)
    if clashes:
        raise ValueError("Installed parts or hardware envelopes interfere")
    printable = cq.Compound.makeCompound([shape for _, shape, _ in placements])
    size = bbox_size(printable)
    if not 120 <= size[1] <= 135:
        raise ValueError(f"Assembly depth outside 120-135mm window: {size[1]} mm")
    body_step = folder / "orbit-10-printable-assembly.step"
    fit_step = folder / "orbit-10-fit-assembly.step"
    save_assembly(body_step, placements, "ORBIT_10_printable_assembly")
    save_assembly(fit_step, placements + refs, "ORBIT_10_with_hardware_reference_envelopes")
    if len(cq.importers.importStep(str(body_step)).val().Solids()) != len(placements):
        raise ValueError("Printable assembly loses a component on STEP reimport")
    if len(cq.importers.importStep(str(fit_step)).val().Solids()) != len(placements + refs):
        raise ValueError("Fit assembly loses a component on STEP reimport")
    draw_sheet(folder, placements, refs)
    chamber = next(shape for label, shape, _ in placements if label == "acoustic_sub_box")
    air = acoustic_air_volume(chamber)
    report = {"assembly_bbox_mm": [round(v, 3) for v in size], "angle_degrees": ANGLE,
              "modeled_empty_air_ml_by_chamber_excluding_hardware": [round(v, 2) for v in air],
              "modeled_empty_air_total_ml_excluding_hardware": round(sum(air), 2),
              "target_working_air_total_ml": 300,
              "printable_instances": len(placements), "hardware_envelopes": len(refs),
              "tested_interference_mm3": clashes, "parts": records}
    (folder / "verification.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "export"
    build(output)
