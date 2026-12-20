import cairocffi as cairo, math, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','images')+os.sep
F='DejaVu Sans'
C=dict(bg=(0.98,0.98,0.97),ink=(0.13,0.14,0.17),mut=(0.42,0.44,0.48),
 mcu=(0.20,0.33,0.62),pwr=(0.80,0.25,0.22),sen=(0.18,0.55,0.38),io=(0.85,0.52,0.12),usb=(0.45,0.32,0.65),ext=(0.35,0.38,0.42))
def new(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s)
    c.set_source_rgb(*C['bg']); c.paint(); return s,c
def rr(c,x,y,w,h,r=10):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def text(c,x,y,t,size=14,bold=False,col=None,anchor='l'):
    c.select_font_face(F,0,1 if bold else 0); c.set_font_size(size)
    c.set_source_rgb(*(col or C['ink']))
    for i,line in enumerate(t.split('\n')):
        xb,yb,ew,eh,xa,ya=c.text_extents(line); xx=x-(ew/2+xb if anchor=='c' else 0)-(xa if anchor=='r' else 0)
        c.move_to(xx,y+i*size*1.3); c.show_text(line)
def box(c,x,y,w,h,title,sub='',col='mcu',fill=True):
    k=C[col]; rr(c,x,y,w,h)
    c.set_source_rgba(*k,0.10 if fill else 0); c.fill_preserve(); c.set_source_rgb(*k); c.set_line_width(2); c.stroke()
    rr(c,x,y,w,30); c.set_source_rgb(*k); c.fill()
    text(c,x+w/2,y+21,title,14,True,(1,1,1),'c')
    if sub: text(c,x+12,y+52,sub,12.5,False,C['ink'])
