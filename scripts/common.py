"""
Shared utilities for hallitusohjelmat morphological analysis.

All analysis scripts import from this module to ensure consistent
tokenization, boilerplate removal, era definitions, and government
exclusions across the pipeline.

Key conventions:
  - Frequencies are normalized to per 10,000 tokens for comparability
  - Governments 71 (Kiviniemi) and 73 (Stubb) are excluded as mid-term
    PM swaps with tiedonanto, not full government programs
  - Era boundaries: 1917-1944, 1945-1965, 1966-1982, 1983-1994, 1995-2014, 2015-2023
  - Voikko PERSON=4 means passive voice in Finnish
"""

import csv
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

# ---------------------------------------------------------------------------
# Paths (relative to repository root)
# ---------------------------------------------------------------------------

REPO_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_DIR / "data"
OUT_DIR = REPO_DIR / "results"
META_PATH = DATA_DIR / "metadata.json"

# ---------------------------------------------------------------------------
# Boilerplate removal
# ---------------------------------------------------------------------------

# Website navigation lines from valtioneuvosto.fi
NAV_LINES = {
    "hyppää sisältöön", "media", "valtioneuvosto", "hakusana",
    "yhteystiedot", "ajankohtaista", "orpon hallitus", "päätökset",
    "säädösvalmistelu ja kehittämishankkeet", "tietoa sivustosta",
    "hallitusohjelmat vuodesta 1917",
}

# PDF metadata / header patterns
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


def strip_boilerplate(text: str, *, preserve_newlines: bool = False) -> str:
    """Remove website nav chrome and PDF metadata from government program text.

    Args:
        text: Raw text of a government program file.
        preserve_newlines: If True, join cleaned lines with newlines
            (needed for sentence splitting). If False (default), join
            with spaces for flat tokenization.

    Returns:
        Cleaned text string.
    """
    cleaned = []
    for line in text.split('\n'):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower() in NAV_LINES:
            continue
        if any(p.match(stripped) for p in PDF_PATTERNS):
            continue
        cleaned.append(stripped)
    return '\n'.join(cleaned) if preserve_newlines else ' '.join(cleaned)


# ---------------------------------------------------------------------------
# Tokenization
# ---------------------------------------------------------------------------

TOKEN_RE = re.compile(
    r"[a-zäöåA-ZÄÖÅ][\w'-]*[a-zäöåA-ZÄÖÅ]|[a-zäöåA-ZÄÖÅ]",
    re.UNICODE,
)


def tokenize(text: str) -> list[str]:
    """Extract word tokens from text."""
    return TOKEN_RE.findall(text)


# ---------------------------------------------------------------------------
# Sentence splitting
# ---------------------------------------------------------------------------

SENT_SPLIT = re.compile(
    r'(?<=[.!?])\s+(?=[A-ZÄÖÅ])'       # period/!/? + space + uppercase
    r'|(?<=\n)(?=[A-ZÄÖÅ•\-–—\d])'     # newline + uppercase/bullet
)


def extract_sentences(text: str) -> list[str]:
    """Split text into sentences/bullet points.

    Args:
        text: Text with preserved newlines
            (use strip_boilerplate(preserve_newlines=True)).

    Returns:
        List of sentence strings longer than 10 characters.
    """
    sentences = []
    for line in text.split('\n'):
        line = line.strip()
        if not line or len(line) < 10:
            continue
        for part in SENT_SPLIT.split(line):
            part = part.strip()
            if len(part) > 10:
                sentences.append(part)
    return sentences


# ---------------------------------------------------------------------------
# Eras
# ---------------------------------------------------------------------------

ERAS = [
    ('1917-1944', lambda y: y <= 1944),
    ('1945-1965', lambda y: 1945 <= y <= 1965),
    ('1966-1982', lambda y: 1966 <= y <= 1982),
    ('1983-1994', lambda y: 1983 <= y <= 1994),
    ('1995-2014', lambda y: 1995 <= y <= 2014),
    ('2015-2023', lambda y: 2015 <= y <= 2023),
]

ERA_NAMES = [e[0] for e in ERAS]


def era_for_year(year: int) -> str | None:
    """Return the era name for a given year, or None."""
    for era_name, filt in ERAS:
        if filt(year):
            return era_name
    return None


# ---------------------------------------------------------------------------
# Excluded governments
# ---------------------------------------------------------------------------

# Kiviniemi (71) and Stubb (73): mid-term PM swaps with tiedonanto,
# not full government programs. Including them would distort metrics.
EXCLUDE_GOVS = {71, 73}

