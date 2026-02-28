#!/usr/bin/env python3
"""
Compute morphological indices per government program.

Produces per-document measurements of passive voice ratio, verb category
frequencies (procrastination, builder/hospice, intent/mechanism), and
other hypothesis-testing indices.

Output files:
  results/voikko_hallitusohjelmat.json - Full results with top verb/adj lists
  results/voikko_hallitusohjelmat.csv  - Summary table for downstream analysis

Usage: uv run python scripts/02_indices.py
"""

import csv
import json
import sys
from collections import Counter

import libvoikko

from common import (
    OUT_DIR, ERAS,
    iterate_governments, analyze_tokens, ensure_output_dir,
)

# --- Verb categories for hypothesis testing ---

PROCRASTINATION_VERBS = {'selvittää', 'arvioida', 'tarkastella', 'kartoittaa'}

BUILDER_VERBS = {
    'rakentaa', 'luoda', 'perustaa', 'uudistaa', 'investoida',
    'käynnistää', 'aloittaa', 'toteuttaa', 'kehittää',
}
HOSPICE_VERBS = {
    'turvata', 'säilyttää', 'ylläpitää', 'taata', 'suojella',
    'varmistaa', 'vahvistaa', 'jatkaa',
}

INTENT_VERBS = {
    'edistää', 'pyrkiä', 'tavoitella', 'tukea', 'parantaa',
    'lisätä', 'edesauttaa',
}
MECHANISM_VERBS = {
    'säätää', 'leikata', 'poistaa', 'muuttaa', 'velvoittaa',
    'rajoittaa', 'kieltää', 'alentaa', 'nostaa', 'lakkauttaa',
    'supistaa', 'sopeuttaa',
}


def compute_indices(analyzed: list[dict]) -> dict:
    """Compute all hypothesis indices from analyzed tokens."""
    total_tokens = len(analyzed)
    if total_tokens == 0:
        return {}

    verbs = [a for a in analyzed if a['word_class'] == 'teonsana']
    nouns = [a for a in analyzed if a['word_class'] == 'nimisana']
    adjs = [a for a in analyzed if a['word_class'] == 'laatusana']

    verb_lemmas = Counter(a['baseform'] for a in verbs)
    adj_lemmas = Counter(a['baseform'] for a in adjs)

    n_verbs = len(verbs)
    n_nouns = len(nouns)
    n_adjs = len(adjs)

    passive_verbs = [a for a in verbs if a['person'] == '4']
    n_passive = len(passive_verbs)

    # Hypothesis indices
    procrastination_count = sum(verb_lemmas.get(v, 0) for v in PROCRASTINATION_VERBS)
    procrastination_passive = sum(
        1 for a in passive_verbs if a['baseform'] in PROCRASTINATION_VERBS
    )

    builder_count = sum(verb_lemmas.get(v, 0) for v in BUILDER_VERBS)
    hospice_count = sum(verb_lemmas.get(v, 0) for v in HOSPICE_VERBS)

    intent_count = sum(verb_lemmas.get(v, 0) for v in INTENT_VERBS)
    mechanism_count = sum(verb_lemmas.get(v, 0) for v in MECHANISM_VERBS)

    # "hallitus" as subject (proxy: "hallitus" followed by verb within 3 tokens)
    hallitus_subject = 0
    for i, a in enumerate(analyzed):
        if a['baseform'] == 'hallitus':
            for j in range(i + 1, min(i + 4, len(analyzed))):
                if analyzed[j]['word_class'] == 'teonsana':
                    hallitus_subject += 1
                    break

    return {
        'total_tokens': total_tokens,
        'n_verbs': n_verbs, 'n_nouns': n_nouns, 'n_adjs': n_adjs,
        'n_passive': n_passive,
        'passive_ratio': n_passive / n_verbs if n_verbs else 0,
        'noun_verb_ratio': n_nouns / n_verbs if n_verbs else 0,
        'adj_per_10k': n_adjs / total_tokens * 10000,
        'verb_per_10k': n_verbs / total_tokens * 10000,
        'noun_per_10k': n_nouns / total_tokens * 10000,
        'procrastination_per_10k': procrastination_count / total_tokens * 10000,
        'procrastination_passive_per_10k': procrastination_passive / total_tokens * 10000,
        'builder_per_10k': builder_count / total_tokens * 10000,
        'hospice_per_10k': hospice_count / total_tokens * 10000,
        'builder_hospice_ratio': builder_count / hospice_count if hospice_count else float('inf'),
        'intent_per_10k': intent_count / total_tokens * 10000,
        'mechanism_per_10k': mechanism_count / total_tokens * 10000,
        'intent_mechanism_ratio': intent_count / mechanism_count if mechanism_count else float('inf'),
        'hallitus_subject_per_10k': hallitus_subject / total_tokens * 10000,
        'unique_verb_lemmas': len(verb_lemmas),
        'unique_noun_lemmas': len(Counter(a['baseform'] for a in nouns)),
        'top_verbs': verb_lemmas.most_common(20),
        'top_adjs': adj_lemmas.most_common(10),
        '_builder_count': builder_count,
        '_hospice_count': hospice_count,
        '_intent_count': intent_count,
        '_mechanism_count': mechanism_count,
        '_procrastination_count': procrastination_count,
    }


