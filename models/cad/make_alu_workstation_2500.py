import json
import os
import subprocess
from collections import Counter

OUT_DIR = "./out"
os.makedirs(OUT_DIR, exist_ok=True)

cmds = []
def add(command, params):
    cmds.append({"command": command, "params": params})

# =====================================================================
# V12 STANDARD 10cm BOARD MASTER EDITION (2500mm FLUSH FRAME + 0 NON-STANDARD BOARD CUTS!)
#   [V12-1] Frame bays optimized to bay1=955mm, bay2=1455mm -> total_x=2500.0mm (middle col DEAD CENTER X=1000.0mm!)
#           so stock 100x70x2.5cm + 150x70x2.5cm desktops sit 100% FLUSH left & right with 32mm front overhang & 0 shims!
#   [V12-2] All 6 shelves use 100% stock 10cm sizes: 90x40x1.8cm (x3) + 140x40x1.8cm (x2) with symmetric 27.5mm side cable gaps
#           & 42mm front LED visor overhang + 50x30x1.8cm PC shelf (pc_bay_w=270mm -> 15mm 4-sided support!).
#   [V12-3] Pegboards deferred per user request (A10-2 & A12-1 rear expansion rails kept for future ¥80 magnetic pegboard!).
#           T1..T4 remain M6x40 + Ø18 wide bottom washer + DIN 985 locknut through-bolts (100% rock-solid on 25mm particle/plywood!).
# =====================================================================

params = [
    ("p30", "30 mm"),
    ("h60", "60 mm"),
    ("caster_h", "73 mm"),             # GD-40S (M8x1.25): 71mm rolling + 2mm leveled pad lift (range 71..81mm)
    ("washer_t", "2 mm"),              # M8x24x2.0mm wide steel flat washer clamped flush against 3030 bottom face
    ("foot_h", "caster_h + washer_t"), # Parametrically linked = 75.0mm (Z=0..75)
    ("cap_t", "4 mm"),                 # 佛山欧贝睿 3030 端盖实测厚度 4.0mm (1995 + 4 = 1999.0mm nominal)
    ("bot_rail_z", "120 mm"),          # Bottom frame Z=120..150 -> PC shelf top 168mm, 70mm clear under B04!
    ("bay1_clear", "1006 mm"),         # V12.1: X=30..1036 -> stock 100x40cm shelf gets razor-crisp 3.0mm side gap!
    ("bay2_clear", "1406 mm"),         # V12.1: X=1066..2472 -> stock 140x40cm shelf gets razor-crisp 3.0mm side gap! total_x=2502mm!
    ("desk_depth", "700 mm"),
    ("upper_depth", "405 mm"),         # V12.2: A14/A15=345mm -> 400mm stock shelves sit 100% FLUSH with front rails (Y=-405..-5)!
    ("desk_h", "775 mm"),              # Frame top=750mm + 25mm standard desktop = EXACT 775.0mm (ZERO shims needed!)
    ("wood_t", "25 mm"),               # Standard 2.5cm (25mm) desktop board!
    ("shelf_t", "18 mm"),              # Standard 1.8cm (18mm) shelf board!
    ("rack_h", "1999 mm"),             # Rear posts=1920mm, Upper posts=1220mm (ALL 31 vertical hole Z-heights UNCHANGED!)
    ("inst_z", "1260 mm"),
    ("upper1_z", "1595 mm"),
    ("top_z", "1965 mm"),              # Top shelf Z=1965..1983mm
    ("pc_bay_w", "240 mm"),            # V12.3: A17=470, A18=270, A19=240 -> 50x30cm stock PC shelf sits 100% FLUSH on left/right/front + 2mm rear gap!
]
for name, expr in params:
    add("parameters.add", {"name": name, "expression": expr})

alu30_bodies = []
alu60_bodies = []
gusset60_bodies = []
gusset30_bodies = []
notab_bracket_bodies = []
brace45_bodies = []
stopblock_bodies = []
m8_bolt_bodies = []
m6_bolt_bodies = []
tnut_bodies = []
wood_screw_bodies = []
wood_pilot_holes = []
through_bolt_bodies = []
through_bolt_holes = []
shim_bodies = []
shelf_bracket_bodies = []
shelf_pilot_holes = []
valance_bodies = []
caster_washer_bodies = []
caster_body_bodies = []
caster_wheel_bodies = []
caster_gear_bodies = []
caster_stem_bodies = []
endcap_bodies = []
skadis_rail_bodies = []
skadis_bolt_bodies = []
tray_bodies = []
grommet_bodies = []
powerstrip_bodies = []
led_bodies = []
arm_bodies = []
wood_bodies = []
shelf_wood_bodies = []
equip_bodies = []
screen_bodies = []
pegboard_bodies = []
chair_bodies = []
human_bodies = []

x0 = "0"
x1 = "p30 + bay1_clear"           # 1000
x2 = "2*p30 + bay1_clear + bay2_clear"  # 2450
total_x = "3*p30 + bay1_clear + bay2_clear" # 2480
mid_x = "p30 + bay1_clear + p30/2"      # 1015
pc_x = f"{x2} - pc_bay_w - p30"         # 2140
r2_mid_x = "2*p30 + bay1_clear + bay2_clear/2 - p30/2" # 1725
frame_top = "desk_h - 25 mm"            # 750.0mm datum (keeps ALL 45 aluminum bars & 31 holes 100% UNCHANGED!)
wood_top = "desk_h - 25 mm + wood_t"    # 774.0mm real top surface of 24mm Russian Birch marine plywood!

def _vshift(origin_xyz, a1, v1, a2, v2, a3, v3):
    out = []
    for i in range(3):
        d = a1 * v1[i] + a2 * v2[i] + a3 * v3[i]
        out.append(f"({origin_xyz[i]}) + ({d:.2f} mm)" if abs(d) > 1e-6 else origin_xyz[i])
    return out

def _cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]

# =====================================================================
# AUTHENTIC EURO-3030 & EURO-3060 UNDERCUT T-SLOT PROFILES (Real Ø6.8mm bore!)
# =====================================================================
def _euro30_pts():
    # Exact 佛山欧贝睿 欧标3030JQ-1.8 cross-section (real slot mouth 8.3mm: 10.85..19.15, inner cavity 14.0x5.8mm behind 2.0mm lip, Ø6.8mm bore!)
    return [
        ["0","0"], ["10.85 mm","0"], ["10.85 mm","2.0 mm"], ["8.0 mm","2.0 mm"], ["8.0 mm","7.8 mm"],
        ["22.0 mm","7.8 mm"], ["22.0 mm","2.0 mm"], ["19.15 mm","2.0 mm"], ["19.15 mm","0"], ["30 mm","0"],
        ["30 mm","10.85 mm"], ["28.0 mm","10.85 mm"], ["28.0 mm","8.0 mm"], ["22.2 mm","8.0 mm"], ["22.2 mm","22.0 mm"],
        ["28.0 mm","22.0 mm"], ["28.0 mm","19.15 mm"], ["30 mm","19.15 mm"], ["30 mm","30 mm"],
        ["19.15 mm","30 mm"], ["19.15 mm","28.0 mm"], ["22.0 mm","28.0 mm"], ["22.0 mm","22.2 mm"], ["8.0 mm","22.2 mm"],
        ["8.0 mm","28.0 mm"], ["10.85 mm","28.0 mm"], ["10.85 mm","30 mm"], ["0","30 mm"],
        ["0","19.15 mm"], ["2.0 mm","19.15 mm"], ["2.0 mm","22.0 mm"], ["7.8 mm","22.0 mm"], ["7.8 mm","8.0 mm"],
        ["2.0 mm","8.0 mm"], ["2.0 mm","10.85 mm"], ["0","10.85 mm"]
    ]

_sk_idx = 0
def add_tslot_3030(name, corner_xyz, length_expr, axis):
    global _sk_idx
    _sk_idx += 1
    sk = f"型材30_{_sk_idx}"
    if axis == "Z":
        plane = {"origin": corner_xyz, "x_dir": [1,0,0], "y_dir": [0,1,0]}
    elif axis == "X":
        plane = {"origin": corner_xyz, "x_dir": [0,1,0], "y_dir": [0,0,1]}
    elif axis == "Y":
        plane = {"origin": corner_xyz, "x_dir": [0,0,1], "y_dir": [1,0,0]}
    add("sketch.create", {"plane": plane, "name": sk})
    add("sketch.line", {"points": _euro30_pts(), "closed": True})
    add("sketch.circle.center", {"center": ["15 mm", "15 mm"], "radius": "3.4 mm"})
    add("sketch.finish", {})
    add("solid.extrude", {"sketch": sk, "distance": length_expr, "operation": "new", "body_name": name})
    alu30_bodies.append(name)

def add_tslot_3060_x(name, corner_xyz, length_expr):
    global _sk_idx
    _sk_idx += 1
    sk = f"型材60_{_sk_idx}"
    # Exact 佛山欧贝睿 欧标3060L (2.2mm wall, real slot mouth 8.4mm: 10.8..19.2, Ø6.8mm center bores!)
    pts = [
        ["0","0"], ["10.8 mm","0"], ["10.8 mm","2.0 mm"], ["8.0 mm","2.0 mm"], ["8.0 mm","7.8 mm"],
        ["22.0 mm","7.8 mm"], ["22.0 mm","2.0 mm"], ["19.2 mm","2.0 mm"], ["19.2 mm","0"], ["30 mm","0"],
        ["30 mm","10.8 mm"], ["28.0 mm","10.8 mm"], ["28.0 mm","8.0 mm"], ["22.2 mm","8.0 mm"], ["22.2 mm","22.0 mm"],
        ["28.0 mm","22.0 mm"], ["28.0 mm","19.2 mm"], ["30 mm","19.2 mm"],
        ["30 mm","40.8 mm"], ["28.0 mm","40.8 mm"], ["28.0 mm","38.0 mm"], ["22.2 mm","38.0 mm"], ["22.2 mm","52.0 mm"],
        ["28.0 mm","52.0 mm"], ["28.0 mm","49.2 mm"], ["30 mm","49.2 mm"], ["30 mm","60 mm"],
        ["19.2 mm","60 mm"], ["19.2 mm","58.0 mm"], ["22.0 mm","58.0 mm"], ["22.0 mm","52.2 mm"], ["8.0 mm","52.2 mm"],
        ["8.0 mm","58.0 mm"], ["10.8 mm","58.0 mm"], ["10.8 mm","60 mm"], ["0","60 mm"],
        ["0","49.2 mm"], ["2.0 mm","49.2 mm"], ["2.0 mm","52.0 mm"], ["7.8 mm","52.0 mm"], ["7.8 mm","38.0 mm"],
        ["2.0 mm","38.0 mm"], ["2.0 mm","40.8 mm"], ["0","40.8 mm"],
        ["0","19.2 mm"], ["2.0 mm","19.2 mm"], ["2.0 mm","22.0 mm"], ["7.8 mm","22.0 mm"], ["7.8 mm","8.0 mm"],
        ["2.0 mm","8.0 mm"], ["2.0 mm","10.8 mm"], ["0","10.8 mm"]
    ]
    add("sketch.create", {"plane": {"origin": corner_xyz, "x_dir": [0,1,0], "y_dir": [0,0,1]}, "name": sk})
    add("sketch.line", {"points": pts, "closed": True})
    add("sketch.circle.center", {"center": ["15 mm", "15 mm"], "radius": "3.4 mm"})
    add("sketch.circle.center", {"center": ["15 mm", "45 mm"], "radius": "3.4 mm"})
    add("sketch.finish", {})
    add("solid.extrude", {"sketch": sk, "distance": length_expr, "operation": "new", "body_name": name})
    alu60_bodies.append(name)

