#!/usr/bin/env python3
"""
Extract complete lemmatized word inventory from hallitusohjelmat corpus.

Produces per-lemma frequency matrices (rows=lemmas, columns=governments)
for verbs, passive verbs, nouns, and adjectives. These CSVs are consumed
by downstream scripts (03, 06, 07, 12).

Output files:
  results/lemmas_verbs.csv          - All verb lemmas × governments
  results/lemmas_verbs_passive.csv  - Passive-only verb lemmas × governments
  results/lemmas_nouns.csv          - Top 1000 noun lemmas × governments
  results/lemmas_adjs.csv           - Top 500 adjective lemmas × governments
  results/lemma_gov_metadata.csv    - Per-government token counts

Usage: uv run python scripts/01_extract_lemmas.py
"""

import csv
from collections import Counter, defaultdict

import libvoikko

from common import (
    DATA_DIR, OUT_DIR,
    iterate_governments, ensure_output_dir,
)


def main():
    voikko = libvoikko.Voikko('fi')
    ensure_output_dir()

    # (baseform, word_class) -> Counter(gov_key -> count)
    lemma_freqs = defaultdict(Counter)
    gov_tokens = {}   # gov_key -> total token count
    gov_order = []    # ordered list of gov_keys

    for gov in iterate_governments():
        gov_key = f"{gov.num:02d}_{gov.year}_{gov.name}"
        gov_order.append(gov_key)
        gov_tokens[gov_key] = len(gov.tokens)

        print(f"  {gov_key}: {len(gov.tokens)} tokens...", flush=True)

        for token in gov.tokens:
            analyses = voikko.analyze(token.lower())
            if analyses:
                a = analyses[0]
                baseform = a.get('BASEFORM', token.lower())
                word_class = a.get('CLASS', 'unknown')
                person = a.get('PERSON', '')
            else:
                baseform = token.lower()
                word_class = 'unknown'
                person = ''

            lemma_freqs[(baseform, word_class)][gov_key] += 1

            # Track passive verb forms separately
            if word_class == 'teonsana' and person == '4':
                lemma_freqs[(baseform, 'teonsana_passiivi')][gov_key] += 1

    print(f"\nTotal unique (lemma, class) pairs: {len(lemma_freqs)}")

    # Build output rows
    rows = []
    for (baseform, word_class), freq_counter in lemma_freqs.items():
        row = {
            'lemma': baseform,
            'class': word_class,
            'total_freq': sum(freq_counter.values()),
            'doc_freq': len(freq_counter),
            'category': '',  # for manual annotation
        }
        for gk in gov_order:
            row[gk] = freq_counter.get(gk, 0)
        rows.append(row)

    rows.sort(key=lambda r: (r['class'], -r['total_freq']))

    # Split by word class
    verb_rows = [r for r in rows if r['class'] == 'teonsana']
    passive_rows = [r for r in rows if r['class'] == 'teonsana_passiivi']
    noun_rows = [r for r in rows if r['class'] == 'nimisana']
    adj_rows = [r for r in rows if r['class'] == 'laatusana']

    def save_csv(filename, data, limit=None):
        if limit:
            data = data[:limit]
        if not data:
            return
        path = OUT_DIR / filename
        fieldnames = ['lemma', 'class', 'total_freq', 'doc_freq', 'category'] + gov_order
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in data:
                writer.writerow(row)
        print(f"Saved: {path} ({len(data)} rows)")

    save_csv('lemmas_verbs.csv', verb_rows)
    save_csv('lemmas_verbs_passive.csv', passive_rows)
    save_csv('lemmas_nouns.csv', noun_rows, limit=1000)
    save_csv('lemmas_adjs.csv', adj_rows, limit=500)

    # Summary stats
    print(f"\nVerb lemmas: {len(verb_rows)}")
    print(f"  (passive forms tracked): {len(passive_rows)}")
    print(f"Noun lemmas: {len(noun_rows)} (saved top 1000)")
    print(f"Adj lemmas: {len(adj_rows)} (saved top 500)")

    print(f"\nTop 30 verb lemmas by frequency:")
    print(f"{'Lemma':25s} {'Total':>6} {'DocFreq':>8}")
    for r in verb_rows[:30]:
        print(f"  {r['lemma']:25s} {r['total_freq']:>6} {r['doc_freq']:>8}")

    # Government metadata CSV
    meta_path = OUT_DIR / 'lemma_gov_metadata.csv'
    with open(meta_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['gov_key', 'number', 'year', 'name', 'total_tokens'])
        for gk in gov_order:
            parts = gk.split('_', 2)
            writer.writerow([gk, int(parts[0]), int(parts[1]), parts[2], gov_tokens[gk]])
    print(f"Saved: {meta_path}")


if __name__ == '__main__':
    main()
