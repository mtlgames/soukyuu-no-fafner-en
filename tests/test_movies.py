import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