# =====================================================================
# REALISTIC FASTENERS — EXACT ACTUAL PURCHASED LENGTHS (NO HIDDEN BOTTOM-OUT!)
# =====================================================================
_bt_idx = 0
def add_m6_gusset_bolt_and_tnut(origin, bolt_dir, slot_axis, has_tnut=True, is_wood_screw=False, is_through_bolt=False, wall_t=5.0, bolt_len=12.0):
    global _bt_idx
    _bt_idx += 1
    def sh(d):
        return [f"({origin[i]}) + ({d * bolt_dir[i]} mm)" if bolt_dir[i] != 0 else origin[i] for i in range(3)]
    if is_through_bolt:
        # V11 SINGLE-SIDED CNC ZERO-FLIP: M6x40 stainless bolt DOWN through 3mm bracket + 24mm birch desktop
        # + Ø18x1.5mm wide bottom washer + DIN 985 M6 nylon locknut (bolt_dir = [0,0,-1])!
        tname = f"M6x40贯通对锁螺栓含大平垫防松螺母_{_bt_idx}"
        # Top ISO 7380 head + M6x12x1.5 washer above 3mm steel bracket
        add("solid.cylinder", {"base": sh(-(wall_t + 5.1)), "axis": bolt_dir, "diameter": "10.5 mm", "height": "3.3 mm", "operation": "new", "body_name": tname})
        add("solid.cylinder", {"base": sh(-(wall_t + 1.8)), "axis": bolt_dir, "diameter": "12.0 mm", "height": "1.5 mm", "operation": "join", "targets": [tname]})
        # M6x40 shank (38.5mm below top washer -> goes through 3mm steel + 24mm birch + 1.5mm bottom washer + 6mm locknut + 4mm spare!)
        add("solid.cylinder", {"base": sh(-(wall_t + 0.3)), "axis": bolt_dir, "diameter": "5.6 mm", "height": "38.5 mm", "operation": "join", "targets": [tname]})
        # Wide Ø18x1.5mm bottom washer + DIN 985 M6 locknut underneath 25mm desktop (at d=25.1..32.6mm!)
        add("solid.cylinder", {"base": sh(25.1), "axis": bolt_dir, "diameter": "18.0 mm", "height": "1.5 mm", "operation": "join", "targets": [tname]})
        add("solid.cylinder", {"base": sh(26.6), "axis": bolt_dir, "diameter": "11.5 mm", "height": "6.0 mm", "operation": "join", "targets": [tname]})
        through_bolt_bodies.append(tname)
        through_bolt_holes.append((sh(-1.0), bolt_dir))
        return
    if is_wood_screw:
        # Exact 固万基 M5x20 pan-head wood screw (head Ø8.0x2.5mm, shank 20mm -> 15.5mm into 24mm birch!) + M5x10x1mm flat washer!
        wname = f"M5x20盘头木牙螺丝_{_bt_idx}"
        add("solid.cylinder", {"base": sh(-(wall_t + 3.8)), "axis": bolt_dir, "diameter": "10.0 mm", "height": "1.0 mm", "operation": "new", "body_name": wname})
        add("solid.cylinder", {"base": sh(-(wall_t + 2.8)), "axis": bolt_dir, "diameter": "8.0 mm", "height": "2.5 mm", "operation": "join", "targets": [wname]})
        add("solid.cylinder", {"base": sh(-(wall_t + 0.3)), "axis": bolt_dir, "diameter": "4.6 mm", "height": "19.5 mm", "operation": "join", "targets": [wname]})
        wood_screw_bodies.append(wname)
        wood_pilot_holes.append((sh(-0.5), bolt_dir))
        return

    # Real ISO 7380 M6 button-head bolt (head Ø10.5x3.3mm, SW4) + REAL M6x12x1.5mm black flat washer (spans 8.5mm gusset slots!)
    bname = f"M6x{int(bolt_len)}半圆头螺栓含平垫_{_bt_idx}"
    washer_t = 1.5
    add("solid.cylinder", {"base": sh(-(wall_t + washer_t + 3.6)), "axis": bolt_dir, "diameter": "10.5 mm", "height": "3.3 mm", "operation": "new", "body_name": bname})
    add("solid.cylinder", {"base": sh(-(wall_t + washer_t + 0.3)), "axis": bolt_dir, "diameter": "12.0 mm", "height": f"{washer_t:.1f} mm", "operation": "join", "targets": [bname]})
    add("solid.cylinder", {"base": sh(-(wall_t + 0.3)), "axis": bolt_dir, "diameter": "5.6 mm", "height": f"{bolt_len - washer_t - 0.1:.1f} mm", "operation": "join", "targets": [bname]})
    m6_bolt_bodies.append(bname)

    if has_tnut:
        tname = f"30M6弹性螺母_{_bt_idx}"
        w_vec = _cross(bolt_dir, slot_axis)
        sk = f"螺母_{_bt_idx}"
        o_nut = _vshift(origin, 2.4, bolt_dir, -6.5, slot_axis, -6.3, w_vec)
        add("sketch.create", {"plane": {"origin": o_nut, "x_dir": slot_axis, "y_dir": w_vec}, "name": sk})
        add("sketch.line", {"points": [["0","0"], ["13 mm","0"], ["13 mm","12.6 mm"], ["0","12.6 mm"]], "closed": True})
        add("sketch.circle.center", {"center": ["6.5 mm", "6.3 mm"], "radius": "3.1 mm"})
        add("sketch.finish", {})
        add("solid.extrude", {"sketch": sk, "distance": "4.8 mm", "operation": "new", "body_name": tname})
        tnut_bodies.append(tname)

_gs_idx = 0
def add_real_gusset(name, origin_xyz, d1_vec, d2_vec, is_60=False, is_notab=False, leg1_is_wood=False, leg2_is_wood=False, leg1_is_through=False, leg2_is_through=False, leg1_slot_axis=None, leg2_slot_axis=None):
    """EXACT VERIFIED 佛山欧贝睿 GUSSETS + 固万基 M6x12x1.5mm FLAT WASHERS (spans 8.5mm slots with zero dig-in!):
      - is_60=True:  欧标3060黑色角码 (58x58x30mm, 5.5mm flange + 1.5mm washer = 7.0mm -> M6x14 -> 7.0mm into 7.8mm slot!)
      - is_notab=True: 30x30x20x3mm 无凸台黑钢锁板角码 (3.0mm flange + 1.5mm washer = 4.5mm -> M6x10 -> 5.5mm into slot!)
      - default:     欧标3030黑色角码 (37x37x30mm, 4.0mm flange + 1.5mm washer = 5.5mm -> M6x12 -> 6.5mm into 7.8mm slot!)"""
    global _gs_idx
    _gs_idx += 1
    sk = f"角码_{_gs_idx}"
    n_vec = _cross(d1_vec, d2_vec)
    if is_notab:
        L, W, wt, blen, h_dia = 30, 20, 3.0, 12.0, 6.8   # V10 FIX: 3mm steel + 1.5mm washer + M6x12 -> 7.5mm into 7.8mm slot (5.1mm thread engagement!)
        o0 = _vshift(origin_xyz, 0, d1_vec, 0, d2_vec, 2.0, n_vec)
    elif is_60:
        L, W, wt, blen, h_dia = 58, 30, 5.5, 14.0, 8.5   # Real Oubeirui 58x58x30 Ø8.5mm hole
        o0 = _vshift(origin_xyz, 0, d1_vec, 0, d2_vec, -3.0, n_vec)
    else:
        L, W, wt, blen, h_dia = 37, 30, 4.0, 12.0, 8.5   # Real Oubeirui 37x37x30 8.5mm slot
        o0 = _vshift(origin_xyz, 0, d1_vec, 0, d2_vec, -3.0, n_vec)

    add("sketch.create", {"plane": {"origin": o0, "x_dir": d1_vec, "y_dir": d2_vec}, "name": sk})
    add("sketch.line", {
        "points": [["0","0"], [f"{L} mm","0"], [f"{L} mm",f"{wt} mm"], [f"{wt} mm",f"{wt} mm"], [f"{wt} mm",f"{L} mm"], ["0",f"{L} mm"]],
        "closed": True
    })
    add("sketch.finish", {})
    add("solid.extrude", {"sketch": sk, "distance": f"{W} mm", "operation": "new", "body_name": name})
    if not is_notab:
        for w_off in [0, W - 3.0]:
            sk_r = f"角码筋_{_gs_idx}_{int(w_off)}"
            o_r = _vshift(o0, 0, d1_vec, 0, d2_vec, w_off, n_vec)
            add("sketch.create", {"plane": {"origin": o_r, "x_dir": d1_vec, "y_dir": d2_vec}, "name": sk_r})
            add("sketch.line", {"points": [[f"{wt} mm",f"{wt} mm"], [f"{L} mm",f"{wt} mm"], [f"{wt} mm",f"{L} mm"]], "closed": True})
            add("sketch.finish", {})
            add("solid.extrude", {"sketch": sk_r, "distance": "3.0 mm", "operation": "join", "targets": [name]})

    offs = [20, 44] if is_60 else ([15] if is_notab else [20])
    neg_d2 = [-d2_vec[0], -d2_vec[1], -d2_vec[2]]
    neg_d1 = [-d1_vec[0], -d1_vec[1], -d1_vec[2]]
    for off in offs:
        p1 = _vshift(o0, off, d1_vec, 0, d2_vec, W/2.0, n_vec)
        add("solid.cylinder", {"base": _vshift(o0, off, d1_vec, -1, d2_vec, W/2.0, n_vec), "axis": d2_vec, "diameter": f"{h_dia} mm", "height": f"{wt+2} mm", "operation": "cut", "targets": [name]})
        add_m6_gusset_bolt_and_tnut(p1, neg_d2, leg1_slot_axis or d1_vec, has_tnut=(not leg1_is_wood and not leg1_is_through), is_wood_screw=leg1_is_wood, is_through_bolt=leg1_is_through, wall_t=wt, bolt_len=blen)
        p2 = _vshift(o0, 0, d1_vec, off, d2_vec, W/2.0, n_vec)
        add("solid.cylinder", {"base": _vshift(o0, -1, d1_vec, off, d2_vec, W/2.0, n_vec), "axis": d1_vec, "diameter": f"{h_dia} mm", "height": f"{wt+2} mm", "operation": "cut", "targets": [name]})
        add_m6_gusset_bolt_and_tnut(p2, neg_d1, leg2_slot_axis or d2_vec, has_tnut=(not leg2_is_wood and not leg2_is_through), is_wood_screw=leg2_is_wood, is_through_bolt=leg2_is_through, wall_t=wt, bolt_len=blen)

    if is_notab: notab_bracket_bodies.append(name)
    elif is_60: gusset60_bodies.append(name)
    else: gusset30_bodies.append(name)

_shb_idx = 0
def add_shelf_small_bracket(name, origin_xyz, d_wood, slot_axis, target_shelf):
    """24x 20x20x16x2mm Black Small Anti-Slip Shelf Brackets:
      - Aluminum leg (20mm down along -Z): M6x10 + M6x12x1.5 washer + 30-M6 T-nut at Z_shelf - 15mm!
      - Wood leg (20mm along d_wood): M4x14 pan-head wood screw at 12mm inward + Ø4.2x12mm pilot hole!"""
    global _shb_idx
    _shb_idx += 1
    sk = f"层板小角片_{_shb_idx}"
    d_alu = [0, 0, -1]
    n_vec = _cross(d_wood, d_alu)
    o0 = _vshift(origin_xyz, 0, d_wood, 0, d_alu, -8.0, n_vec)
    L, W, wt = 20.0, 16.0, 2.0
    add("sketch.create", {"plane": {"origin": o0, "x_dir": d_wood, "y_dir": d_alu}, "name": sk})
    add("sketch.line", {
        "points": [["0","0"], [f"{L} mm","0"], [f"{L} mm",f"{wt} mm"], [f"{wt} mm",f"{wt} mm"], [f"{wt} mm",f"{L} mm"], ["0",f"{L} mm"]],
        "closed": True
    })
    add("sketch.finish", {})
    add("solid.extrude", {"sketch": sk, "distance": f"{W} mm", "operation": "new", "body_name": name})
    # Aluminum-side M6x10 + M6x12x1.5 washer + 30-M6 T-nut at 15mm below shelf underside
    p_alu = _vshift(o0, 0, d_wood, 15.0, d_alu, W/2.0, n_vec)
    add("solid.cylinder", {"base": _vshift(o0, -1, d_wood, 15.0, d_alu, W/2.0, n_vec), "axis": d_wood, "diameter": "6.6 mm", "height": f"{wt+2} mm", "operation": "cut", "targets": [name]})
    neg_wood = [-d_wood[0], -d_wood[1], -d_wood[2]]
    add_m6_gusset_bolt_and_tnut(p_alu, neg_wood, slot_axis, has_tnut=True, wall_t=wt, bolt_len=10.0)
    # Wood-side M4x14 pan-head wood screw at 12mm along d_wood pointing +Z into 18mm shelf!
    p_wd = _vshift(o0, 12.0, d_wood, 0, d_alu, W/2.0, n_vec)
    add("solid.cylinder", {"base": _vshift(o0, 12.0, d_wood, -1, d_alu, W/2.0, n_vec), "axis": d_alu, "diameter": "4.6 mm", "height": f"{wt+2} mm", "operation": "cut", "targets": [name]})
    w4 = f"M4x14层板木螺丝_{_shb_idx}"
    add("solid.cylinder", {"base": _vshift(p_wd, 0, d_wood, wt + 2.5, d_alu, 0, n_vec), "axis": [0,0,1], "diameter": "7.0 mm", "height": "2.2 mm", "operation": "new", "body_name": w4})
    add("solid.cylinder", {"base": _vshift(p_wd, 0, d_wood, wt + 0.3, d_alu, 0, n_vec), "axis": [0,0,1], "diameter": "3.8 mm", "height": "13.5 mm", "operation": "join", "targets": [w4]})
    wood_screw_bodies.append(w4)
    shelf_pilot_holes.append((_vshift(p_wd, 0, d_wood, 0.5, d_alu, 0, n_vec), target_shelf))
    shelf_bracket_bodies.append(name)

