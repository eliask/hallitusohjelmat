#!/usr/bin/env python3
"""
Section-level morphological analysis of large government programs.

Splits programs into sections by heading, then computes per-section
verb profiles (passive %, commitment category distribution, key verbs).
Only processes programs with >2000 tokens (enough to have sections).

Tests whether verb profiles differ across policy domains within a
single government program. E.g., do fiscal sections use more mechanism
verbs than social policy sections?

Usage: uv run python scripts/13_section_analysis.py
"""

import csv
import re
from collections import Counter
from dataclasses import dataclass

import libvoikko

from common import (
    OUT_DIR,
    iterate_governments,
    tokenize,
    analyze_tokens,
    ensure_output_dir,
    era_for_year,
    strip_boilerplate,
    DATA_DIR,
    EXCLUDE_GOVS,
)

# Heading pattern: "N Heading" or "N. Heading" or "N.N Heading"
# Must start at beginning of line, number, optional dot/subsection, then uppercase
HEADING_RE = re.compile(
    r'^(\d+(?:\.\d+)?)[.\s]\s*([A-ZÄÖÅ].*)',
)

# Page header boilerplate (PDF artifacts like "6VAHVA JA VÄLITTÄVÄ SUOMI...")
PAGE_HEADER_RE = re.compile(
    r'^\d+[A-ZÄÖÅ]{4,}',
)

# Verb commitment categories (same as 11_hallitus_verbs.py)
COMMIT_VERBS = {
    'pyrkiä', 'ryhtyä', 'katsoa', 'tahtoa', 'aikoa',
    'toivoa', 'tulla', 'pitää',
}
ACTION_VERBS = {
    'toteuttaa', 'tehdä', 'uudistaa', 'säätää', 'perustaa',
    'antaa', 'käynnistää', 'leikata', 'poistaa', 'muuttaa',
    'lakkauttaa', 'purkaa', 'sopeuttaa',
}
INTENT_VERBS = {
    'edistää', 'kehittää', 'tukea', 'vahvistaa', 'parantaa',
    'turvata', 'lisätä', 'varmistaa', 'jatkaa',
}
DEFER_VERBS = {
    'selvittää', 'arvioida', 'seurata', 'tarkastella', 'kartoittaa',
}


def classify_verb(baseform: str) -> str:
    if baseform in COMMIT_VERBS:
        return 'COMMIT'
    if baseform in ACTION_VERBS:
        return 'ACTION'
    if baseform in INTENT_VERBS:
        return 'INTENT'
    if baseform in DEFER_VERBS:
        return 'DEFER'
    return 'OTHER'


@dataclass
class Section:
    number: str          # e.g. "1" or "1.1"
    title: str           # heading text
    text: str            # section body
    tokens: list[str]


def split_sections(raw_text: str) -> list[Section]:
    """Split government program text into sections by heading."""
    lines = raw_text.split('\n')
    sections = []
    current_num = '0'
    current_title = 'Johdanto'
    current_lines = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            current_lines.append('')
            continue

        # Skip PDF page headers
        if PAGE_HEADER_RE.match(stripped):
            continue

        m = HEADING_RE.match(stripped)
        if m:
            # Save previous section
            body = '\n'.join(current_lines).strip()
            if body:
                tokens = tokenize(body)
                if tokens:
                    sections.append(Section(
                        number=current_num,
                        title=current_title,
                        text=body,
                        tokens=tokens,
                    ))

            current_num = m.group(1)
            current_title = m.group(2).strip()
            current_lines = []
        else:
            current_lines.append(stripped)

    # Final section
    body = '\n'.join(current_lines).strip()
    if body:
        tokens = tokenize(body)
        if tokens:
            sections.append(Section(
                number=current_num,
                title=current_title,
                text=body,
                tokens=tokens,
            ))

    return sections


# Domain classification by heading keywords
DOMAIN_KEYWORDS = {
    'TALOUS': ['talous', 'finanssi', 'vero', 'eläke', 'investoin', 'omistaja',
               'julkinen talous', 'talouspolitiik'],
    'SOTE': ['sosiaali', 'tervey', 'hyvinvoin', 'hoiva', 'sote'],
    'KOULUTUS': ['koulutus', 'oppi', 'sivistys', 'tiede', 'tutkimus', 'kulttuuri'],
    'TYÖ': ['työ', 'työllisyys', 'työelämä', 'työmarkkin', 'elinkeino', 'yrittäj'],
    'TURVALLISUUS': ['turvallisuus', 'puolustus', 'oikeus', 'poliis', 'raja'],
    'ULKO': ['ulko', 'kansainväli', 'eu', 'nato'],
    'YMPÄRISTÖ': ['ympäristö', 'ilmasto', 'energia', 'luonto', 'hiilineutraal'],
    'KUNTA': ['kunta', 'alue', 'maaseutu', 'kaupunki', 'asumi'],
    'HALLINTO': ['hallinto', 'hallinnon', 'digitali', 'tieto'],
    'LIIKENNE': ['liikenne', 'viestintä', 'infra'],
}


def classify_domain(title: str) -> str:
    title_lower = title.lower()
    for domain, keywords in DOMAIN_KEYWORDS.items():
        if any(kw in title_lower for kw in keywords):
            return domain
    return 'MUU'


