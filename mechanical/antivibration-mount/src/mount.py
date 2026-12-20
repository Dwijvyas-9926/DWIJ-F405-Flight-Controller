"""
DWIJ-F405 V1 - anti-vibration mount (3D-printed, PETG/ASA)
Origin = PCB centre = IMU (U301) centre.  X = long axis (70 mm), +Y = FRONT (FRONT arrow / USB-C edge). Z up = component side.
Parts: (1) FC tray (top plate, snap-in), (2) frame base plate (bottom), (3) damper-hole test coupon.
All key numbers are parameters - edit and re-run.
"""
import cadquery as cq

# ---------------- PCB ----------------
PCB_L, PCB_W, PCB_T = 70.0, 40.0, 1.6
FIT       = 0.15          # clearance per side around PCB
LEDGE     = 1.0           # support ledge under PCB edge (keeps clear of THT pins at 2.15 mm)
STANDOFF  = 4.0           # air gap under PCB for header pin tails (trim tails to <= 3 mm)
# ---------------- tray ----------------
BASE_T    = 1.6           # tray floor = damper groove thickness
WALL      = 1.6
CORNER_R  = 1.0
# snap hooks (on short walls, positions in mm along Y; chosen to miss labels/pads)
HOOK_W    = 4.0
HOOK_ARM  = 0.9           # flexing arm thickness
HOOK_LIP  = 0.9           # overlap onto PCB top surface
HOOK_H    = 1.2           # lip block height above PCB
SLOT      = 0.5
HOOKS     = [(-1,17.0),(-1,-17.0),(1,12.5),(1,-17.0)]   # KiCad y flipped (KiCad Y points down)   # (side, y)
# USB-C cable cut-out in front wall (USB at x = +23.5..+32.5)
USB_X0, USB_X1 = 21.0, 35.0
# ---------------- dampers ----------------
DAMP_X, DAMP_Y = 44.0, 21.0      # damper centres at (+-X, +-Y)  -> 88 x 42 mm pattern
DAMP_HOLE = 5.1                  # hole for damper ball neck  (verify with coupon!)
EAR_R     = 6.0
GAP       = 8.0                  # plate-to-plate distance set by ball (info only)
# ---------------- base plate ----------------
BOT_T     = 1.6
RIB_H     = 2.5
RIB_W     = 1.6
M3        = 3.3
TETHER_D  = 2.5

px, py = PCB_L/2+FIT, PCB_W/2+FIT          # pocket half sizes
ox, oy = px+WALL, py+WALL                  # outer wall half sizes
z_pcb_bot = BASE_T+STANDOFF
z_pcb_top = z_pcb_bot+PCB_T

def rrect(w,h,r): return cq.Workplane("XY").rect(w,h).extrude(1).edges("|Z").fillet(r).faces("<Z").wires().toPending()

def lobes_outline(t, z0=0):
    """convex hull of the 4 damper ears + tray body -> clean professional outline"""
    sk=(cq.Sketch().push([(sx*DAMP_X,sy*DAMP_Y) for sx in (-1,1) for sy in (-1,1)]).circle(EAR_R)
        .reset().rect(2*ox,2*oy).reset().hull())
    return cq.Workplane("XY").workplane(offset=z0).placeSketch(sk).extrude(t)

def tray():
    t = lobes_outline(BASE_T)
    # walls up to PCB top
    ring=(cq.Workplane("XY").workplane(offset=BASE_T).rect(2*ox,2*oy).extrude(z_pcb_top-BASE_T)
          .edges("|Z").fillet(CORNER_R+WALL))
    pocket=(cq.Workplane("XY").workplane(offset=z_pcb_bot).rect(2*px,2*py).extrude(10).edges("|Z").fillet(CORNER_R))
    under=(cq.Workplane("XY").workplane(offset=BASE_T).rect(2*(px-LEDGE),2*(py-LEDGE)).extrude(STANDOFF+0.01)
           .edges("|Z").fillet(CORNER_R))
    t=t.union(ring).cut(pocket).cut(under)
    # USB cable window in front (-Y) wall, down to floor
    t=t.cut(cq.Workplane("XY").workplane(offset=BASE_T).center((USB_X0+USB_X1)/2,oy).rect(USB_X1-USB_X0,4*WALL).extrude(20))
    # snap hooks
    for side,y in HOOKS:
        xin = side*px                     # inner face of wall
        xo  = side*ox
        # free the arm: two side slots + gap to ledge, from floor up
        for dy in (-1,1):
            t=t.cut(cq.Workplane("XY").workplane(offset=BASE_T).center(side*(px+WALL/2-LEDGE/2), y+dy*(HOOK_W/2+SLOT/2))
                    .rect(WALL+LEDGE+0.2,SLOT).extrude(20))
        t=t.cut(cq.Workplane("XY").workplane(offset=BASE_T).center(side*(px-LEDGE/2-0.1),y)
                .rect(LEDGE+0.2,HOOK_W+2*SLOT).extrude(STANDOFF+0.01))
        # thin the arm from outside to HOOK_ARM
        thin=WALL-HOOK_ARM
        if thin>0:
            t=t.cut(cq.Workplane("XY").workplane(offset=BASE_T+0.8).center(side*(ox-thin/2),y).rect(thin+0.01,HOOK_W).extrude(20))
        # lip: flat underside at PCB top, 0.7 mm overlap, 45-deg lead-in chamfer
        zt=z_pcb_top
        P=[(side*(px+HOOK_ARM),zt),(side*(px-HOOK_LIP),zt),(side*(px-HOOK_LIP),zt+0.4),
           (side*(px-0.0),zt+HOOK_H),(side*(px+HOOK_ARM),zt+HOOK_H)]
        lip=cq.Workplane("XZ").polyline(P).close().extrude(HOOK_W/2,both=True).translate((0,y,0))
        t=t.union(lip)
    # FRONT arrow engraved on tray front strip (points +Y, toward USB-C edge)
    ya=oy+2.6
    t=t.cut(cq.Workplane("XY").workplane(offset=BASE_T-0.5)
            .polyline([(0,ya+2.2),(3,ya-0.6),(-3,ya-0.6)]).close().extrude(2))
    # damper holes
    for sx in (-1,1):
        for sy in (-1,1):
            t=t.cut(cq.Workplane("XY").center(sx*DAMP_X,sy*DAMP_Y).circle(DAMP_HOLE/2).extrude(50,both=True))
    # safety tether holes (under PCB)
    for sy in (-1,1):
        t=t.cut(cq.Workplane("XY").center(0,sy*8).circle(TETHER_D/2).extrude(50,both=True))
    return t

