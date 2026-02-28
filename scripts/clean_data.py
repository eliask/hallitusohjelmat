#!/usr/bin/env python3
"""
Clean boilerplate from hallitusohjelmat data files.

Removes website navigation chrome (valtioneuvosto.fi) and PDF metadata
(ISBN, ISSN, publisher info, page numbers) from the raw text files.

The analysis scripts also strip boilerplate at runtime, so this is a
data-quality step for the published repository — readers inspecting
data/ will see clean government program text.

Run once after initial data copy:
  uv run python scripts/clean_data.py

Writes cleaned files back in-place. Reports what was removed.
"""

import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Same patterns as common.py — duplicated here intentionally so this
# script has no dependency on the analysis pipeline.

NAV_LINES = {
    "hyppää sisältöön", "media", "valtioneuvosto", "hakusana",
    "yhteystiedot", "ajankohtaista", "orpon hallitus", "päätökset",
    "säädösvalmistelu ja kehittämishankkeet", "tietoa sivustosta",
    "hallitusohjelmat vuodesta 1917",
}

PDF_PATTERNS = [
    re.compile(r'^ISBN\b', re.I),
    re.compile(r'^ISSN\b', re.I),
    re.compile(r'^Taitto:', re.I),
    re.compile(r'^Tekijänoikeuslaki', re.I),
    re.compile(r'^Valtioneuvosto\s*$', re.I),
    re.compile(r'^Valtioneuvoston (julkaisuja|kanslia|hallintoyksikkö)', re.I),
    re.compile(r'^Helsinki\s+\d{4}\s*$'),
    re.compile(r'^\d+\s*$'),  # lone page numbers
    re.compile(r'^VA\s*LT\s*I\s*O\s*N\s*E\s*U\s*V\s*O\s*S\s*T\s*O', re.I),
]

# Additional patterns for PDF boilerplate not caught above
EXTRA_PDF_PATTERNS = [
    re.compile(r'^Paino:', re.I),
    re.compile(r'^Julkaisujen jakelu', re.I),
    re.compile(r'^Distribution av publikationer', re.I),
    re.compile(r'^julkaisuarkisto\s+Valto', re.I),
    re.compile(r'^Publikations-$', re.I),
    re.compile(r'^arkivet\s+Valto', re.I),
    re.compile(r'^julkaisut\.valtioneuvosto\.fi', re.I),
    re.compile(r'^Julkaisumyynti', re.I),
    re.compile(r'^Beställningar av publikationer', re.I),
    re.compile(r'^PunaMusta\b', re.I),
    re.compile(r'^\d{4}:\d+$'),  # publication numbers like "2023:58"
    # Single-character lines (OCR artifacts from spaced-out PDF labels)
    re.compile(r'^[A-ZÄÖÅ]$'),
    # Table of contents lines with dot leaders (". . . . . . 6" or "....... 6")
    re.compile(r'^.{5,}\s*(\.\s*){4,}\d+\s*$'),
    # Swedish publisher / distribution metadata
    re.compile(r'^Statsrådets\b', re.I),
    re.compile(r'^nätbokhandel', re.I),
    re.compile(r'^verkkokirjakauppa', re.I),
    re.compile(r'^Painotuotteet', re.I),
    re.compile(r'^Sisältö\s*$', re.I),  # lone "Sisältö" heading before ToC
    # URLs and phone numbers
    re.compile(r'^(vn)?julkaisumyynti\.fi', re.I),
    re.compile(r'^\d{4}\s+\d{4}$'),  # phone numbers like "1234 5678"
    re.compile(r'^\d{4}-\d{4}$'),  # ISSN-like numbers
]


def is_boilerplate(line: str) -> bool:
    """Check if a stripped line is boilerplate."""
    if not line:
        return False  # keep blank lines for readability
    if line.lower() in NAV_LINES:
        return True
    if any(p.match(line) for p in PDF_PATTERNS):
        return True
    if any(p.match(line) for p in EXTRA_PDF_PATTERNS):
        return True
    return False


def clean_file(path: Path) -> int:
    """Clean boilerplate from a single file. Returns count of lines removed."""
    text = path.read_text(encoding='utf-8', errors='ignore')
    lines = text.split('\n')

    cleaned = []
    removed = 0
    # Track consecutive blank lines to avoid excessive whitespace
    prev_blank = False

    for line in lines:
        stripped = line.strip()
        if is_boilerplate(stripped):
            removed += 1
            continue
        if not stripped:
            if prev_blank:
                continue  # collapse multiple blank lines
            prev_blank = True
        else:
            prev_blank = False
        cleaned.append(line)

    # Strip leading/trailing blank lines
    while cleaned and not cleaned[0].strip():
        cleaned.pop(0)
    while cleaned and not cleaned[-1].strip():
        cleaned.pop()

    # Write back
    if removed > 0:
        path.write_text('\n'.join(cleaned) + '\n', encoding='utf-8')

    return removed


def main():
    txt_files = sorted(DATA_DIR.glob("hallitus*.txt"))
    print(f"Cleaning {len(txt_files)} data files...\n")

    total_removed = 0
    files_changed = 0

    for path in txt_files:
        removed = clean_file(path)
        if removed > 0:
            print(f"  {path.name}: removed {removed} boilerplate lines")
            total_removed += removed
            files_changed += 1

    print(f"\nDone. Removed {total_removed} boilerplate lines from {files_changed} files.")
    print(f"({len(txt_files) - files_changed} files had no boilerplate.)")


if __name__ == '__main__':
    main()