_sb_idx = 0
def add_shear_stop_gusset(name, origin_xyz, d_out, d_down):
    """4x VERIFIED 佛山欧贝睿 37x37x30 Black 3030 Gussets bolted directly beneath the 4 middle-column B03 heavy gussets!
    (Zero extra unverified SKU — uses exact same ¥0.95 gusset + M6x12 + M6 washer!)"""
    global _sb_idx
    _sb_idx += 1
    sk = f"止滑角码_{_sb_idx}"
    n_vec = _cross(d_out, d_down)
    o0 = _vshift(origin_xyz, 0, d_out, 0, d_down, -3.0, n_vec)
    L, W, wt = 37, 30, 4.0
    add("sketch.create", {"plane": {"origin": o0, "x_dir": d_out, "y_dir": d_down}, "name": sk})
    add("sketch.line", {"points": [["0","0"], [f"{L} mm","0"], [f"{L} mm",f"{wt} mm"], [f"{wt} mm",f"{wt} mm"], [f"{wt} mm",f"{L} mm"], ["0",f"{L} mm"]], "closed": True})
    add("sketch.finish", {})
    add("solid.extrude", {"sketch": sk, "distance": f"{W} mm", "operation": "new", "body_name": name})
    for w_off in [0, W - 3.0]:
        sk_r = f"止滑筋_{_sb_idx}_{int(w_off)}"
        o_r = _vshift(o0, 0, d_out, 0, d_down, w_off, n_vec)
        add("sketch.create", {"plane": {"origin": o_r, "x_dir": d_out, "y_dir": d_down}, "name": sk_r})
        add("sketch.line", {"points": [[f"{wt} mm",f"{wt} mm"], [f"{L} mm",f"{wt} mm"], [f"{wt} mm",f"{L} mm"]], "closed": True})
        add("sketch.finish", {})
        add("solid.extrude", {"sketch": sk_r, "distance": "3.0 mm", "operation": "join", "targets": [name]})
    # Bolt down-leg to middle column with M6x12 + 1.5mm washer + 30-M6 T-nut!
    p_bolt = _vshift(o0, 0, d_out, 20.0, d_down, W/2.0, n_vec)
    add("solid.cylinder", {"base": _vshift(o0, -1, d_out, 20.0, d_down, W/2.0, n_vec), "axis": d_out, "diameter": "8.5 mm", "height": f"{wt+2} mm", "operation": "cut", "targets": [name]})
    neg_out = [-d_out[0], -d_out[1], -d_out[2]]
    add_m6_gusset_bolt_and_tnut(p_bolt, neg_out, d_down, has_tnut=True, wall_t=wt, bolt_len=12.0)
    stopblock_bodies.append(name)

_br_idx = 0
def add_rear_45_brace(name, origin_xyz, d1_vec, d2_vec):
    """EXACT VERIFIED GUANGDONG STOCK 45° BRACE (东莞智森 30型-45度黑色角铝: 59x59x22mm, 6.0mm thick -> M6x12!)"""
    global _br_idx
    _br_idx += 1
    sk = f"斜撑_{_br_idx}"
    n_vec = _cross(d1_vec, d2_vec)
    o0 = _vshift(origin_xyz, 0, d1_vec, 0, d2_vec, 1.0, n_vec) # center 22mm width on 30mm tube (4..26mm)!
    L, wt, W = 59, 6.0, 22
    add("sketch.create", {"plane": {"origin": o0, "x_dir": d1_vec, "y_dir": d2_vec}, "name": sk})
    add("sketch.line", {
        "points": [["32 mm","0"], [f"{L} mm","0"], [f"{L} mm",f"{wt} mm"], ["38 mm",f"{wt} mm"], [f"{wt} mm","38 mm"], [f"{wt} mm",f"{L} mm"], ["0",f"{L} mm"], ["0","32 mm"]],
        "closed": True
    })
    add("sketch.finish", {})
    add("solid.extrude", {"sketch": sk, "distance": f"{W} mm", "operation": "new", "body_name": name})
    neg_d2 = [-d2_vec[0], -d2_vec[1], -d2_vec[2]]
    neg_d1 = [-d1_vec[0], -d1_vec[1], -d1_vec[2]]
    # 1x ISO 7380 M6x12 + 30-M6 T-nut on each 6.0mm landing tab (at 48mm along leg1 & leg2 -> 6.0mm into slot!)
    p1 = _vshift(o0, 48, d1_vec, 0, d2_vec, W/2.0, n_vec)
    add("solid.cylinder", {"base": _vshift(o0, 48, d1_vec, -1, d2_vec, W/2.0, n_vec), "axis": d2_vec, "diameter": "6.5 mm", "height": "10 mm", "operation": "cut", "targets": [name]})
    add_m6_gusset_bolt_and_tnut(p1, neg_d2, d1_vec, has_tnut=True, wall_t=6.0, bolt_len=12.0)
    p2 = _vshift(o0, 0, d1_vec, 48, d2_vec, W/2.0, n_vec)
    add("solid.cylinder", {"base": _vshift(o0, -1, d1_vec, 48, d2_vec, W/2.0, n_vec), "axis": d1_vec, "diameter": "6.5 mm", "height": "10 mm", "operation": "cut", "targets": [name]})
    add_m6_gusset_bolt_and_tnut(p2, neg_d1, d2_vec, has_tnut=True, wall_t=6.0, bolt_len=12.0)
    brace45_bodies.append(name)

_m8_idx = 0
def add_real_endtap_m8_joint(post_name, beam_name, mating_center_xyz, bolt_dir):
    """REAL DIN 7984 Low-Head M8x25 (MAX Ø13.0mm, h=5.0mm, SW5 hex!) + FULL THROUGH Ø8.0mm access tunnel!"""
    global _m8_idx
    _m8_idx += 1
    bname = f"DIN7984矮头M8x25_{_m8_idx}"
    def sh(d):
        return [f"({mating_center_xyz[i]}) + ({d * bolt_dir[i]} mm)" if bolt_dir[i] != 0 else mating_center_xyz[i] for i in range(3)]
    add("solid.cylinder", {"base": sh(-32.0), "axis": bolt_dir, "diameter": "8.0 mm", "height": "24.8 mm", "operation": "cut", "targets": [post_name]})
    # Max DIN 7984 head diameter Ø13.0mm x h=5.0mm -> verified against 15.0x6.2mm slot cavity!
    add("solid.cylinder", {"base": sh(-7.4), "axis": bolt_dir, "diameter": "13.0 mm", "height": "5.0 mm", "operation": "new", "body_name": bname})
    add("solid.cylinder", {"base": sh(-2.4), "axis": bolt_dir, "diameter": "6.4 mm", "height": "22.0 mm", "operation": "join", "targets": [bname]})
    m8_bolt_bodies.append(bname)

# =====================================================================
# ZERO-CNC DIRECT-THREADED 6x GD-40S (M8x25 STEM) LEVELING CASTERS
#   - Screwed DIRECTLY into 3030 vertical leg bottom M8 tap (tap depth >= 28mm!)
#   - 1x M8x24x2.0mm wide black steel flat washer clamped DEAD FLUSH between GD-40S hex collar
#     and 3030 end face -> ZERO exposed bending neck, 23mm full M8 engagement (~18 threads)!
#   - 0.0mm eccentricity, ZERO custom CNC plates, 100% drop-in compatible with M8 leveling feet!
# =====================================================================
def add_gd40s_direct_caster(tag, cx, cy):
    # M8x24x2.0mm wide steel flat washer (Z=73.0..75.0mm, Ø8.4mm center bore!) clamped flush against 3030 bottom face
    wsh = f"M8加宽平垫(24x2)-{tag}"
    add("solid.cylinder", {"base": [cx, cy, "caster_h + 0.1 mm"], "axis": [0,0,1], "diameter": "24 mm", "height": "washer_t - 0.2 mm", "operation": "new", "body_name": wsh})
    add("solid.cylinder", {"base": [cx, cy, "caster_h - 1 mm"], "axis": [0,0,1], "diameter": "8.4 mm", "height": "washer_t + 2 mm", "operation": "cut", "targets": [wsh]})
    caster_washer_bodies.append(wsh)

    # M8x25 steel threaded stem (Z=73..98mm -> 23mm inside Ø6.8mm core bore, modeled Ø6.4mm for zero thread false-hit)
    st = f"GD40S_M8x25丝杆-{tag}"
    add("solid.cylinder", {"base": [cx, cy, "caster_h"], "axis": [0,0,1], "diameter": "6.4 mm", "height": "25 mm", "operation": "new", "body_name": st})
    caster_stem_bodies.append(st)

    # HIGH-FIDELITY GD-40S (71+10mm height, modeled at 73mm leveled: Ø30x8mm NBR pad Z=0..8,
    # Ø16 stem Z=8..48, Ø44 die-cast body Z=56..68, Ø32x5mm top hex flange Z=68..73, Ø42x20mm wheel!)
    cname = f"GD40S福马轮主体-{tag}"
    add("solid.cylinder", {"base": [cx, cy, "68 mm"], "axis": [0,0,1], "diameter": "32 mm", "height": "5 mm", "operation": "new", "body_name": cname})
    add("solid.cylinder", {"base": [cx, cy, "56 mm"], "axis": [0,0,1], "diameter": "44 mm", "height": "12 mm", "operation": "join", "targets": [cname]})
    for sx in (-16.5, 11.5):
        add("solid.box", {"corner": [f"({cx}) + ({sx} mm)", f"({cy}) + 16 mm", "18 mm"], "length": "5 mm", "width": "24 mm", "height": "42 mm", "operation": "join", "targets": [cname]})
    add("solid.box", {"corner": [f"({cx}) - 16.5 mm", f"({cy}) + 14 mm", "48 mm"], "length": "33 mm", "width": "26 mm", "height": "12 mm", "operation": "join", "targets": [cname]})
    add("solid.cylinder", {"base": [cx, cy, "0"], "axis": [0,0,1], "diameter": "30 mm", "height": "8 mm", "operation": "join", "targets": [cname]})
    add("solid.cylinder", {"base": [cx, cy, "8 mm"], "axis": [0,0,1], "diameter": "16 mm", "height": "40 mm", "operation": "join", "targets": [cname]})
    caster_body_bodies.append(cname)

    gname = f"GD40S红色调节轮-{tag}"
    add("solid.cylinder", {"base": [cx, cy, "48 mm"], "axis": [0,0,1], "diameter": "44 mm", "height": "7.5 mm", "operation": "new", "body_name": gname})
    add("solid.box", {"corner": [f"({cx}) - 18 mm", f"({cy}) + 12 mm", "47 mm"], "length": "36 mm", "width": "22 mm", "height": "10 mm", "operation": "cut", "targets": [gname]})
    caster_gear_bodies.append(gname)

    wname = f"GD40S黑色尼龙滚轮-{tag}"
    add("solid.cylinder", {"base": [f"({cx}) - 10.0 mm", f"({cy}) + 37 mm", "23 mm"], "axis": [1,0,0], "diameter": "42 mm", "height": "20 mm", "operation": "new", "body_name": wname})
    caster_wheel_bodies.append(wname)

