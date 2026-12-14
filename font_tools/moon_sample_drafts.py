"""Create review-only SVG inputs for five 月/有 batch examples."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import json

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / 'releases/ZaiJianSans-Regular.otf'
WORK = ROOT / 'build/moon-samples'
WORK.mkdir(parents=True, exist_ok=True)
font = TTFont(FONT)
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()

def contours(char):
    pen = RecordingPen()
    glyphs[cmap[ord(char)]].draw(pen)
    result, current = [], []
    for operation, args in pen.value:
        current.append((operation, args))
        if operation in ('closePath', 'endPath'):
            result.append(current)
            current = []
    if current:
        raise ValueError(f'Open source contour: {char}')
    return result

def path_from(parts, transform=None):
    pen = SVGPathPen(glyphs)
    target = TransformPen(pen, transform) if transform else pen
    for part in parts:
        for operation, args in part:
            getattr(target, operation)(*args)
    return pen.getCommands()

def svg(paths):
    body = ''.join(f'<path id="{identity}" fill="#202720" d="{data}"/>' for identity, data in paths)
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><g transform="translate(0 880) scale(1 -1)">' + body + '</g></svg>'

def save(stem, paths):
    (WORK / f'{stem}-input.svg').write_text(svg(paths), encoding='utf-8')

yue_hook = (
    'M207 787 H821 V31 C821 -23 806 -48 769 -61 '
    'C730 -75 663 -76 556 -76 C551 -53 537 -18 524 3 '
    'C607 0 688 1 711 2 C735 3 742 10 742 32 V714 H207 Z'
)
peng_left = (
    'M125 785 H449 V26 C449 -14 440 -35 414 -48 '
    'C388 -59 345 -61 279 -60 C276 -41 266 -10 256 9 '
    'C303 7 347 7 360 8 C374 8 378 12 378 26 V716 H125 Z'
)
peng_right = (
    'M558 785 H905 V22 C905 -22 896 -45 866 -58 '
    'C837 -71 788 -72 711 -72 C708 -51 697 -17 687 3 '
    'C743 0 796 1 811 2 C827 2 833 7 833 23 V716 H558 Z'
)
qian_hook = (
    'M116 523 H482 V6 C482 -32 474 -52 446 -63 '
    'C419 -75 374 -76 307 -76 C302 -57 291 -28 281 -9 '
    'C332 -11 378 -11 391 -10 C405 -10 409 -6 409 7 V455 H116 Z'
)
save('yue', [('monthly-hook', yue_hook)])
save('peng', [('left-monthly-hook', peng_left), ('right-monthly-hook', peng_right)])
qian = contours('前')
if len(qian) != 6:
    raise ValueError('Unexpected 前 source contours')
save('qian', [('unmodified', path_from(qian[:3])), ('embedded-monthly-hook', qian_hook)])

narrow_friend = contours('抜')[:2]
tuo = contours('椭')
sui = contours('随')
if len(tuo) != 5 or len(sui) != 6:
    raise ValueError('Unexpected 椭/随 source contours')
save('tuo', [
    ('unmodified-wood-and-hill', path_from(tuo[:2])),
    ('friend-replaces-you', path_from(narrow_friend, (0.55, 0, 0, 1, 395, 0))),
])
save('sui', [
    ('unmodified', path_from([sui[0], sui[4], sui[5]])),
    ('friend-replaces-you', path_from(narrow_friend, (0.66, 0, 0, 0.75, 318, 212))),
])
notes = {
    'status': '仅供用户审阅，未入库',
    'font': str(FONT.relative_to(ROOT)).replace('\\', '/'),
    'samples': [
        {'original': '月', 'stem': 'yue', 'rule': '仅保留原月的横折钩'},
        {'original': '朋', 'stem': 'peng', 'rule': '两个位置的月都仅保留横折钩'},
        {'original': '前', 'stem': 'qian', 'rule': '保留其余轮廓，内部月仅保留横折钩'},
        {'original': '椭', 'stem': 'tuo', 'rule': '保留木和阝，用窄体友替代内部有'},
        {'original': '随', 'stem': 'sui', 'rule': '保留阝、辶等其余轮廓，用窄体友替代内部有'},
    ],
}
(WORK / 'notes.json').write_text(json.dumps(notes, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Prepared SVG inputs:', ', '.join(x['original'] for x in notes['samples']))



