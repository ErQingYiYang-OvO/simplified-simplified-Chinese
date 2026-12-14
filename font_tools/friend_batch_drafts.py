"""Prepare review-only 有→友 vector drafts from Source Han Sans contours."""
import sys,csv,json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
sys.path.insert(0,str(Path(__file__).resolve().parent))
from moon_batch_drafts import triads
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'build/moon-batch'; INPUT=WORK/'input';INPUT.mkdir(exist_ok=True,parents=True)
font=TTFont(ROOT/'sources/09_SourceHanSansSC/OTF/SimplifiedChinese/SourceHanSansSC-Regular.otf')
glyphs=font.getGlyphSet();cmap=font.getBestCmap()
with (ROOT/'reports/moon_inventory_2026-09-29.csv').open(encoding='utf-8-sig') as s:
 chars=[r['字符'] for r in csv.DictReader(s) if r['分组']=='含有部件']
def contours(ch):
 pen=RecordingPen();glyphs[cmap[ord(ch)]].draw(pen);out=[];part=[]
 for op,args in pen.value:
  part.append((op,args))
  if op in ('closePath','endPath'):
   b=BoundsPen(glyphs)
   for o,a in part:getattr(b,o)(*a)
   out.append((part,b.bounds));part=[]
 return out
friend=contours('抜')[:2]
fx0,fy0,fx1,fy1=(281,-83,968,839)
manifest=[]
for ch in chars:
 code=f'U{ord(ch):04X}'
 if ch=='有':
  manifest.append({'char':ch,'code':code,'status':'already_approved','draft':'glyphs/versions/glyph-0008/v1-approved/user-confirmed.svg'})
  continue
 if ch=='椭':
  manifest.append({'char':ch,'code':code,'status':'sample','draft':'glyphs/ai/drafts/tuo-moon-batch-v1.svg'})
  continue
 if ch=='随':
  manifest.append({'char':ch,'code':code,'status':'sample','draft':'glyphs/ai/drafts/sui-moon-batch-v4.svg'})
  continue
 cs=contours(ch)
 matches=[]
 for k,i,j,score in triads(cs):
  curves=sum(op=='curveTo' for op,args in cs[k][0])
  if curves==11:matches.append((k,i,j,score))
 if len(matches)!=1:
  manifest.append({'char':ch,'code':code,'status':'needs_manual','reason':'有与其他笔画融合或候选轮廓不唯一','candidates':len(matches)})
  continue
 k,i,j,score=matches[0]
 x0,y0,x1,y1=cs[k][1]
 # The lower slanted arms of 友 need room above 辶 in these structures.
 if ch in '迶髄':y0=max(y0,150)
 sx=(x1-x0)/(fx1-fx0);sy=(y1-y0)/(fy1-fy0)
 tx=x0-fx0*sx;ty=y1-fy1*sy
 pen=SVGPathPen(glyphs)
 for n,(part,b) in enumerate(cs):
  if n in (k,i,j):continue
  for op,args in part:getattr(pen,op)(*args)
 target=TransformPen(pen,(sx,0,0,sy,tx,ty))
 for part,b in friend:
  for op,args in part:getattr(target,op)(*args)
 d=pen.getCommands()
 svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><title>'+ch+' · 有换友草稿</title><g transform="translate(0 880) scale(1 -1)"><path fill="#202720" fill-rule="nonzero" d="'+d+'"/></g></svg>'
 (INPUT/f'{code}.svg').write_text(svg,encoding='utf-8')
 manifest.append({'char':ch,'code':code,'status':'prepared','draft':f'glyphs/ai/drafts/{code}-friend-batch-v1.svg','source_parent':k,'source_bbox':[x0,y0,x1,y1],'scale':[sx,sy]})
(WORK/'friend-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
from collections import Counter
print(Counter(x['status'] for x in manifest))
print('needs manual:',''.join(x['char'] for x in manifest if x['status']=='needs_manual'))
