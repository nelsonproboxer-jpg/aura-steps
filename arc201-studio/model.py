"""
N.U.N. STUDIO APARTMENTS, ABUJA  -  single source of truth.

Every drawing sheet reads its geometry from this file and from nowhere
else, so plans, sections, elevations and the roof plan cannot disagree.

Units: metres.  Site origin (0,0) = south-west corner of the plot.
x runs west -> east, y runs south -> north.  Levels are in metres above
site datum (+0.000 = finished courtyard level).
"""
from dataclasses import dataclass, field
import math

# ----------------------------------------------------------------- SITE ----
SITE_W = 30.0          # east-west frontage (m)
SITE_D = 25.0          # north-south depth (m)
SITE_AREA = SITE_W * SITE_D            # 750 m2
ROAD_EDGE = 0.0        # access road runs along the SOUTH boundary (y < 0)
ROAD_W = 7.3           # carriageway width (assumed)
VERGE = 2.0            # verge + drain between boundary and carriageway

LAT, LON = 9.0765, 7.3986   # Abuja

# ------------------------------------------------------------ MATERIALS ----
T_EXT = 0.225          # 225 sandcrete block, external + party walls
T_INT = 0.150          # 150 sandcrete block partitions
COL = 0.225            # RC column 225 x 225
PLASTER = 0.0          # (drawn to structural face; plaster ignored at 1:100)

# --------------------------------------------------------------- LEVELS ----
LV_GROUND = 0.000      # courtyard / paving
LV_FFL = 0.450         # residential block plinth (3 risers x 150) - "walk-up"
LV_PAV = 0.150         # amenity pavilion FFL (1:20 graded approach, step-free)
CEIL = 3.000           # floor-to-ceiling height in units
LV_CEIL = LV_FFL + CEIL                 # +3.450
LV_WALLPLATE = LV_FFL + 3.150           # +3.600 top of ring beam
BATH_CEIL = 2.400      # dropped ceiling over bathroom -> storage deck above
PITCH = 25.0           # roof pitch (deg) - hipped, long-span aluminium
EAVE = 0.600           # eaves overhang beyond outer wall / column face
DOOR_H = 2.100
HOOD = 0.600           # concrete hood over rear windows (projection)
RISER, TREAD = 0.150, 0.300

# ----------------------------------------------------- STRUCTURAL GRID -----
UNIT_W = 4.200         # party-wall to party-wall (c/c)
N_UNITS = 6
GX0 = 2.400            # grid 1
GRID_X = [GX0 + i * UNIT_W for i in range(N_UNITS + 1)]   # grids 1..7
GRID_Y = {"A": 12.600, # veranda column line
          "B": 15.000, # front (south) wall of units
          "C": 22.500} # rear (north) wall of units
VERANDA = GRID_Y["B"] - GRID_Y["A"]     # 2.400
UNIT_D = GRID_Y["C"] - GRID_Y["B"]      # 7.500

BAR_X0 = GRID_X[0] - T_EXT / 2          # 2.2875  west outer face
BAR_X1 = GRID_X[-1] + T_EXT / 2         # 27.7125 east outer face
BAR_Y0 = GRID_Y["B"] - T_EXT / 2        # 14.8875 front outer face
BAR_Y1 = GRID_Y["C"] + T_EXT / 2        # 22.6125 rear outer face
PLINTH_Y0 = BAR_Y0 - 2.450                  # 12.4375 veranda slab edge (50 beyond col face)

# ------------------------------------------------------- AMENITY PAVILION --
# common room | laundry | accessible WC + cleaner's store
PAV_GX = [2.400, 8.400, 10.800, 12.900]
PAV_GY = [1.800, 6.000, 7.200]          # south wall, north wall, canopy cols
PAV_X0, PAV_X1 = PAV_GX[0] - T_EXT / 2, PAV_GX[-1] + T_EXT / 2
PAV_Y0, PAV_Y1 = PAV_GY[0] - T_EXT / 2, PAV_GY[1] + T_EXT / 2

# ------------------------------------------------------------- SECURITY ----
SEC = (15.40, 0.60, 17.80, 3.00)        # x0,y0,x1,y1 outer faces

# ------------------------------------------------------ GATES & PARKING ----
PED_GATE = (13.50, 15.00)               # x-range on south boundary
VEH_GATE = (18.75, 23.25)               # 4.5 m sliding gate
AISLE = (18.00, 0.00, 24.00, 9.60)
BAYS = [  # x0, y0, x1, y1, label
    (24.00, 1.90, 29.00, 4.40, "P1"),
    (24.00, 4.40, 29.00, 6.90, "P2"),
    (24.00, 6.90, 29.00, 10.50, "P3"),   # accessible: 2.4 bay + 1.2 transfer
]
REFUSE = (24.50, 0.45, 28.50, 1.75)     # clear of the sliding-gate track
BIKES = (15.40, 3.60, 17.80, 5.40)