# =====================================================================
# 1. ALL-BLACK 3030 + 3060 FRAME (6x ZERO-CNC GD-40S + ALL 31 HOLES!)
# =====================================================================

# 6x GD-40S (M8x25) Casters DIRECT-THREADED DEAD-CENTER under all 6 vertical 3030 legs!
for label, xe in [("左靠窗", x0), ("中立柱", x1), ("右靠底墙", x2)]:
    add_gd40s_direct_caster(f"后{label}", f"{xe} + p30/2", "-p30/2")
    add_gd40s_direct_caster(f"前{label}", f"{xe} + p30/2", "-desk_depth + p30/2")

# 3x Rear Uprights (1920mm + 4mm 欧贝睿端盖 = EXACT 1999mm!) + 3x Front Legs (675mm, Z=75..750)
for label, xe in [("左靠窗", x0), ("中立柱", x1), ("右靠底墙", x2)]:
    add_tslot_3030(f"黑3030后立柱-{label}", [xe, "-p30", "foot_h"], "rack_h - foot_h - cap_t", "Z")
    add("solid.box", {"corner": [xe, "-p30", "rack_h - cap_t"], "length": "p30", "width": "p30", "height": "cap_t", "operation": "new", "body_name": f"欧贝睿3030黑端盖-后{label}"})
    endcap_bodies.append(f"欧贝睿3030黑端盖-后{label}")
    add_tslot_3030(f"黑3030前桌腿-{label}", [xe, "-desk_depth", "foot_h"], f"({frame_top}) - foot_h", "Z")

# Front 3060 Desktop Main Beams (Z=690..750!)
add_tslot_3060_x("黑3060主前梁-R1焊区", ["p30", "-desk_depth", f"({frame_top}) - h60"], "bay1_clear")
add_tslot_3060_x("黑3060主前梁-R2电脑", ["2*p30 + bay1_clear", "-desk_depth", f"({frame_top}) - h60"], "bay2_clear")

# 3x Desktop Side Crossbars (Z=720..750) + 3x Bottom Side Rails at Z=120..150 (ALL 31 HOLES UNCHANGED!)
for label, xe in [("左靠窗", x0), ("中立柱", x1), ("右靠底墙", x2)]:
    add_tslot_3030(f"黑3030桌面侧梁-{label}", [xe, "-desk_depth + p30", f"({frame_top}) - p30"], "desk_depth - 2*p30", "Y")
    add_tslot_3030(f"黑3030底层侧拉梁-{label}", [xe, "-desk_depth + p30", "bot_rail_z"], "desk_depth - 2*p30", "Y")

# Rear Desktop Beams (Y=-205..-175; R2 B04 upgraded to 3060!) + Bottom Rear Rails at Z=120..150
add_tslot_3030("黑3030桌底后主梁-R1", ["p30", "-205 mm", f"({frame_top}) - p30"], "bay1_clear", "X")
add_tslot_3060_x("黑3060桌底后主梁-R2(升级3060防弯)", ["2*p30 + bay1_clear", "-205 mm", f"({frame_top}) - h60"], "bay2_clear")
add_tslot_3030("黑3030底层后拉梁-R1", ["p30", "-p30", "bot_rail_z"], "bay1_clear", "X")
add_tslot_3030("黑3030底层后拉梁-R2", ["2*p30 + bay1_clear", "-p30", "bot_rail_z"], "bay2_clear", "X")
add_tslot_3030("黑3030跨中防弯肋-R2", [r2_mid_x, "-desk_depth + p30", f"({frame_top}) - p30"], "desk_depth - p30 - 205 mm", "Y")

# 6-Leg Only PC Shelf Frame at Z=120..150mm (V12.3 FLUSH: A17=470, A18=270, A19=240 -> 50x30cm board flush left/right/front!) + 7th endcap!
add_tslot_3030("黑3030主机托架前横梁", [pc_x, "-530 mm", "bot_rail_z"], "pc_bay_w + p30", "X")
add("solid.box", {"corner": [f"({pc_x}) - cap_t", "-530 mm", "bot_rail_z"], "length": "cap_t", "width": "p30", "height": "p30", "operation": "new", "body_name": "欧贝睿3030黑端盖-主机前梁左端"})
endcap_bodies.append("欧贝睿3030黑端盖-主机前梁左端")
add_tslot_3030("黑3030主机托架后横梁", [f"({pc_x}) + p30", "-60 mm", "bot_rail_z"], "pc_bay_w", "X")
add_tslot_3030("黑3030主机托架内纵梁", [pc_x, "-500 mm", "bot_rail_z"], "470 mm", "Y")

# R1 & R2 Universal Expansion Rear Rails (A10-2 & A12-1, BOTH at Z=1015..1045 -> center Z=1030, H=955mm!)
# Kept for future 3D-printed pegboard mounts, power/tool holders, and general T-slot expansion!
add_tslot_3030("黑3030通用扩展后横梁-R1(A10-2)", ["p30", "-p30", "1015 mm"], "bay1_clear", "X")
add_tslot_3030("黑3030通用扩展后横梁-R2(A12-1)", ["2*p30 + bay1_clear", "-p30", "1015 mm"], "bay2_clear", "X")

# 3x Upper Front Posts (1220mm + 4mm 欧贝睿端盖 = EXACT 1999.0mm! ZERO shims needed on 25mm standard desktop!)
for label, xe in [("左靠窗", x0), ("中立柱", x1), ("右靠底墙", x2)]:
    add_tslot_3030(f"黑3030上层前立柱-{label}", [xe, "-upper_depth", "desk_h"], "rack_h - desk_h - cap_t", "Z")
    add("solid.box", {"corner": [xe, "-upper_depth", "rack_h - cap_t"], "length": "p30", "width": "p30", "height": "cap_t", "operation": "new", "body_name": f"欧贝睿3030黑端盖-上前{label}"})
    endcap_bodies.append(f"欧贝睿3030黑端盖-上前{label}")

upper_levels_r1 = [("仪器层", "inst_z"), ("上层1", "upper1_z"), ("顶层", "top_z")]
upper_levels_r2 = [("上层1", "upper1_z"), ("顶层", "top_z")]

for label, xe, lvls in [("左靠窗", x0, upper_levels_r1), ("中立柱", x1, upper_levels_r1), ("右靠底墙", x2, upper_levels_r2)]:
    for lname, ze in lvls:
        add_tslot_3030(f"黑3030上层侧梁-{label}-{lname}", [xe, "-upper_depth + p30", f"{ze} - p30"], "upper_depth - 2*p30", "Y")

for lname, ze in upper_levels_r1:
    add_tslot_3030(f"黑3030上层后梁-R1-{lname}", ["p30", "-p30", f"{ze} - p30"], "bay1_clear", "X")
    add_tslot_3030(f"黑3030上层前梁-R1-{lname}", ["p30", "-upper_depth", f"{ze} - p30"], "bay1_clear", "X")

for lname, ze in upper_levels_r2:
    add_tslot_3060_x(f"黑3060上层后梁-R2-{lname}", ["2*p30 + bay1_clear", "-p30", f"{ze} - h60"], "bay2_clear")
    add_tslot_3060_x(f"黑3060上层前梁-R2-{lname}", ["2*p30 + bay1_clear", "-upper_depth", f"{ze} - h60"], "bay2_clear")

# =====================================================================
# 2. ZERO-DEADLOCK, ZERO-BOTTOM-OUT, R6-HARDENED FASTENERS!
# =====================================================================

# 2A. Desktop Front 3060 Beams <-> 3 Front Legs
for z_off in ["15 mm", "45 mm"]:
    add_real_endtap_m8_joint("黑3030前桌腿-左靠窗", "黑3060主前梁-R1焊区", ["p30", "-desk_depth + p30/2", f"({frame_top}) - {z_off}"], [1,0,0])
    add_real_endtap_m8_joint("黑3030前桌腿-右靠底墙", "黑3060主前梁-R2电脑", [x2, "-desk_depth + p30/2", f"({frame_top}) - {z_off}"], [-1,0,0])

for bname, bx0, span in [("R1", "p30", "bay1_clear"), ("R2", "2*p30 + bay1_clear", "bay2_clear")]:
    add_real_gusset(f"3030加长角码-前左-{bname}", [bx0, "-desk_depth + 3 mm", f"({frame_top}) - h60"], [1,0,0], [0,0,-1], is_60=True)
    add_real_gusset(f"3030加长角码-前右-{bname}", [f"{bx0} + {span}", "-desk_depth + 27 mm", f"({frame_top}) - h60"], [-1,0,0], [0,0,-1], is_60=True)

# 2B. Side Crossbars — ALL 31 Ø8.0 HOLES UNCHANGED!
for label, xe in [("左靠窗", x0), ("中立柱", x1), ("右靠底墙", x2)]:
    add_real_gusset(f"3030加长角码-前侧-{label}", [f"{xe} + 3 mm", "-desk_depth + p30", f"({frame_top}) - p30"], [0,0,-1], [0,1,0], is_60=True)
    add_real_endtap_m8_joint(f"黑3030后立柱-{label}", f"黑3030桌面侧梁-{label}", [f"{xe} + p30/2", "-p30", f"({frame_top}) - p30/2"], [0,-1,0])
    add_real_gusset(f"3030角码-后侧-{label}", [f"{xe} + 3 mm", "-p30", f"({frame_top}) - p30"], [0,-1,0], [0,0,-1])

    add_real_endtap_m8_joint(f"黑3030前桌腿-{label}", f"黑3030底层侧拉梁-{label}", [f"{xe} + p30/2", "-desk_depth + p30", "bot_rail_z + p30/2"], [0,1,0])
    add_real_gusset(f"3030角码-底侧前-{label}", [f"{xe} + 3 mm", "-desk_depth + p30", "bot_rail_z + p30"], [0,1,0], [0,0,1])
    if label == "右靠底墙":
        # Flip right-rear bottom side gusset under Z=140 (Z=112..140 -> 10mm above Z=102 caster locknuts & flat Z=170 for PC shelf!)
        add_real_gusset(f"3030角码-底侧后-{label}", [f"{xe} + 3 mm", "-p30", "bot_rail_z"], [0,-1,0], [0,0,-1])
    else:
        add_real_gusset(f"3030角码-底侧后-{label}", [f"{xe} + 3 mm", "-p30", "bot_rail_z + p30"], [0,0,1], [0,-1,0])

# 2C. Bottom Rear M8 End-Taps (restored!) + Gussets + 4x 150x150 Rear 45° Anti-Sway Diagonal Braces!
add_real_endtap_m8_joint("黑3030后立柱-左靠窗", "黑3030底层后拉梁-R1", ["p30", "-p30/2", "bot_rail_z + p30/2"], [1,0,0])
add_real_endtap_m8_joint("黑3030后立柱-右靠底墙", "黑3030底层后拉梁-R2", [x2, "-p30/2", "bot_rail_z + p30/2"], [-1,0,0])
add_real_gusset("3030角码-底后中左", [x1, "-p30 + 3 mm", "bot_rail_z + p30"], [-1,0,0], [0,0,1])
add_real_gusset("3030角码-底后中右", [f"{x1} + p30", "-p30 + 27 mm", "bot_rail_z + p30"], [1,0,0], [0,0,1])

# [OPTION A FIX] 4x VERIFIED 佛山欧贝睿 58x58x30mm Heavy 3060 Black Gussets in all 4 rear 90° corners (replaces wrong 45° acute brackets!)
add_real_gusset("3060重型防晃角码-底后左", ["p30", "-p30 + 27 mm", "bot_rail_z + p30"], [1,0,0], [0,0,1], is_60=True)
add_real_gusset("3060重型防晃角码-底后右", [x2, "-p30 + 3 mm", "bot_rail_z + p30"], [-1,0,0], [0,0,1], is_60=True)
add_real_gusset("3060重型防晃角码-顶后左", ["p30", "-p30 + 3 mm", "top_z - p30"], [1,0,0], [0,0,-1], is_60=True)
add_real_gusset("3060重型防晃角码-顶后右", [x2, "-p30 + 27 mm", "top_z - h60"], [-1,0,0], [0,0,-1], is_60=True)

