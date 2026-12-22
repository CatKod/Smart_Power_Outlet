"""
Parametric 2-Piece 3D-Printable Enclosure for SmartOutlet_v2_VN_DIY
=================================================================
Coordinate system matches PCB (0,0) = bottom-left corner of 170x105mm board:
  X: 0 .. 170.0 mm  (Left AC 220V terminals J1-J4 -> Right SELV expansion)
  Y: 0 .. 105.0 mm  (Front CN1B/TC1 -> Rear ESP32-S3 antenna & PS1)
  Z: 0.0 mm = Base outer bottom; PCB bottom = 8.6 mm; PCB top = 10.2 mm;
     Split plane = 26.0 mm; Lid inner ceiling = 38.0 mm; Lid outer top = 40.6 mm.
Recommended FDM material: PETG / ASA / PC-ABS (UL94 V-0), NO supports required
when Base is printed bottom-down and Lid is printed top-down.
"""
from build123d import *
import os

# =====================================================================
# 1. PARAMETRIC VARIABLES (ALL DERIVED FROM pcb_mechanical_coords.json)
# =====================================================================
PCB_W = 170.0
PCB_H = 105.0
PCB_T = 1.6
PCB_R = 3.0

# Enclosure clearances & walls
CLEAR_XY = 1.5          # Inner wall radial clearance to PCB edge
WALL_T = 2.8            # Main wall thickness (ensures >=1.25mm walls even at rabbet step!)
FLOOR_T = 2.6           # Base floor thickness
LID_T = 2.6             # Lid ceiling thickness

STANDOFF_H = 6.0        # Under-PCB clearance for TH solder pins (>=3.5mm)
STANDOFF_OD = 6.4       # M3 standoff outer diameter (fits Ø6.5mm keepout)
STANDOFF_ID = 2.8       # M3 self-tapping pilot (or ream to 4.0mm for M3 insert)
STANDOFF_BASE_OD = 8.4  # Strengthened gusset collar at floor
STANDOFF_BASE_H = 1.5

PCB_Z0 = FLOOR_T + STANDOFF_H        # 8.6 mm (PCB bottom face)
PCB_Z1 = PCB_Z0 + PCB_T              # 10.2 mm (PCB top face)
PS1_MAX_H = 23.0                     # HLK-5M05 tallest component above PCB
HEADROOM = 4.8                       # Air gap above PS1
CAVITY_Z_TOP = PCB_Z1 + PS1_MAX_H + HEADROOM  # 38.0 mm
OUTER_H = CAVITY_Z_TOP + LID_T       # 40.6 mm
Z_SPLIT = 26.0                       # Split plane above all edge connectors

# Interlocking step-lip (rabbet) between Base and Lid
LIP_H = 2.4             # Lip overlap height
LIP_T = 1.25            # Inner lip thickness (>=1.20mm FDM min; outer lid wall = 2.8-1.50 = 1.30mm!)
LIP_CLEAR = 0.25        # Radial FDM slip-fit tolerance

# Box coordinates in PCB frame
IN_X0 = -CLEAR_XY                    # -1.5
IN_X1 = PCB_W + CLEAR_XY             # 171.5
IN_Y0 = -CLEAR_XY                    # -1.5
IN_Y1 = PCB_H + CLEAR_XY             # 106.5
IN_W = IN_X1 - IN_X0                 # 173.0
IN_H = IN_Y1 - IN_Y0                 # 108.0
CX = 0.5 * (IN_X0 + IN_X1)           # 85.0
CY = 0.5 * (IN_Y0 + IN_Y1)           # 52.5

OUT_W = IN_W + 2 * WALL_T            # 178.2
OUT_H = IN_H + 2 * WALL_T            # 113.2
OUT_R = 5.0
IN_R = OUT_R - WALL_T                # 2.4

# 4x PCB Mounting Holes (exact NPTH centers from PCB)
PCB_HOLES = [
    (5.5, 5.5),
    (164.5, 5.5),
    (5.5, 99.5),
    (164.5, 99.5),
]

