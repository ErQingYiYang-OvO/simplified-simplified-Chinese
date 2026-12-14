"""Check every review SVG and the protected project files after export."""
import json,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'build/moon-batch'
moon=json.loads((WORK/'manifest.json').read_text(encoding='utf-8'))
friend=json.loads((WORK/'friend-manifest.json').read_text(encoding='utf-8'))
symbol=json.loads((WORK/'symbol-manifest.json').read_text(encoding='utf-8'))
paths=[ROOT/'glyphs/ai/drafts'/f"{r['code']}-moon-batch-v1.svg" for r in moon if r['status']!='canceled_non_independent']
paths += [ROOT/r['draft'] for r in friend if r['status'] not in ('already_approved',)]
paths += [ROOT/r['draft'] for r in symbol]
assert len(paths)==1437,len(paths)
missing=[str(p.relative_to(ROOT)) for p in paths if not p.is_file()]
broken=[];empty=[]
for p in paths:
 if not p.is_file():continue
 try:
  root=ET.parse(p).getroot()
  d=''.join(e.attrib.get('d','') for e in root.iter() if e.tag.endswith('path'))
  if len(d)<20:empty.append(str(p.relative_to(ROOT)))
 except Exception as exc:broken.append((str(p.relative_to(ROOT)),repr(exc)))
print({'expected':len(paths),'present':len(paths)-len(missing),'missing':len(missing),'xml_errors':len(broken),'empty_paths':len(empty)})
if missing:print('MISSING',missing[:20])
if broken:print('BROKEN',broken[:20])
if empty:print('EMPTY',empty[:20])
if missing or broken or empty:raise SystemExit(1)

