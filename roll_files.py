"""Check the local roll files without fetching or reading any voter records."""

import argparse
import csv
from collections import Counter
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

from pypdf import PdfReader

INDEX = Path(__file__).parent / "data" / "up-2023-electoral-rolls.csv"


class InvalidPDF(ValueError):
    """The file cannot be confirmed as a PDF with at least one page."""


def check_pdf(stream):
    try:
        reader = PdfReader(stream, strict=True)
        pages = len(reader.pages)
    except Exception as exc:
        # Malformed cross-references can also raise built-in exceptions.
        raise InvalidPDF("Cannot read the PDF page tree") from exc
    if not pages:
        raise InvalidPDF("Empty page tree")


def check_existing(path):
    if not Path(path).exists():
        return False
    with open(path, "rb") as file:
        check_pdf(file)
    return True


def save_pdf(path, status, content):
    if status != 200:
        raise InvalidPDF(f"Unexpected HTTP status {status}")
    check_pdf(BytesIO(content))
    path = Path(path)
    file = NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(file.name)
    try:
        with file:
            file.write(content)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def expected_files(index):
    names = set()
    parts = set()
    with index.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            key = int(row["AC_Number"]), int(row["Part_Number"])
            if key in parts:
                raise ValueError(f"Repeated constituency and part {key}")
            parts.add(key)
            names.add(f"{row['District']}_{key[0]}_{key[1]}.pdf")
    if not names:
        raise ValueError("No parts in index")
    return names


def inventory(folder, index=INDEX):
    expected = expected_files(index)
    files = [p for p in folder.rglob("*") if p.suffix.lower() == ".pdf" and p.is_file()]
    counts = Counter(p.name for p in files)
    invalid = 0
    for path in files:
        try:
            if not check_existing(path):
                invalid += 1
        except (InvalidPDF, OSError):
            invalid += 1
    return {
        "missing": len(expected - counts.keys()),
        "unexpected": len(counts.keys() - expected),
        "duplicate_copies": len(files) - len(counts),
        "unreadable": invalid,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory of extracted PDFs")
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("Expected a directory")
    issues = inventory(args.folder)
    print(issues)
    raise SystemExit(int(any(issues.values())))
