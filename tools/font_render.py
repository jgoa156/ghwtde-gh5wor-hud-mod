"""Renders text with a PC (DE) .fnt.xen exactly as laid out in the file: charmap -> glyph -> UV crop of the
font's own texture. Used to check converted WoR fonts offline, by the preview and (text) by the
texture builders (wor_vocals, wor_versus).

usage: python font_render.py <font.fnt.xen> <text> <out.png>
"""
import io, struct, sys, os
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
TOOLS = paths.GH_TOOLS


def load(path):
    b = open(path, 'rb').read()
    tex_off = struct.unpack_from('>I', b, 0x200a4)[0]
    glyphs = []
    off = 0x200a8
    while off + 36 <= tex_off:
        g = struct.unpack_from('>4f2f3f', b, off)
        if not all(0.0 <= v <= 1.0 for v in g[:4]):
            break
        glyphs.append(g)
        off += 36
    dds = b[tex_off + 40:]
    tex = Image.open(io.BytesIO(dds)).convert('RGBA')
    return b, glyphs, tex


def glyph_index(b, ch):
    return struct.unpack_from('>H', b, 0x18 + 2 * ord(ch))[0]


# WoR's title / text fonts as build.py puts them in the UI pak's source (they exist after a build)
UI_PAK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'pak_src', 'wor_hud_ui')
TITLE, TEXT = os.path.join(UI_PAK, 'WoR_HUD_title_a1.fnt.xen'), os.path.join(UI_PAK, 'WoR_HUD_text_a1.fnt.xen')


def strip(font, s):
    """Glyphs laid out on a common baseline (bottoms aligned); spaces only advance."""
    b, glyphs, tex = load(font)
    tw, th = tex.size
    parts, x, cap = [], 0, 0
    for ch in s:
        g = glyphs[glyph_index(b, ch)]
        if ch == ' ':
            x += int(g[4] * 0.45)
            continue
        u0, v0, u1, v1, w = g[:5]
        crop = tex.crop((round(u0 * tw), round(v0 * th), round(u1 * tw), round(v1 * th)))
        parts.append((x, crop))
        x += max(int(w), crop.size[0]) - 4
        cap = max(cap, crop.size[1])
    out = Image.new('RGBA', (max(x + 4, 1), cap), (0, 0, 0, 0))
    for px, c in parts:
        out.alpha_composite(c, (px, cap - c.size[1]))
    return out


def text(font, s, height, colour, shadow=False):
    """`s` in `font`, `height` px tall, tinted `colour` (white glyphs x colour), optionally with a drop shadow."""
    im = strip(font, s)
    im = im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)
    r, g, b, a = im.split()
    out = Image.merge('RGBA', [c.point(lambda v, m=m: v * m // 255) for c, m in zip((r, g, b), colour)] + [a])
    if shadow:
        sh = Image.new('RGBA', (out.width + 4, out.height + 4), (0, 0, 0, 0))
        black = Image.merge('RGBA', [a.point(lambda v: 0)] * 3 + [a])
        sh.alpha_composite(black, (3, 4))
        sh.alpha_composite(out, (0, 0))
        out = sh
    return out


def render(path, text, bg=(40, 40, 40, 255)):
    b, glyphs, tex = load(path)
    tw, th = tex.size
    parts, x, hmax = [], 0, 0
    for ch in text:
        g = glyphs[glyph_index(b, ch)]
        u0, v0, u1, v1, w, h = g[:6]
        crop = tex.crop((round(u0 * tw), round(v0 * th), round(u1 * tw), round(v1 * th)))
        parts.append((x, crop))
        x += max(int(w), crop.size[0])
        hmax = max(hmax, crop.size[1])
    out = Image.new('RGBA', (max(x, 1), max(hmax, 1)), bg)
    for px, c in parts:
        out.alpha_composite(c, (px, 0))
    return out


if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2]).save(sys.argv[3])
