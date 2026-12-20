import unittest

from port_scanner import parse_ports


class ParsePortsTests(unittest.TestCase):
    def test_single_ports(self):
        self.assertEqual(parse_ports("22,80,443"), [22, 80, 443])

    def test_ranges_and_duplicates(self):
        self.assertEqual(parse_ports("80,20-22,22"), [20, 21, 22, 80])

    def test_reversed_range(self):
        self.assertEqual(parse_ports("100-98"), [98, 99, 100])

    def test_invalid_empty(self):
        with self.assertRaises(ValueError):
            parse_ports(",,,")


if __name__ == "__main__":
    unittest.main()
