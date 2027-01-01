import hashlib
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pmf  # noqa: E402

MOVIE = ROOT / "work/iso/PSP_GAME/USRDIR/DATA/MOVIE/ENDING_A.PMF"


@unittest.skipUnless(MOVIE.exists(), "disc not unpacked")
class Container(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = MOVIE.read_bytes()
        cls.aus = pmf.access_units(pmf.es(cls.data))

    def test_own_frames_give_identical_bytes(self):
        self.assertEqual(pmf.swap(self.data, self.aus), self.data)

    def test_oversized_frame_is_refused(self):
        aus = list(self.aus)
        aus[1] += b"\x00"
        with self.assertRaisesRegex(ValueError, "too big"):
            pmf.swap(self.data, aus)

    def test_conformed_group_has_the_original_sequence_and_the_same_picture(self):
        """Two SPS in one movie hang the game. 70 frames: frame_num wraps in both widths."""
        rng = np.random.default_rng(0)
        frames = np.repeat(np.repeat(rng.integers(0, 255, (70, 34, 60, 3), "u1"), 8, 1), 8, 2)
        aus = pmf._x264(frames, [30] * 70)
        new = pmf.conform(aus, [self.aus[0]] + [self.aus[1]] * 69)
        sps = [p for p in self.aus[0].split(b"\x00\x00\x00\x01") if p and p[0] & 31 == 7]
        self.assertTrue(sps)
        self.assertEqual(sps, [p for p in b"".join(new).split(b"\x00\x00\x00\x01") if p and p[0] & 31 == 7])
        self.assertEqual(decoded(aus), decoded(new))


def decoded(aus):
    r = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-f", "h264", "-i", "-", "-fps_mode", "passthrough", "-f", "rawvideo",
                        "-pix_fmt", "yuv420p", "-"], input=b"".join(aus), capture_output=True, check=True)
    assert len(r.stdout) == len(aus) * 480 * 272 * 3 // 2 and not r.stderr, r.stderr
    return hashlib.sha1(r.stdout).hexdigest()


if __name__ == "__main__":
    unittest.main()
