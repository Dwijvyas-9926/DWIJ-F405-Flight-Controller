"""Generate the KiCad 7 project (hierarchical schematic + project symbol library) from design.py."""
import math, os, re, uuid, json, collections
from sexp import load_lib, flatten, pins
import design
import layout
G = 2.54

PROJ = "fc_v1"
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KLIB = "/usr/share/kicad/symbols/"
U = lambda: str(uuid.uuid4())
ROOT_UUID = "a1f0c3d2-0001-4000-8000-000000000001"

# ------------------------------------------------------------------ custom symbols
def pin(etype, x, y, ang, name, num, length=2.54, hide=False):
    return (f'(pin {etype} line (at {x} {y} {ang}) (length {length}){" hide" if hide else ""} '
            f'(name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))')

def box_symbol(name, ref, value, fp, ds, left, right, bottom, w=12.7, desc=""):
    """left/right: list of (num,name,etype) top->bottom; bottom: list placed along bottom edge."""
    n = max(len(left), len(right))
    h = (n + 1) * 2.54
    top = round(math.ceil(h / 2 / 2.54) * 2.54, 2)
    bot = -top
    ps = []
    for i, (num, nm, et) in enumerate(left):
        ps.append(pin(et, -w - 2.54, round(top - 2.54 * (i + 1), 2), 0, nm, num))
    for i, (num, nm, et) in enumerate(right):
        ps.append(pin(et, w + 2.54, round(top - 2.54 * (i + 1), 2), 180, nm, num))
    for i, (num, nm, et) in enumerate(bottom):
        ps.append(pin(et, round(-((len(bottom) - 1) * 2.54) / 2 + 2.54 * i, 2), bot - 2.54, 90, nm, num))
    return f'''(symbol "{name}" (in_bom yes) (on_board yes)
    (property "Reference" "{ref}" (at {-w} {top + 1.27} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Value" "{value}" (at {-w} {bot - 5.08} 0) (effects (font (size 1.27 1.27)) (justify left)))
    (property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "{ds}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "ki_description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "{name}_0_1" (rectangle (start {-w} {top}) (end {w} {bot}) (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "{name}_1_1" {" ".join(ps)})
  )'''

def custom_symbols():
    out = {}
    out["ICM-42688-P"] = box_symbol(
        "ICM-42688-P", "U", "ICM-42688-P", "Package_LGA:Bosch_LGA-14_3x2.5mm_P0.5mm",
        "https://invensense.tdk.com/download-pdf/icm-42688-p-datasheet/",
        left=[("8", "VDD", "power_in"), ("5", "VDDIO", "power_in"), ("12", "AP_CS", "input"),
              ("13", "AP_SCLK", "input"), ("14", "AP_SDI", "input"), ("1", "AP_SDO", "tri_state")],
        right=[("4", "INT1", "output"), ("9", "INT2/FSYNC", "bidirectional"), ("2", "RESV", "passive"),
               ("3", "RESV", "passive"), ("7", "RESV", "passive"), ("10", "RESV", "passive"), ("11", "RESV", "passive")],
        bottom=[("6", "GND", "power_in")], desc="6-axis IMU, LGA-14 2.5x3 mm. Pins per TDK DS-000347 Table 10")
    out["DPS310"] = box_symbol(
        "DPS310", "U", "DPS310", "Package_LGA:Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering",
        "https://www.infineon.com/dgdl/Infineon-DPS310-DataSheet-v01_02-EN.pdf",
        left=[("8", "VDD", "power_in"), ("6", "VDDIO", "power_in"), ("2", "CSB", "input")],
        right=[("3", "SDI/SDA", "bidirectional"), ("4", "SCK/SCL", "input"), ("5", "SDO/ADDR", "bidirectional")],
        bottom=[("1", "GND", "power_in"), ("7", "GND", "power_in")], desc="Barometric pressure sensor, LGA-8 2.0x2.5 mm")
    reg = load_lib(KLIB + "Regulator_Linear.kicad_sym")
    t = flatten(reg, "LP5907MFX-1.2", "TPS7A2033PDBV")
    t = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "TPS7A2033PDBVR"', t)
    t = re.sub(r'\(property "Datasheet" "[^"]*"', '(property "Datasheet" "https://www.ti.com/lit/ds/symlink/tps7a20.pdf"', t)
    t = re.sub(r'\(property "Footprint" "[^"]*"', '(property "Footprint" "Package_TO_SOT_SMD:SOT-23-5"', t)
    t = re.sub(r'\(property "ki_description" "(?:[^"\\]|\\.)*"', '(property "ki_description" "300mA ultra-low-noise LDO, 3.3V, SOT-23-5 (1 IN, 2 GND, 3 EN, 4 NC, 5 OUT)"', t)
    out["TPS7A2033PDBV"] = t
    pwr = load_lib(KLIB + "power.kicad_sym")
    base = flatten(pwr, "+3V3")
    for net in ["+3V3_SENS", "VSYS", "VIN_5V", "VDDA"]:
        s = base.replace('"+3V3_', f'"{net}_').replace('(symbol "+3V3"', f'(symbol "{net}"', 1)
        s = s.replace('(property "Value" "+3V3"', f'(property "Value" "{net}"')
        s = s.replace('(name "+3V3"', f'(name "{net}"')
        s = re.sub(r'\(property "ki_description" "(?:[^"\\]|\\.)*"', lambda m: f'(property "ki_description" "Power symbol, global net {net}"', s)
        out[net] = s
    return out

