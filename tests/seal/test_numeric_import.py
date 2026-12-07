import unittest
from seal import numeric

class TestNumericImport(unittest.TestCase):
    def test_import(self):
        self.assertIsNotNone(numeric)

if __name__ == '__main__':
    unittest.main()
