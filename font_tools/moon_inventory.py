"""Inventory month-shaped CJK glyph candidates from SC cmap and CJKVI IDS."""
from pathlib import Path
import re
import csv
import hashlib
from functools import lru_cache
from fontTools.ttLib import TTFont
import sys
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(encoding='utf-8')

ROOT=Path(__file__).resolve().parents[1]
IDS=ROOT/'build/cjkvi-ids/ids.txt'
SOURCE=ROOT/'sources/09_SourceHanSansSC/OTF/SimplifiedChinese/SourceHanSansSC-Regular.otf'
RELEASE=ROOT/'releases/ZaiJianSans-Regular.otf'
rows={}
for line in IDS.read_text(encoding='utf-8').splitlines():
    if not line.startswith('U+'):
        continue
    cols=line.split('\t')
    if len(cols)>=3:
        rows[cols[1]]=cols[2:]

def mainland(cols):
    choices=[]
    for entry in cols:
        seq=re.sub(r'\[[^]]*\]','',entry)
        tags=re.findall(r'\[([^]]*)\]',entry)
        if not tags or any('G' in tag for tag in tags):
            choices.append(seq)
    return choices or [re.sub(r'\[[^]]*\]','',cols[0])]

@lru_cache(None)
def expand(ch):
    if ch not in rows:
        return frozenset((ch,))
    result={ch}
    for seq in mainland(rows[ch]):
        for part in seq:
            if part in '⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻' or part==ch:
                continue
            result.update(expand(part))
    return frozenset(result)

font=TTFont(RELEASE)
cmap=font.getBestCmap()
han={chr(cp) for cp in cmap if 0x3400<=cp<=0x9FFF or 0x20000<=cp<=0x323AF or 0xF900<=cp<=0xFAFF}
groups={'direct':set(),'you':set(),'meat':set(),'uncovered':set()}
for ch in han:
    if ch not in rows:
        groups['uncovered'].add(ch)
        continue
    d=expand(ch)
    if '有' in d:
        groups['you'].add(ch)
    elif '月' in d:
        groups['direct'].add(ch)
    elif '肉' in d or '⺼' in d:
        groups['meat'].add(ch)
manual={chr(cp) for cp in range(0x4DBA,0x4DBE)}
assert manual <= groups['uncovered']
groups['uncovered'] -= manual
groups['direct'] |= manual
assert {'月','前','青','育','朋','肩'} <= groups['direct']
assert {'有','椭','随'} <= groups['you']
assert '能' not in groups['direct']  # Current approved glyph has ム + 力.
other_moon={chr(cp) for cp in (0x2E9D,0x2F49,0x322A,0x328A) if cp in cmap}
assert len(other_moon)==4

REPORT=ROOT/'reports/moon_inventory_2026-09-29.md'
CSV=ROOT/'reports/moon_inventory_2026-09-29.csv'
REPORT.parent.mkdir(parents=True,exist_ok=True)

def lines(chars,chunk=50):
    chars=sorted(chars,key=ord)
    return '\n'.join(''.join(chars[i:i+chunk]) for i in range(0,len(chars),chunk))

report=f'''# 含“月”字形筛查清单（2026-09-29）

范围：项目当前发行字体 `releases/ZaiJianSans-Regular.otf` 的 CJK 字符映射，共 {len(han)} 字。以简中思源黑体 Regular 的字形为主要核对对象；“有”“能”等已修改字以当前发行字体为准。下列按 Unicode 码位排列，完整码位和来源分类见同名 CSV。

筛查方法：[CJKVI IDS 拆字资料](https://github.com/cjkvi/cjkvi-ids)中适用于中国大陆字形的记录递归展开，包括藏在“前→刖”等部件里的“月”；与发行字体字符映射取交集，再对资料缺失的字符进行字体目视核对。IDS 版本 `86b4d16159f0079437870408f0ca186e529015db`；数据 SHA-256 `{hashlib.sha256(IDS.read_bytes()).hexdigest()}`。

**重要边界：**这是一份覆盖字体字符表的结构筛查结果，不等同于对 {len(han)} 个实际轮廓逐一人工认证。IDS 可能将形近的“月”“肉”“⺼”分开记录，也可能遗漏字体特有的形状。需要批量改字时，先核对下文“肉/⺼待核”的 {len(groups['meat'])} 字，并对实际将改的字形做视觉复核。

## 含“月”候选：{len(groups['direct'])} 字

包含“月”本身和“前”这类经多层部件含月的字；另补入字体中目视可见月、但 IDS 未收录的 䶺、䶻、䶼、䶽 四字。

```text
{lines(groups['direct'])}
```

## 含“有”部件：{len(groups['you'])} 字，单独列出

按你的要求，这组不计入上面的含月名单。包括已改为“友”字形的“有”，以及“椭”“随”等仍含“有”部件的字。

```text
{lines(groups['you'])}
```

## “肉/⺼”形近组：{len(groups['meat'])} 字，待核

拆字资料没有把这组标为“月”，但部分字体字形中的“肉/⺼”形态可能近似月。为了不漏掉将来可能需要改的字，独立保留，暂不计入前两组。项目当前“能”字形已经改为上部类“ム”加下部“力”。

```text
{lines(groups['meat'])}
```

## 拆字资料未覆盖的其余字符：{len(groups['uncovered'])} 字

这些字已进入字体，但资料无拆字记录。目视核对中未确认直接的月部件；如对极罕见字要求绝对穷尽，需要逐字复查。

```text
{lines(groups['uncovered'])}
```

## 字体内另有四个含“月”的非汉字字符

这四个是部首或带圈、带括号的月字符，不计入上面的汉字数字：

```text
{lines(other_moon)}
```
'''
REPORT.write_text(report,encoding='utf-8')
with CSV.open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.writer(stream)
    writer.writerow(['分组','字符','Unicode','字体字形名','拆字证据','备注'])
    for name,chars in [('含月',groups['direct']),('含有部件',groups['you']),('肉或⺼待核',groups['meat']),('IDS未覆盖',groups['uncovered']),('非汉字含月',other_moon)]:
        for ch in sorted(chars,key=ord):
            note='字体目视补录' if ch in manual else ('已改为友字形' if ch=='有' else '')
            writer.writerow([name,ch,f'U+{ord(ch):04X}',cmap[ord(ch)],' | '.join(mainland(rows[ch])) if ch in rows else '',note])
print({name:len(chars) for name,chars in groups.items()},'total CJK:',len(han))
print(REPORT)
print(CSV)

def contact(chars,path):
    chars=sorted(chars,key=ord)
    columns=10
    cell_w,cell_h=120,120
    image=Image.new('RGB',(columns*cell_w,((len(chars)+columns-1)//columns)*cell_h),'white')
    draw=ImageDraw.Draw(image)
    render=ImageFont.truetype(str(ROOT/'sources/09_SourceHanSansSC/OTF/SimplifiedChinese/SourceHanSansSC-Regular.otf'),72)
    label=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
    for i,ch in enumerate(chars):
        x=(i%columns)*cell_w
        y=(i//columns)*cell_h
        draw.text((x+16,y+78),ch,font=render,anchor='ls',fill='#202720')
        draw.text((x+6,y+104),f'U+{ord(ch):04X}',font=label,fill='#52624c')
    image.save(path)

contact(groups['meat'],ROOT/'build/moon-audit/meat.png')
contact(groups['uncovered'],ROOT/'build/moon-audit/uncovered.png')
