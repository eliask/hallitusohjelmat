#!/usr/bin/env python3
"""
Bigram/collocation analysis of hallitusohjelmat.

Key questions:
1. What follows "selvitetään"? (modifier predicts outcome per Gemini)
2. Multi-word escape patterns: "asetetaan työryhmä", "kehysten puitteissa"
3. What objects get "kehitetään", "turvataan", "edistetään"?

Usage: uv run python scripts/05_bigrams.py
"""

import csv
import re
from collections import Counter, defaultdict

import libvoikko

from common import (
    OUT_DIR, ERAS, ERA_NAMES, iterate_governments,
    analyze_token, ensure_output_dir
)


# Key verbs to track collocations for
TARGET_VERBS = {
    'selvittää', 'kehittää', 'edistää', 'turvata', 'vahvistaa',
    'toteuttaa', 'varmistaa', 'arvioida', 'uudistaa', 'lisätä',
    'parantaa', 'tukea',
}

# Multi-word escape patterns to search for
ESCAPE_PATTERNS = [
    ('selvitetään_mahdollisuudet', r'selvite\w+\s+mahdollisuu\w+'),
    ('selvitetään_ja_verb', r'selvite\w+\s+ja\s+\w+[td]aan'),
    ('asetetaan_työryhma', r'asete\w+\s+työryhmä\w*'),
    ('asetetaan_selvitys', r'asete\w+\s+selvitys\w*'),
    ('kehysten_puitteissa', r'kehy\w+\s+puittei\w+'),
    ('kolmikantaisesti', r'kolmikantai\w+'),
    ('tavoitteena_on', r'tavoitteena\s+on\b'),
    ('hallitus_pyrkii', r'hallitus\s+pyrkii\b'),
    ('hallitus_toteuttaa', r'hallitus\s+toteutta\w+'),
    ('hallitus_selvittaa', r'hallitus\s+selvittä\w+'),
    ('on_valttamatonta', r'on\s+välttämätön\w*'),
    ('mikali_taloustilanne', r'mikäli\s+taloustilanne\w*'),
]


