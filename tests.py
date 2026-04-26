"""
tests.py  –  Address Validator & Cleaner
Run:  python tests.py
"""

import unittest
from validator import AddressValidator, AddressCleaner, AddressProcessor


class TestCleaner(unittest.TestCase):

    def setUp(self):
        self.c = AddressCleaner()

    def test_title_case(self):
        street, *_ = self.c.clean("123 MAIN STREET", "", "", "")
        self.assertEqual(street, "123 Main St")

    def test_abbreviates_street_type(self):
        street, *_ = self.c.clean("500 Oak Avenue", "", "", "")
        self.assertIn("Ave", street)

    def test_state_full_name(self):
        _, _, state, _ = self.c.clean("", "", "california", "")
        self.assertEqual(state, "CA")

    def test_state_uppercase(self):
        _, _, state, _ = self.c.clean("", "", "tx", "")
        self.assertEqual(state, "TX")

    def test_removes_accents(self):
        street, *_ = self.c.clean("123 Rúa Principal", "", "", "")
        self.assertNotIn("ú", street)


class TestValidator(unittest.TestCase):

    def setUp(self):
        self.v = AddressValidator()

    def test_valid_full_address(self):
        r = self.v.validate("742 Evergreen Terrace", "Springfield", "IL", "62704")
        self.assertTrue(r.is_valid)
        self.assertEqual(r.issues, [])

    def test_missing_street_number(self):
        r = self.v.validate("Main Street", "Austin", "TX", "78701")
        self.assertFalse(r.is_valid)
        self.assertTrue(len(r.issues) > 0)

    def test_intersection_rejected(self):
        r = self.v.validate("Main St & Oak Ave", "Dallas", "TX", "75201")
        self.assertFalse(r.is_valid)

    def test_invalid_zip(self):
        r = self.v.validate("456 Oak Ave", "LA", "CA", "ABCDE")
        self.assertFalse(r.is_valid)

    def test_unknown_state(self):
        r = self.v.validate("99 Harbor Dr", "Sydney", "NS", "2000")
        self.assertFalse(r.is_valid)

    def test_state_filter_pass(self):
        v = AddressValidator(state_filter="CA")
        r = v.validate("123 Main St", "Los Angeles", "CA", "90001")
        self.assertTrue(r.is_valid)

    def test_state_filter_fail(self):
        v = AddressValidator(state_filter="CA")
        r = v.validate("123 Main St", "Austin", "TX", "78701")
        self.assertFalse(r.is_valid)

    def test_cleaned_title_case(self):
        r = self.v.validate("123 oak avenue", "austin", "TX", "78701")
        self.assertIn("Oak", r.cleaned)


class TestProcessor(unittest.TestCase):

    ADDRESSES = [
        {"street": "742 Evergreen Terrace", "city": "Springfield", "state": "IL", "zip_code": "62704"},
        {"street": "350 Fifth Avenue",       "city": "New York",    "state": "NY", "zip_code": "10118"},
        {"street": "742 Evergreen Terrace",  "city": "Springfield", "state": "IL", "zip_code": "62704"},  # dup
        {"street": "Bad Address",            "city": "",            "state": "",   "zip_code": ""},
    ]

    def test_counts(self):
        p = AddressProcessor()
        out = p.process(self.ADDRESSES)
        self.assertEqual(out["total"],      4)
        self.assertEqual(out["duplicates"], 1)
        self.assertEqual(out["valid"],      2)

    def test_deduplication(self):
        p = AddressProcessor()
        out = p.process(self.ADDRESSES)
        dup = [r for r in out["results"] if "Duplicate removed" in r.issues]
        self.assertEqual(len(dup), 1)

    def test_state_filter(self):
        addresses = [
            {"street": "123 Main St", "city": "LA",      "state": "CA", "zip_code": "90001"},
            {"street": "456 Oak Ave", "city": "Houston", "state": "TX", "zip_code": "77001"},
        ]
        p = AddressProcessor(state_filter="CA")
        out = p.process(addresses)
        self.assertEqual(out["valid"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