def arrow(c,pts,col='ink',lab='',lw=2,both=False,lpos=None):
    k=C[col]; c.set_source_rgb(*k); c.set_line_width(lw); c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()
    def head(a,b):
        ang=math.atan2(b[1]-a[1],b[0]-a[0]); c.new_path(); c.move_to(*b)
        for d in (2.6,-2.6): c.line_to(b[0]-11*math.cos(ang+d*0.18*math.pi/1.0*0.55),b[1]-11*math.sin(ang+d*0.18*math.pi/1.0*0.55))
        c.close_path(); c.fill()
    head(pts[-2],pts[-1])
    if both: head(pts[1],pts[0])
    if lab:
        (x,y)=lpos if lpos else ((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2-7)
        text(c,x,y,lab,11.5,False,C['mut'],'c')

# ---------- 1. system block diagram ----------
s,c=new(1500,900)
text(c,750,42,'DWIJ-F405 V1 — system block diagram',24,True,anchor='c')
text(c,750,68,'STM32F405RGT6 at the centre; every line is labelled with the MCU pins it uses',13,False,C['mut'],'c')
box(c,560,300,380,300,'STM32F405RGT6  (U101)',
 'Cortex-M4F @168 MHz · 1 MB flash\n\n8 MHz crystal (Y101) → HSE\nBOOT0 button (SW101) → USB DFU\nStatus LEDs  PB5 (L0) · PB6 (L1)\n\nFirmware: Betaflight target\nDWIJF405',col='mcu')
# left column: power
box(c,40,110,330,170,'POWER','5 V BEC ──J201──▶ TVS ─ D202 ─┐\nUSB VBUS ─────────── D203 ─┴▶ VSYS\nVSYS ▶ U201 AP7361C ▶ +3V3 (MCU)\nVSYS ▶ U202 TPS7A2033 ▶ +3V3_SENS\n            (clean rail for gyro+baro)',col='pwr')
box(c,40,320,330,120,'USB-C  (J701)','USB 2.0 FS device, ESD: U701\nD- PA11 · D+ PA12\nConfigurator, DFU flashing',col='usb')
box(c,40,480,330,150,'SENSORS','ICM-42688-P gyro/acc (U301)\n  SPI1 PA5/PB4/PA7, CS PC14, INT PC15\n  centred on the board\nDPS368 barometer (U401)\n  I2C1 SCL PB8 / SDA PB7, addr 0x76',col='sen')
box(c,40,670,330,150,'BATTERY / AUX','VBAT sense J801 → 20k/1k → PC4\nCurrent test pad TP801 → PC5\nBuzzer J802 ← AO3400A ← PB9\nLED strip J803 ← PB1 (WS2812)',col='io')
# right column: comms
box(c,1130,110,330,120,'UART2 → RECEIVER  (J501)','ExpressLRS / CRSF\nTX2 PA2 · RX2 PA3',col='io')
box(c,1130,260,330,120,'UART1 → GPS  (J502)','GPS Rescue capable\nTX1 PA9 · RX1 PA10',col='io')
box(c,1130,410,330,150,'SPARE UARTs','UART3  J503  PC10 / PC11\nUART4  J504  PA0 / PA1\nUART5  J505  PC12 / PD2\n(VTX, telemetry, MSP …)',col='io')
box(c,1130,600,330,190,'MOTOR OUTPUTS → ESCs','M1 J601  PC9\nM2 J602  PC8\nM3 J603  PB15\nM4 J604  PA8\nsignal + GND only, 47 Ω series\nDShot / Multishot to EMAX Bullet 35A',col='ext')
# arrows
arrow(c,[(370,195),(470,195),(470,320),(560,320)],'pwr','3V3')
arrow(c,[(370,380),(560,380)],'usb','USB',both=True)
arrow(c,[(370,550),(560,550)],'sen','SPI1 / I2C1',both=True)
arrow(c,[(370,740),(470,740),(470,580),(560,580)],'io','ADC / GPIO')
arrow(c,[(940,330),(1040,330),(1040,170),(1130,170)],'io','UART2',both=True,lpos=(1085,163))
arrow(c,[(940,370),(1060,370),(1060,320),(1130,320)],'io','UART1',both=True,lpos=(1095,313))
arrow(c,[(940,480),(1130,480)],'io','UART3/4/5',both=True)
arrow(c,[(940,570),(1040,570),(1040,690),(1130,690)],'ext','TIM PWM/DShot',lpos=(1085,683))
text(c,750,870,'Board: 70 × 40 mm · 2 layers · 1.6 mm · GND pour both sides · 2.54 mm headers · no mounting holes (soft-mount tray)',13,False,C['mut'],'c')
s.write_to_png(OUT+'block_diagram.png')

# ---------- 2. power tree ----------
s,c=new(1500,560)
text(c,750,42,'Power tree — where every rail comes from',24,True,anchor='c')
box(c,40,110,250,110,'5 V BEC  (external)','≥ 2 A, regulated\n→ J201 (5Vin, G)',col='pwr')
box(c,40,330,250,110,'USB-C VBUS','from PC/laptop\n(setup only)',col='usb')
box(c,360,110,230,110,'Input protection','D201 SMF5.0A TVS\nC201 10 µF + C202 100 nF',col='pwr')
box(c,660,200,220,140,'VSYS  (diode-OR)','D202 B5819W (BEC)\nD203 B5819W (USB)\nNo back-feeding\neither way',col='pwr')
box(c,960,90,250,130,'U201 AP7361C-33E','1 A LDO → +3V3\nMCU, LEDs, I2C pull-ups,\nVBAT, crystal',col='mcu')
box(c,960,300,250,130,'U202 TPS7A2033','low-noise LDO\n→ +3V3_SENS\ngyro + barometer only',col='sen')
box(c,1260,110,210,300,'VIN_5V users','Header 5 V pins:\nJ501 receiver\nJ502 GPS\nJ503/J504/J505\nJ802 buzzer\nJ803 LED strip\n\n⚠ off on USB-only\npower',col='io')
arrow(c,[(290,165),(360,165)],'pwr')
arrow(c,[(590,165),(625,165),(625,240),(660,240)],'pwr')
arrow(c,[(290,385),(625,385),(625,300),(660,300)],'usb')
arrow(c,[(880,240),(920,240),(920,155),(960,155)],'mcu')
arrow(c,[(880,300),(920,300),(920,365),(960,365)],'sen')
arrow(c,[(590,130),(620,130),(620,80),(1365,80),(1365,110)],'io','VIN_5V (before D202)',lpos=(990,72))
text(c,750,500,'Test points:  TP201 VIN_5V · TP202 VSYS · TP203 +3V3 · TP204 +3V3_SENS · TP205 GND',14,False,C['ink'],'c')
text(c,750,528,'Never connect a LiPo to J201. ESC/motor power never passes through this board.',13,True,C['pwr'],'c')
s.write_to_png(OUT+'power_tree.png')

# ---------- 3. wiring diagram ----------
s,c=new(1500,1000)
text(c,750,42,'Wiring diagram — DWIJ-F405 in a quad',24,True,anchor='c')
text(c,750,68,'Betaflight QUAD-X motor order, viewed from above, FRONT = USB-C edge',13,False,C['mut'],'c')
# FC centre
box(c,560,380,380,240,'DWIJ-F405 V1','J201  5Vin · G   ← BEC\nJ801  VBAT · G  ← battery +/−\nJ501  UART2     ↔ ELRS receiver\nJ502  UART1     ↔ GPS\nJ601–J604  M1–M4 → ESC signal\nJ802  buzzer · J803 LED strip',col='mcu')
box(c,620,120,260,130,'LiPo battery','XT60 → PDB / ESC power\n(4S typical)',col='pwr')
box(c,960,150,300,130,'5 V BEC','LiPo in → 5 V ≥ 2 A out\n→ J201 (check polarity!)',col='pwr')
box(c,60,150,300,140,'ELRS receiver → J501','Rx 5V → 5V   Rx GND → G\nRx TX → RX2 (pin 4)\nRx RX → TX2 (pin 3)',col='io')
box(c,60,700,300,140,'GPS module → J502','GPS 5V → 5V   GND → G\nGPS TX → RX1\nGPS RX → TX1',col='io')
box(c,1140,700,300,140,'Buzzer / LED strip','Buzzer + → BZ+, − → BZ−\nWS2812 5V, G, DIN → LED\n(≤ 4 LEDs on this board)',col='io')
# motors
mot=[('M4  front-left',(160,420),'J604'),('M2  front-right',(1180,420),'J602'),('M3  rear-left',(160,540),'J603'),('M1  rear-right',(1180,540),'J601')]
for n,(x,y),j in mot:
    box(c,x,y,190,80,n,f'ESC → {j}\nsignal + GND',col='ext')
arrow(c,[(750,250),(750,300),(1110,300),(1110,280)],'pwr','battery +/−',lpos=(930,293))
arrow(c,[(1110,280),(1110,330),(900,330),(900,380)],'pwr','5 V',lpos=(1000,323))
arrow(c,[(700,250),(700,380)],'pwr','VBAT sense',lpos=(650,320))
arrow(c,[(360,220),(520,220),(520,430),(560,430)],'io','UART2',both=True,lpos=(445,213))
arrow(c,[(360,770),(520,770),(520,605),(560,605)],'io','UART1',both=True,lpos=(445,763))
arrow(c,[(940,590),(1100,590),(1100,770),(1140,770)],'io')
for n,(x,y),j in mot:
    if x<500: arrow(c,[(560,y+40),(x+190,y+40)],'ext')
    else: arrow(c,[(940,y+40),(x,y+40)],'ext')
text(c,750,900,'ESC power comes straight from the battery/PDB. Only the signal and GND wires go to the FC.',14,True,C['ink'],'c')
text(c,750,930,'Leave every wire with a small slack loop so vibration cannot bypass the rubber dampers.',13,False,C['mut'],'c')
s.write_to_png(OUT+'wiring_diagram.png')
print('done')