def main():
    min_words = 200
    if '--min-words' in sys.argv:
        idx = sys.argv.index('--min-words')
        min_words = int(sys.argv[idx + 1])

    voikko = libvoikko.Voikko('fi')
    ensure_output_dir()

    all_results = []

    for gov in iterate_governments(min_tokens=min_words):
        analyzed = analyze_tokens(voikko, gov.tokens)
        indices = compute_indices(analyzed)

        result = {'number': gov.num, 'name': gov.name, 'year': gov.year, **indices}
        all_results.append(result)

        bh = indices.get('builder_hospice_ratio', 0)
        bh_str = f"{bh:.2f}" if bh != float('inf') else "inf"
        print(
            f"{gov.year} {gov.name:20s}  "
            f"tok={indices['total_tokens']:6d}  "
            f"pass={indices['passive_ratio']:.0%}  "
            f"procrast={indices['procrastination_per_10k']:5.1f}  "
            f"B/H={bh_str:>5s}  "
            f"I/M={indices['intent_mechanism_ratio']:.2f}"
        )

    all_results.sort(key=lambda x: (x['year'], x['number']))

    # Save JSON
    json_path = OUT_DIR / 'voikko_hallitusohjelmat.json'
    for r in all_results:
        r['top_verbs'] = [[v, c] for v, c in r['top_verbs']]
        r['top_adjs'] = [[v, c] for v, c in r['top_adjs']]
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2, default=str)

    # Save CSV
    csv_path = OUT_DIR / 'voikko_hallitusohjelmat.csv'
    csv_fields = [
        'number', 'name', 'year', 'total_tokens',
        'n_verbs', 'n_nouns', 'n_adjs',
        'passive_ratio', 'noun_verb_ratio',
        'verb_per_10k', 'noun_per_10k', 'adj_per_10k',
        'procrastination_per_10k', 'procrastination_passive_per_10k',
        'builder_per_10k', 'hospice_per_10k', 'builder_hospice_ratio',
        'intent_per_10k', 'mechanism_per_10k', 'intent_mechanism_ratio',
        'hallitus_subject_per_10k',
        'unique_verb_lemmas', 'unique_noun_lemmas',
    ]
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields, extrasaction='ignore')
        writer.writeheader()
        for r in all_results:
            row = {k: (999 if v == float('inf') else v) for k, v in r.items()}
            writer.writerow(row)

    print(f"\nSaved: {json_path}")
    print(f"Saved: {csv_path}")
    print(f"\nTotal governments analyzed: {len(all_results)}")

    # Era averages
    print("\n" + "=" * 70)
    print("HYPOTHESIS CHECK: Era averages")
    print("=" * 70)

    header = f"{'Era':<12} {'N':>3} {'Passive%':>9} {'Procrast':>9} {'B/H':>7} {'I/M':>7} {'N/V':>7} {'Adj/10k':>8}"
    print(header)
    print("-" * len(header))

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        n = len(docs)
        avg = lambda key: sum(r[key] for r in docs) / n
        bh_vals = [r['builder_hospice_ratio'] for r in docs if r['builder_hospice_ratio'] != float('inf')]
        avg_bh = sum(bh_vals) / len(bh_vals) if bh_vals else 0
        im_vals = [r['intent_mechanism_ratio'] for r in docs if r['intent_mechanism_ratio'] != float('inf')]
        avg_im = sum(im_vals) / len(im_vals) if im_vals else 0

        print(
            f"{era_name:<12} {n:>3} "
            f"{avg('passive_ratio'):>8.0%} "
            f"{avg('procrastination_per_10k'):>9.1f} "
            f"{avg_bh:>7.2f} "
            f"{avg_im:>7.2f} "
            f"{avg('noun_verb_ratio'):>7.2f} "
            f"{avg('adj_per_10k'):>8.1f}"
        )


if __name__ == '__main__':
    main()
