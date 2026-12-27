"""Check all registered inputs and optionally reproduce the two font binaries in isolation."""
import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from library import Library, ROOT


def check_catalog(root=ROOT):
    catalog = Library(root)
    counts = catalog.validate()
    glyphs = {item["id"]: item for item in catalog.records("glyphs")}
    entries = catalog.records("dictionary")
    if glyphs.keys() != {entry["glyph_id"] for entry in entries}:
        raise ValueError("Some registered glyphs have no dictionary entry")
    for entry in entries:
        glyph = glyphs[entry["glyph_id"]]
        for key in ("revision", "status", "approved_svg_sha256"):
            if entry[key] != glyph[key]:
                raise ValueError(f"{glyph['id']} has an inconsistent {key}")
        if glyph["status"] != "用户确认":
            raise ValueError(f"{glyph['id']} is not approved")
        approved = catalog.asset(glyph["approved_source"], "glyphs/versions")
        preview = catalog.asset(glyph["outline"], "glyphs/svg")
        svg = approved.read_bytes()
        if svg != preview.read_bytes() or hashlib.sha256(svg).hexdigest() != glyph["approved_svg_sha256"]:
            raise ValueError(f"{glyph['id']} does not match the approved SVG")
        for key in ("font_file", "ai_file", "recipe_file", "fontforge_file", "reference_image"):
            if key in glyph and not (catalog.root / glyph[key]).is_file():
                raise FileNotFoundError(glyph[key])
    return counts


def reproduce():
    from font_tools.build_approved import build
    from font_tools.build_web_extension import build_woff

    with TemporaryDirectory(dir=ROOT / "build", prefix="verify-") as folder:
        target = Path(folder)
        audit = build(target)
        if not all(audit["checks"].values()):
            raise ValueError("Font audit failed")
        otf = target / "ZaiJianSans-Regular.otf"
        woff = target / "zaijian.woff"
        build_woff(otf, woff)
        for new, subdir in ((otf, "releases"), (woff, "browser-extension")):
            if new.read_bytes() != (ROOT / subdir / new.name).read_bytes():
                raise ValueError(f"{new.name} differs from the existing release")
            print("Reproduced", new.name, hashlib.sha256(new.read_bytes()).hexdigest())
        rebuilt = Library(target).document("approved-font-audit.json")
        if rebuilt != Library().document("releases/approved-font-audit.json"):
            raise ValueError("Release audit differs from the rebuilt audit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true", help="compare a temporary build with the released files")
    args = parser.parse_args()
    print("Catalog and approved SVGs verified", check_catalog(), flush=True)
    if args.rebuild:
        reproduce()
