"""WoR audio extraction helpers (tools/wor_yourock.py you_rock_sound): read an Xbox FSB4 bank's sample headers, wrap
raw XMA data as an XMA2 WAVE file, run ffmpeg. (The main menu music collection that used them lives in its own repo,
ghwtde-all-main-menu-music.)"""
import math, struct, subprocess


def fsb4_samples(path):
    """[(name, samples, bytes, mode, freq, chans, data offset)] of an FSB4 bank."""
    with open(path, 'rb') as f:
        h = f.read(48)
        magic, num, shdr, _ = struct.unpack_from('<4sIII', h, 0)
        assert magic == b'FSB4', magic
        hdr = f.read(shdr)
    out, p, off = [], 0, 48 + shdr
    for _ in range(num):
        size = struct.unpack_from('<H', hdr, p)[0]
        name = hdr[p + 2:p + 32].split(b'\0')[0].decode('latin-1')
        nsamp, nbytes, _, _, mode = struct.unpack_from('<IIIII', hdr, p + 32)
        freq, _, _, _, chans = struct.unpack_from('<iHhHH', hdr, p + 52)
        out.append((name, nsamp, nbytes, mode, freq, chans, off))
        off += nbytes
        p += size
    return out


def xma2_riff(raw, samples, freq, chans):
    """Raw FSB4 XMA data as an XMA2 WAVE file (WAVEFORMATEX 0x166 + XMA2WAVEFORMATEX)."""
    block = 0x10000
    xma2 = struct.pack('<HIIIIIIIBBH', (chans + 1) // 2, {1: 0x4, 2: 0x3}.get(chans, 0), samples, block, 0, samples,
                       0, 0, 0, 4, max(1, math.ceil(len(raw) / block)))
    fmt = struct.pack('<HHIIHHH', 0x166, chans, freq, freq * chans * 2, 2048, 16, len(xma2)) + xma2
    body = b'WAVE' + b'fmt ' + struct.pack('<I', len(fmt)) + fmt + b'data' + struct.pack('<I', len(raw)) + raw
    return b'RIFF' + struct.pack('<I', len(body)) + body


def ffmpeg(*args):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    return r.stderr