CUSTOM = custom_symbols()

def get_symbol(lib, name):
    if lib == PROJ:
        return CUSTOM[name]
    return flatten(load_lib(KLIB + lib + ".kicad_sym"), name)

def libsym_for_sch(lib, name):
    s = get_symbol(lib, name)
    return s.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)

# ------------------------------------------------------------------ geometry
def rot_pt(x, y, r):
    """lib coords (y up) -> schematic offset (y down) with CCW rotation r."""
    sx, sy = x, -y
    t = math.radians(r)
    return (round(sx * math.cos(t) + sy * math.sin(t), 4), round(-sx * math.sin(t) + sy * math.cos(t), 4))

def pin_offset(x, y, r, mirror=False):
    if mirror:
        x = -x
    return rot_pt(x, y, r)

def outward(ang, r, mirror=False):
    if mirror:
        ang = (180 - ang) % 360
    """Direction (in schematic, y down) pointing away from the symbol body at a pin's connection point."""
    a = (ang + r) % 360          # lib-angle of pin body direction
    # the pin line runs from the connection point toward the body in direction a (lib coords).
    # outward is the opposite direction.
    o = (a + 180) % 360
    return {0: "R", 90: "U", 180: "L", 270: "D"}[o]

def fmt(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")

# ------------------------------------------------------------------ net classification
sheet_nets = collections.defaultdict(set)
for sh in design.SHEETS:
    for p in sh["parts"]:
        for n in p["nets"].values():
            if n != "NC" and n not in design.POWER_NETS:
                sheet_nets[n].add(sh["file"])
GLOBAL = {n for n, s in sheet_nets.items() if len(s) > 1}

# ------------------------------------------------------------------ writers
def label(net, x, y, d):
    ang = {"R": 0, "U": 90, "L": 180, "D": 270}[d]
    just = "left" if d in ("R", "U") else "right"
    if net in GLOBAL:
        return (f'  (global_label "{net}" (shape bidirectional) (at {fmt(x)} {fmt(y)} {ang}) (fields_autoplaced)\n'
                f'    (effects (font (size 1.27 1.27)) (justify {just}))\n    (uuid "{U()}")\n'
                f'    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {fmt(x)} {fmt(y)} 0)\n'
                f'      (effects (font (size 1.27 1.27)) (justify {just}) hide))\n  )\n')
    return (f'  (label "{net}" (at {fmt(x)} {fmt(y)} {ang}) (fields_autoplaced)\n'
            f'    (effects (font (size 1.27 1.27)) (justify {just} bottom))\n    (uuid "{U()}")\n  )\n')

pwr_counter = [0]
def power_symbol(net, x, y, d, path):
    lib, name = design.POWER_NETS[net]
    if net == "GND":
        rot = {"D": 0, "U": 180, "R": 90, "L": 270}[d]
    else:
        rot = {"U": 0, "D": 180, "L": 90, "R": 270}[d]
    pwr_counter[0] += 1
    ref = f"#PWR{pwr_counter[0]:03d}"
    tx, ty = {"U": (0, -3.3), "D": (0, 3.6), "L": (-4.6, 0), "R": (4.6, 0)}[d]
    return symbol_instance(dict(ref=ref, lib=lib, sym=name, value=net, fp="", pos=(x, y), rot=rot, virtual=True,
                                text=((x, y), (x + tx, y + ty))), path), (lib, name)

def prop(name, val, x, y, hide=False, ang=0):
    return (f'    (property "{name}" "{val}" (at {fmt(x)} {fmt(y)} {ang})\n'
            f'      (effects (font (size 1.27 1.27)){" hide" if hide else ""})\n    )\n')

def prop_j(name, val, x, y, hide, ang=0, just="left"):
    return (f'    (property "{name}" "{val}" (at {fmt(x)} {fmt(y)} {ang})\n'
            f'      (effects (font (size 1.27 1.27)) (justify {just}){" hide" if hide else ""})\n    )\n')

def symbol_instance(p, path):
    lib, name = p["lib"], p["sym"]
    x, y = p["pos"]; r = p.get("rot", 0)
    virtual = p.get("virtual", False)
    mir = p.get("mirror", False)
    s = (f'  (symbol (lib_id "{lib}:{name}") (at {fmt(x)} {fmt(y)} {r}){" (mirror y)" if mir else ""} (unit 1)\n'
         f'    (in_bom {"no" if virtual or p.get("inbom") is False else "yes"}) (on_board {"no" if virtual else "yes"}) (dnp no)\n'
         f'    (uuid "{U()}")\n')
    ps_ = pins(get_symbol(lib, name))
    offs = [pin_offset(q["x"], q["y"], r, mir) for q in ps_]
    ang = 90 if r in (90, 270) else 0          # field angles are relative to the symbol: keep text horizontal
    vertical2 = len(offs) == 2 and abs(offs[0][0] - offs[1][0]) < 0.01 and not name.startswith("Conn_")
    horizontal2 = len(offs) == 2 and abs(offs[0][1] - offs[1][1]) < 0.01 and not name.startswith("Conn_")
    T = p.get("text") or (layout.TEXT.get(p["ref"]) and tuple((x + a * G, y + b * G) for a, b in layout.TEXT[p["ref"]]))
    if T:
        (rx, ry), (vx, vy) = T
        s += prop("Reference", p["ref"], rx, ry, hide=virtual, ang=ang)
        s += prop("Value", p["value"], vx, vy, hide=(name == "PWR_FLAG"), ang=ang)
    elif name == "PWR_FLAG":
        s += prop("Reference", p["ref"], x, y, hide=True)
        s += prop("Value", p["value"], x, y - 3.0, hide=True)
    elif name == "TestPoint":
        s += prop("Reference", p["ref"], x, y - 3.6, hide=False)
        s += prop("Value", p["value"], x, y - 5.8, hide=False)
    elif vertical2:
        jj = "right" if r in (90, 180) else "left"
        s += prop_j("Reference", p["ref"], x + 2.0, y - 1.0, virtual, ang, jj)
        s += prop_j("Value", p["value"], x + 2.0, y + 1.6, False, ang, jj)
    elif horizontal2:
        s += prop("Reference", p["ref"], x, y - 2.3, hide=virtual, ang=ang)
        s += prop("Value", p["value"], x, y + 2.6, hide=False, ang=ang)
    else:
        ys = [o[1] for o in offs] or [0]
        s += prop("Reference", p["ref"], x, y + min(ys) - 6.35, hide=virtual, ang=ang)
        s += prop("Value", p["value"], x, y + min(ys) - 3.81, hide=False, ang=ang)
    s += prop("Footprint", p.get("fp", ""), x, y, hide=True)
    s += prop("Datasheet", p.get("ds", ""), x, y, hide=True)
    for key, pk in (("mpn", "MPN"), ("lcsc", "LCSC"), ("lcsc", "Supplier Part"), ("lcsc", "LCSC Part"), ("lcsc", "JLCPCB Part #"), ("assembly", "Assembly"), ("note", "Note")):
        if p.get(key):
            s += prop(pk, p[key], x, y, hide=True)
    if p.get("lcsc"):
        s += prop("Supplier", "LCSC", x, y, hide=True)
    for pn in pins(get_symbol(lib, name)):
        s += f'    (pin "{pn["num"]}" (uuid "{U()}"))\n'
    s += (f'    (instances\n      (project "{PROJ}"\n        (path "{path}"\n'
          f'          (reference "{p["ref"]}") (unit 1)\n        )\n      )\n    )\n  )\n')
    return s

def text_note(x, y, txt):
    txt = txt.replace('"', "'").replace("\n", "\\n")
    return f'  (text "{txt}" (at {x} {y} 0)\n    (effects (font (size 1.5 1.5)) (justify left top))\n    (uuid "{U()}")\n  )\n'

def write_sheet(sh, sheet_uuid, page):
    path = f"/{ROOT_UUID}/{sheet_uuid}"
    used = set(); body = ""
    F = sh["file"]
    OX, OY = layout.OFFSET.get(F, (0, 0))
    for n in sh.get("notes", []):
        body += text_note(*n)
    for nx, ny, nt in layout.NOTES.get(F, []):
        body += f'  (text "{nt}" (at {fmt((nx + OX) * G)} {fmt((ny + OY) * G)} 0)\n    (effects (font (size 1.27 1.27)) (justify left bottom))\n    (uuid "{U()}")\n  )\n'
    # ---- placement overrides
    parts = []
    for p in sh["parts"]:
        p = dict(p)
        if p["ref"] in layout.PLACE:
            t = layout.PLACE[p["ref"]]
            p["pos"] = (round((t[0] + OX) * G, 4), round((t[1] + OY) * G, 4)); p["rot"] = t[2]
            p["mirror"] = len(t) > 3 and t[3] == "mirror"
        parts.append(p)
    # ---- pin coordinates
    pinpos = {}; pininfo = []
    for p in parts:
        sym = get_symbol(p["lib"], p["sym"]); r = p.get("rot", 0); x0, y0 = p["pos"]
        for pn in pins(sym):
            net = p["nets"].get(pn["num"])
            if net is None:
                raise SystemExit(f'{p["ref"]}: pin {pn["num"]} ({pn["name"]}) has no net assignment')
            dx, dy = pin_offset(pn["x"], pn["y"], r, p.get("mirror", False))
            X, Y = round(x0 + dx, 4), round(y0 + dy, 4)
            pinpos[f'{p["ref"]}.{pn["num"]}'] = (X, Y)
            pininfo.append((p, pn, net, X, Y))
        missing = set(p["nets"]) - {pn["num"] for pn in pins(sym)}
        if missing:
            raise SystemExit(f'{p["ref"]}: nets given for non-existent pins {missing}')
    def P(pt):
        if isinstance(pt, str):
            return pinpos[pt]
        return (round((pt[0] + OX) * G, 4), round((pt[1] + OY) * G, 4))
    # ---- explicit wires / power / labels
    segs = []
    for poly in layout.WIRES.get(F, []):
        pts = [P(q) for q in poly]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                if a[0] != b[0] and a[1] != b[1]:
                    raise SystemExit(f"{F}: diagonal wire {a}->{b}")
                segs.append((a, b))
    pwr = [(n, P(q), d) for n, q, d in layout.PWR.get(F, [])]
    lbl = [(n, P(q), d) for n, q, d in layout.LBL.get(F, [])]
    # every point something connects at
    cpoints = set(pinpos[k] for k in pinpos) | {q for _, q, _ in pwr} | {q for _, q, _ in lbl}
    for a, b in segs:
        cpoints.add(a); cpoints.add(b)
    def inside(pt, a, b):
        if a[0] == b[0] == pt[0]:
            return min(a[1], b[1]) < pt[1] < max(a[1], b[1])
        if a[1] == b[1] == pt[1]:
            return min(a[0], b[0]) < pt[0] < max(a[0], b[0])
        return False
    # split segments at every connection point lying inside them
    changed = True
    while changed:
        changed = False; out = []
        for a, b in segs:
            hit = next((q for q in cpoints if inside(q, a, b)), None)
            if hit:
                out += [(a, hit), (hit, b)]; changed = True
            else:
                out.append((a, b))
        segs = out
    segs = list(dict.fromkeys(segs))
    wired = set()
    for a, b in segs:
        wired.add(a); wired.add(b)
    wired |= {q for _, q, _ in pwr} | {q for _, q, _ in lbl}
    # pins touching another part's pin count as wired
    owner = collections.defaultdict(set)
    for p, pn, net, X, Y in pininfo:
        owner[(X, Y)].add(p["ref"])
    # junction dots
    deg = collections.Counter()
    for a, b in segs:
        deg[a] += 1; deg[b] += 1
    for q, refs in owner.items():
        deg[q] += len(refs)
    for _, q, _ in pwr + lbl:
        deg[q] += 1
    for q, n in deg.items():
        if n >= 3 and q in wired:
            body += f'  (junction (at {fmt(q[0])} {fmt(q[1])}) (diameter 0) (color 0 0 0 0) (uuid "{U()}"))\n'
    for a, b in segs:
        body += f'  (wire (pts (xy {fmt(a[0])} {fmt(a[1])}) (xy {fmt(b[0])} {fmt(b[1])})) (stroke (width 0) (type default)) (uuid "{U()}"))\n'
    for n, q, d in pwr:
        inst, libname = power_symbol(n, q[0], q[1], d, path); used.add(libname); body += inst
    for n, q, d in lbl:
        body += label(n, q[0], q[1], d)
    # ---- symbols + fallback stubs for anything not wired
    for p in parts:
        used.add((p["lib"], p["sym"]))
        body += symbol_instance(p, path)
    placed = set()
    for p, pn, net, X, Y in pininfo:
        key = (p["ref"], X, Y)
        if key in placed:
            continue
        placed.add(key)
        if net == "NC":
            body += f'  (no_connect (at {fmt(X)} {fmt(Y)}) (uuid "{U()}"))\n'
            continue
        if (X, Y) in wired or len(owner[(X, Y)]) > 1:
            continue
        r = p.get("rot", 0)
        d = "D" if (p.get("virtual") and p["sym"] == "PWR_FLAG") else outward(pn["ang"], r, p.get("mirror", False))
        if not p.get("virtual"):
            L = 5.08
            ex, ey = {"R": (L, 0), "L": (-L, 0), "U": (0, -L), "D": (0, L)}[d]
            X2, Y2 = round(X + ex, 4), round(Y + ey, 4)
            body += f'  (wire (pts (xy {fmt(X)} {fmt(Y)}) (xy {fmt(X2)} {fmt(Y2)})) (stroke (width 0) (type default)) (uuid "{U()}"))\n'
            X, Y = X2, Y2
        if net in design.POWER_NETS:
            inst, libname = power_symbol(net, X, Y, d, path)
            used.add(libname); body += inst
        else:
            body += label(net, X, Y, d)
    libs = "".join("    " + libsym_for_sch(l, n).replace("\n", "\n    ") + "\n" for l, n in sorted(used))
    txt = (f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid "{U()}")\n\n  (paper "{layout.PAPER.get(sh["file"], sh["paper"])}")\n\n'
           f'  (title_block\n    (title "DWIJ-F405 V1 - {sh["name"]}")\n    (date "2026-11-25")\n    (rev "V1-draft")\n'
           f'    (company "Nishit")\n    (comment 1 "Generated from tools/design.py - edit there, regenerate")\n  )\n\n'
           f'  (lib_symbols\n{libs}  )\n\n{body})\n')
    open(os.path.join(OUT, sh["file"]), "w").write(txt)