def base():
    b = lobes_outline(BOT_T)
    # perimeter rib (stiffener), kept away from dampers
    rib=(cq.Workplane("XY").workplane(offset=BOT_T).rect(2*ox,2*oy).extrude(RIB_H).edges("|Z").fillet(CORNER_R+WALL)
         .cut(cq.Workplane("XY").workplane(offset=BOT_T).rect(2*ox-2*RIB_W,2*oy-2*RIB_W).extrude(RIB_H).edges("|Z").fillet(CORNER_R)))
    # centre cross rib
    rib=rib.union(cq.Workplane("XY").workplane(offset=BOT_T).rect(2*ox-1,RIB_W).extrude(RIB_H))
    b=b.union(rib)
    # frame mounting: 30.5 and 45 mm M3 patterns
    for s in (30.5,45.0):
        for sx in (-1,1):
            for sy in (-1,1):
                b=b.cut(cq.Workplane("XY").center(sx*s/2,sy*s/2).circle(M3/2).extrude(50,both=True))
                b=b.cut(cq.Workplane("XY").workplane(offset=BOT_T).center(sx*s/2,sy*s/2).circle(3.4).extrude(RIB_H+1))
    # strap slots for velcro mounting
    for sx in (-1,1):
        b=b.cut(cq.Workplane("XY").center(sx*33,0).slot2D(22,3.2,90).extrude(50,both=True))
    # damper holes + clearance for ball body through rib area
    for sx in (-1,1):
        for sy in (-1,1):
            b=b.cut(cq.Workplane("XY").center(sx*DAMP_X,sy*DAMP_Y).circle(DAMP_HOLE/2).extrude(50,both=True))
            b=b.cut(cq.Workplane("XY").workplane(offset=BOT_T).center(sx*DAMP_X,sy*DAMP_Y).circle(5.2).extrude(RIB_H+1))
    for sy in (-1,1):
        b=b.cut(cq.Workplane("XY").center(0,sy*8).circle(TETHER_D/2).extrude(50,both=True))
    # FRONT arrow (engraved 0.6 mm), points to +Y (same side as USB-C)
    arrow=(cq.Workplane("XY").workplane(offset=BOT_T-0.6)
           .polyline([(0,oy-3),(4,oy-8),(1.5,oy-8),(1.5,oy-13),(-1.5,oy-13),(-1.5,oy-8),(-4,oy-8)]).close().extrude(5))
    b=b.cut(arrow)
    return b

def coupon():
    holes=[4.8,5.0,5.2,5.4,5.6,6.0,6.5]
    c=cq.Workplane("XY").rect(len(holes)*11+4,14).extrude(BASE_T).edges("|Z").fillet(2)
    for i,d in enumerate(holes):
        x=-(len(holes)-1)*5.5+i*11
        c=c.cut(cq.Workplane("XY").center(x,1).circle(d/2).extrude(10,both=True))
        for k in range(i+1):  # notch count = index (1 notch = 4.8 ...)
            c=c.cut(cq.Workplane("XY").center(x-3+k*1.0,-6.2).rect(0.5,1.6).extrude(10,both=True))
    return c

if __name__=="__main__":
    import os
    out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","generated"); os.makedirs(out,exist_ok=True)
    T,B,C=tray(),base(),coupon()
    for n,o in [("DWIJ_F405_tray",T),("DWIJ_F405_base",B),("damper_hole_test",C)]:
        cq.exporters.export(o,f"{out}/{n}.stl",tolerance=0.02,angularTolerance=0.1)
        cq.exporters.export(o,f"{out}/{n}.step")
        v=o.val().Volume()/1000
        bb=o.val().BoundingBox()
        print(n,"vol %.2f cm3  ~%.1f g PETG"%(v,v*1.27),"bbox %.1f x %.1f x %.1f"%(bb.xlen,bb.ylen,bb.zlen))
    # assembly (tray lifted by GAP) for preview
    asm=B.union(T.translate((0,0,BOT_T+GAP)))
    cq.exporters.export(T.translate((0,0,BOT_T+GAP)).union(B),f"{out}/assembly_preview.stl",tolerance=0.05)
