# Tools

Scripts that regenerate the images in `docs/images/`.

| Script | Output | Needs |
|---|---|---|
| `render_gerbers.py` | `pcb_top.png`, `pcb_bottom.png` from the Gerbers | `pip install gerbonara cairosvg pillow numpy` |
| `make_diagrams.py` | `block_diagram.png`, `power_tree.png`, `wiring_diagram.png` | `pip install cairocffi` |

Schematic page images: `pdftoppm -r 140 -png hardware/schematic/DWIJ-F405_V1_schematic.pdf page`

## `schematic_generator/` (design history)
The first V1 schematic was generated from a single source-of-truth table, then refined by hand in KiCad. **The KiCad files in `hardware/kicad/` are now the master copy.** These scripts are kept for reference and for netlist cross-checking.

| Script | Purpose |
|---|---|
| `design.py` | Every component, value, footprint and pin→net connection |
| `gen_kicad.py` | Turns `design.py` into KiCad schematic sheets |
| `check_netlist.py` | Compares a KiCad-exported netlist against `design.py` |
| `gen_docs.py` | Generates the pin and BOM tables in `docs/design-notes/` |
| `sexp.py` | Small KiCad S-expression helper |
