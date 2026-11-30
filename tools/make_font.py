"""しっぽり明朝（fontsourceの分割ファイル）から、index.html で使う文字だけを集めた
fonts/shippori-500.woff2 を作る。文を書き直したら、もう一度実行する。
使い方: python make_font.py <fontsourceのshippori-minchoフォルダ> <index.htmlのフォルダ>
"""
import re, sys, os, html
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
from fontTools import subset

src, site = sys.argv[1], sys.argv[2]
text = html.unescape(re.sub(r"<[^>]+>", " ", open(os.path.join(site, "index.html"), encoding="utf-8").read()))
# かな・記号はすべて入れておく（文を少し直しても欠けにくいように）
extra = "".join(chr(c) for c in list(range(0x3000, 0x3100)) + list(range(0x30A0, 0x3100)) + list(range(0xFF01, 0xFF5F)))
chars = sorted(set(c for c in text + extra if ord(c) > 0x7F))
css = open(os.path.join(src, "500.css"), encoding="utf-8").read()
need = []
for block in css.split("@font-face")[1:]:
    f = re.search(r"files/([^)]+-500-normal\.woff2)", block).group(1)
    ranges = []
    for r in re.search(r"unicode-range:\s*([^;]+);", block).group(1).split(","):
        r = r.strip()[2:]
        a, _, b = r.partition("-")
        ranges.append((int(a, 16), int(b or a, 16)))
    if any(any(a <= ord(c) <= b for a, b in ranges) for c in chars):
        need.append(f)
tmp = []
for i, f in enumerate(need):
    ft = TTFont(os.path.join(src, "files", f)); ft.flavor = None
    p = f"/tmp/_sub{i}.ttf"; ft.save(p); tmp.append(p)
merged = Merger().merge(tmp) if len(tmp) > 1 else TTFont(tmp[0])
opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["*"]
s = subset.Subsetter(opts); s.populate(text="".join(chars)); s.subset(merged)
out = os.path.join(site, "fonts", "shippori-500.woff2")
merged.flavor = "woff2"; merged.save(out)
print(f"{len(chars)}文字、分割ファイル{len(need)}個から作成: {os.path.getsize(out)//1024}KB")
