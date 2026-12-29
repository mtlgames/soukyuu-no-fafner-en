"""PSP PSMF movies (.PMF): read the H.264 stream, swap in a re-encoded one without touching the container.

A PMF is a 0x800-byte PSMF header + 2048-byte MPEG-PS packs; video is PES stream 0xE0. `swap` keeps every pack, PES
header, timestamp and table byte for byte and only overwrites the 0xE0 payload: the new stream must have the same access
units (frames), same keyframes, each no bigger than the original's (padded with trailing zeros).
"""
import math
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor

FINEST = 24   # quantizer; a finer one only makes the release patch bigger


def pes_payloads(data):
    """[(offset, length)] of every video (0xE0) PES payload, in stream order."""
    out = []
    pos = 0x800 if data[:4] == b"PSMF" else 0
    while pos + 4 <= len(data):
        if data[pos:pos + 3] != b"\x00\x00\x01":
            raise ValueError(f"no start code at 0x{pos:x}")
        sid = data[pos + 3]
        if sid == 0xBA:                             # pack header (MPEG-2): 14 bytes + stuffing
            pos += 14 + (data[pos + 13] & 7)
            continue
        if sid == 0xB9:                             # program end
            pos += 4
            continue
        n = struct.unpack(">H", data[pos + 4:pos + 6])[0]
        if sid == 0xE0:
            hl = data[pos + 8]                      # MPEG-2 PES: flags, flags, header length
            out.append((pos + 9 + hl, n - 3 - hl))
        pos += 6 + n
    return out


def es(data):
    return b"".join(data[o:o + n] for o, n in pes_payloads(data))


def nals(stream):
    """[(start of the start code, nal type)] in an Annex B stream."""
    out = []
    i = stream.find(b"\x00\x00\x01")
    while i >= 0:
        s = i - 1 if i > 0 and stream[i - 1] == 0 else i
        out.append((s, stream[i + 3] & 0x1F))
        i = stream.find(b"\x00\x00\x01", i + 3)
    return out


def access_units(stream):
    """Split at access unit delimiters (type 9) or, without them, before each SPS/first slice (first_mb == 0)."""
    ns = nals(stream)
    starts = []
    if any(t == 9 for _, t in ns):
        starts = [s for s, t in ns if t == 9]
    else:
        pending = None
        for s, t in ns:
            if t in (6, 7, 8) and pending is None:
                pending = s
            if t in (1, 5):
                hdr = stream.find(b"\x00\x00\x01", s) + 4
                if stream[hdr] & 0x80:              # ue(v) first_mb_in_slice == 0 -> leading bit 1
                    starts.append(pending if pending is not None else s)
                pending = None
        if not starts:
            raise ValueError("no slices")
    starts[0] = 0
    return [stream[a:b] for a, b in zip(starts, starts[1:] + [len(stream)])]


def is_key(au):
    return any(t == 5 for _, t in nals(au))


def swap(data, new_aus):
    """data with its video payload replaced by new_aus padded to the original frame sizes."""
    old = access_units(es(data))
    if len(old) != len(new_aus):
        raise ValueError(f"{len(new_aus)} frames, original has {len(old)}")
    over = [(i, len(n), len(o)) for i, (o, n) in enumerate(zip(old, new_aus)) if len(n) > len(o)]
    if over:
        raise ValueError(f"{len(over)} frames too big (index, new, old): {over[:8]}")
    keys = [i for i, o in enumerate(old) if is_key(o)]
    nkeys = [i for i, n in enumerate(new_aus) if is_key(n)]
    if keys != nkeys:
        raise ValueError(f"keyframes differ: original {keys}, new {nkeys}")
    stream = b"".join(n.ljust(len(o), b"\x00") for o, n in zip(old, new_aus))
    out = bytearray(data)
    pos = 0
    for o, n in pes_payloads(data):
        out[o:o + n] = stream[pos:pos + n]
        pos += n
    assert pos == len(stream)
    return bytes(out)


def _x264(frames, qps):
    """Access units of one closed keyframe group: H.264 Main 2.1 like the originals (1 reference, no B frames)."""
    n, h, w, _ = frames.shape
    zones = "/".join(f"{i},{i},q={q}" for i, q in enumerate(qps))
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "30000/1001", "-i", "-",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "main", "-level", "2.1", "-bf", "0", "-refs", "1",
                        "-preset", "slow", "-crf", str(qps[0]),   # -qp would clamp the zones; the keyframe goes by crf, not by its zone
                        "-qmin", "1", "-qmax", "51", "-qdiff", "51",
                        "-colorspace", "smpte170m", "-threads", "1", "-x264-params",
                        f"keyint=9999:min-keyint=1:scenecut=0:aud=1:open-gop=0:weightp=0:mbtree=0:zones={zones}",
                        "-bsf:v", "filter_units=remove_types=6", "-f", "h264", "-"], input=frames.tobytes(), capture_output=True, check=True)
    aus = access_units(r.stdout)
    assert len(aus) == n, f"{len(aus)} access units for {n} frames"
    return aus


def encode(frames, room, tries=30):
    """Access units of one keyframe group, each at most room[i] bytes: a frame that is too big gets a coarser quantizer. A frame
    whose room is too small even for the coarsest one shows the picture before it."""
    frames, qps = frames.copy(), [FINEST] * len(room)
    for _ in range(tries):
        aus = _x264(frames, qps)
        ratio = [len(a) / r for a, r in zip(aus, room)]
        if max(ratio) <= 1:
            return aus
        for i, r in enumerate(ratio):
            if r > 1 and qps[i] >= 48 and i:
                frames[i] = frames[i - 1]
        qps = [min(51, q + max(1, math.ceil(6 * math.log2(r)))) if r > 1 else q for q, r in zip(qps, ratio)]
    raise ValueError(f"no fit: frame, bytes, room {[(i, len(a), r) for i, (a, r) in enumerate(zip(aus, room)) if len(a) > r]}")


def replace(data, frames, changed):
    """The movie with frames[i] (n, h, w, RGB) in place of its picture for every i in changed: the keyframe groups that hold
    one are encoded again, the others keep their bytes."""
    old = access_units(es(data))
    keys = [i for i, o in enumerate(old) if is_key(o)] + [len(old)]
    groups = [(a, b) for a, b in zip(keys, keys[1:]) if any(a <= i < b for i in changed)]
    with ThreadPoolExecutor(6) as pool:
        done = list(pool.map(lambda g: encode(frames[g[0]:g[1]], [len(o) for o in old[g[0]:g[1]]]), groups))
    new = list(old)
    for (a, b), aus in zip(groups, done):
        new[a:b] = aus
    return swap(data, new)