# Rear Desktop Beams (Y=-205..-175; R1 is 3030, R2 B04 is upgraded 3060!)
add_real_gusset("3030角码-R1后主左", ["p30", "-205 mm", f"({frame_top}) - p30 + 3 mm"], [0,-1,0], [1,0,0])
add_real_gusset("3030角码-R1后主右", [x1, "-205 mm", f"({frame_top}) - p30 + 3 mm"], [-1,0,0], [0,-1,0])
add_real_gusset("3030角码-R2后主左", [f"{x1} + p30", "-205 mm", f"({frame_top}) - p30 + 3 mm"], [0,-1,0], [1,0,0])
add_real_gusset("3030角码-R2后主右", [x2, "-205 mm", f"({frame_top}) - p30 + 3 mm"], [-1,0,0], [0,-1,0])
add_real_gusset("3030角码-R2后主左后", [f"{x1} + p30", "-175 mm", f"({frame_top}) - p30 + 27 mm"], [0,1,0], [1,0,0])
add_real_gusset("3030角码-R2后主右后", [x2, "-175 mm", f"({frame_top}) - p30 + 27 mm"], [-1,0,0], [0,1,0])

# R2 Mid-Span Rib (465mm, Y=-670..-205)
add_real_gusset("3030角码-跨中前", [f"{r2_mid_x} + p30", "-desk_depth + p30", f"({frame_top}) - p30 + 3 mm"], [1,0,0], [0,1,0])
add_real_gusset("3030角码-跨中后", [f"{r2_mid_x} + p30", "-205 mm", f"({frame_top}) - p30 + 27 mm"], [1,0,0], [0,-1,0])

# 6-Leg Only Double-Gusseted PC Shelf Frame at Z=120..150mm (V12.3 FLUSH: A18 at Y=-530..-500!)
add_real_gusset("3030角码-主机架前右内", [x2, "-500 mm", "bot_rail_z + 3 mm"], [0,1,0], [-1,0,0])
add_real_gusset("3030角码-主机架前右外", [x2, "-530 mm", "bot_rail_z + 27 mm"], [0,-1,0], [-1,0,0])
add_real_gusset("3030角码-主机架前左", [f"({pc_x}) + p30", "-500 mm", "bot_rail_z + 3 mm"], [1,0,0], [0,1,0])
add_real_gusset("3030角码-主机架后左内", [f"({pc_x}) + p30", "-60 mm", "bot_rail_z + 3 mm"], [0,-1,0], [1,0,0])
add_real_gusset("3030角码-主机架后左外", [pc_x, "-30 mm", "bot_rail_z + 27 mm"], [0,-1,0], [-1,0,0])
add_real_gusset("3030角码-主机架后右", [x2, "-60 mm", "bot_rail_z + 3 mm"], [-1,0,0], [0,-1,0])

# R1 & R2 Universal Expansion Rear Rails (Z=1015..1045 -> center Z=1030, H=955mm!)
add_real_endtap_m8_joint("黑3030后立柱-左靠窗", "黑3030通用扩展后横梁-R1(A10-2)", ["p30", "-p30/2", "1030 mm"], [1,0,0])
add_real_gusset("3030角码-扩展梁R1中下", [x1, "-p30 + 27 mm", "1015 mm"], [-1,0,0], [0,0,-1])
add_real_gusset("3030角码-扩展梁R1中上", [x1, "-p30 + 3 mm", "1045 mm"], [-1,0,0], [0,0,1])
add_real_endtap_m8_joint("黑3030后立柱-右靠底墙", "黑3030通用扩展后横梁-R2(A12-1)", [x2, "-p30/2", "1030 mm"], [-1,0,0])
add_real_gusset("3030角码-扩展梁R2中下", [f"{x1} + p30", "-p30 + 3 mm", "1015 mm"], [1,0,0], [0,0,-1])

# [V12.3 ZERO-EDGE-SPLIT] 10x Under-Desk No-Tab 3mm Steel Brackets (removed 2 edge-close brackets at X=1021; R1前右/后右 moved to X=900 -> 90mm from seam!)
for tag, bx in [("R1前左", "p30 + 200 mm"), ("R1前右", "900 mm"), ("R2前左", "2*p30 + bay1_clear + 220 mm"), ("R2前右", "2*p30 + bay1_clear + bay2_clear - 244 mm")]:
    add_real_gusset(f"无凸台锁板角码-{tag}", [bx, "-desk_depth + p30", frame_top], [0,0,-1], [0,1,0], is_notab=True, leg2_is_wood=True, leg1_slot_axis=[1,0,0])
for tag, bx in [("R1后左", "p30 + 200 mm"), ("R1后右", "900 mm"), ("R2后左", "2*p30 + bay1_clear + 220 mm"), ("R2后右", "2*p30 + bay1_clear + bay2_clear - 244 mm")]:
    add_real_gusset(f"无凸台锁板角码-{tag}", [bx, "-205 mm", frame_top], [0,-1,0], [0,0,-1], is_notab=True, leg1_is_wood=True, leg2_slot_axis=[1,0,0])
for tag, by in [("中缝前", "-520 mm"), ("中缝后", "-295 mm")]:
    add_real_gusset(f"无凸台拉平角码-R2{tag}", [f"{x1} + p30", by, frame_top], [0,0,-1], [1,0,0], is_notab=True, leg2_is_wood=True, leg1_slot_axis=[0,1,0])

# [V11 ZERO-FLIP] 4x Upper Front Post Base Brackets — ALL on INNER faces over open air -> Ø6.5mm THROUGH-HOLES + M6x40 locknut clamp!
# T1(45,-345), T2(985,-345) on W-D1; T3(1045,-345), T4(2435,-345) on W-D2! ZERO flipping needed at wood factory!
add_real_gusset("无凸台底座角码-左靠窗内侧(T1贯通对锁)", ["p30", "-upper_depth + 3 mm", wood_top], [0,0,1], [1,0,0], is_notab=True, leg2_is_through=True)
add_real_gusset("无凸台底座角码-中柱左R1(T2贯通对锁)", [x1, "-upper_depth + 3 mm", wood_top], [-1,0,0], [0,0,1], is_notab=True, leg1_is_through=True)
add_real_gusset("无凸台底座角码-中柱右R2(T3贯通对锁)", [f"{x1} + p30", "-upper_depth + 3 mm", wood_top], [0,0,1], [1,0,0], is_notab=True, leg2_is_through=True)
add_real_gusset("无凸台底座角码-右靠底墙内侧(T4贯通对锁)", [x2, "-upper_depth + 3 mm", wood_top], [-1,0,0], [0,0,1], is_notab=True, leg1_is_through=True)

# 2D. Upper Shelf Rack + [R6 FIX] 4x Anti-Slip Shear Stop Blocks under Middle-Column B03 Heavy Gussets!
for lname, ze in upper_levels_r1:
    add_real_endtap_m8_joint("黑3030上层前立柱-左靠窗", f"黑3030上层前梁-R1-{lname}", ["p30", "-upper_depth + p30/2", f"{ze} - 15 mm"], [1,0,0])
    add_real_endtap_m8_joint("黑3030后立柱-左靠窗", f"黑3030上层后梁-R1-{lname}", ["p30", "-p30/2", f"{ze} - 15 mm"], [1,0,0])
    add_real_gusset(f"3030角码-R1前中-{lname}", [x1, "-upper_depth + 27 mm", f"{ze} - p30"], [-1,0,0], [0,0,-1])
    add_real_gusset(f"3030角码-R1后中-{lname}", [x1, "-p30 + 27 mm", f"{ze} - p30"], [-1,0,0], [0,0,-1])

for lname, ze in upper_levels_r2:
    for z_off in ["15 mm", "45 mm"]:
        add_real_endtap_m8_joint("黑3030上层前立柱-右靠底墙", f"黑3060上层前梁-R2-{lname}", [x2, "-upper_depth + p30/2", f"{ze} - {z_off}"], [-1,0,0])
        add_real_endtap_m8_joint("黑3030后立柱-右靠底墙", f"黑3060上层后梁-R2-{lname}", [x2, "-p30/2", f"{ze} - {z_off}"], [-1,0,0])
    add_real_gusset(f"3030加长角码-R2前中-{lname}", [f"{x1} + p30", "-upper_depth + 3 mm", f"{ze} - h60"], [1,0,0], [0,0,-1], is_60=True)
    add_real_gusset(f"3030加长角码-R2后中-{lname}", [f"{x1} + p30", "-p30 + 3 mm", f"{ze} - h60"], [1,0,0], [0,0,-1], is_60=True)
    # Anti-slip shear stop gusset (verified 佛山欧贝睿 37x37x30) directly beneath each 58mm heavy gusset!
    add_shear_stop_gusset(f"3030止滑顶托角码-R2前中-{lname}", [f"{x1} + p30", "-upper_depth + 3 mm", f"{ze} - h60 - 58.5 mm"], [1,0,0], [0,0,-1])
    add_shear_stop_gusset(f"3030止滑顶托角码-R2后中-{lname}", [f"{x1} + p30", "-p30 + 3 mm", f"{ze} - h60 - 58.5 mm"], [1,0,0], [0,0,-1])

for label, xe, lvls in [("左靠窗", x0, upper_levels_r1), ("中立柱", x1, upper_levels_r1), ("右靠底墙", x2, upper_levels_r2)]:
    for lname, ze in lvls:
        add_real_gusset(f"3030角码-上侧前-{label}-{lname}", [f"{xe} + 3 mm", "-upper_depth + p30", f"{ze} - p30"], [0,0,-1], [0,1,0])
        if label == "中立柱":
            add_real_endtap_m8_joint(f"黑3030后立柱-{label}", f"黑3030上层侧梁-{label}-{lname}", [f"{xe} + p30/2", "-p30", f"{ze} - 15 mm"], [0,-1,0])
        else:
            add_real_gusset(f"3030角码-上侧后-{label}-{lname}", [f"{xe} + 3 mm", "-p30", f"{ze} - p30"], [0,-1,0], [0,0,-1])

# =====================================================================
# 3. WALNUT BOARDS, REAL SKADIS RAIL ADAPTERS, EQUIPMENT & ERGONOMICS
# =====================================================================
# 4-Sided FLUSH Stock 50x30x1.8cm PC Shelf (300x500x18 at X=2202..2502, Y=-532..-32, Z=150..168 -> 100% FLUSH left/right/front + 2mm rear clearance!)
add("solid.box", {"corner": [pc_x, "-532 mm", "bot_rail_z + p30"], "length": "300 mm", "width": "500 mm", "height": "shelf_t", "operation": "new", "body_name": "标准层板-离地主机托板(50x30x1.8cm)"})
shelf_wood_bodies.append("标准层板-离地主机托板(50x30x1.8cm)")

# Stock 25mm Standard 10cm Desktops (100x70x2.5cm + 150x70x2.5cm -> X=1..1001 & 1002..2502, FLUSH with 2502mm frame!)
# Seam at X=1001.5 sits cleanly over B01(3060) & A11(3030) + 2x stainless flat mending plates; A08 rests 100% on solid W-D2!
add("solid.box", {"corner": ["1 mm", "-desk_depth - 32 mm", frame_top], "length": "999.5 mm", "width": "700 mm", "height": "wood_t", "operation": "new", "body_name": "标准桌板-R1焊台(100x70x2.5cm)"})
add("solid.box", {"corner": ["435 mm", "-140 mm", f"({frame_top}) - 2 mm"], "length": "150 mm", "width": "70 mm", "height": "wood_t + 4 mm", "operation": "cut", "targets": ["标准桌板-R1焊台(100x70x2.5cm)"]})
add("solid.cylinder", {"base": ["160 mm", "-105 mm", f"({frame_top}) - 2 mm"], "axis": [0,0,1], "diameter": "60 mm", "height": "wood_t + 4 mm", "operation": "cut", "targets": ["标准桌板-R1焊台(100x70x2.5cm)"]})