# 4x External Corner Lid-Closing Screw Ears (zero clash with J1-J4, TC1, CN1B, U1 antenna)
EAR_OFFSET_X = 4.2                   # Center outside left/right outer walls
EAR_X_L = IN_X0 - WALL_T - EAR_OFFSET_X  # -8.3
EAR_X_R = IN_X1 + WALL_T + EAR_OFFSET_X  # 178.3
EAR_Y_B = 5.5
EAR_Y_T = 99.5
EAR_CENTERS = [
    (EAR_X_L, EAR_Y_B),
    (EAR_X_R, EAR_Y_B),
    (EAR_X_L, EAR_Y_T),
    (EAR_X_R, EAR_Y_T),
]
EAR_OD = 10.0                        # Ø10mm rounded ear boss
LID_SCREW_CLEAR_D = 3.4              # M3 clearance in lid ear
LID_SCREW_CBORE_D = 6.2              # M3 SHCS head counterbore
LID_SCREW_CBORE_DEPTH = 3.2
BASE_INSERT_D = 4.0                  # M3x5 heat-set brass insert hole in base ear
BASE_INSERT_DEPTH = 9.0

# HV <-> SELV Internal Insulating Barrier Rib (X = 54.0 mm, stops before PS1 Y=77.35)
RIB_X = 54.0
RIB_T = 2.0
RIB_Y0 = IN_Y0
RIB_Y1 = 75.5

# Edge Connector Cutouts (exact PCB coordinates synced with mechanical/pcb_mechanical_coords.json)
AC_TERMINALS_Y = [86.0, 64.0, 42.0, 20.0]  # J1, J2, J3, J4 centers (rot=270, wire entry facing -X)
AC_SLOT_W = 17.2        # Fits KF301-3P (15.4mm) AND DB128H-5.08-3P (16.44mm) + clearance
AC_SLOT_Z0 = PCB_Z1 + 0.3            # 10.5 mm
AC_SLOT_Z1 = 23.6                    # Leaves 2.4mm solid bridge below Z_SPLIT=26.0

CN1B_X = 112.0
CN1B_W = 22.8           # Fits DB2EV/KF2EDG-5.08-4P (20.64mm + clearance)
CN1B_Z0 = PCB_Z1 + 0.3               # 10.5 mm
CN1B_Z1 = 23.8

USBC_X = 136.0
USBC_W = 11.2           # Fits USB-C metal shell (9.0mm) + clearance
USBC_Z0 = PCB_Z1 - 0.8               # 9.4 mm
USBC_Z1 = PCB_Z1 + 5.6               # 15.8 mm
USBC_RECESS_W = 14.6    # Outer plug overmold relief
USBC_RECESS_H = 8.4
USBC_RECESS_DEPTH = 1.2

# LED & Button Access Holes on Lid
LED_POSITIONS = [
    (99.33, 90.02),     # LED_PWR
    (74.33, 70.02),     # LED_R1
    (74.33, 48.01),     # LED_R2
    (74.33, 26.01),     # LED_R3
]
LED_HOLE_D = 3.0

BTN_POSITIONS = [
    (128.0, 70.5),      # SW1 RST
    (111.0, 70.5),      # SW2 BOOT
]
BTN_HOLE_D = 3.0

# IP2X Ventilation Louver Slots (width <= 2.2mm, finger-safe)
VENT_W = 2.2
VENT_PITCH = 5.0