# ramp: 1:12, 450 rise -> 5.4 m, parallel to veranda edge, bottom at east
RAMP_W = 1.500
RAMP_Y0, RAMP_Y1 = PLINTH_Y0 - RAMP_W, PLINTH_Y0
RAMP_TOP_LANDING = (19.20, 20.70)
RAMP_RUN = (20.70, 26.10)
RAMP_BOT_LANDING = (26.10, 27.60)


# ------------------------------------------------------- TYPICAL UNIT ------
# Local unit coordinates: u = 0 on left party-wall grid, u = 4.2 on right
# party-wall grid; v = 0 on front-wall grid (B), v = 7.5 on rear-wall grid (C)
# "Standard" unit = wet core (kitchen + bath) on the RIGHT (east).
# Units alternate standard / mirrored so wet cores share a party wall.
IL, IR = T_EXT / 2, UNIT_W - T_EXT / 2          # inner faces  0.1125 / 4.0875
IF, IB = T_EXT / 2, UNIT_D - T_EXT / 2          # 0.1125 / 7.3875

BATH_W, BATH_D = 1.600, 2.250                   # clear
BATH_U0 = IR - BATH_W                           # 2.4875
BATH_V0 = IB - BATH_D                           # 5.1375
PART_U = (BATH_U0 - T_INT, BATH_U0)             # bath west partition
PART_V = (BATH_V0 - T_INT, BATH_V0)             # bath south partition

@dataclass
class Opening:
    tag: str
    wall: str      # 'front' | 'rear' | 'bathS'
    u0: float      # start along wall (local u)
    u1: float
    sill: float    # above FFL
    head: float    # above FFL
    kind: str      # 'door' | 'window' | 'louvre' | 'slide'
    hinge: str = "" # for doors: 'L' or 'R' (as seen in plan, local u)

UNIT_OPENINGS = [
    Opening("D1", "front", 3.0375, 3.9375, 0.0, DOOR_H, "door", "R"),
    Opening("W1", "front", 0.6125, 2.4125, 0.900, DOOR_H, "window"),
    Opening("W2", "rear", 0.4625, 1.9625, 1.050, DOOR_H, "window"),
    Opening("W3", "rear", 2.9875, 3.5875, 1.800, 2.400, "louvre"),
    Opening("D2", "bathS", 3.1375, 3.9375, 0.0, DOOR_H, "slide"),
]

# furniture (local u0, v0, u1, v1, kind, label)
UNIT_FURN = [
    (0.1125, 5.4375, 1.4625, 7.3875, "bed", "BED 1350x1950"),
    (1.5125, 6.9375, 1.9125, 7.3375, "nightstand", ""),
    (0.1125, 3.7125, 1.4125, 4.0125, "shelf", "OPEN SHELVES"),       # living side
    (0.1125, 4.0125, 1.4125, 4.6125, "wardrobe", "WARDROBE"),        # bed side
    (3.4875, 1.4125, 4.0875, 3.8125, "kitchen", "KITCHENETTE"),
    (0.1125, 1.2500, 0.9125, 2.7500, "sofa", ""),
    (1.1500, 1.7000, 1.6000, 2.3000, "table", ""),
    (0.8125, 0.1125, 2.0125, 0.6625, "desk", ""),
    (2.2500, 2.5000, 2.9500, 3.2000, "dining", ""),
]
# wet-room bathroom fittings
BATH_SHOWER_V = IB - 0.900                      # shower zone v >= 6.4875
WC = (IR, 5.950)                                # pan against right wall
BASIN = (BATH_U0, 5.500)                        # basin on bath left wall


# ------------------------------------------------------------ ROOFS --------
def roof_bar():
    """Hipped roof over units + veranda."""
    x0, x1 = BAR_X0 - EAVE, BAR_X1 + EAVE
    y0 = GRID_Y["A"] - COL / 2 - EAVE
    y1 = BAR_Y1 + EAVE
    return x0, y0, x1, y1

def roof_pav():
    x0, x1 = PAV_X0 - EAVE, PAV_X1 + EAVE
    y0 = PAV_Y0 - EAVE
    y1 = PAV_GY[2] + COL / 2 + EAVE
    return x0, y0, x1, y1

TAN = math.tan(math.radians(PITCH))

def ridge_level_bar():
    # roof plane springs from wall-plate level at outer support faces
    span = BAR_Y1 - (GRID_Y["A"] - COL / 2)     # 10.125
    return LV_WALLPLATE + span / 2 * TAN