# String-form exclusions for scripts that work from CSV column names
EXCLUDE_GOV_KEYS = {'71_2010_Kiviniemi', '73_2014_Stubb'}

# ---------------------------------------------------------------------------
# Government iteration
# ---------------------------------------------------------------------------


@dataclass
class Gov:
    """A government program with its metadata and tokenized text."""
    num: int
    year: int
    name: str
    text: str
    tokens: list[str]

    @property
    def era(self) -> str | None:
        return era_for_year(self.year)


def load_metadata() -> list[dict]:
    """Load government metadata from data/metadata.json."""
    with open(META_PATH) as f:
        return json.load(f)


def iterate_governments(
    *,
    min_tokens: int = 100,
    preserve_newlines: bool = False,
) -> Iterator[Gov]:
    """Yield Gov objects for each valid government program.

    Skips excluded governments (mid-term PM swaps) and programs
    shorter than min_tokens.

    Args:
        min_tokens: Minimum word count to include a program.
        preserve_newlines: Pass to strip_boilerplate (True for
            scripts that need sentence splitting).

    Yields:
        Gov objects in numeric order.
    """
    metadata = load_metadata()
    meta_by_num = {m['number']: m for m in metadata}

    for txt_path in sorted(DATA_DIR.glob("hallitus*.txt")):
        match = re.search(r'hallitus(\d+)\.txt', txt_path.name)
        if not match:
            continue
        num = int(match.group(1))
        if num in EXCLUDE_GOVS:
            continue

        meta = meta_by_num.get(num, {})
        name = meta.get('name', f'gov_{num}')
        year = meta.get('year', 0)

        raw_text = txt_path.read_text(encoding='utf-8', errors='ignore')
        text = strip_boilerplate(raw_text, preserve_newlines=preserve_newlines)
        tokens = tokenize(text)

        if len(tokens) < min_tokens:
            continue

        yield Gov(num=num, year=year, name=name, text=text, tokens=tokens)


# ---------------------------------------------------------------------------
# Voikko analysis helpers
# ---------------------------------------------------------------------------


def analyze_token(voikko, token: str) -> dict:
    """Analyze a single token with Voikko.

    Args:
        voikko: A libvoikko.Voikko('fi') instance.
        token: The word to analyze.

    Returns:
        Dict with keys: token, baseform, word_class, person, mood,
        tense, participle, negative.
    """
    analyses = voikko.analyze(token.lower())
    if analyses:
        a = analyses[0]
        return {
            'token': token.lower(),
            'baseform': a.get('BASEFORM', token.lower()),
            'word_class': a.get('CLASS', 'unknown'),
            'person': a.get('PERSON', ''),
            'mood': a.get('MOOD', ''),
            'tense': a.get('TENSE', ''),
            'participle': a.get('PARTICIPLE', ''),
            'negative': a.get('NEGATIVE', ''),
        }
    return {
        'token': token.lower(),
        'baseform': token.lower(),
        'word_class': 'unknown',
        'person': '', 'mood': '', 'tense': '',
        'participle': '', 'negative': '',
    }


def analyze_tokens(voikko, tokens: list[str]) -> list[dict]:
    """Analyze all tokens with Voikko. See analyze_token for dict keys."""
    return [analyze_token(voikko, t) for t in tokens]


# ---------------------------------------------------------------------------
# CSV helpers (for scripts that read intermediate CSV outputs)
# ---------------------------------------------------------------------------


def load_csv(path: Path) -> list[dict]:
    """Load a CSV file into a list of dicts."""
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def get_gov_columns(headers: list[str]) -> list[str]:
    """Extract government column names (format: NN_YYYY_Name) from CSV headers."""
    return [h for h in headers if len(h) >= 2 and h[:2].isdigit() and '_' in h]


def parse_gov_col(col: str) -> tuple[int, int, str]:
    """Parse 'NN_YYYY_Name' column name into (number, year, name)."""
    parts = col.split('_', 2)
    return int(parts[0]), int(parts[1]), parts[2] if len(parts) > 2 else ''


# ---------------------------------------------------------------------------
# Statistics helpers
# ---------------------------------------------------------------------------


def z_score(values: list[float]) -> list[float]:
    """Z-score normalize a list of values (population statistics)."""
    n = len(values)
    if n == 0:
        return []
    mean = sum(values) / n
    variance = sum((v - mean) ** 2 for v in values) / n
    std = math.sqrt(variance) if variance > 0 else 1
    return [(v - mean) / std for v in values]


def ensure_output_dir():
    """Create the results/ directory if it doesn't exist."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