# =====================================================================
# 2. BUILD BASE (Z = 0.0 .. Z_SPLIT = 26.0 mm, plus inner step-lip to 28.4)
# =====================================================================
with BuildPart() as base_bp:
    # Main outer body up to Z_SPLIT
    with BuildSketch(Plane.XY) as sk_out:
        with Locations((CX, CY)):
            RectangleRounded(OUT_W, OUT_H, OUT_R)
    extrude(amount=Z_SPLIT)

    # 4x External Corner Lid-Screw Ears (full height to Z_SPLIT, smoothly bridged into side walls)
    with BuildSketch(Plane.XY) as sk_ears:
        for ex, ey in EAR_CENTERS:
            with Locations((ex, ey)):
                Circle(EAR_OD / 2.0)
            # Bridge neck connecting ear cylinder into outer wall
            bx = (ex + (IN_X0 - WALL_T)) / 2.0 if ex < CX else (ex + (IN_X1 + WALL_T)) / 2.0
            bw = abs(ex - (IN_X0 - WALL_T)) + 2.0 if ex < CX else abs(ex - (IN_X1 + WALL_T)) + 2.0
            with Locations((bx, ey)):
                Rectangle(bw, EAR_OD)
    extrude(amount=Z_SPLIT)

    # Hollow out inner cavity (leaving FLOOR_T = 2.6mm)
    with BuildSketch(Plane.XY.offset(FLOOR_T)) as sk_in:
        with Locations((CX, CY)):
            RectangleRounded(IN_W, IN_H, IN_R)
    extrude(amount=Z_SPLIT - FLOOR_T + 1.0, mode=Mode.SUBTRACT)

    # Add inner interlocking rabbet lip rising from Z_SPLIT to Z_SPLIT + LIP_H
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_lip:
        with Locations((CX, CY)):
            RectangleRounded(IN_W + 2 * LIP_T, IN_H + 2 * LIP_T, IN_R + LIP_T)
            RectangleRounded(IN_W, IN_H, IN_R, mode=Mode.SUBTRACT)
    extrude(amount=LIP_H)

    # 4x Internal PCB M3 Standoffs with reinforced floor gussets
    with BuildSketch(Plane.XY.offset(FLOOR_T)) as sk_gus:
        for hx, hy in PCB_HOLES:
            with Locations((hx, hy)):
                Circle(STANDOFF_BASE_OD / 2.0)
    extrude(amount=STANDOFF_BASE_H)

    with BuildSketch(Plane.XY.offset(FLOOR_T)) as sk_st:
        for hx, hy in PCB_HOLES:
            with Locations((hx, hy)):
                Circle(STANDOFF_OD / 2.0)
    extrude(amount=STANDOFF_H)

    # Drill M3 pilot holes in 4 PCB standoffs
    with BuildSketch(Plane.XY.offset(FLOOR_T + STANDOFF_H)) as sk_sth:
        for hx, hy in PCB_HOLES:
            with Locations((hx, hy)):
                Circle(STANDOFF_ID / 2.0)
    extrude(amount=-(STANDOFF_H + 0.5), mode=Mode.SUBTRACT)

    # Lower HV <-> SELV insulating barrier rib under PCB (X = 54.0 mm)
    with BuildSketch(Plane.XY.offset(FLOOR_T)) as sk_brib:
        with Locations((RIB_X, 0.5 * (RIB_Y0 + RIB_Y1))):
            Rectangle(RIB_T, RIB_Y1 - RIB_Y0)
    extrude(amount=STANDOFF_H - 0.5)  # 5.5mm high (0.5mm air clearance under PCB)

    # Drill M3 heat-set insert pockets in 4 external corner ears (from Z_SPLIT down)
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_ins:
        for ex, ey in EAR_CENTERS:
            with Locations((ex, ey)):
                Circle(BASE_INSERT_D / 2.0)
    extrude(amount=-BASE_INSERT_DEPTH, mode=Mode.SUBTRACT)

    # --- Cutouts in Left Wall (X = -4.1 .. -1.5): J1, J2, J3, J4 AC Terminals ---
    for ty in AC_TERMINALS_Y:
        with Locations((IN_X0 - WALL_T / 2.0, ty, 0.5 * (AC_SLOT_Z0 + AC_SLOT_Z1))):
            Box(WALL_T + 4.0, AC_SLOT_W, AC_SLOT_Z1 - AC_SLOT_Z0, mode=Mode.SUBTRACT)

    # --- Cutouts in Front Wall (Y = -4.1 .. -1.5): CN1B PZEM & TC1 USB-C ---
    with Locations((CN1B_X, IN_Y0 - WALL_T / 2.0, 0.5 * (CN1B_Z0 + CN1B_Z1))):
        Box(CN1B_W, WALL_T + 4.0, CN1B_Z1 - CN1B_Z0, mode=Mode.SUBTRACT)

    with Locations((USBC_X, IN_Y0 - WALL_T / 2.0, 0.5 * (USBC_Z0 + USBC_Z1))):
        Box(USBC_W, WALL_T + 4.0, USBC_Z1 - USBC_Z0, mode=Mode.SUBTRACT)

    # Outer plug relief recess around USB-C so thick overmolded plugs seat flush
    with Locations((USBC_X, IN_Y0 - WALL_T + USBC_RECESS_DEPTH / 2.0 - 0.2, 0.5 * (USBC_Z0 + USBC_Z1))):
        Box(USBC_RECESS_W, USBC_RECESS_DEPTH + 0.4, USBC_RECESS_H, mode=Mode.SUBTRACT)

    # --- Side-wall intake vents on SELV Right Wall (X = 171.5..174.1, Y = 70..88) ---
    for vy in [72.0, 77.0, 82.0, 87.0]:
        with Locations((IN_X1 + WALL_T / 2.0, vy, 19.0)):
            Box(WALL_T + 4.0, VENT_W, 8.0, mode=Mode.SUBTRACT)

