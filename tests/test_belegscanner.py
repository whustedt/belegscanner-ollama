"""Kleine Unit-Tests ohne echte Belege, Ollama oder OCR-Installation."""
import tempfile
import unittest
from pathlib import Path

import belegscanner as b


class NamingTest(unittest.TestCase):
    def setUp(self):
        self.text = "Rechnung Apple Store\n28.12.2026\niPad Pro\nGesamtbetrag 1.500,00 €"
        self.data = {
            "date": "2026-12-28",
            "date_evidence": "28.12.2026",
            "title": "iPad Pro Rechnung Apple Store",
            "total": "1500.00",
            "amount_evidence": "1.500,00",
            "currency": "EUR",
            "review_reason": None,
        }

    def test_valid(self):
        stem, _, reasons = b.validate(self.data, self.text)
        self.assertEqual(stem, "20261228 iPad Pro Rechnung Apple Store 1500€")
        self.assertFalse(reasons)

    def test_wrong_amount(self):
        self.data["total"] = "150.00"
        self.assertIsNone(b.validate(self.data, self.text)[0])

    def test_wrong_date(self):
        self.data["date"] = "2026-12-29"
        self.assertIsNone(b.validate(self.data, self.text)[0])

    def test_missing_amount(self):
        self.data.update(total=None, amount_evidence=None, currency=None)
        self.assertIsNone(b.validate(self.data, self.text)[0])

    def test_review(self):
        self.data["review_reason"] = "Mehrere Belege"
        self.assertIsNone(b.validate(self.data, self.text)[0])

    def test_safe_filename(self):
        self.assertEqual(b.safe_title("../bad/name:hello.pdf"), "bad name hello")


class PublicationTest(unittest.TestCase):
    def test_collision(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            out = path / "out"
            a, z = path / "a", path / "z"
            a.write_bytes(b"one")
            z.write_bytes(b"two")
            first = b.publish(a, out, "Test")
            second = b.publish(z, out, "Test")
            self.assertEqual(first.name, "Test.pdf")
            self.assertEqual(second.name, "Test (2).pdf")
            self.assertEqual(first.read_bytes(), b"one")
            self.assertEqual(second.read_bytes(), b"two")

    def test_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            a = Path(temp) / "a"
            z = Path(temp) / "z"
            a.write_bytes(b"beleg")
            z.write_bytes(b"beleg")
            self.assertEqual(b.file_hash(a), b.file_hash(z))


if __name__ == "__main__":
    unittest.main()