def analyze_section(voikko, section: Section) -> dict:
    """Compute verb profile for a single section."""
    analyzed = analyze_tokens(voikko, section.tokens)
    total = len(analyzed)
    verbs = [a for a in analyzed if a['word_class'] == 'teonsana']
    n_verbs = len(verbs)

    passive = [v for v in verbs if v['person'] == '4']
    n_passive = len(passive)

    # Verb category counts
    categories = Counter()
    for v in verbs:
        categories[classify_verb(v['baseform'])] += 1

    # Top verbs
    verb_lemmas = Counter(v['baseform'] for v in verbs)

    return {
        'tokens': total,
        'n_verbs': n_verbs,
        'n_passive': n_passive,
        'passive_pct': n_passive / n_verbs if n_verbs else 0,
        'commit_pct': categories['COMMIT'] / n_verbs if n_verbs else 0,
        'action_pct': categories['ACTION'] / n_verbs if n_verbs else 0,
        'intent_pct': categories['INTENT'] / n_verbs if n_verbs else 0,
        'defer_pct': categories['DEFER'] / n_verbs if n_verbs else 0,
        'top_verbs': verb_lemmas.most_common(5),
    }


def main():
    voikko = libvoikko.Voikko('fi')
    ensure_output_dir()

    min_tokens = 2000
    csv_rows = []

    for gov in iterate_governments(min_tokens=min_tokens, preserve_newlines=True):
        sections = split_sections(gov.text)

        # Skip if too few sections (not really structured)
        if len(sections) < 3:
            continue

        print(f"\n{'='*70}")
        print(f"{gov.year} {gov.name} ({gov.num}) — {len(gov.tokens)} tokens, "
              f"{len(sections)} sections")
        print(f"{'='*70}")

        # Analyze each top-level section (skip subsections for overview)
        top_sections = [s for s in sections if '.' not in s.number or s.number == '0']
        if len(top_sections) < 3:
            top_sections = sections  # fall back to all sections

        print(f"\n{'Sec':<6} {'Domain':<12} {'Title':<40} {'Tok':>5} "
              f"{'Pass%':>6} {'COM%':>5} {'ACT%':>5} {'INT%':>5} {'DEF%':>5}  Top verbs")
        print('-' * 130)

        for section in top_sections:
            if len(section.tokens) < 30:
                continue

            result = analyze_section(voikko, section)
            domain = classify_domain(section.title)

            top_v = ', '.join(f"{v}({c})" for v, c in result['top_verbs'][:3])

            print(
                f"{section.number:<6} {domain:<12} "
                f"{section.title[:40]:<40} "
                f"{result['tokens']:>5} "
                f"{result['passive_pct']:>5.0%} "
                f"{result['commit_pct']:>5.0%} "
                f"{result['action_pct']:>5.0%} "
                f"{result['intent_pct']:>5.0%} "
                f"{result['defer_pct']:>5.0%}  "
                f"{top_v}"
            )

            csv_rows.append({
                'gov_number': gov.num,
                'gov_name': gov.name,
                'gov_year': gov.year,
                'era': gov.era,
                'section_number': section.number,
                'section_title': section.title[:80],
                'domain': domain,
                'tokens': result['tokens'],
                'n_verbs': result['n_verbs'],
                'n_passive': result['n_passive'],
                'passive_pct': f"{result['passive_pct']:.4f}",
                'commit_pct': f"{result['commit_pct']:.4f}",
                'action_pct': f"{result['action_pct']:.4f}",
                'intent_pct': f"{result['intent_pct']:.4f}",
                'defer_pct': f"{result['defer_pct']:.4f}",
                'top_3_verbs': '; '.join(f"{v}({c})" for v, c in result['top_verbs'][:3]),
            })

        # Domain summary for this government
        domain_stats = {}
        for section in sections:
            if len(section.tokens) < 30:
                continue
            domain = classify_domain(section.title)
            result = analyze_section(voikko, section)
            if domain not in domain_stats:
                domain_stats[domain] = {
                    'tokens': 0, 'n_verbs': 0, 'n_passive': 0,
                    'commit': 0, 'action': 0, 'intent': 0, 'defer': 0,
                }
            d = domain_stats[domain]
            d['tokens'] += result['tokens']
            d['n_verbs'] += result['n_verbs']
            d['n_passive'] += result['n_passive']
            d['commit'] += int(result['commit_pct'] * result['n_verbs'])
            d['action'] += int(result['action_pct'] * result['n_verbs'])
            d['intent'] += int(result['intent_pct'] * result['n_verbs'])
            d['defer'] += int(result['defer_pct'] * result['n_verbs'])

        if domain_stats:
            print(f"\n  Domain summary:")
            print(f"  {'Domain':<12} {'Tokens':>6} {'Pass%':>6} {'COM%':>5} "
                  f"{'ACT%':>5} {'INT%':>5} {'DEF%':>5}")
            print(f"  {'-'*50}")
            for domain in sorted(domain_stats.keys()):
                d = domain_stats[domain]
                nv = d['n_verbs'] or 1
                print(
                    f"  {domain:<12} {d['tokens']:>6} "
                    f"{d['n_passive']/nv:>5.0%} "
                    f"{d['commit']/nv:>5.0%} "
                    f"{d['action']/nv:>5.0%} "
                    f"{d['intent']/nv:>5.0%} "
                    f"{d['defer']/nv:>5.0%}"
                )

    # Save CSV
    csv_path = OUT_DIR / 'section_analysis.csv'
    fields = [
        'gov_number', 'gov_name', 'gov_year', 'era',
        'section_number', 'section_title', 'domain',
        'tokens', 'n_verbs', 'n_passive',
        'passive_pct', 'commit_pct', 'action_pct', 'intent_pct', 'defer_pct',
        'top_3_verbs',
    ]
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)

    print(f"\n\nSaved: {csv_path}")
    print(f"Total sections analyzed: {len(csv_rows)}")


if __name__ == '__main__':
    main()
