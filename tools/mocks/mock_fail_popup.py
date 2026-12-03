"""Mock of the WoR "song ended" / "song failed" box (the DE's dialog_box_fail_wtde restyled like our WoR popups):
our dialog frame (WoR's dialog_bg + mirror), WoR title / text fonts, the brush bar behind the selected option.

usage: python tools/mock_fail_popup.py <background screenshot> <out.png>
"""
import os, sys
from PIL import Image, ImageEnhance

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))

from font_render import TEXT, TITLE, text  # noqa: E402,F401  (mock_battle uses fonts.text too)

ROOT = os.path.join(_TOOLS, '..')
PREVIEW = os.path.join(ROOT, 'build', 'preview')
GOLD, WHITE, RED, CREAM, BROWN = (238, 190, 92), (255, 255, 255), (232, 36, 44), (232, 214, 170), (60, 34, 14)


def centre(img, im, cx, cy):
    img.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def row(img, parts, cx, cy, gap=10):
    w = sum(p.width for p in parts) + gap * (len(parts) - 1)
    x = cx - w / 2
    for p in parts:
        img.alpha_composite(p, (round(x), round(cy - p.height / 2)))
        x += p.width + gap


def main():
    src, out = sys.argv[1], sys.argv[2]
    title, song, percent, difficulty = 'FAILED', 'Freak On a Leash', '22', 'EXPERT'
    options = ('RETRY SONG', 'NEW SONG', 'QUIT')
    shot = Image.open(src).convert('RGB')
    w, h = shot.size
    cw = round(h * 16 / 9)
    bg = shot.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((1280, 720), Image.LANCZOS)
    img = ImageEnhance.Brightness(bg).enhance(0.8).convert('RGBA')
    frame = Image.open(os.path.join(PREVIEW, 'WoR_HUD_dialog_frame.png')).convert('RGBA').resize((980, 534), Image.LANCZOS)
    img.alpha_composite(frame, (150, 99))
    # after WoR's own fail box (user reference, 2026-10-11): FAILED in the banner, the song in the title font (white),
    # COMPLETED / % ON in the text font (cream), the percent and difficulty large in red, gold options + brush
    centre(img, text(TITLE, title, 40, BROWN), 640, 168)
    centre(img, text(TITLE, song, 27, WHITE, shadow=True), 640, 264)                   # ~ the options' size (user)
    row(img, [text(TEXT, 'COMPLETED', 26, CREAM), text(TEXT, percent, 46, RED), text(TEXT, '%', 26, CREAM), text(TEXT, 'ON', 26, CREAM),
              text(TEXT, difficulty, 46, RED)], 640, 318, gap=12)
    bar = Image.open(os.path.join(PREVIEW, 'WoR_HUD_light_bar.png')).convert('RGBA').resize((420, 40), Image.LANCZOS)
    for k, (label, focus) in enumerate(((o, i == 0) for i, o in enumerate(options))):
        y = 430 + 40 * k
        if focus:
            centre(img, bar, 640, y)
        centre(img, text(TITLE, label, 30, WHITE if focus else GOLD, shadow=True), 640, y)
    img.convert('RGB').save(out)
    print('wrote', out)


if __name__ == '__main__':
    main()
