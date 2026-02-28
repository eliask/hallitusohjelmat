#!/usr/bin/env python3
"""
Negation patterns and sentence complexity in hallitusohjelmat.

1. Negation: Track "ei" (negative verb) usage. Are programs drawing fewer
   lines (saying "we won't do X")? Or more defensive ("tätä ei heikennetä")?
2. Sentence length: Are sentences getting longer/shorter?
3. Type-token ratio: Lexical diversity per era.
4. Verb density: verbs per 100 tokens (fewer verbs = more abstract noun phrases)

Usage: uv run python scripts/09_negation_complexity.py
"""

from collections import Counter

import libvoikko

from common import (
    OUT_DIR,
    ERAS,
    iterate_governments,
    extract_sentences,
    ensure_output_dir,
    tokenize,
)


def main():
    voikko = libvoikko.Voikko('fi')
    ensure_output_dir()

    all_results = []

    for gov in iterate_governments(preserve_newlines=True):
        # --- Negation analysis ---
        neg_count = 0
        neg_verb_followers = Counter()  # what verb follows "ei"?
        verb_count = 0
        noun_count = 0
        adj_count = 0
        unique_lemmas = set()

        for i, token in enumerate(gov.tokens):
            analyses = voikko.analyze(token.lower())
            if not analyses:
                continue
            a = analyses[0]
            cls = a.get('CLASS', '')
            baseform = a.get('BASEFORM', token.lower())
            unique_lemmas.add(baseform)

            if cls == 'teonsana':
                verb_count += 1
                if a.get('PARTICIPLE'):
                    continue

            if cls == 'nimisana':
                noun_count += 1
            elif cls == 'laatusana':
                adj_count += 1

            # Detect "ei" as negative verb
            if token.lower() in ('ei', 'eikä') or (cls == 'teonsana' and a.get('NEGATIVE') == 'true' and baseform == 'ei'):
                neg_count += 1
                # What verb follows? Look ahead up to 3 tokens
                for j in range(i + 1, min(i + 4, len(gov.tokens))):
                    next_analyses = voikko.analyze(gov.tokens[j].lower())
                    if next_analyses and next_analyses[0].get('CLASS') == 'teonsana':
                        neg_verb_followers[next_analyses[0].get('BASEFORM', gov.tokens[j].lower())] += 1
                        break

        # --- Sentence length ---
        sentences = extract_sentences(gov.text)
        sent_lengths = [len(tokenize(s)) for s in sentences]
        avg_sent_len = sum(sent_lengths) / len(sent_lengths) if sent_lengths else 0
        median_sent_len = sorted(sent_lengths)[len(sent_lengths) // 2] if sent_lengths else 0

        # --- Type-token ratio ---
        ttr = len(unique_lemmas) / len(gov.tokens) if gov.tokens else 0

        # --- Noun/verb ratio ---
        nv_ratio = noun_count / verb_count if verb_count > 0 else 0

        result = {
            'number': gov.num, 'name': gov.name, 'year': gov.year,
            'tokens': len(gov.tokens),
            'neg_count': neg_count,
            'neg_per_10k': neg_count / len(gov.tokens) * 10000,
            'top_neg_verbs': neg_verb_followers.most_common(5),
            'n_sentences': len(sentences),
            'avg_sent_len': avg_sent_len,
            'median_sent_len': median_sent_len,
            'ttr': ttr,
            'verb_count': verb_count,
            'noun_count': noun_count,
            'adj_count': adj_count,
            'nv_ratio': nv_ratio,
            'verb_density': verb_count / len(gov.tokens) * 100,
            'noun_density': noun_count / len(gov.tokens) * 100,
        }
        all_results.append(result)

    all_results.sort(key=lambda x: (x['year'], x['number']))

    # --- Negation by era ---
    print("=" * 90)
    print("NEGATION FREQUENCY (per 10k tokens)")
    print("=" * 90)
    print(f"{'Era':<12} {'N':>3} {'Neg/10k':>8} {'Interpretation'}")
    print("-" * 60)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        total_tok = sum(r['tokens'] for r in docs)
        total_neg = sum(r['neg_count'] for r in docs)
        per_10k = total_neg / total_tok * 10000
        print(f"{era_name:<12} {len(docs):>3} {per_10k:>8.1f}")

    # Top negated verbs by era
    print(f"\n{'=' * 90}")
    print("WHAT GETS NEGATED? Top verbs following 'ei' by era")
    print(f"{'=' * 90}")

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        combined = Counter()
        for r in docs:
            for verb, count in r['top_neg_verbs']:
                combined[verb] += count
        if not combined:
            continue
        print(f"\n  {era_name}:")
        for verb, count in combined.most_common(10):
            print(f"    {verb:25s} {count:>5}")

    # --- Sentence length by era ---
    print(f"\n{'=' * 90}")
    print("SENTENCE LENGTH BY ERA (tokens per sentence)")
    print(f"{'=' * 90}")
    print(f"{'Era':<12} {'N':>3} {'AvgSentLen':>11} {'MedianLen':>10}")
    print("-" * 40)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        # Weighted average
        total_sent = sum(r['n_sentences'] for r in docs)
        weighted_avg = sum(r['avg_sent_len'] * r['n_sentences'] for r in docs) / total_sent if total_sent else 0
        weighted_median = sum(r['median_sent_len'] * r['n_sentences'] for r in docs) / total_sent if total_sent else 0
        print(f"{era_name:<12} {len(docs):>3} {weighted_avg:>11.1f} {weighted_median:>10.1f}")

    # --- Type-token ratio ---
    print(f"\n{'=' * 90}")
    print("LEXICAL DIVERSITY: Type-Token Ratio (unique lemmas / total tokens)")
    print("Lower = more repetitive. Expected to decline with document length.")
    print(f"{'=' * 90}")
    print(f"{'Era':<12} {'N':>3} {'Avg TTR':>8} {'Avg tokens':>11}")
    print("-" * 40)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        avg_ttr = sum(r['ttr'] for r in docs) / len(docs)
        avg_tok = sum(r['tokens'] for r in docs) / len(docs)
        print(f"{era_name:<12} {len(docs):>3} {avg_ttr:>8.3f} {avg_tok:>11.0f}")

    # --- Noun/verb ratio and density ---
    print(f"\n{'=' * 90}")
    print("NOUN/VERB RATIO AND VERB DENSITY")
    print("Higher N/V ratio = more nominal, less action-oriented")
    print("Lower verb density = fewer verbs per 100 tokens = more abstract")
    print(f"{'=' * 90}")
    print(f"{'Era':<12} {'N':>3} {'N/V ratio':>10} {'Verb%':>6} {'Noun%':>6}")
    print("-" * 42)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        total_v = sum(r['verb_count'] for r in docs)
        total_n = sum(r['noun_count'] for r in docs)
        total_tok = sum(r['tokens'] for r in docs)
        nv = total_n / total_v if total_v else 0
        vd = total_v / total_tok * 100
        nd = total_n / total_tok * 100
        print(f"{era_name:<12} {len(docs):>3} {nv:>10.2f} {vd:>6.1f} {nd:>6.1f}")

    # --- Key individual governments ---
    print(f"\n{'=' * 90}")
    print("KEY GOVERNMENTS: Complexity metrics")
    print(f"{'=' * 90}")
    key_govs = {65, 66, 67, 70, 72, 74, 75, 77}
    for r in all_results:
        if r['number'] in key_govs:
            print(
                f"  {r['year']} {r['name']:<20} "
                f"neg={r['neg_per_10k']:.1f}/10k  "
                f"sent_len={r['avg_sent_len']:.1f}  "
                f"TTR={r['ttr']:.3f}  "
                f"N/V={r['nv_ratio']:.2f}  "
                f"verb%={r['verb_density']:.1f}"
            )


if __name__ == '__main__':
    main()
