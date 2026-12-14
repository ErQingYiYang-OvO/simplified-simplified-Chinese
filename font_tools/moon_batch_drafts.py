"""Generate review-only Source Han Sans SVG drafts for 月 shell changes.

No official glyph, dictionary or font file is modified by this script.
"""
from __future__ import annotations
import csv
import json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'build/moon-batch'
INPUT = WORK / 'input'
INPUT.mkdir(parents=True, exist_ok=True)
FONT = ROOT / 'releases/ZaiJianSans-Regular.otf'
font = TTFont(FONT)
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
with (ROOT / 'reports/moon_inventory_2026-09-29.csv').open(encoding='utf-8-sig') as stream:
    chars = [r['字符'] for r in csv.DictReader(stream) if r['分组'] == '含月']

def contours(ch):
    pen = RecordingPen()
    glyphs[cmap[ord(ch)]].draw(pen)
    current, output = [], []
    for op, args in pen.value:
        current.append((op, args))
        if op in ('closePath', 'endPath'):
            bounds = BoundsPen(glyphs)
            for name, params in current:
                getattr(bounds, name)(*params)
            output.append((current, bounds.bounds))
            current = []
    if current:
        raise ValueError(f'Open contour: {ch}')
    return output

def triads(cs):
    bounds = [b for _,b in cs]
    proposals = []
    for i, a in enumerate(bounds):
        ax0, ay0, ax1, ay1 = a
        aw, ah = ax1-ax0, ay1-ay0
        if aw<50 or ah<18 or aw/ah<0.4:
            continue
        for j in range(i+1,len(bounds)):
            bx0, by0, bx1, by1 = bounds[j]
            bw,bh=bx1-bx0,by1-by0
            if bw<50 or bh<18 or bw/bh<0.4:
                continue
            if abs(ax0-bx0)>35 or abs(ax1-bx1)>35:
                continue
            if min(abs(by0-ay1),abs(ay0-by1))<10:
                continue
            for k,c in enumerate(bounds):
                if k in (i,j):
                    continue
                cx0,cy0,cx1,cy1=c
                if cx0>min(ax0,bx0)-15 or cx1<max(ax1,bx1)+15:
                    continue
                if cy0>min(ay0,by0)-12 or cy1<max(ay1,by1)+12:
                    continue
                if cy1-cy0<max(ah,bh)*2.2:
                    continue
                score=abs(ax0-bx0)+abs(ax1-bx1)+abs(ah-bh)+abs((ay0+ay1)-(by0+by1))*0.01
                proposals.append((score,k,i,j))
    proposals.sort(key=lambda item: (item[0], (bounds[item[1]][2]-bounds[item[1]][0]) * (bounds[item[1]][3]-bounds[item[1]][1])))
    selected=[];used=set()
    for score,k,i,j in proposals:
        if any(x in used for x in (k,i,j)):
            continue
        selected.append((k,i,j,round(score)))
        used.update((k,i,j))
    return selected

def hook(cs,k,i,j):
    outer, (x0,y0,x1,y1)=cs[k]
    curve_count=sum(op=='curveTo' for op,_ in outer)
    if curve_count<3:
        return None,'uncurved_parent'
    holes=[cs[i][1],cs[j][1]]
    inner_right=sum(h[2] for h in holes)/2
    top_inner=max(h[3] for h in holes)
    top_xs=[]
    for op,args in outer:
        if op in ('moveTo','lineTo') and abs(args[0][1]-y1)<2:
            top_xs.append(args[0][0])
    if not top_xs:
        return None,'no_top_edge'
    top_left=min(top_xs)
    if top_left>=inner_right-25 or top_inner>=y1-12:
        return None,'invalid_top'
    # Find the preserved, curved right-hand hook. Its first point is the
    # bottom of the original inner right edge, and its last point is on
    # the outer right edge.
    endpoint=None
    possible=[]
    for n in range(len(outer)-1):
        op,args=outer[n]
        if op not in ('moveTo','lineTo'):
            continue
        px,py=args[0]
        if abs(px-inner_right)>12 or py>=min(h[1] for h in holes):
            continue
        run=[]
        for next_op,next_args in outer[n+1:]:
            if next_op=='curveTo':
                run.append((next_op,next_args))
            else:
                break
        if len(run)<3:
            continue
        ex,ey=run[-1][1][-1]
        if abs(ex-x1)>15 or ey>min(h[1] for h in holes):
            continue
        possible.append((abs(px-inner_right)+abs(ex-x1),n,run,py,ey))
    if not possible:
        return None,'no_hook_tail'
    _,_,run,inner_bottom,outer_bottom=min(possible)
    if len(run)>8:
        return None,'hook_tail_too_long'
    replacement=[
        ('moveTo',((x1,outer_bottom),)),
        ('lineTo',((x1,y1),)),
        ('lineTo',((top_left,y1),)),
        ('lineTo',((top_left,top_inner),)),
        ('lineTo',((inner_right,top_inner),)),
        ('lineTo',((inner_right,inner_bottom),)),
        *run,
        ('closePath',()),
    ]
    return replacement,'exact_hook_tail'

def path_of(parts):
    pen=SVGPathPen(glyphs)
    for part in parts:
        for op,args in part:
            getattr(pen,op)(*args)
    return pen.getCommands()

def svg(d,ch,details):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">' + '<title>'+ch+' · 月部件简化草稿</title>' + '<g transform="translate(0 880) scale(1 -1)"><path fill="#202720" fill-rule="nonzero" d="'+d+'"/></g></svg>'

if __name__ == '__main__':
    manifest=[]
    for index,ch in enumerate(chars,1):
        cs=contours(ch)
        tri=triads(cs)
        replacements={}
        reasons=[]
        for k,i,j,score in tri:
            path,why=hook(cs,k,i,j)
            if path is not None:
                replacements[k]=(path,i,j,score)
            else:
                reasons.append(why)
        removed=set()
        for k,(_,i,j,_) in replacements.items():
            removed.update((i,j))
        paths=[]
        for n,(path,_) in enumerate(cs):
            if n in removed:
                continue
            paths.append(replacements[n][0] if n in replacements else path)
        code=f'U{ord(ch):04X}'
        if replacements:
            (INPUT / f'{code}.svg').write_text(svg(path_of(paths),ch,replacements),encoding='utf-8')
        manifest.append({'char':ch,'code':code,'source_glyph':cmap[ord(ch)],'status':'prepared' if replacements else 'needs_manual','moon_parts':len(replacements),'candidate_triads':len(tri),'reasons':reasons})
        if index%300==0:
            print('prepared',index,'/',len(chars),flush=True)
    (WORK/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    from collections import Counter
    print(Counter(m['status'] for m in manifest))
    print(Counter(m['moon_parts'] for m in manifest))
    