def write_root(sheets):
    body = ""; x = 25.4; y = 40
    for i, (sh, su) in enumerate(sheets):
        col, row = i % 4, i // 4
        X, Y = 25.4 + col * 95, 50 + row * 60
        body += (f'  (sheet (at {X} {Y}) (size 76.2 38.1) (fields_autoplaced)\n'
                 f'    (stroke (width 0.1524) (type solid))\n    (fill (color 0 0 0 0.0000))\n    (uuid "{su}")\n'
                 f'    (property "Sheetname" "{sh["name"]}" (at {X} {Y - 0.7} 0)\n      (effects (font (size 1.27 1.27)) (justify left bottom))\n    )\n'
                 f'    (property "Sheetfile" "{sh["file"]}" (at {X} {Y + 38.7} 0)\n      (effects (font (size 1.27 1.27)) (justify left top))\n    )\n'
                 f'    (instances\n      (project "{PROJ}"\n        (path "/{ROOT_UUID}" (page "{i + 2}"))\n      )\n    )\n  )\n')
    note = text_note(25.4, 30, "DWIJ-F405 V1 flight controller - hierarchical schematic (8 sheets).\nInter-sheet signals use global labels; power nets use power symbols.\n70 x 40 mm, 2-layer, 1.6 mm FR-4, no mounting holes. External 5 V BEC. Betaflight first.")
    txt = (f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid "{ROOT_UUID}")\n\n  (paper "A3")\n\n'
           f'  (title_block\n    (title "DWIJ-F405 V1 - Top level")\n    (date "2026-11-25")\n    (rev "V1-draft")\n    (company "Nishit")\n  )\n\n'
           f'  (lib_symbols\n  )\n\n{note}{body}\n  (sheet_instances\n    (path "/" (page "1"))\n  )\n)\n')
    open(os.path.join(OUT, f"{PROJ}.kicad_sch"), "w").write(txt)

def write_project_files():
    lib = "(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n  " + "\n  ".join(CUSTOM.values()) + "\n)\n"
    open(os.path.join(OUT, f"{PROJ}.kicad_sym"), "w").write(lib)
    open(os.path.join(OUT, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (lib (name "fc_v1")(type "KiCad")(uri "${KIPRJMOD}/fc_v1.kicad_sym")(options "")(descr "DWIJ-F405 project symbols"))\n)\n')
    pro = {"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
           "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
           "sheets": [], "text_variables": {}}
    open(os.path.join(OUT, f"{PROJ}.kicad_pro"), "w").write(json.dumps(pro, indent=2))

if __name__ == "__main__":
    sheets = [(sh, f"b2e0c3d2-0002-4000-8000-{i + 1:012d}") for i, sh in enumerate(design.SHEETS)]
    for i, (sh, su) in enumerate(sheets):
        write_sheet(sh, su, i + 2)
    write_root(sheets)
    write_project_files()
    print("global nets:", sorted(GLOBAL))
    print("wrote", len(sheets), "sheets to", OUT)