# ------------------------------------------------- HELPERS / SCHEDULES -----
def unit_origin(i):
    """Global (x,y) of the local unit origin for unit i (1..6) and mirror flag.
    Units 1,3,5 standard (wet core east); 2,4,6 mirrored (wet core west)."""
    x = GRID_X[i - 1]
    mirrored = (i % 2 == 0)
    return x, GRID_Y["B"], mirrored

def to_global(i, u, v):
    x, y, m = unit_origin(i)
    return (x + (UNIT_W - u) if m else x + u), y + v

TYPICAL_UNIT = 3          # drawn on the 1:50 sheet (grids 3-4, standard hand)
ACCESSIBLE_UNIT = 6       # east end, nearest ramp + accessible bay

def areas():
    unit_gross = UNIT_W * (BAR_Y1 - BAR_Y0)
    unit_net = (IR - IL) * (IB - IF)
    veranda = UNIT_W * VERANDA
    bar = (BAR_X1 - BAR_X0) * (BAR_Y1 - BAR_Y0)
    ver_all = (BAR_X1 - BAR_X0) * (BAR_Y0 - PLINTH_Y0)
    pav = (PAV_X1 - PAV_X0) * (PAV_Y1 - PAV_Y0)
    pav_canopy = (PAV_X1 - PAV_X0) * (PAV_GY[2] + COL / 2 - PAV_Y1)
    sec = (SEC[2] - SEC[0]) * (SEC[3] - SEC[1])
    bikes = (BIKES[2] - BIKES[0]) * (BIKES[3] - BIKES[1])
    refuse = (REFUSE[2] - REFUSE[0]) * (REFUSE[3] - REFUSE[1])
    ramp = (RAMP_BOT_LANDING[1] - RAMP_TOP_LANDING[0]) * RAMP_W
    pergola = PERGOLA[2] * PERGOLA[3]
    built = bar + ver_all + pav + pav_canopy + sec + bikes + refuse + ramp + pergola
    return dict(unit_gross=unit_gross, unit_net=unit_net, veranda=veranda,
                bar=bar, veranda_all=ver_all, pavilion=pav,
                pav_canopy=pav_canopy, security=sec, bikes=bikes,
                refuse=refuse, ramp=ramp, pergola=pergola, built=built,
                coverage=built / SITE_AREA)

# drainage / existing ground (ASSUMED - no survey supplied with the brief)
def existing_level(y):
    """Existing ground falls gently north -> south towards the road drain."""
    return -0.10 + 0.50 * (y / SITE_D)        # +0.40 at north boundary, -0.10 at road
TANK = (1.25, 4.20, 0.95)       # rainwater tank centre x, y, radius (10 000 L) beside laundry
SOAKAWAY = (28.85, 23.70, 0.75) # soakaway pit (overflow), NE corner

# section cut lines (global) - shared by plans and section sheets
SEC_A_X = 12.000      # A-A : north-south through typical unit 3 (living window -> bed -> rear window)
SEC_B_Y = 20.600      # B-B : east-west through all units (bathrooms + sleeping zones)

# courtyard pergola: x, y, w, d
PERGOLA = (5.40, 8.40, 4.20, 2.70)

# ----------------------------------------------------- PER-UNIT VARIANTS ---
@dataclass
class UnitSpec:
    accessible: bool
    bath_v0: float          # bath clear south face (local v)
    part_v: tuple           # bath south partition (local v range)
    shower_v: float         # start of level-access shower zone
    wc: tuple               # WC pan centre on the wall (u, v)
    basin: tuple            # basin wall position (u, v)
    bed_w: float
    d2: tuple               # bathroom sliding-door opening (u0, u1)


def unit_spec(i):
    """Unit 6 is the accessible variant: longer bathroom (1500 turning circle,
    WC near the door with grab rails, 900 slider), 1200 bed for transfer space."""
    if i == ACCESSIBLE_UNIT:
        bv0 = IB - 2.700
        return UnitSpec(True, bv0, (bv0 - T_INT, bv0), IB - 0.900, (IR, bv0 + 0.320),
                        (BATH_U0, 6.000), 1.200, (3.0875, 3.9875))
    return UnitSpec(False, BATH_V0, PART_V, BATH_SHOWER_V, WC, BASIN, 1.350, (3.1375, 3.9375))


def unit_openings(i):
    sp = unit_spec(i)
    out = []
    for op in UNIT_OPENINGS:
        if op.tag == "D2":
            op = Opening("D2", "bathS", sp.d2[0], sp.d2[1], 0.0, DOOR_H, "slide")
        out.append(op)
    return out


