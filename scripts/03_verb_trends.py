#!/usr/bin/env python3
"""
Compute verb lemma trends across eras in hallitusohjelmat.

For each verb, compute per-era normalized frequency (per 10k tokens),
then identify biggest risers, fallers, and era-specific verbs.

Usage: uv run python scripts/03_verb_trends.py
"""

import csv
from collections import defaultdict

from common import (
    OUT_DIR, ERAS, ERA_NAMES, EXCLUDE_GOV_KEYS,
    load_csv, get_gov_columns, parse_gov_col,
    ensure_output_dir
)


MIN_TOKENS = 200  # Exclude very short caretaker/transition govs


def main():
    ensure_output_dir()

    # Load government metadata
    meta_path = OUT_DIR / 'lemma_gov_metadata.csv'
    gov_meta = {}
    with open(meta_path) as f:
        for row in csv.DictReader(f):
            gov_meta[row['gov_key']] = {
                'year': int(row['year']),
                'name': row['name'],
                'tokens': int(row['total_tokens']),
            }

    # Load verb lemma matrix
    verb_path = OUT_DIR / 'lemmas_verbs.csv'
    gov_keys = []
    lemma_data = []  # list of {lemma, total_freq, doc_freq, gov_freqs: {gov_key: count}}

    with open(verb_path) as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        gov_keys = get_gov_columns(fields)

        for row in reader:
            gov_freqs = {}
            for gk in gov_keys:
                c = int(row[gk])
                if c > 0:
                    gov_freqs[gk] = c
            lemma_data.append({
                'lemma': row['lemma'],
                'total_freq': int(row['total_freq']),
                'doc_freq': int(row['doc_freq']),
                'gov_freqs': gov_freqs,
            })

    # Filter govs
    valid_govs = {
        gk for gk in gov_keys
        if gk not in EXCLUDE_GOV_KEYS
        and gk in gov_meta
        and gov_meta[gk]['tokens'] >= MIN_TOKENS
    }

    # Group govs by era
    era_govs = {}
    era_tokens = {}
    for era_name, filt in ERAS:
        gks = [gk for gk in valid_govs if filt(gov_meta[gk]['year'])]
        era_govs[era_name] = gks
        era_tokens[era_name] = sum(gov_meta[gk]['tokens'] for gk in gks)

    print("Era sizes:")
    for era_name, _ in ERAS:
        n = len(era_govs[era_name])
        t = era_tokens[era_name]
        print(f"  {era_name}: {n} govs, {t:,} tokens")
    print()

    # Compute per-era normalized frequency for each verb
    # (total occurrences in era / total tokens in era) * 10000
    verb_era_freq = {}  # lemma -> {era: freq_per_10k}

    for ld in lemma_data:
        lemma = ld['lemma']
        era_freqs = {}
        for era_name, _ in ERAS:
            gks = era_govs[era_name]
            count = sum(ld['gov_freqs'].get(gk, 0) for gk in gks)
            tokens = era_tokens[era_name]
            era_freqs[era_name] = (count / tokens * 10000) if tokens else 0
        verb_era_freq[lemma] = era_freqs

    first_era = ERA_NAMES[0]
    last_era = ERA_NAMES[-1]

    # --- BIGGEST RISERS: early→late ---
    # Only consider verbs with at least 20 total occurrences
    MIN_FREQ = 20
    candidates = [ld for ld in lemma_data if ld['total_freq'] >= MIN_FREQ]

    def rise_score(lemma):
        f = verb_era_freq[lemma]
        early = max(f[ERA_NAMES[0]], f[ERA_NAMES[1]], 0.01)  # avoid div/0
        late = max(f[ERA_NAMES[-1]], f[ERA_NAMES[-2]])
        return late / early

    def fall_score(lemma):
        f = verb_era_freq[lemma]
        early = max(f[ERA_NAMES[0]], f[ERA_NAMES[1]])
        late = max(f[ERA_NAMES[-1]], f[ERA_NAMES[-2]], 0.01)
        return early / late

    risers = sorted(candidates, key=lambda ld: -rise_score(ld['lemma']))
    fallers = sorted(candidates, key=lambda ld: -fall_score(ld['lemma']))

    def print_table(title, items, n=25):
        print(f"\n{'=' * 100}")
        print(title)
        print(f"{'=' * 100}")
        header = f"{'Lemma':25s} {'Total':>6} " + " ".join(f"{e:>10s}" for e in ERA_NAMES)
        print(header)
        print("-" * len(header))
        for ld in items[:n]:
            lemma = ld['lemma']
            f = verb_era_freq[lemma]
            vals = " ".join(f"{f[e]:>10.1f}" for e in ERA_NAMES)
            print(f"{lemma:25s} {ld['total_freq']:>6} {vals}")

    print_table("BIGGEST RISERS (early→late ratio, per 10k tokens)", risers)
    print_table("BIGGEST FALLERS (early→late ratio, per 10k tokens)", fallers)

    # --- ERA-SPECIFIC verbs: high in one era, low elsewhere ---
    print(f"\n{'=' * 100}")
    print("ERA-SPECIFIC VERBS (peak in one era, >2x any other era)")
    print(f"{'=' * 100}")

    for era_name, _ in ERAS:
        specifics = []
        for ld in candidates:
            lemma = ld['lemma']
            f = verb_era_freq[lemma]
            this_era = f[era_name]
            if this_era < 3:  # minimum frequency
                continue
            other_max = max(f[e] for e in ERA_NAMES if e != era_name)
            if other_max > 0 and this_era / other_max >= 2.0:
                specifics.append((lemma, this_era, other_max, this_era / other_max))

        specifics.sort(key=lambda x: -x[2])  # by absolute other_max (most common verbs first)
        specifics.sort(key=lambda x: -x[3])  # then by ratio

        print(f"\n  {era_name}:")
        for lemma, this_f, other_max, ratio in specifics[:10]:
            f = verb_era_freq[lemma]
            vals = " ".join(f"{f[e]:>6.1f}" for e in ERA_NAMES)
            print(f"    {lemma:25s}  ratio={ratio:>5.1f}x  {vals}")

    # --- Top 10 verbs per era ---
    print(f"\n{'=' * 100}")
    print("TOP 10 VERBS PER ERA (excl. 'olla', per 10k tokens)")
    print(f"{'=' * 100}")

    for era_name, _ in ERAS:
        ranked = sorted(
            [(ld['lemma'], verb_era_freq[ld['lemma']][era_name])
             for ld in candidates if ld['lemma'] != 'olla'],
            key=lambda x: -x[1]
        )
        print(f"\n  {era_name}:")
        for i, (lemma, freq) in enumerate(ranked[:10], 1):
            print(f"    {i:2d}. {lemma:25s} {freq:>6.1f}/10k")

    # --- Save full trend data as CSV ---
    trend_path = OUT_DIR / 'verb_trends.csv'
    with open(trend_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['lemma', 'total_freq', 'doc_freq'] + ERA_NAMES + ['rise_ratio', 'fall_ratio'])
        for ld in sorted(candidates, key=lambda x: -x['total_freq']):
            lemma = ld['lemma']
            f = verb_era_freq[lemma]
            writer.writerow([
                lemma, ld['total_freq'], ld['doc_freq'],
                *[f"{f[e]:.2f}" for e in ERA_NAMES],
                f"{rise_score(lemma):.2f}",
                f"{fall_score(lemma):.2f}",
            ])
    print(f"\nSaved: {trend_path}")


if __name__ == '__main__':
    main()
