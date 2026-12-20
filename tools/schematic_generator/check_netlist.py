"""
Scripted electrical-rule check on the netlist that KiCad itself exported (kicad-cli sch export netlist).
KiCad 7's CLI has no ERC command, so these checks re-implement the important ERC rules and also
verify every pin against the design table in design.py.
"""
import collections, os, sys, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
import design

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tree = ET.parse(os.path.join(ROOT, "fc_v1.xml"))
findings = []   # (severity, rule, message)
def add(sev, rule, msg): findings.append((sev, rule, msg))

# ---- actual connectivity from KiCad
comps = {c.get("ref"): c for c in tree.iter("comp")}
nets = []
for n in tree.iter("net"):
    nodes = [(nd.get("ref"), nd.get("pin"), nd.get("pintype") or "", nd.get("pinfunction") or "") for nd in n.iter("node")]
    nets.append((n.get("name"), nodes))
pin_to_net = {}
for name, nodes in nets:
    for ref, pin, ptype, pfun in nodes:
        pin_to_net[(ref, pin)] = name

def short(name):
    return name.split("/")[-1]

# ---- expected connectivity from design.py (physical parts only)
expected = collections.defaultdict(set); nc_pins = []
virtual_flags = collections.defaultdict(list)
for sh in design.SHEETS:
    for p in sh["parts"]:
        if p.get("virtual"):
            virtual_flags[p["nets"]["1"]].append(p["ref"]); continue
        for pin, net in p["nets"].items():
            if net == "NC": nc_pins.append((p["ref"], pin))
            else: expected[net].add((p["ref"], pin))

# 1. every expected net is exactly one KiCad net with exactly the expected pins
for net, members in sorted(expected.items()):
    actual_names = {pin_to_net.get(m) for m in members}
    if None in actual_names:
        missing = [m for m in members if m not in pin_to_net]
        add("ERROR", "pin-missing", f"{net}: pins absent from KiCad netlist: {missing}")
        continue
    if len(actual_names) != 1:
        add("ERROR", "net-split", f"{net}: design net is split across KiCad nets {sorted(actual_names)}")
        continue
    kname = actual_names.pop()
    knodes = {(r, p) for nm, nodes in nets if nm == kname for r, p, *_ in nodes}
    extra = knodes - members
    if extra:
        add("ERROR", "net-merge", f"{net}: KiCad net '{kname}' also contains {sorted(extra)}")
    if short(kname) != net:
        add("WARN", "net-name", f"{net}: KiCad named it '{kname}'")

# 2. NC pins must be alone on an 'unconnected' net
for ref, pin in nc_pins:
    kn = pin_to_net.get((ref, pin))
    if kn and not kn.startswith("unconnected"):
        add("ERROR", "nc-connected", f"{ref}.{pin} flagged NC but connected to {kn}")

# 3. single-pin nets (other than NC)
for name, nodes in nets:
    if len(nodes) == 1 and not name.startswith("unconnected"):
        add("ERROR", "single-pin-net", f"net {name} has only {nodes[0][0]}.{nodes[0][1]}")

# 4. power-input pins must be driven by a power output or a PWR_FLAG
for name, nodes in nets:
    types = [t for *_, t, f in [(r, p, t, f) for r, p, t, f in nodes]]
    if any(t == "power_in" for t in types):
        driven = any(t == "power_out" for t in types) or short(name) in virtual_flags
        if not driven:
            add("ERROR", "power-undriven", f"net {name}: power_in pins with no power_out or PWR_FLAG")

# 5. driver conflicts: more than one output / power_out on a net
for name, nodes in nets:
    outs = [(r, p) for r, p, t, f in nodes if t in ("output", "power_out")]
    if len(outs) > 1:
        add("ERROR", "driver-conflict", f"net {name}: multiple drivers {outs}")

# 6. power_out pins wired only to passives is fine; power_out to power_out is caught above.
# 7. footprints present and exist in the KiCad libraries
FP_ROOT = "/usr/share/kicad/footprints"
for ref, c in sorted(comps.items()):
    fp = (c.findtext("footprint") or "").strip()
    if not fp:
        add("ERROR", "no-footprint", f"{ref} has no footprint"); continue
    lib, name = fp.split(":")
    if not os.path.exists(os.path.join(FP_ROOT, lib + ".pretty", name + ".kicad_mod")):
        add("ERROR", "footprint-missing", f"{ref}: {fp} not found in KiCad library")

# 8. duplicate references across sheets
seen = collections.Counter(p["ref"] for sh in design.SHEETS for p in sh["parts"])
for r, n in seen.items():
    if n > 1: add("ERROR", "dup-ref", f"{r} used {n} times")

# 9. every design part present in KiCad
for sh in design.SHEETS:
    for p in sh["parts"]:
        if not p.get("virtual") and p["ref"] not in comps:
            add("ERROR", "part-missing", f'{p["ref"]} ({sh["name"]}) missing from netlist')

# ---- report
errs = [f for f in findings if f[0] == "ERROR"]; warns = [f for f in findings if f[0] == "WARN"]
lines = ["SCRIPTED ERC REPORT - DWIJ-F405 V1", "=" * 40,
         f"Source netlist: fc_v1.xml exported by kicad-cli {os.popen('kicad-cli version').read().strip()}",
         f"Components: {len(comps)}   Nets: {len(nets)}   Design nets checked: {len(expected)}   NC pins: {len(nc_pins)}",
         f"Errors: {len(errs)}   Warnings: {len(warns)}", ""]
for sev, rule, msg in findings:
    lines.append(f"[{sev}] {rule}: {msg}")
if not findings:
    lines.append("No findings.")
lines += ["", "Checks run: design-vs-netlist pin match (every pin), net split/merge, NC isolation, single-pin nets,",
          "undriven power inputs, multiple drivers, footprint assigned and present in library, duplicate refs, missing parts.",
          "NOT a substitute for KiCad's own ERC (Inspect > Electrical Rules Checker) - run that in KiCad 7/8 on your PC."]
open(os.path.join(ROOT, "docs", "erc_report.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(1 if errs else 0)
