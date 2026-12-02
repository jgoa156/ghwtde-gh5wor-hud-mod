"""The edited box textures, cols 296..408 rows 0..127, 6x: alpha (grey) and colour over black, back and front."""
import os
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r'E:\Dev\ghwt\ghwt-wor-hud\tools')
os.chdir(r'E:\Dev\ghwt\ghwt-wor-hud')
import paths
import wor_1g

S = r'C:\Users\rockb\AppData\Local\Temp\claude\29abb69cf93759cc\c79847cf-5b81-4fd4-93cf-cbd3337d1633\scratchpad'
tmp = tempfile.mkdtemp()


def edited(name, src):
    p = os.path.join(tmp, name + '.png')
    shutil.copy(os.path.join(paths.WOR_PNG, src + '.png'), p)
    wor_1g.ART_EDITS[name](p)
    return np.asarray(Image.open(p).convert('RGBA')).astype(float)


back = edited('WoR_HUD_score_box', 'band_HUD_star_score_meter')
front = edited('WoR_HUD_score_front', 'band_HUD_star_score_meter_front')
np.save(S + r'\back_edited.npy', back)
np.save(S + r'\front_edited.npy', front)
X0, X1, K = 296, 408, 6
tiles = []
for name, t in (('back', back), ('front', front)):
    c = t[:, X0:X1]
    a = np.repeat(c[..., 3:4], 3, 2)
    col = c[..., :3] * c[..., 3:4] / 255
    for lab, arr in ((f'{name} alpha', a), (f'{name} rgb x alpha', col * (2.0 if name == 'front' else 3.0))):
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).resize(((X1 - X0) * K, 128 * K), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        for x in range(0, X1 - X0, 8):
            dr.line((x * K, 0, x * K, 5), fill=(255, 255, 0))
            dr.text((x * K + 1, 6), str(X0 + x), fill=(255, 255, 0))
        for y in range(0, 128, 8):
            dr.line((0, y * K, 5, y * K), fill=(0, 255, 255))
            dr.text((6, y * K + 1), str(y), fill=(0, 255, 255))
        tiles.append((lab, im))
W = (X1 - X0) * K
sheet = Image.new('RGB', (W * 2 + 8, (128 * K + 16) * 2), (60, 0, 0))
dr = ImageDraw.Draw(sheet)
for i, (lab, im) in enumerate(tiles):
    x, y = (i % 2) * (W + 8), (i // 2) * (128 * K + 16)
    sheet.paste(im, (x, y + 16))
    dr.text((x + 4, y + 2), lab, fill=(255, 255, 255))
sheet.save(S + r'\socket_alpha.png')
print(sheet.size)
shutil.rmtree(tmp, True)
