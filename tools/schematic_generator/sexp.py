"""Minimal S-expression utilities for KiCad files (block extraction, symbol flattening, pin listing)."""
import re

def find_block(s, start):
    """Return end index (exclusive) of the balanced block starting at s[start]=='('."""
    depth = 0; i = start; n = len(s); in_str = False
    while i < n:
        c = s[i]
        if in_str:
            if c == '\\': i += 2; continue
            if c == '"': in_str = False
        else:
            if c == '"': in_str = True
            elif c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: return i + 1
        i += 1
    raise ValueError("unbalanced")

def top_symbols(libtext):
    """Map name -> block text for top-level symbols in a .kicad_sym file."""
    out = {}
    # top-level symbols are at depth 1 inside (kicad_symbol_lib ...)
    i = libtext.index('(kicad_symbol_lib') + 1
    depth = 1; in_str = False; j = i
    while j < len(libtext):
        c = libtext[j]
        if in_str:
            if c == '\\': j += 2; continue
            if c == '"': in_str = False
        elif c == '"': in_str = True
        elif c == '(':
            if depth == 1 and libtext.startswith('(symbol "', j):
                end = find_block(libtext, j)
                name = re.match(r'\(symbol "([^"]+)"', libtext[j:]).group(1)
                out[name] = libtext[j:end]
                j = end; continue
            depth += 1
        elif c == ')':
            depth -= 1
        j += 1
    return out

_libcache = {}
def load_lib(path):
    if path not in _libcache:
        _libcache[path] = top_symbols(open(path).read())
    return _libcache[path]

def children(block):
    """Yield (start,end) of direct child blocks of block (block starts with '(')."""
    i = 1; depth = 0; in_str = False; res = []
    while i < len(block) - 1:
        c = block[i]
        if in_str:
            if c == '\\': i += 2; continue
            if c == '"': in_str = False
        elif c == '"': in_str = True
        elif c == '(':
            e = find_block(block, i); res.append((i, e)); i = e; continue
        i += 1
    return res

def flatten(lib, name, newname=None):
    """Return a flattened symbol block (no 'extends'), renamed to newname (default name)."""
    blk = lib[name]
    m = re.search(r'\(extends "([^"]+)"\)', blk)
    target = newname or name
    if not m:
        base = blk; base_name = name
        props = None
    else:
        parent = m.group(1)
        base = flatten(lib, parent)  # parent flattened, still named parent
        base_name = parent
        props = [blk[a:b] for a, b in children(blk) if blk[a:b].startswith('(property')]
    # rename header and sub-units
    out = base.replace('(symbol "%s"' % base_name, '(symbol "%s"' % target, 1)
    out = re.sub(r'\(symbol "%s_(\d+)_(\d+)"' % re.escape(base_name), lambda mm: '(symbol "%s_%s_%s"' % (target, mm.group(1), mm.group(2)), out)
    if props is not None:
        # replace parent's properties with child's
        kids = children(out)
        pieces = []; last = 0; inserted = False
        for a, b in kids:
            seg = out[a:b]
            if seg.startswith('(property'):
                pieces.append(out[last:a])
                if not inserted:
                    pieces.append('\n    '.join(props)); inserted = True
                last = b
        pieces.append(out[last:])
        out = ''.join(pieces)
    return out

PIN_RE = re.compile(r'\(pin (\w+) (\w+) \(at ([-\d.]+) ([-\d.]+) (\d+)\) \(length ([-\d.]+)\)( hide)?\s*\(name "([^"]*)".*?\(number "([^"]*)"', re.S)
def pins(symblock):
    """List of dicts for pins in units 0/1 of a flattened symbol."""
    res = []
    for a, b in children(symblock):
        sub = symblock[a:b]
        mm = re.match(r'\(symbol "[^"]+_(\d+)_(\d+)"', sub)
        if not mm: continue
        if mm.group(1) not in ('0', '1'): continue
        for p in PIN_RE.finditer(sub):
            res.append(dict(etype=p.group(1), x=float(p.group(3)), y=float(p.group(4)), ang=int(p.group(5)),
                            hidden=bool(p.group(7)), name=p.group(8), num=p.group(9)))
    return res
