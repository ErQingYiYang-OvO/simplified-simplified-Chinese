"""Build a searchable, read-only local review index for SVG drafts."""
import csv,html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'build/moon-batch'
moon=json.loads((WORK/'manifest.json').read_text(encoding='utf-8'))
friend=json.loads((WORK/'friend-manifest.json').read_text(encoding='utf-8'))
symbol=json.loads((WORK/'symbol-manifest.json').read_text(encoding='utf-8'))
rows=[]
for item in moon:
 if item['status']=='canceled_non_independent':
  continue
 path=f"glyphs/ai/drafts/{item['code']}-moon-batch-v1.svg"
 rows.append({'group':'月删笔','char':item['char'],'code':item['code'],'status':item['status'],'flag':item['status'] not in ('prepared','prepared_pass2'),'path':path,'note':item.get('reason','')})
for item in friend:
 if item['status']=='already_approved':
  continue
 path=item['draft']
 rows.append({'group':'有换友','char':item['char'],'code':item['code'],'status':item['status'],'flag':item['status']=='prepared_fused','path':path,'note':item.get('reason','')})
for item in symbol:
 rows.append({'group':'含月符号','char':item['char'],'code':item['code'],'status':item['status'],'flag':False,'path':item['draft'],'note':'部首或带括号、带圈的月字符'})
rows.sort(key=lambda r:(r['group'],int(r['code'][1:],16)))
report=ROOT/'reports/moon_batch_review_2026-09-29.html'
csvpath=ROOT/'reports/moon_batch_review_2026-09-29.csv'
with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['类别','原字','Unicode','审阅标记','SVG草稿','说明'])
 for r in rows:w.writerow([r['group'],r['char'],r['code'],'重点复核' if r['flag'] else '普通审阅',r['path'],r['note']])
data=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
page='''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>月删笔／有换友 · SVG 草稿审阅</title>
<style>
@font-face{font-family:SourceHan;src:url('../sources/09_SourceHanSansSC/OTF/SimplifiedChinese/SourceHanSansSC-Regular.otf') format('opentype')}
:root{color-scheme:light;font-family:system-ui,'Microsoft YaHei',sans-serif;color:#202720;background:#f5f5f1}
body{margin:0 auto;max-width:1500px;padding:24px}h1{font-size:1.6rem;margin:0 0 8px}p{line-height:1.55;margin:0 0 12px}.toolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:16px 0}.toolbar input,.toolbar select,.toolbar button{font:inherit;padding:8px 10px;border:1px solid #bbc4b9;border-radius:6px;background:white;color:#202720}.toolbar input{min-width:220px}.toolbar button{cursor:pointer}.toolbar button:disabled{opacity:.45;cursor:default}#count{margin-left:auto;color:#52624c}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:14px}.card{background:white;border:1px solid #dde2d8;border-radius:9px;overflow:hidden}.card.flag{border-color:#c49a52}.card .pair{display:grid;grid-template-columns:1fr 1fr;height:145px}.card .original{font:92px SourceHan,'Microsoft YaHei',sans-serif;display:flex;align-items:center;justify-content:center;background:#f2f3f0}.card img{width:100%;height:100%;object-fit:contain}.card .meta{padding:9px 10px;font-size:14px}.card .meta a{color:#226346;text-decoration:none}.card .tag{font-size:12px;color:#7a5732}.card .note{font-size:12px;color:#777;min-height:1.2em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.pages{display:flex;gap:10px;justify-content:center;align-items:center;margin:20px 0}small{color:#52624c}
</style></head><body><h1>“月”删笔与“有”换“友”草稿</h1>
<p>左侧为原字，右侧为 Illustrator 导出的待审 SVG。点击字形可打开向量文件。黄色边框提示结构复杂，建议重点核对。甫、庸等没有完整独立“月”的 132 字已撤销草稿；混合结构只改独立“月”。所有草稿尚未写入字体或字典；“有”本字已在此前确认并入库，本表不重复列出。</p>
<div class="toolbar"><input id="search" placeholder="按原字或 Unicode 查找" aria-label="查找原字或 Unicode"><select id="group"><option value="">全部类别</option><option value="月删笔">月删笔</option><option value="有换友">有换友</option><option value="含月符号">含月符号</option></select><select id="flag"><option value="">全部审阅项</option><option value="focus">重点复核</option><option value="ordinary">普通审阅</option></select><span id="count"></span></div>
<div id="grid" class="grid"></div><div class="pages"><button id="prev">上一页</button><span id="page"></span><button id="next">下一页</button></div>
<small>审阅记录时请写原字或 Unicode，例如“前 / U524D”。</small>
<script>const rows=DATA;const PAGE=72;let current=0;const $=id=>document.getElementById(id);function filtered(){const q=$('search').value.trim().toUpperCase(),g=$('group').value,f=$('flag').value;return rows.filter(r=>(!q||r.char.includes(q)||r.code.includes(q))&&(!g||r.group===g)&&(!f||(f==='focus'?r.flag:!r.flag)))}function draw(){const list=filtered(),pages=Math.max(1,Math.ceil(list.length/PAGE));current=Math.min(current,pages-1);$('count').textContent=list.length+' 字';$('page').textContent=(current+1)+' / '+pages;$('prev').disabled=current===0;$('next').disabled=current>=pages-1;const grid=$('grid');grid.replaceChildren();for(const r of list.slice(current*PAGE,(current+1)*PAGE)){const card=document.createElement('div');card.className='card'+(r.flag?' flag':'');const pair=document.createElement('div');pair.className='pair';const original=document.createElement('div');original.className='original';original.textContent=r.char;const link=document.createElement('a');link.href='../'+r.path;link.target='_blank';link.title='打开 SVG 草稿';const pic=document.createElement('img');pic.loading='lazy';pic.src='../'+r.path;pic.alt=r.char+' 的改字草稿';link.append(pic);pair.append(original,link);const meta=document.createElement('div');meta.className='meta';const title=document.createElement('div');title.textContent=r.char+' · '+r.code+' · '+r.group;const tag=document.createElement('div');tag.className='tag';tag.textContent=r.flag?'重点复核':'普通审阅';const note=document.createElement('div');note.className='note';note.textContent=r.note||' ';note.title=r.note||'';meta.append(title,tag,note);card.append(pair,meta);grid.append(card)}}for(const id of ['search','group','flag'])$(id).addEventListener(id==='search'?'input':'change',()=>{current=0;draw()});$('prev').addEventListener('click',()=>{current--;draw();scrollTo(0,0)});$('next').addEventListener('click',()=>{current++;draw();scrollTo(0,0)});draw();</script></body></html>'''.replace('DATA',data)
report.write_text(page,encoding='utf-8')
from collections import Counter
print('rows',len(rows),'groups',Counter(r['group'] for r in rows),'focus',sum(r['flag'] for r in rows))
print(report)