# ------------------------------------------------- PAVILION / SECURITY -----
# rectangles are (x0, y0, x1, y1) in site coordinates, openings are
# (wall-line, axis, a0, a1, sill, head, kind, label)
PAV_WC_SPLIT = PAV_GY[1] - T_EXT / 2 - 2.200          # WC clear depth 2.2 m from north wall
PAV_OPENINGS = [
    # common room
    ("y", PAV_GY[1], 4.200, 6.600, 0.0, 2.400, "slide", "glazed sliding doors 2400"),
    ("y", PAV_GY[0], 3.300, 4.800, 1.500, 2.400, "high", "high-level window"),
    ("y", PAV_GY[0], 6.000, 7.500, 1.500, 2.400, "high", "high-level window"),
    ("y", PAV_GY[1], 2.900, 3.900, 0.900, 2.400, "window", ""),
    ("y", PAV_GY[1], 6.900, 7.900, 0.900, 2.400, "window", ""),
    # laundry
    ("y", PAV_GY[1], 9.600, 10.500, 0.0, 2.100, "door", "R"),
    ("y", PAV_GY[1], 8.700, 9.300, 1.200, 2.400, "window", ""),
    ("y", PAV_GY[0], 9.000, 10.200, 1.500, 2.400, "high", ""),
    # accessible WC (door opens OUT onto canopy) + store (door on east wall)
    ("y", PAV_GY[1], 11.300, 12.200, 0.0, 2.100, "door_out", "L"),
    ("x", PAV_GX[3], 2.100, 2.900, 0.0, 2.100, "door_out", "S"),
    ("x", PAV_GX[3], 4.400, 5.000, 1.800, 2.400, "high", ""),
]
SEC_OPENINGS = [   # security post: door N, windows W, E, S (all-round watch)
    ("y", SEC[3] - T_EXT / 2, 16.500, 17.300, 0.0, 2.100, "door", "R"),
    ("x", SEC[0] + T_EXT / 2, 1.200, 2.400, 0.900, 2.100, "window", ""),
    ("x", SEC[2] - T_EXT / 2, 1.200, 2.400, 0.900, 2.100, "window", ""),
    ("y", SEC[1] + T_EXT / 2, 16.000, 17.200, 0.900, 2.100, "window", ""),
]

# ------------------------------------------------------- SITE WORKS --------
BWALL_T = 0.225                     # boundary wall (2.1 m on W, N, E; 0.9 m + railing to road)
BWALL_H, FRONT_H = 2.100, 0.900
STEP_PROJ = 2 * TREAD               # 3 risers -> 2 goings in front of the plinth edge
STEPS = [(2.400, 4.200), (13.350, 15.150)]     # x-ranges of veranda steps (south facing)
LV_REAR = 0.150                     # graded rear strip
LV_GATE = -0.050                    # forecourt at the gates (falls to road drain)

# paved walks (x0, y0, x1, y1) at courtyard level
PATHS = [
    (PED_GATE[0], BWALL_T, PED_GATE[1], PLINTH_Y0 - STEP_PROJ),     # gate -> central steps
    (PED_GATE[1], BWALL_T, AISLE[0], 6.000),                      # forecourt (security, bikes)
    (PAV_X0, PAV_GY[2] + COL / 2, PED_GATE[0], 8.100),            # walk along pavilion canopy
    (STEPS[0][0], 8.100, STEPS[0][1], PLINTH_Y0 - STEP_PROJ),      # walk to west steps
    (PED_GATE[1], AISLE[3], RAMP_BOT_LANDING[1], RAMP_Y0),        # to ramp foot / accessible bay
]
# trees: x, y, canopy radius (m)
TREES = [
    (1.05, 16.60, 1.55), (1.05, 20.80, 1.55), (1.05, 9.50, 1.40),     # west: shade end wall
    (11.10, 9.70, 2.30), (16.70, 8.30, 1.70),                         # courtyard shade
    (28.95, 12.70, 1.40), (28.95, 16.70, 1.50), (28.95, 20.80, 1.50), # east: shade end wall
    (4.20, 0.85, 1.05), (8.40, 0.85, 1.05), (11.90, 0.85, 1.05),      # road buffer
]

# ------------------------------------------------------ CONSTRUCTION -------
ROOF_T = 0.200          # rafter + purlin + sheet build-up (vertical)
FOUND_D = -0.900        # underside of strip footing
FOUND_W, FOUND_T = 0.675, 0.225
SLAB_T = 0.150          # oversite concrete on hardcore
RING_BEAM = 0.225       # depth of ring beam under wall plate


if __name__ == "__main__":
    for k, v in areas().items():
        print(f"{k:12s} {v:8.2f}")
    print("ridge bar", round(ridge_level_bar(), 3))
