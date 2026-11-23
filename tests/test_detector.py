import unittest
from src.detector import is_version_compatible, parse_version


class TestDetector(unittest.TestCase):
    def test_parse_version(self):
        self.assertEqual(parse_version("6.0.11"), (6, 0, 11))
        self.assertEqual(parse_version("ngspice-36"), (36,))

    def test_version_compatibility(self):
        self.assertTrue(is_version_compatible("38", "36"))
        self.assertTrue(is_version_compatible("6.0.0", "6.0"))
        self.assertFalse(is_version_compatible("5.9.9", "6.0.0"))


if __name__ == "__main__":
    unittest.main()
