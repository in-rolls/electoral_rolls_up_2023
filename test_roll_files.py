import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pypdf import PdfWriter

from roll_files import InvalidPDF, check_existing, expected_files, inventory, save_pdf


def pdf(pages=1):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=72, height=72)
    buf = BytesIO()
    writer.write(buf)
    return buf.getvalue()


class RollFilesTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "East_30_1.pdf"
        self.index = self.root / "parts.csv"
        self.index.write_text("District,AC_Number,Part_Number\nEast,30,1\nWest,30,2\n")

    def test_valid_pdf_keeps_exact_bytes(self):
        self.assertFalse(check_existing(self.path))
        body = pdf(2)
        save_pdf(self.path, 200, body)
        self.assertTrue(check_existing(self.path))
        self.assertEqual(body, self.path.read_bytes())

    def test_invalid_responses_leave_no_file(self):
        for status, body in [
            (200, b"<html>error</html>"),
            (200, b"x" * 20015),
            (200, pdf()[:-12]),
            (200, pdf(0)),
            (403, pdf()),
            (206, pdf()),
        ]:
            with self.subTest(status=status, size=len(body)):
                with self.assertRaises(InvalidPDF):
                    save_pdf(self.path, status, body)
                self.assertFalse(self.path.exists())

    def test_existing_partial_file_raises_and_is_preserved(self):
        self.path.write_bytes(b"%PDF-1.7\n")
        with self.assertRaises(InvalidPDF):
            check_existing(self.path)
        self.assertEqual(b"%PDF-1.7\n", self.path.read_bytes())

    def test_interrupted_replace_keeps_original_and_removes_temporary_file(self):
        self.path.write_bytes(pdf())
        before = self.path.read_bytes()
        with patch.object(Path, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                save_pdf(self.path, 200, pdf(2))
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(set(self.root.iterdir()), {self.path, self.index})

    def test_split_constituency(self):
        self.path.write_bytes(pdf())
        (self.root / "West_30_2.pdf").write_bytes(pdf())
        self.assertFalse(any(inventory(self.root, self.index).values()))

    def test_inventory_counts_problems_independently(self):
        self.path.write_bytes(pdf())
        sub = self.root / "volume"
        sub.mkdir()
        (sub / self.path.name).write_bytes(b"<html>")
        (sub / "East_30_2.pdf").write_bytes(pdf())
        self.assertEqual(
            inventory(self.root, self.index),
            {"missing": 1, "unexpected": 1, "duplicate_copies": 1, "unreadable": 1},
        )

    def test_repeated_part_fails_even_in_different_districts(self):
        with self.index.open("a") as f:
            f.write("East,30,2\n")
        with self.assertRaisesRegex(ValueError, "Repeated"):
            expected_files(self.index)