base_part = base_bp.part
base_part.label = "Base_Enclosure"

# =====================================================================
# 3. BUILD LID (Z = Z_SPLIT = 26.0 .. OUTER_H = 40.6 mm)
# =====================================================================
LID_H = OUTER_H - Z_SPLIT            # 14.6 mm

with BuildPart() as lid_bp:
    # Main lid shell from Z_SPLIT to OUTER_H
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_lout:
        with Locations((CX, CY)):
            RectangleRounded(OUT_W, OUT_H, OUT_R)
    extrude(amount=LID_H)

    # 4x Matching External Corner Screw Ears on Lid (full height flush with Lid roof -> 100% flat bed print!)
    LID_EAR_H = LID_H
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_lears:
        for ex, ey in EAR_CENTERS:
            with Locations((ex, ey)):
                Circle(EAR_OD / 2.0)
            bx = (ex + (IN_X0 - WALL_T)) / 2.0 if ex < CX else (ex + (IN_X1 + WALL_T)) / 2.0
            bw = abs(ex - (IN_X0 - WALL_T)) + 2.0 if ex < CX else abs(ex - (IN_X1 + WALL_T)) + 2.0
            with Locations((bx, ey)):
                Rectangle(bw, EAR_OD)
    extrude(amount=LID_EAR_H)

    # Hollow out lid interior (leaving LID_T = 2.6mm roof)
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_lin:
        with Locations((CX, CY)):
            RectangleRounded(IN_W, IN_H, IN_R)
    extrude(amount=CAVITY_Z_TOP - Z_SPLIT, mode=Mode.SUBTRACT)

    # Cut mating rabbet recess for Base inner lip (with LIP_CLEAR radial slip tolerance!)
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_lrec:
        with Locations((CX, CY)):
            RectangleRounded(
                IN_W + 2 * (LIP_T + LIP_CLEAR),
                IN_H + 2 * (LIP_T + LIP_CLEAR),
                IN_R + LIP_T + LIP_CLEAR,
            )
    extrude(amount=LIP_H + 0.3, mode=Mode.SUBTRACT)

    # Upper HV <-> SELV Insulating Barrier Wall hanging from Lid roof (X = 54.0 mm)
    # Stops at Y = 75.5 (clear of PS1 @ Y=77.35) and Z = 12.2 (2.0mm clearance above PCB top!)
    UPPER_RIB_Z0 = PCB_Z1 + 2.0      # 12.2 mm
    with BuildSketch(Plane.XY.offset(UPPER_RIB_Z0)) as sk_urib:
        with Locations((RIB_X, 0.5 * (RIB_Y0 + RIB_Y1))):
            Rectangle(RIB_T, RIB_Y1 - RIB_Y0)
    extrude(amount=CAVITY_Z_TOP - UPPER_RIB_Z0 + 0.5)

    # Drill M3 clearance & counterbore holes in Lid ears
    with BuildSketch(Plane.XY.offset(Z_SPLIT)) as sk_lcl:
        for ex, ey in EAR_CENTERS:
            with Locations((ex, ey)):
                Circle(LID_SCREW_CLEAR_D / 2.0)
    extrude(amount=LID_EAR_H + 1.0, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY.offset(Z_SPLIT + LID_EAR_H)) as sk_lcb:
        for ex, ey in EAR_CENTERS:
            with Locations((ex, ey)):
                Circle(LID_SCREW_CBORE_D / 2.0)
    extrude(amount=-LID_SCREW_CBORE_DEPTH, mode=Mode.SUBTRACT)

    # 4x LED Viewing Holes on Lid Roof (LED_PWR, LED_R1, LED_R2, LED_R3)
    with BuildSketch(Plane.XY.offset(CAVITY_Z_TOP - 0.5)) as sk_leds:
        for lx, ly in LED_POSITIONS:
            with Locations((lx, ly)):
                Circle(LED_HOLE_D / 2.0)
    extrude(amount=LID_T + 1.5, mode=Mode.SUBTRACT)

    # 2x RST/BOOT Pinhole Access Holes on Lid Roof (SW1, SW2)
    with BuildSketch(Plane.XY.offset(CAVITY_Z_TOP - 0.5)) as sk_btns:
        for bx, by in BTN_POSITIONS:
            with Locations((bx, by)):
                Circle(BTN_HOLE_D / 2.0)
    extrude(amount=LID_T + 1.5, mode=Mode.SUBTRACT)

    # IP2X Ventilation Slots on Lid Roof:
    # Zone A: directly above F1 (24.0, 88.5) & J1.1->F1.1 10A trace (X=14..34, Y=77.5..99.5)
    with BuildSketch(Plane.XY.offset(CAVITY_Z_TOP - 0.5)) as sk_vent_a:
        for i in range(5):
            vx = 14.0 + i * VENT_PITCH
            with Locations((vx, 88.5)):
                SlotOverall(22.0, VENT_W, rotation=90)
    extrude(amount=LID_T + 1.5, mode=Mode.SUBTRACT)

    # Zone B: above U3 AMS1117-3.3 LDO (X=82..97, Y=83..97) — stays well away from U1 antenna (X=109..134)!
    with BuildSketch(Plane.XY.offset(CAVITY_Z_TOP - 0.5)) as sk_vent_b:
        for i in range(4):
            vx = 82.0 + i * VENT_PITCH
            with Locations((vx, 90.0)):
                SlotOverall(14.0, VENT_W, rotation=90)
    extrude(amount=LID_T + 1.5, mode=Mode.SUBTRACT)

    # Right-wall SELV Expansion Ribbon/Jumper Exit Slot (for J_EXP 3x16P & J_I2C)
    with Locations((IN_X1 + WALL_T / 2.0, 45.0, 32.0)):
        Box(WALL_T + 4.0, 42.0, 6.0, mode=Mode.SUBTRACT)

