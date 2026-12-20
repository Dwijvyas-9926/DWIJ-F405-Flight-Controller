import warnings; warnings.filterwarnings('ignore')
from gerbonara import LayerStack
from gerbonara.utils import MM
import cairosvg, numpy as np, io, os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
from PIL import Image
s=LayerStack.open(os.path.join(ROOT,'manufacturing/jlcpcb/gerbers'))
W=1800
bb=s.board_bounds(unit=MM)
(x0,y0),(x1,y1)=bb
m=1.0; bounds=((x0-m,y0-m),(x1+m,y1+m))
def mask(layer):
    svg=layer.to_svg(fg='black',bg='white',force_bounds=bounds,margin=0)
    png=cairosvg.svg2png(bytestring=str(svg).encode(),output_width=W)
    im=np.array(Image.open(io.BytesIO(png)).convert('RGBA')).astype(float)/255
    return im[...,3]*(1-im[...,0])
def drillmask():
    import itertools
    ms=None
    for d in s.drill_layers:
        svg=d.to_svg(fg='black',bg='white',force_bounds=bounds,margin=0)
        png=cairosvg.svg2png(bytestring=str(svg).encode(),output_width=W)
        im=np.array(Image.open(io.BytesIO(png)).convert('RGBA')).astype(float)/255; a=im[...,3]*(1-im[...,0])
        ms=a if ms is None else np.maximum(ms,a)
    return ms
# board area from outline: fill
out=s.outline
svg=out.to_svg(fg='black',bg='white',force_bounds=bounds,margin=0)
png=cairosvg.svg2png(bytestring=str(svg).encode(),output_width=W)
_i=np.array(Image.open(io.BytesIO(png)).convert('RGBA')); o=(_i[...,3]>128)&(_i[...,0]<128)
H=o.shape[0]
# fill board rectangle (outline is rectangle)
ys,xs=np.where(o); board=np.zeros_like(o); board[ys.min():ys.max()+1, xs.min():xs.max()+1]=True
dr=drillmask()
for side in ('top','bottom'):
    cu=mask(s[(side,'copper')]); sm=mask(s[(side,'mask')]); sk=mask(s[(side,'silk')])
    if dr.shape!=cu.shape: dr=np.array(Image.fromarray((dr*255).astype('uint8')).resize(cu.shape[::-1]))/255
    img=np.zeros(cu.shape+(3,)); img[:]=(24,26,30)  # background
    sub=np.array([12,58,40]); cmask=np.array([30,110,70]); gold=np.array([214,176,92]); silk=np.array([240,240,235])
    b=board[...,None]
    col=sub*(1-cu[...,None])+cmask*cu[...,None]   # copper under mask lighter
    col=col*(1-sm[...,None])+gold*sm[...,None]   # exposed pads
    col=col*(1-sk[...,None]*(1-sm[...,None]))+silk*(sk[...,None]*(1-sm[...,None]))
    img=np.where(b,col,img)
    img=img*(1-dr[...,None])+np.array([10,10,10])*dr[...,None]
    im=Image.fromarray(img.clip(0,255).astype('uint8'))
    if side=='bottom': im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im.save(os.path.join(ROOT,f'docs/images/pcb_{side}.png'))
print('ok',bounds)