add("solid.box", {"corner": ["1002.5 mm", "-desk_depth - 32 mm", frame_top], "length": "1498.5 mm", "width": "700 mm", "height": "wood_t", "operation": "new", "body_name": "标准桌板-R2电脑(150x70x2.5cm)"})
add("solid.box", {"corner": ["1380 mm", "-140 mm", f"({frame_top}) - 2 mm"], "length": "270 mm", "width": "70 mm", "height": "wood_t + 4 mm", "operation": "cut", "targets": ["标准桌板-R2电脑(150x70x2.5cm)"]})
add("solid.box", {"corner": ["2160 mm", "-140 mm", f"({frame_top}) - 2 mm"], "length": "150 mm", "width": "70 mm", "height": "wood_t + 4 mm", "operation": "cut", "targets": ["标准桌板-R2电脑(150x70x2.5cm)"]})
add("solid.cylinder", {"base": ["1200 mm", "-105 mm", f"({frame_top}) - 2 mm"], "axis": [0,0,1], "diameter": "60 mm", "height": "wood_t + 4 mm", "operation": "cut", "targets": ["标准桌板-R2电脑(150x70x2.5cm)"]})
add("solid.cylinder", {"base": ["1880 mm", "-105 mm", f"({frame_top}) - 2 mm"], "axis": [0,0,1], "diameter": "60 mm", "height": "wood_t + 4 mm", "operation": "cut", "targets": ["标准桌板-R2电脑(150x70x2.5cm)"]})
wood_bodies.extend(["标准桌板-R1焊台(100x70x2.5cm)", "标准桌板-R2电脑(150x70x2.5cm)"])
# 2x 65x38x3mm 304 Stainless Flat Mending Plates pulling the desktop seam X=1001.5 dead-flat (clears A09-2 & T2!)
for tag_m, my in [("前", "-615 mm"), ("后", "-470 mm")]:
    mname = f"304不锈钢中缝拉平连接片-{tag_m}"
    add("solid.box", {"corner": ["969 mm", my, f"({frame_top}) - 3 mm"], "length": "65 mm", "width": "38 mm", "height": "3 mm", "operation": "new", "body_name": mname})
    notab_bracket_bodies.append(mname)
# 12x Under-desk wood-screw pilot holes + 4x Ø6.5mm through-holes (T1..T4 M6x40 locknut clamp!)
for base_pt, bdir in wood_pilot_holes:
    add("solid.cylinder", {"base": base_pt, "axis": bdir, "diameter": "5.0 mm", "height": "17.5 mm", "operation": "cut", "targets": ["标准桌板-R1焊台(100x70x2.5cm)", "标准桌板-R2电脑(150x70x2.5cm)"]})
for base_pt, bdir in through_bolt_holes:
    add("solid.cylinder", {"base": base_pt, "axis": bdir, "diameter": "6.5 mm", "height": "wood_t + 2 mm", "operation": "cut", "targets": ["标准桌板-R1焊台(100x70x2.5cm)", "标准桌板-R2电脑(150x70x2.5cm)"]})

for tag, xc in [("E1焊台扩展孔盖(Ø60)", 160), ("E2笔记本扩展孔盖(Ø60)", 1200)]:
    add("solid.cylinder", {"base": [f"{xc} mm", "-105 mm", f"({wood_top}) + 0.2 mm"], "axis": [0,0,1], "diameter": "68 mm", "height": "2.2 mm", "operation": "new", "body_name": tag})
    grommet_bodies.append(tag)

def add_cable_box_frame(name, x0_mm, len_mm):
    add("solid.box", {"corner": [f"{x0_mm} mm", "-145 mm", f"({wood_top}) + 0.2 mm"], "length": f"{len_mm} mm", "width": "80 mm", "height": "2.5 mm", "operation": "new", "body_name": name})
    add("solid.box", {"corner": [f"{x0_mm + 8} mm", "-135 mm", f"({wood_top}) - 1 mm"], "length": f"{len_mm - 16} mm", "width": "60 mm", "height": "5 mm", "operation": "cut", "targets": [name]})
    grommet_bodies.append(name)

add_cable_box_frame("桌面毛刷走线盒-R1焊台(雅盛160x80)", 430, 160)
add_cable_box_frame("桌面毛刷走线盒-R2主控(雅盛280x80)", 1375, 280)
add_cable_box_frame("桌面毛刷走线盒-R2主机区(雅盛160x80)", 2155, 160)

# Stock 18mm Upper Shelves: R1 = 100x40x1.8cm (x3) & R2 = 140x40x1.8cm (x2) — 100% FLUSH front edge (Y=-405..-5) + 3.0mm side gap!
for bname, bx0, span, sw_mm, lvls in [("R1焊区", "p30", "bay1_clear", "1000 mm", upper_levels_r1), ("R2电脑", "2*p30 + bay1_clear", "bay2_clear", "1400 mm", upper_levels_r2)]:
    for lname, ze in lvls:
        sname = f"标准层板-{bname}-{lname}({sw_mm.split()[0]}x400)"
        add("solid.box", {"corner": [f"{bx0} + ({span} - {sw_mm})/2", "-upper_depth", ze], "length": sw_mm, "width": "400 mm", "height": "shelf_t", "operation": "new", "body_name": sname})
        shelf_wood_bodies.append(sname)

# 24x 20x20x16x2mm Shelf Anti-Slip Corner Brackets + M6x10/Washer/T-nut + M4x14 Wood Screws!
for lname, ze in upper_levels_r1:
    sname = f"标准层板-R1焊区-{lname}(1000x400)"
    for tag_x, gx in [("左", "184 mm"), ("右", "880 mm")]:
        add_shelf_small_bracket(f"层板小角片-R1{lname}后{tag_x}", [gx, "-30 mm", ze], [0,-1,0], [1,0,0], sname)
        add_shelf_small_bracket(f"层板小角片-R1{lname}前{tag_x}", [gx, "-upper_depth + p30", ze], [0,1,0], [1,0,0], sname)
for lname, ze in upper_levels_r2:
    sname = f"标准层板-R2电脑-{lname}(1400x400)"
    for tag_x, gx in [("左", "1240 mm"), ("右", "2290 mm")]:
        add_shelf_small_bracket(f"层板小角片-R2{lname}后{tag_x}", [gx, "-30 mm", ze], [0,-1,0], [1,0,0], sname)
        add_shelf_small_bracket(f"层板小角片-R2{lname}前{tag_x}", [gx, "-upper_depth + p30", ze], [0,1,0], [1,0,0], sname)
for tag_y, gy in [("后", "-164 mm"), ("前", "-400 mm")]:
    add_shelf_small_bracket(f"层板小角片-主机左{tag_y}", [f"({pc_x}) + p30", gy, "bot_rail_z + p30"], [1,0,0], [0,1,0], "标准层板-离地主机托板(50x30x1.8cm)")
    add_shelf_small_bracket(f"层板小角片-主机右{tag_y}", [x2, gy, "bot_rail_z + p30"], [-1,0,0], [0,1,0], "标准层板-离地主机托板(50x30x1.8cm)")

# Cut all 24 pre-drilled blind pilot holes in the 6x 18mm walnut shelves (Ø4.2x12mm clearance around Ø3.8 M4 screw!)
for p_base, tgt in shelf_pilot_holes:
    add("solid.cylinder", {"base": p_base, "axis": [0,0,1], "diameter": "4.2 mm", "height": "12.0 mm", "operation": "cut", "targets": [tgt]})

# EXACT VERIFIED 广州鑫龍 600x130x90mm Under-Desk Cable Tray (Y=-165..-35 -> 10mm clear of B04 3060 & 70mm clear of E3!)
def add_cable_tray(name, x_start, length_expr):
    add("solid.box", {"corner": [x_start, "-165 mm", f"({frame_top}) - 94 mm"], "length": length_expr, "width": "130 mm", "height": "4 mm", "operation": "new", "body_name": name})
    add("solid.box", {"corner": [x_start, "-165 mm", f"({frame_top}) - 90 mm"], "length": length_expr, "width": "4 mm", "height": "90 mm", "operation": "join", "targets": [name]})
    add("solid.box", {"corner": [x_start, "-39 mm", f"({frame_top}) - 90 mm"], "length": length_expr, "width": "4 mm", "height": "60 mm", "operation": "join", "targets": [name]})
    tray_bodies.append(name)

add_cable_tray("桌底走线槽-R1焊台(鑫龍600x130x90避让夹具)", "420 mm", "580 mm")
add_cable_tray("桌底走线槽-R2电脑(鑫龍600x130x90避让夹具)", "1160 mm", "600 mm")

add("solid.box", {"corner": ["460 mm", "-145 mm", f"({frame_top}) - 88 mm"], "length": "340 mm", "width": "72 mm", "height": "32 mm", "operation": "new", "body_name": "暗藏排插-R1焊台分控排插"})
add("solid.box", {"corner": ["1200 mm", "-145 mm", f"({frame_top}) - 88 mm"], "length": "360 mm", "width": "72 mm", "height": "32 mm", "operation": "new", "body_name": "暗藏排插-R2电脑分控排插"})
add("solid.box", {"corner": ["1580 mm", "-140 mm", f"({frame_top}) - 88 mm"], "length": "160 mm", "width": "65 mm", "height": "38 mm", "operation": "new", "body_name": "暗藏电源砖-灯带24V与笔记本电源"})
powerstrip_bodies.extend(["暗藏排插-R1焊台分控排插", "暗藏排插-R2电脑分控排插", "暗藏电源砖-灯带24V与笔记本电源"])

add("solid.box", {"corner": ["90 mm", "-upper_depth + 4 mm", "inst_z - p30 - 16 mm"], "length": "870 mm", "width": "22 mm", "height": "14 mm", "operation": "new", "body_name": "COB灯条-R1焊台(4000K)"})
add("solid.box", {"corner": ["1180 mm", "-upper_depth + 4 mm", "upper1_z - h60 - 16 mm"], "length": "1120 mm", "width": "22 mm", "height": "14 mm", "operation": "new", "body_name": "COB灯条-R2电脑补光(4000K)"})
led_bodies.extend(["COB灯条-R1焊台(4000K)", "COB灯条-R2电脑补光(4000K)"])

# REAL C-CLAMP MONITOR ARMS on BOTH R1 (X=330) & R2 (X=1830) clamping cleanly to rear desktop edge (Y=-32mm)!
def add_c_clamp_monitor_arm(name, cx_mm, pole_h, arm_dx, scr_y):
    # Top clamp plate resting on desktop (Y=-122..-32, Z=wood_top+1..wood_top+15 -> clears pegboard above!)
    add("solid.box", {"corner": [f"{cx_mm - 45} mm", "-122 mm", f"({wood_top}) + 1 mm"], "length": "90 mm", "width": "90 mm", "height": "14 mm", "operation": "new", "body_name": name})
    # Rear C-steel drop strap behind desktop rear edge (Y=-31.5..-21.5 -> fits cleanly inside rear 30mm bay!)
    add("solid.box", {"corner": [f"{cx_mm - 35} mm", "-31.5 mm", f"({frame_top}) - 52 mm"], "length": "70 mm", "width": "10 mm", "height": f"({wood_top}) - ({frame_top}) + 67 mm", "operation": "join", "targets": [name]})
    # Under-desk C-clamp lower jaw (Y=-115..-21.5, Z=frame_top-52..frame_top-40 -> clears A11/B04 at Y=-145 by 30mm!)
    add("solid.box", {"corner": [f"{cx_mm - 35} mm", "-115 mm", f"({frame_top}) - 52 mm"], "length": "70 mm", "width": "93.5 mm", "height": "12 mm", "operation": "join", "targets": [name]})
    # Under-desk screw & pressure pad clamping underside of 25mm desktop
    add("solid.cylinder", {"base": [f"{cx_mm} mm", "-82 mm", f"({frame_top}) - 72 mm"], "axis": [0,0,1], "diameter": "14 mm", "height": "70 mm", "operation": "join", "targets": [name]})
    add("solid.cylinder", {"base": [f"{cx_mm} mm", "-82 mm", f"({frame_top}) - 8 mm"], "axis": [0,0,1], "diameter": "44 mm", "height": "7 mm", "operation": "join", "targets": [name]})
    # Main vertical column & arm reaching forward to monitor VESA back
    add("solid.cylinder", {"base": [f"{cx_mm} mm", "-92 mm", f"({wood_top}) + 15 mm"], "axis": [0,0,1], "diameter": "36 mm", "height": f"{pole_h} mm", "operation": "join", "targets": [name]})
    add("solid.box", {"corner": [f"{min(cx_mm, cx_mm + arm_dx) - 18} mm", f"{scr_y} mm", f"({wood_top}) + {pole_h - 15} mm"], "length": f"{abs(arm_dx) + 36} mm", "width": f"{-92 - scr_y + 18} mm", "height": "28 mm", "operation": "join", "targets": [name]})
    arm_bodies.append(name)