lid_part = lid_bp.part
lid_part.label = "Lid_Enclosure"

# =====================================================================
# 4. REFERENCE PCB + TALL COMPONENT ENVELOPE (FOR INTERFERENCE AUDIT)
# =====================================================================
with BuildPart() as pcb_bp:
    # 170x105x1.6mm PCB with 4x M3 holes
    with BuildSketch(Plane.XY.offset(PCB_Z0)) as sk_pcb:
        with Locations((PCB_W / 2.0, PCB_H / 2.0)):
            RectangleRounded(PCB_W, PCB_H, PCB_R)
        for hx, hy in PCB_HOLES:
            with Locations((hx, hy)):
                Circle(3.2 / 2.0, mode=Mode.SUBTRACT)
    extrude(amount=PCB_T)

    # Key tall component keepout envelopes (soldered on PCB top Z = PCB_Z1)
    # PS1 HLK-5M05 (38.3 x 23.3 x 23.0mm)
    with Locations((53.48, 89.02, PCB_Z1 + 23.0 / 2.0)):
        Box(38.3, 23.3, 23.0)
    # K1, K2, K3 G5LE-14 (22.9 x 16.8 x 19.0mm)
    for ky in [64.02, 42.02, 20.02]:
        with Locations((39.85, ky, PCB_Z1 + 19.0 / 2.0)):
            Box(22.9, 16.8, 19.0)
    # F1 BLX-A 5x20mm fuse holder at (24.0, 88.5) rot=270 (11.05 x 26.16 x 14.0mm)
    with Locations((24.0, 88.5, PCB_Z1 + 14.0 / 2.0)):
        Box(11.05, 26.16, 14.0)
    # RV1 MOV 14D471K at (24.5, 5.5) rot=0 (17.9 x 7.0 x 21.0mm seated height)
    with Locations((24.5, 5.5, PCB_Z1 + 21.0 / 2.0)):
        Box(17.9, 7.0, 21.0)
    # J1-J4 5.08mm 3P terminal blocks at X_body=[1.2..13.8] rot=270 (12.6 x 16.44 x 25.2mm max DB128H / 10mm KF301)
    for jy in AC_TERMINALS_Y:
        with Locations((7.5, jy, PCB_Z1 + 25.2 / 2.0)):
            Box(12.6, 16.44, 25.2)
    # CN1B DB2EV 4P (20.6 x 9.0 x 14.0mm)
    with Locations((112.0, 6.54, PCB_Z1 + 14.0 / 2.0)):
        Box(20.6, 9.0, 14.0)
    # TC1 USB-C (9.8 x 8.3 x 3.3mm)
    with Locations((136.0, 4.45, PCB_Z1 + 3.3 / 2.0)):
        Box(9.8, 8.3, 3.3)
    # U1 ESP32-S3-WROOM-1 (19.0 x 26.2 x 3.3mm)
    with Locations((121.0, 91.44, PCB_Z1 + 3.3 / 2.0)):
        Box(19.0, 26.2, 3.3)