def main():
    ensure_output_dir()
    voikko = libvoikko.Voikko('fi')

    # Storage
    # For each target verb: what lemma follows it? {verb_lemma: Counter(next_lemma -> count)}
    verb_followers = defaultdict(lambda: defaultdict(Counter))  # era -> verb -> Counter(follower)
    verb_followers_global = defaultdict(Counter)  # verb -> Counter(follower)

    # Escape pattern counts per government
    escape_results = []

    # Bigram frequencies (lemma pairs) per era
    era_bigrams = defaultdict(Counter)

    for gov in iterate_governments(min_tokens=100):
        # Determine era
        era = gov.era

        # Analyze all tokens
        analyzed = []
        for token in gov.tokens:
            a = analyze_token(voikko, token)
            analyzed.append({
                'token': token.lower(),
                'baseform': a['baseform'],
                'word_class': a['word_class'],
                'person': a['person'],
            })

        # Extract verb followers (what lemma comes after target verb?)
        for i in range(len(analyzed) - 1):
            a = analyzed[i]
            if a['word_class'] == 'teonsana' and a['baseform'] in TARGET_VERBS:
                # Look at next 1-3 non-function-word tokens
                for j in range(i + 1, min(i + 4, len(analyzed))):
                    b = analyzed[j]
                    if b['word_class'] in ('nimisana', 'laatusana', 'teonsana'):
                        verb_followers[era][a['baseform']][b['baseform']] += 1
                        verb_followers_global[a['baseform']][b['baseform']] += 1
                        break

        # Lemma bigrams for era
        for i in range(len(analyzed) - 1):
            a, b = analyzed[i], analyzed[i + 1]
            if a['word_class'] in ('teonsana', 'nimisana', 'laatusana') and \
               b['word_class'] in ('teonsana', 'nimisana', 'laatusana'):
                bigram = (a['baseform'], b['baseform'])
                era_bigrams[era][bigram] += 1

        # Escape pattern counting
        text_lower = gov.text.lower()
        escape_row = {'number': gov.num, 'name': gov.name, 'year': gov.year, 'tokens': len(gov.tokens)}
        for pattern_name, regex in ESCAPE_PATTERNS:
            count = len(re.findall(regex, text_lower))
            escape_row[pattern_name] = count
            escape_row[f'{pattern_name}_per_10k'] = count / len(gov.tokens) * 10000 if gov.tokens else 0
        escape_results.append(escape_row)

    # --- Print results ---

    # 1. What follows selvittää?
    print("=" * 80)
    print("WHAT FOLLOWS 'SELVITTÄÄ' (by era, top 10 followers)")
    print("=" * 80)
    for era_name, _ in ERAS:
        followers = verb_followers[era_name].get('selvittää', Counter())
        if not followers:
            continue
        print(f"\n  {era_name}:")
        for word, count in followers.most_common(10):
            print(f"    {word:30s} {count:>4}")

    # 2. Top followers for each target verb (global)
    print(f"\n{'=' * 80}")
    print("VERB → OBJECT PATTERNS (global, top 5 per verb)")
    print(f"{'=' * 80}")
    for verb in sorted(TARGET_VERBS):
        followers = verb_followers_global[verb]
        if not followers:
            continue
        top = followers.most_common(5)
        top_str = ", ".join(f"{w}({c})" for w, c in top)
        print(f"  {verb:20s} → {top_str}")

    # 3. Escape patterns by era
    print(f"\n{'=' * 80}")
    print("ESCAPE PATTERNS (per 10k tokens by era)")
    print(f"{'=' * 80}")
    pattern_names = [p[0] for p in ESCAPE_PATTERNS]
    header = f"{'Era':<12} " + " ".join(f"{p[:16]:>17s}" for p in pattern_names[:6])
    print(header)
    print("-" * len(header))

    for era_name, filt in ERAS:
        docs = [r for r in escape_results if filt(r['year'])]
        if not docs:
            continue
        total_tokens = sum(r['tokens'] for r in docs)
        vals = []
        for pn in pattern_names[:6]:
            total = sum(r.get(pn, 0) for r in docs)
            per_10k = total / total_tokens * 10000 if total_tokens else 0
            vals.append(f"{per_10k:>17.1f}")
        print(f"{era_name:<12} " + " ".join(vals))

    # print remaining patterns
    print()
    header2 = f"{'Era':<12} " + " ".join(f"{p[:16]:>17s}" for p in pattern_names[6:])
    print(header2)
    print("-" * len(header2))
    for era_name, filt in ERAS:
        docs = [r for r in escape_results if filt(r['year'])]
        if not docs:
            continue
        total_tokens = sum(r['tokens'] for r in docs)
        vals = []
        for pn in pattern_names[6:]:
            total = sum(r.get(pn, 0) for r in docs)
            per_10k = total / total_tokens * 10000 if total_tokens else 0
            vals.append(f"{per_10k:>17.1f}")
        print(f"{era_name:<12} " + " ".join(vals))

    # 4. Per-government escape patterns for key governments
    print(f"\n{'=' * 80}")
    print("ESCAPE PATTERNS: Key governments (raw counts)")
    print(f"{'=' * 80}")

    key_govs = [65, 72, 74, 75, 76, 77]  # Aho, Katainen, Sipilä, Rinne, Marin, Orpo
    for r in escape_results:
        if r['number'] in key_govs:
            print(f"\n  {r['year']} {r['name']} ({r['tokens']} tokens):")
            for pn in pattern_names:
                count = r.get(pn, 0)
                if count > 0:
                    print(f"    {pn:35s} {count:>4}  ({r[f'{pn}_per_10k']:.1f}/10k)")

    # 5. Top lemma bigrams per era
    print(f"\n{'=' * 80}")
    print("TOP 20 LEMMA BIGRAMS BY ERA")
    print(f"{'=' * 80}")
    for era_name, _ in ERAS:
        bigrams = era_bigrams[era_name]
        if not bigrams:
            continue
        print(f"\n  {era_name}:")
        for (a, b), count in bigrams.most_common(20):
            print(f"    {a:20s} + {b:20s} {count:>5}")

    # Save escape patterns CSV
    csv_path = OUT_DIR / 'escape_patterns.csv'
    fields = ['number', 'name', 'year', 'tokens'] + pattern_names + [f'{p}_per_10k' for p in pattern_names]
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for r in sorted(escape_results, key=lambda x: (x['year'], x['number'])):
            writer.writerow(r)
    print(f"\nSaved: {csv_path}")


if __name__ == '__main__':
    main()
