"""Package the approved outlines used by the browser extension, retaining their codepoints."""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]


def build_woff(src, dest):
    audit = json.loads((src.parent / "approved-font-audit.json").read_text("utf-8"))
    if audit["font_sha256"] != hashlib.sha256(src.read_bytes()).hexdigest():
        raise ValueError("Font does not match approved audit")
    entries = json.loads((root / "data/dictionary.json").read_text("utf-8"))["entries"]
    points = {ord(e["original"]) for e in entries}
    font = TTFont(src, recalcTimestamp=False)
    if not points <= font.getBestCmap().keys():
        raise ValueError("Missing dictionary characters in desktop font")
    opts = subset.Options()
    opts.layout_features = []
    opts.name_IDs += [13, 14]
    opts.drop_tables += ["BASE", "vhea", "vmtx", "VORG", "GSUB", "GPOS", "GDEF"]
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=points)
    sub.subset(font)
    font.flavor = "woff"
    font.save(dest)
    font.close()
    with TTFont(dest) as web:
        if set(web.getBestCmap()) != points:
            raise ValueError("Web font character coverage mismatch")
    return len(points)


def build():
    src = root / "releases" / "ZaiJianSans-Regular.otf"
    out = root / "browser-extension"
    dest = out / "zaijian.woff"
    count = build_woff(src, dest)
    shutil.copyfile(src.parent / "SOURCE-OFL.txt", out / "SOURCE-OFL.txt")
    im = Image.new("RGBA", (512, 512))
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((0, 0, 511, 511), radius=112, fill="#096354")
    face = ImageFont.truetype(str(src), 418)
    l,t,r,b = draw.textbbox((0, 0), "简", font=face)
    draw.text(((512-l-r)//2, (512-t-b)//2), "简", font=face, fill="#f2ffe8")
    for size in (16, 32, 48, 128):
        im.resize((size, size), Image.Resampling.LANCZOS).save(out / f"icon{size}.png")
    print(count, "characters;", dest.stat().st_size, "bytes")
    if (out / "manifest.json").exists():
        version = json.loads((out / "manifest.json").read_text("utf-8"))["version"]
        archive = root / "build" / "packages" / f"ZaiJian-Web-v{version}.zip"
        archive.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(out.iterdir()):
                if p.is_file() and p.suffix in {".js",".css",".html",".woff",".png",".json",".txt",".md"}:
                    z.write(p, "ZaiJian-Web/" + p.name)
        print(archive.name)


if __name__ == "__main__":
    build()