# R2 Main 32" Monitor (Shifted slightly left X=1445..2159 so RIGHT exposed pegboard expands to a huge 300x600mm zone!)
add_c_clamp_monitor_arm("显示器支架-R2桌边夹持C型气弹簧臂", 1830, 310, -8, -176)
add("solid.box", {"corner": ["1465 mm", "-212 mm", f"({wood_top}) + 150 mm"], "length": "714 mm", "width": "35 mm", "height": "422 mm", "operation": "new", "body_name": "屏幕-32寸4K主屏(714x422)"})
screen_bodies.append("屏幕-32寸4K主屏(714x422)")

add("solid.box", {"corner": ["1105 mm", "-450 mm", f"({wood_top}) + 2 mm"], "length": "260 mm", "width": "220 mm", "height": "65 mm", "operation": "new", "body_name": "支架-16寸笔记本散热支架"})
arm_bodies.append("支架-16寸笔记本散热支架")
add("solid.box", {"corner": ["1090 mm", "-470 mm", f"({wood_top}) + 68 mm"], "length": "360 mm", "width": "255 mm", "height": "22 mm", "operation": "new", "body_name": "设备-16寸笔记本(360x255)"})
add("solid.box", {"corner": ["1090 mm", "-225 mm", f"({wood_top}) + 90 mm"], "length": "360 mm", "width": "14 mm", "height": "235 mm", "operation": "join", "targets": ["设备-16寸笔记本(360x255)"]})
screen_bodies.append("设备-16寸笔记本(360x255)")

# R1 24" Soldering Monitor on REAL C-CLAMP ARM (X=330, clamping rear desktop edge cleanly UNDER the 980x360 pegboard!)
add_c_clamp_monitor_arm("显示器支架-R1桌边夹持C型气弹簧臂", 330, 235, 35, -194)
add("solid.box", {"corner": ["95 mm", "-230 mm", f"({wood_top}) + 95 mm"], "length": "540 mm", "width": "35 mm", "height": "325 mm", "operation": "new", "body_name": "屏幕-24寸焊接验证屏(540x325)"})
screen_bodies.append("屏幕-24寸焊接验证屏(540x325)")

# =====================================================================
# 3B. [V12.6 NO-PEGBOARD FINAL] XIAOMI ROUTER BE6500 ON A12-2 BEAM
#     + DUAL-BOLT TRIANGULAR CANTILEVER SADDLE BRACKETS (ZERO PORT OBSTRUCTION!)
#     * Pegboards removed per user request (power strip sits below A12-2).
#     * Router back sits at Y=-45mm -> FULL 45mm corridor behind router for RJ45/DC plugs!
#     * Split dual wings at X = center ± 124mm -> 216mm wide open center bay clears ALL 4x 2.5G ports!
#     * Dual-face lock (A12-2 TOP T-slot + FRONT T-slot) + 45° triangular rib -> rock-solid zero sag!
# =====================================================================
router_mount_bodies = []
router_cable_bodies = []

def add_be6500_on_a12(cx_mm=1280.0):
    """Exact Xiaomi BE6500 (318.8W x 46.9D x 242H) + 4x RJ45 & DC plugs + Dual-Bolt Saddle Wings on A12-2 (Z=1015..1045)."""
    w, d, bh, ah = 318.8, 46.9, 108.0, 134.0
    x0 = cx_mm - w / 2.0        # 1120.6..1439.4 (54.6mm clear of A02 column!)
    y_back = -45.0              # FULL 45.0mm rear clearance to wall Y=0 for RJ45 plugs + bend radius!
    y_front = y_back - d        # -91.9mm (119mm clear behind 16" laptop, 85mm clear behind 32" monitor!)
    z_bot = 1055.2              # 10.2mm elevated above A12-2 top (Z=1045) for 100% open bottom cooling!

    rname = "设备-小米路由器BE6500(318.8x46.9x242)"
    add("solid.box", {"corner": [f"{x0} mm", f"{y_front} mm", f"{z_bot} mm"],
                      "length": f"{w} mm", "width": f"{d} mm", "height": f"{bh} mm",
                      "operation": "new", "body_name": rname})
    for k in range(6):
        ax = x0 + 22.0 + k * 51.0
        add("solid.box", {"corner": [f"{ax} mm", f"{y_front + 19.0} mm", f"{z_bot + bh} mm"],
                          "length": "22 mm", "width": "8.5 mm", "height": f"{ah} mm",
                          "operation": "join", "targets": [rname]})
    equip_bodies.append(rname)

    # Front indicator LED strip
    lname = "BE6500状态指示灯"
    add("solid.box", {"corner": [f"{cx_mm - 10} mm", f"{y_front - 0.6} mm", f"{z_bot + 26} mm"],
                      "length": "20 mm", "width": "0.6 mm", "height": "3.0 mm",
                      "operation": "new", "body_name": lname})
    led_bodies.append(lname)

    # Realistic 4x 2.5G RJ45 Ethernet plugs + 1x DC power plug in center rear span (proving 100% port clearance!)
    for pidx, pdx in enumerate([-60.0, -32.0, -4.0, 24.0, 58.0]):
        pname = f"BE6500背部插头-{pidx+1}"
        # Plug body sticking straight out the back (Y=-44.8..-22.8, length 22mm -> 22.8mm still clear to wall!)
        add("solid.box", {"corner": [f"{cx_mm + pdx - 6} mm", "-44.8 mm", f"{z_bot + 16} mm"],
                          "length": "12 mm", "width": "22 mm", "height": "14 mm",
                          "operation": "new", "body_name": pname})
        # Cable curving cleanly straight DOWN behind A12-2? Wait: A12-2 is at Y=-30..0, Z=1015..1045!
        # So cables drop cleanly in FRONT of A12-2? No! At Y=-44..-32 (between router back Y=-45 and A12-2 front Y=-30)
        # OR right over the top of A12-2! Wait: at Y=-37..-31 (6mm cable!) it passes straight DOWN right in front of A12-2 (Y=-30) into the power strip below!
        add("solid.cylinder", {"base": [f"{cx_mm + pdx} mm", "-34.5 mm", "940 mm"],
                               "axis": [0, 0, 1], "diameter": "5.5 mm", "height": f"{(z_bot + 22) - 940} mm",
                               "operation": "join", "targets": [pname]})
        router_cable_bodies.append(pname)

    # 2x ROCK-SOLID DUAL-BOLT TRIANGULAR CANTILEVER SADDLE BRACKETS (Left X=cx-124, Right X=cx+124 -> 216mm open center!)
    # Outer edge of each 32mm wing is at ±140mm (19mm inside router outer edges ±159.4mm) — add outer side-stop tabs at ±160mm?
    # Even better: center wings at ±140mm (inner edge ±124mm -> HUGE 248mm open center for all ports & bottom cooling, outer edge ±156mm + 4mm side end-lip at ±160mm locking router left/right!)
    for tag_s, side in [("左", -1), ("右", 1)]:
        wx_c = cx_mm + side * 141.0      # Wing center at ±141mm (inner face ±125mm -> 250mm completely open center!)
        wx0 = wx_c - 16.0                # 32mm wide wing (spans ±125..±157mm)
        mname = f"3D打印BE6500双锁托架-{tag_s}"
        # 1) Top strap clamping A12-2 TOP face (Y=-30..-2, Z=1045.2..1055.0)
        add("solid.box", {"corner": [f"{wx0} mm", "-98.0 mm", "1045.2 mm"],
                          "length": "32 mm", "width": "96.0 mm", "height": "9.8 mm",
                          "operation": "new", "body_name": mname})
        # 2) Top T-slot anti-rotation tongue (Y=-18.8..-11.2, Z=1042.8..1045.2)
        add("solid.box", {"corner": [f"{wx0 + 2} mm", "-18.8 mm", "1042.8 mm"],
                          "length": "28 mm", "width": "7.6 mm", "height": "2.4 mm",
                          "operation": "join", "targets": [mname]})
        # 3) Front vertical faceplate hugging A12-2 FRONT face (Y=-38.0..-30.2, Z=1015.0..1045.2)
        add("solid.box", {"corner": [f"{wx0} mm", "-38.0 mm", "1015.0 mm"],
                          "length": "32 mm", "width": "7.8 mm", "height": "30.2 mm",
                          "operation": "join", "targets": [mname]})
        # 4) Front T-slot anti-rotation tongue (Y=-30.2..-27.8, Z=1026.2..1033.8)
        add("solid.box", {"corner": [f"{wx0 + 2} mm", "-30.2 mm", "1026.2 mm"],
                          "length": "28 mm", "width": "2.4 mm", "height": "7.6 mm",
                          "operation": "join", "targets": [mname]})
        # 5) Under-shelf triangular stiffening ribs (2x 6mm thick ribs on outer/inner faces, Y=-94..-38, Z=1024..1045.2)
        for rx_off in (0.0, 26.0):
            add("solid.box", {"corner": [f"{wx0 + rx_off} mm", "-92.0 mm", "1033.0 mm"],
                              "length": "6 mm", "width": "54.0 mm", "height": "12.2 mm",
                              "operation": "join", "targets": [mname]})
            add("solid.box", {"corner": [f"{wx0 + rx_off} mm", "-66.0 mm", "1018.0 mm"],
                              "length": "6 mm", "width": "28.0 mm", "height": "15.0 mm",
                              "operation": "join", "targets": [mname]})
        # 6) Rear backrest lip (Y=-44.8..-38.8, Z=1055.0..1091.0 -> 36mm tall, sits ONLY at outer ends ±125..±157mm -> 250mm center ports 100% clear!)
        add("solid.box", {"corner": [f"{wx0} mm", "-44.8 mm", "1055.0 mm"],
                          "length": "32 mm", "width": "6.0 mm", "height": "36.0 mm",
                          "operation": "join", "targets": [mname]})
        # 7) Low front retention lip (Y=-98.0..-92.2, Z=1055.0..1071.0 -> 16mm tall, exposes front logo & LED!)
        add("solid.box", {"corner": [f"{wx0} mm", "-98.0 mm", "1055.0 mm"],
                          "length": "32 mm", "width": "5.8 mm", "height": "16.0 mm",
                          "operation": "join", "targets": [mname]})
        # 8) Outer side-stop anti-slide wall (wraps outer left/right edge of BE6500 at X = cx ± 160mm -> zero lateral slide when plugging LAN cables!)
        side_x = (cx_mm - 165.0) if side == -1 else (cx_mm + 160.0)
        add("solid.box", {"corner": [f"{side_x} mm", "-98.0 mm", "1045.2 mm"],
                          "length": "5.0 mm", "width": "59.2 mm", "height": "28.0 mm",
                          "operation": "join", "targets": [mname]})
        # Bridge outer side-stop wall smoothly to wing (±157..±160)
        br_x = (cx_mm - 160.0) if side == -1 else (cx_mm + 157.0)
        add("solid.box", {"corner": [f"{br_x} mm", "-98.0 mm", "1045.2 mm"],
                          "length": "3.0 mm", "width": "59.2 mm", "height": "9.8 mm",
                          "operation": "join", "targets": [mname]})
        # Cut M6 bolt holes (Top slot Y=-15mm, Front slot Z=1030mm)
        add("solid.cylinder", {"base": [f"{wx_c} mm", "-15.0 mm", "1041.0 mm"], "axis": [0, 0, 1], "diameter": "6.5 mm", "height": "16.0 mm", "operation": "cut", "targets": [mname]})
        add("solid.cylinder", {"base": [f"{wx_c} mm", "-40.0 mm", "1030.0 mm"], "axis": [0, 1, 0], "diameter": "6.5 mm", "height": "14.0 mm", "operation": "cut", "targets": [mname]})
        router_mount_bodies.append(mname)
        # Visualized M6x12 bolts (Top + Front)
        b_top = f"路由器托架顶螺栓-{tag_s}"
        add("solid.cylinder", {"base": [f"{wx_c} mm", "-15.0 mm", "1055.1 mm"], "axis": [0, 0, 1], "diameter": "10.5 mm", "height": "3.5 mm", "operation": "new", "body_name": b_top})
        b_frt = f"路由器托架前螺栓-{tag_s}"
        add("solid.cylinder", {"base": [f"{wx_c} mm", "-41.6 mm", "1030.0 mm"], "axis": [0, 1, 0], "diameter": "10.5 mm", "height": "3.5 mm", "operation": "new", "body_name": b_frt})
        m6_bolt_bodies.extend([b_top, b_frt])