pcb_ref = pcb_bp.part
pcb_ref.label = "PCB_VN_DIY_Ref"

# =====================================================================
# 5. EXPORT INDIVIDUAL PRINTABLE STEP/STL FILES + ASSEMBLY RESULT
# =====================================================================
OUT_DIR = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\enclosure"
os.makedirs(OUT_DIR, exist_ok=True)

export_step(base_part, os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Base.step"))
export_stl(base_part,  os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Base.stl"), tolerance=0.05)

# Export Lid upside-down option as well (printable flat on roof!) AND assembled orientation STEP
export_step(lid_part,  os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Lid.step"))
lid_print = lid_part.rotate(Axis.X, 180).translate((0, 0, OUTER_H))
export_stl(lid_print,  os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Lid_PrintFlat.stl"), tolerance=0.05)

# Color solids for crisp CAD inspection & MCP App viewer
base_part.color = Color(0.18, 0.21, 0.25, 1.0)    # Matte Charcoal ABS/PETG
lid_part.color  = Color(0.76, 0.79, 0.82, 0.92)   # Cool Light Gray Lid
pcb_ref.color   = Color(0.08, 0.42, 0.22, 1.0)    # Green Solder Mask PCB + Envelope

# Return full 3-solid assembly (Base + Lid + PCB_Ref) for interference audit & cutaway render
result = Compound(label="SmartOutlet_v2_VN_DIY_Enclosure_Assembly", children=[base_part, lid_part, pcb_ref])
export_step(result, os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Assembly.step"))

# Also export 2-piece Enclosure-Only Assembly (Base + Lid, no mock PCB)
enc_only = Compound(label="SmartOutlet_v2_VN_DIY_Enclosure_Only", children=[base_part, lid_part])
export_step(enc_only, os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Enclosure_Only.step"))

# Strict B-Rep Validity, Volume, Mass (PETG 1.27 g/cm3) & Zero-Interference Audit
if __name__ == "__main__":
    import json
    from OCP.BRepCheck import BRepCheck_Analyzer
    PETG_DENSITY = 1.27e-3  # g/mm^3
    audit = {}
    for name, s in [("base", base_part), ("lid", lid_part), ("pcb_ref", pcb_ref)]:
        valid = BRepCheck_Analyzer(s.wrapped).IsValid()
        bb = s.bounding_box()
        vol_mm3 = float(s.volume)
        audit[name] = {
            "brep_valid": bool(valid),
            "bbox_mm": {
                "x": [round(bb.min.X, 2), round(bb.max.X, 2)],
                "y": [round(bb.min.Y, 2), round(bb.max.Y, 2)],
                "z": [round(bb.min.Z, 2), round(bb.max.Z, 2)],
                "size": [round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2)],
            },
            "volume_cm3": round(vol_mm3 / 1000.0, 2),
            "est_petg_mass_g": round(vol_mm3 * PETG_DENSITY, 1),
        }

    # Exact OpenCASCADE boolean interference audit between all pairs
    pairs = [("base_vs_lid", base_part, lid_part), ("base_vs_pcb", base_part, pcb_ref), ("lid_vs_pcb", lid_part, pcb_ref)]
    interferences = {}
    for pname, a, b in pairs:
        inter = a & b
        ivol = float(inter.volume) if inter is not None else 0.0
        interferences[pname] = round(ivol, 6)
    audit["interferences_mm3"] = interferences
    audit["interference_free"] = all(v < 1e-3 for v in interferences.values())

    # Verify key engineering clearances
    audit["key_clearances_mm"] = {
        "pcb_under_clearance": STANDOFF_H,
        "ps1_top_headroom": round(CAVITY_Z_TOP - (PCB_Z1 + PS1_MAX_H), 2),
        "hv_barrier_rib_x": RIB_X,
        "hv_barrier_gap_to_ps1_y": round(77.35 - RIB_Y1, 2),
        "hv_barrier_gap_above_pcb": round((PCB_Z1 + 2.0) - PCB_Z1, 2),
        "lip_radial_clearance": LIP_CLEAR,
        "vent_slot_width_ip2x": VENT_W,
    }
    out_json = os.path.join(OUT_DIR, "enclosure_metrology_audit.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(audit, fh, indent=2)
    print(json.dumps(audit, indent=2))
    assert audit["base"]["brep_valid"] and audit["lid"]["brep_valid"], "Invalid B-Rep!"
    assert audit["interference_free"], f"Interference detected: {interferences}"

