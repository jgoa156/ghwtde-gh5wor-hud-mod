"""Prototype: band copies of the score box textures with the star socket warped like the band star (0.9x about the
star centre + nudge); offline render of the star group at 6x vs the game frames.
usage: python socket_fix.py"""
import os
import shutil
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r'E:\Dev\ghwt\ghwt-wor-hud\tools')
os.chdir(r'E:\Dev\ghwt\ghwt-wor-hud')
import desc_gen
import preview_hud
import wor_1g
import wor_band

S = r'C:\Users\rockb\AppData\Local\Temp\claude\29abb69cf93759cc\c79847cf-5b81-4fd4-93cf-cbd3337d1633\scratchpad'
R = r'E:\Dev\ghwt\ghwt-wor-hud\tests\results'
back = np.load(S + r'\back_edited.npy')
front = np.load(S + r'\front_edited.npy')
KX, KY = wor_1g.SCORE_K * wor_1g.SCORE_X_K, wor_1g.SCORE_K
BACK_POS = wor_1g.SCORE_C
FRONT_POS = wor_1g.sx(wor_1g.sm(40.857, 18.429))
# M (the socket, warped): texel columns >= split, by rows: (first row, last row, split); rows not listed: SPLIT_OUT
SPLITS = {'back': ((34, 90, 341),), 'front': ((32, 92, 340),)}
SPLIT_OUT = 300


def star_centre():
    wor_1g.all_descs()
    m = desc_gen.ROOTS['wor_band_meter_1g_ghwor']
    return wor_band.star_centre(m)


def fit_socket(a, pos, c, k, d, splits):
    """a: 128x512x4 straight RGBA float; pos: the sprite's canvas centre; c: the star centre (canvas); the star's
    0.9x about c then d applies to the socket texels (columns >= split per row)"""
    h, w = a.shape[:2]
    split = np.full(h, SPLIT_OUT)
    for r0, r1, s in splits:
        split[r0:r1 + 1] = s
    cols = np.arange(w)[None, :]
    m = (cols >= split[:, None]).astype(np.float32)
    # star centre in this texture's continuous texel coords, then cv2's pixel-centre coords (-0.5)
    cu = 256 + (c[0] - pos[0]) / KX - 0.5
    cv = 64 + (c[1] - pos[1]) / KY - 0.5
    du, dv = d[0] / KX, d[1] / KY
    M = np.float32([[k, 0, cu * (1 - k) + du], [0, k, cv * (1 - k) + dv]])
    prem = a.copy()
    prem[..., :3] *= a[..., 3:4] / 255.0
    sock = prem * m[..., None]
    wsock = cv2.warpAffine(sock, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    base = prem * (1 - m[..., None])
    # the body runs on from its split up to the warped socket's split (only where the socket moved right)
    for r in range(h):
        s = split[r]
        if s == SPLIT_OUT:
            continue
        # the warped image of column s in row r: u' = cu + k (s - cu) + du (rows shift too; take this row's value)
        ws = cu + k * (s - cu) + du
        e = int(np.ceil(ws))
        if e > s:
            base[r, s:e + 1] = prem[r, s - 1]
    out = wsock + base * (1 - wsock[..., 3:4] / 255.0)
    rgb = np.where(out[..., 3:4] > 0, out[..., :3] / np.maximum(out[..., 3:4], 1e-6) * 255.0, 0)
    return np.concatenate([rgb, out[..., 3:4]], -1).clip(0, 255)


def textures():
    c = star_centre()
    out = {}
    for tag, d in (('band', (0.0, 0.0)), ('band3', wor_band.STAR_D_3G1V)):
        out[f'WoR_HUD_score_box_{tag}'] = fit_socket(back, BACK_POS, c, wor_band.STAR_BAND_K, d, SPLITS['back'])
        out[f'WoR_HUD_score_front_{tag}'] = fit_socket(front, FRONT_POS, c, wor_band.STAR_BAND_K, d, SPLITS['front'])
    return c, out


def swap(root, tag):
    def walk(e):
        t = e.extra.get('texture')
        if t in ('WoR_HUD_score_box', 'WoR_HUD_score_front'):
            e.extra['texture'] = f'{t}_{tag}'
        for ch in e.children:
            walk(ch)
    walk(root)


def render(root, x0, y0, x1, y1, K=6, glow=1.0):
    img = Image.new('RGBA', ((x1 - x0) * K, (y1 - y0) * K), (0, 0, 0, 255))
    vals = preview_hud.state(1.6, 0.6, 4)
    vals['star_meter_num'] = {'text': '5'}
    vals['band_HUD_gold_star_glow'] = {'alpha': glow}
    preview_hud.draw(img, [((0.0, 0.0), root)], (-x0 * K, -y0 * K), K, vals)
    return img.convert('RGB')


def main():
    c, tex = textures()
    print('star centre (group frame)', c)
    prev = tempfile.mkdtemp()
    for f in os.listdir(r'E:\Dev\ghwt\ghwt-wor-hud\build\preview'):
        shutil.copy(os.path.join(r'E:\Dev\ghwt\ghwt-wor-hud\build\preview', f), prev)
    for n, a in tex.items():
        Image.fromarray(a.astype(np.uint8), 'RGBA').save(os.path.join(prev, n + '.png'))
        Image.fromarray(a.astype(np.uint8), 'RGBA').save(os.path.join(S, n + '.png'))
    preview_hud.PREVIEW = prev
    wor_band.score_desc()
    band_root = desc_gen.ROOTS[wor_band.NAME]
    wor_band.score_desc(wor_band.NAME_3G1V, wor_band.STAR_D_3G1V)
    b3_root = desc_gen.ROOTS[wor_band.NAME_3G1V]
    import copy
    b3_fix = copy.deepcopy(b3_root)
    swap(b3_fix, 'band3')
    band_fix = copy.deepcopy(band_root)
    swap(band_fix, 'band')
    one = desc_gen.ROOTS['wor_band_meter_1g_ghwor']
    # group frame crop around the star; 3g1v star centre moved by the nudge
    cx, cy = c
    box = lambda dx=0.0, dy=0.0: (int(cx + dx - 49), int(cy + dy - 40), int(cx + dx + 66), int(cy + dy + 43))
    tiles = [('1-player 1.0 (as 2.14)', render(one, *box())),
             ('3g1v 2.15 build (offline)', render(b3_root, *box(-3.1, -1.6))),
             ('3g1v FIX (offline)', render(b3_fix, *box(-3.1, -1.6))),
             ('band 2.15 build (offline)', render(band_root, *box())),
             ('band FIX (offline)', render(band_fix, *box()))]
    W, H = tiles[0][1].size
    sheet = Image.new('RGB', (3 * (W + 8), 2 * (H + 18)), (60, 0, 0))
    dr = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(tiles):
        x, y = (i % 3) * (W + 8), (i // 3) * (H + 18)
        sheet.paste(im, (x, y + 18))
        dr.text((x + 4, y + 3), name, fill=(255, 255, 0))
    sheet.save(S + r'\socket_fix_render.png')
    print('sheet', sheet.size)
    shutil.rmtree(prev, True)


if __name__ == '__main__':
    main()
