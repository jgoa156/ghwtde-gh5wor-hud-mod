"""2.12: the measured WoR data the build needs for mock_vocal_wor_v3 (approved 2026-11-29, note ends "As WoR").

The mock redraws the 2.11 run against WoR's full-band footage; these are the measures it drew with, saved so the build
does not need the video: tools/data/vocal_wor_v3.npz

  notes   V (the calibrated vertical cross-section, Q units, RGB) and Hw (the end wall's profile, DQ units, peak 1)
  glow    the now line's green glow: WoR's and 2.11's (quiet frames, RGB over the far background by distance DQG)
  fill    the sung fill's vertical profile (WoR / 2.11, Qf units)
  sp      WoR's star power glows: Tv (top, by canvas row), Ex (along x), Lv / El (under the lyrics)
  arrow   ARROW_K, the arrowheads' calibration (mock_vocal_wor_v3.calibrate_arrows)

usage: python tools/wor_vocal_cal_v3.py [2.11 run folder] [cache folder with wfb_all.npy]
"""
import os
import sys

import numpy as np

_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # tools\ (this script is one level down)
for _d in ('', 'mocks', 'oneoff', 'calib'):
    sys.path.insert(0, os.path.join(_TOOLS, _d))
HERE = _TOOLS
OUT = os.path.join(HERE, 'data', 'vocal_wor_v3.npz')


def main():
    import mock_vocal_wor_v3 as v3
    v2 = v3.v2
    W = v2.wor_all()
    kit = v3.Kit(W)
    ns = kit.ns
    Wmed = np.median(np.stack([np.asarray(W[i]) for i in ns[::2]]).astype(np.float32), 0)
    v3.calibrate_arrows(kit, Wmed)
    G = v2.wor_glows(W)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    np.savez_compressed(OUT, V=kit.N['V'], Hw=v2.norm_end(kit.N['we']), Q=v2.Q, DQN=v2.DQ,
                        gw=kit.gw, go=kit.go, DQG=v3.DQ, fw=kit.fw, fo=kit.fo, Qf=kit.Qf,
                        Tv=G['Tv'], Ex=G['Ex'], Lv=G['Lv'], El=G['El'], arrow_k=np.array(v3.ARROW_K))
    print(OUT, 'arrow_k', v3.ARROW_K)


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    main()