add_be6500_on_a12(1280.0)
# Modem stays cleanly on R2 Upper1 shelf; main router BE6500 is now mounted on A12-2 beam!
add("solid.box", {"corner": ["1860 mm", "-240 mm", "upper1_z + shelf_t + 2 mm"], "length": "195 mm", "width": "85 mm", "height": "32 mm", "operation": "new", "body_name": "网络设备-光猫与千兆交换机"})
add("solid.box", {"corner": ["110 mm", "-260 mm", "inst_z + shelf_t + 2 mm"], "length": "300 mm", "width": "180 mm", "height": "190 mm", "operation": "new", "body_name": "设备-示波器"})
add("solid.box", {"corner": ["470 mm", "-280 mm", "inst_z + shelf_t + 2 mm"], "length": "220 mm", "width": "200 mm", "height": "165 mm", "operation": "new", "body_name": "设备-可调电源"})
# PC tower: centered on flush 50x30cm PC shelf at Z=168mm -> X=2244.5..2459.5, Y=-497..-67, top Z=620mm (70mm clear under B04!)
add("solid.box", {"corner": [f"({pc_x}) + 42.5 mm", "-497 mm", "bot_rail_z + p30 + shelf_t + 2 mm"], "length": "215 mm", "width": "430 mm", "height": "450 mm", "operation": "new", "body_name": "设备-台式主机(承放面168mm)"})
equip_bodies.extend(["网络设备-光猫与千兆交换机", "设备-示波器", "设备-可调电源", "设备-台式主机(承放面168mm)"])

add("solid.box", {"corner": ["1360 mm", "-935 mm", "30 mm"], "length": "640 mm", "width": "50 mm", "height": "45 mm", "operation": "new", "body_name": "参考-人体工学椅"})
add("solid.box", {"corner": ["1655 mm", "-1230 mm", "30 mm"], "length": "50 mm", "width": "640 mm", "height": "45 mm", "operation": "join", "targets": ["参考-人体工学椅"]})
add("solid.box", {"corner": ["1655 mm", "-935 mm", "75 mm"], "length": "50 mm", "width": "50 mm", "height": "410 mm", "operation": "join", "targets": ["参考-人体工学椅"]})
add("solid.box", {"corner": ["1450 mm", "-1150 mm", "485 mm"], "length": "460 mm", "width": "440 mm", "height": "55 mm", "operation": "join", "targets": ["参考-人体工学椅"]})
add("solid.box", {"corner": ["1460 mm", "-1165 mm", "540 mm"], "length": "440 mm", "width": "55 mm", "height": "600 mm", "operation": "join", "targets": ["参考-人体工学椅"]})
chair_bodies.append("参考-人体工学椅")

add("solid.box", {"corner": ["1520 mm", "-490 mm", "0"], "length": "100 mm", "width": "180 mm", "height": "505 mm", "operation": "new", "body_name": "参考-182cm坐姿人模"})
add("solid.box", {"corner": ["1740 mm", "-490 mm", "0"], "length": "100 mm", "width": "180 mm", "height": "505 mm", "operation": "join", "targets": ["参考-182cm坐姿人模"]})
add("solid.box", {"corner": ["1510 mm", "-950 mm", "543 mm"], "length": "340 mm", "width": "560 mm", "height": "114 mm", "operation": "join", "targets": ["参考-182cm坐姿人模"]})
add("solid.box", {"corner": ["1500 mm", "-1090 mm", "657 mm"], "length": "360 mm", "width": "210 mm", "height": "540 mm", "operation": "join", "targets": ["参考-182cm坐姿人模"]})
add("solid.box", {"corner": ["1590 mm", "-1085 mm", "1210 mm"], "length": "180 mm", "width": "200 mm", "height": "225 mm", "operation": "join", "targets": ["参考-182cm坐姿人模"]})
human_bodies.append("参考-182cm坐姿人模")

# =====================================================================
# 4. APPEARANCES
# =====================================================================
add("appearance.assign", {"bodies": alu30_bodies, "color": "#cbd5e1"})         # 本色喷砂氧化银 3030
add("appearance.assign", {"bodies": alu60_bodies, "color": "#b8c4d0"})         # 本色喷砂氧化银 3060
add("appearance.assign", {"bodies": gusset60_bodies, "color": "#ea580c"})      # Orange-Red: 58x58x30 重型双孔角码 (高亮示意)
add("appearance.assign", {"bodies": gusset30_bodies, "color": "#f59e0b"})      # Amber: 37x37x30 标准压铸银角码 (高亮示意)
add("appearance.assign", {"bodies": notab_bracket_bodies + shelf_bracket_bodies, "color": "#10b981"}) # Emerald: 锁板角码 & 24个层板小角片
add("appearance.assign", {"bodies": stopblock_bodies, "color": "#ec4899"})     # Magenta: 中柱 B03 止滑顶托角码
add("appearance.assign", {"bodies": m8_bolt_bodies, "color": "#a855f7"})       # Purple: DIN 7984 矮头 M8x25 (SW5)
add("appearance.assign", {"bodies": m6_bolt_bodies, "color": "#0ea5e9"})       # Cyan: ISO 7380 304本色 M6x10 / 12 / 14
add("appearance.assign", {"bodies": tnut_bodies, "color": "#f43f5e"})          # Pink: 30-M6 弹性滚珠螺母
add("appearance.assign", {"bodies": wood_screw_bodies, "color": "#84cc16"})    # Lime: M5x20 / M4x14 304盘头木螺丝
add("appearance.assign", {"bodies": through_bolt_bodies, "color": "#06b6d4"})  # Bright Teal: 4x M6x40 贯通对锁螺栓+Ø18大平垫+防松螺母
add("appearance.assign", {"bodies": caster_washer_bodies, "color": "#94a3b8"}) # 304本色 M8x24x2.0 加宽平垫
add("appearance.assign", {"bodies": caster_stem_bodies, "color": "#f97316"})   # Bright Orange: GD-40S M8x1.25 丝杆
add("appearance.assign", {"bodies": caster_body_bodies, "color": "#d1d5db"})   # Silver: GD-40S 压铸机身
add("appearance.assign", {"bodies": caster_wheel_bodies, "color": "#111827"})  # Black Nylon: GD-40S Ø42x20 滚轮
add("appearance.assign", {"bodies": caster_gear_bodies, "color": "#dc2626"})   # Red: GD-40S 红色调节齿轮
add("appearance.assign", {"bodies": endcap_bodies, "color": "#94a3b8"})        # 浅灰/银色 30x30x4mm 端盖
add("appearance.assign", {"bodies": tray_bodies, "color": "#64748b"})
add("appearance.assign", {"bodies": grommet_bodies, "color": "#cbd5e1"})       # 银色铝合金毛刷走线盒
add("appearance.assign", {"bodies": powerstrip_bodies, "color": "#38bdf8"})
add("appearance.assign", {"bodies": led_bodies, "color": "#fde047"})
add("appearance.assign", {"bodies": arm_bodies, "color": "#94a3b8"})
add("appearance.assign", {"bodies": wood_bodies, "color": "#a3a8ad"})          # 太空漫步-8041 (2.5cm 超哑中浅冷灰主桌板)
add("appearance.assign", {"bodies": shelf_wood_bodies, "color": "#d6d9dc"})    # 水晶灰-8049 (1.8cm 超哑极浅银灰上层板与主机板)
if valance_bodies: add("appearance.assign", {"bodies": valance_bodies, "color": "#ecd5ad"})
if pegboard_bodies: add("appearance.assign", {"bodies": pegboard_bodies, "color": "#f1f5f9"})
if router_mount_bodies: add("appearance.assign", {"bodies": router_mount_bodies, "color": "#0284c7"}) # 亮蓝色 3D 打印双锁防晃托架
if router_cable_bodies: add("appearance.assign", {"bodies": router_cable_bodies, "color": "#f97316"}) # 橙色网线插头与线缆示意（零遮挡！）
if shim_bodies: add("appearance.assign", {"bodies": shim_bodies, "color": "#f43f5e"})
add("appearance.assign", {"bodies": equip_bodies, "color": "#3f5368"})
add("appearance.assign", {"bodies": screen_bodies, "color": "#1e3a5f"})
add("appearance.assign", {"bodies": chair_bodies, "color": "#3a404a"})
add("appearance.assign", {"bodies": human_bodies, "color": "#34a878", "opacity": 0.40})

script_path = os.path.join(OUT_DIR, "build_alu_black_3030_final.json")
with open(script_path, "w", encoding="utf-8") as f:
    json.dump({"commands": cmds}, f, ensure_ascii=False, indent=2)

sc_path = os.path.join(OUT_DIR, "alu_desk_black_3030_final.sc")
print(f"V12 BUILD: 3030={len(alu30_bodies)}, 3060={len(alu60_bodies)}, G60={len(gusset60_bodies)}, G30={len(gusset30_bodies)}, NOTAB={len(notab_bracket_bodies)}, STOP={len(stopblock_bodies)}, M8={len(m8_bolt_bodies)}, M6={len(m6_bolt_bodies)}, TNUT={len(tnut_bodies)}, WOODSCR={len(wood_screw_bodies)}, THRU_M6x40={len(through_bolt_bodies)}")
res = subprocess.run(
    ["solidcraft-cli", "run", script_path, "--save", sc_path, "--param-check", "warn"],
    capture_output=True, text=True
)
print("BUILD RC:", res.returncode)
if res.returncode != 0:
    print("STDERR:", res.stderr[:3000])
    raise SystemExit(1)

inter = subprocess.run(
    ["solidcraft-cli", "run", "-", "--in", sc_path, "--results"],
    input='{"commands":[{"command":"inspect.interference","params":{}}]}',
    capture_output=True, text=True
)
data = json.loads(inter.stdout)[0]
print("INTERFERENCE COUNT:", data["count"], "CHECKED:", data["checked"], "UNCHECKED:", data.get("unchecked"))
for it in data.get("interferences", [])[:25]:
    print("  CLASH:", it["a"], "<->", it["b"], it["bbox"])

pt = subprocess.run(
    ["solidcraft-cli", "eval", "--in", sc_path, "--param", "desk_h=760", "--param", "desk_depth=720", "--quiet"],
    capture_output=True, text=True
)
print("PARAM TEST (desk_h=760, desk_depth=720) RC:", pt.returncode)

ev = subprocess.run(["solidcraft-cli", "eval", "--in", sc_path], capture_output=True, text=True)
info = json.loads(ev.stdout)
c30, c60 = Counter(), Counter()
for b in info["bodies"]:
    nm = b["name"]
    if nm.startswith("黑3030"):
        bb = b["bbox"]
        dims = sorted([round(bb["max"][i] - bb["min"][i], 1) for i in range(3)])
        c30[dims[2]] += 1
    elif nm.startswith("黑3060"):
        bb = b["bbox"]
        dims = sorted([round(bb["max"][i] - bb["min"][i], 1) for i in range(3)])
        c60[dims[2]] += 1
print("BLACK 3030:", dict(sorted(c30.items())), "total_m:", round(sum(k*v for k,v in c30.items())/1000, 3))
print("BLACK 3060:", dict(sorted(c60.items())), "total_m:", round(sum(k*v for k,v in c60.items())/1000, 3))
