#!/usr/bin/env python3
"""
Nominalization cross-reference: verb→noun ratio over time.

Tests the "zombisubstantiivi" hypothesis: are verbs being replaced by
their nominal forms? E.g., "kehitetään" → "kehitys", "selvitetään" → "selvitys".

Voikko lemmatizes -minen forms back to the verb, so those are already
counted as verbs. The TRUE nominalization signal is in non-minen derivations:
  -tus/-tys (selvitys, uudistus, kehitys)
  -nti (arviointi, investointi)
  -lu/-ly (tarkastelu, sääntely, valmistelu, suunnittelu)
  -nta (valvonta, torjunta, hallinta)
  -mus (parannus via parantaa)
  -o (arvio via arvioida)

These get their OWN lemma in voikko, unlike -minen which maps back to verb.

Usage: uv run python scripts/06_nominalization.py
"""

import csv
from common import (
    OUT_DIR, ERAS, EXCLUDE_GOVS,
    load_csv, get_gov_columns, parse_gov_col,
    ensure_output_dir,
)

# Manually curated verb→noun pairs (only those confirmed in corpus)
# Format: (verb_lemma, [noun_lemma_1, noun_lemma_2, ...])
VERB_NOUN_PAIRS = [
    ('kehittää', ['kehitys', 'kehittely']),
    ('selvittää', ['selvitys']),
    ('edistää', ['edistys']),
    ('vahvistaa', ['vahvistus']),
    ('parantaa', ['parannus']),
    ('turvata', ['turva']),
    ('lisätä', ['lisäys', 'lisä']),
    ('toteuttaa', ['toteutus']),
    ('uudistaa', ['uudistus']),
    ('varmistaa', ['varmistus']),  # may not be in corpus
    ('arvioida', ['arviointi', 'arvio']),
    ('tehdä', ['teko']),
    ('rakentaa', ['rakennus']),
    ('laatia', ['laadinta']),
    ('luoda', ['luonti']),
    ('rahoittaa', ['rahoitus']),
    ('investoida', ['investointi']),
    ('sääntellä', ['sääntely']),
    ('valmistella', ['valmistelu']),
    ('suunnitella', ['suunnittelu', 'suunnitelma']),
    ('valvoa', ['valvonta']),
    ('hallita', ['hallinto', 'hallinta']),
    ('kouluttaa', ['koulutus']),
    ('johtaa', ['johto']),
    ('kasvattaa', ['kasvatus', 'kasvu']),
    ('muuttaa', ['muutos']),
    ('torjua', ['torjunta']),
]


def main():
    ensure_output_dir()

    verb_path = OUT_DIR / 'lemmas_verbs.csv'
    noun_path = OUT_DIR / 'lemmas_nouns.csv'

    verbs_data = load_csv(verb_path)
    nouns_data = load_csv(noun_path)

    # Build lemma → row lookup
    verb_lookup = {r['lemma']: r for r in verbs_data}
    noun_lookup = {r['lemma']: r for r in nouns_data}

    # Get government columns (should be same in both files)
    gov_cols = get_gov_columns(list(verbs_data[0].keys()))

    # Parse gov metadata
    gov_meta = []
    for col in gov_cols:
        num, year, name = parse_gov_col(col)
        gov_meta.append({'col': col, 'num': num, 'year': year, 'name': name})

    # Load token counts from the metadata CSV
    meta_path = OUT_DIR / 'lemma_gov_metadata.csv'
    meta_data = load_csv(meta_path)
    token_counts = {int(r['number']): int(r['total_tokens']) for r in meta_data}

    # Compute era token totals
    era_tokens = {}
    for era_name, filt in ERAS:
        era_tokens[era_name] = sum(
            token_counts.get(g['num'], 0)
            for g in gov_meta
            if filt(g['year']) and g['num'] not in EXCLUDE_GOVS
        )

    # --- Analysis ---
    print("=" * 90)
    print("NOMINALIZATION CROSS-REFERENCE: Verb vs Noun forms by era")
    print("=" * 90)
    print()
    print("For each verb→noun pair, shows per-10k-token frequency of verb and noun(s) by era.")
    print("Rising noun/verb ratio = nominalization (action → abstraction).")
    print()

    results = []

    for verb_lemma, noun_lemmas in VERB_NOUN_PAIRS:
        verb_row = verb_lookup.get(verb_lemma)
        noun_rows = [noun_lookup.get(n) for n in noun_lemmas]
        noun_rows = [r for r in noun_rows if r is not None]

        if not verb_row and not noun_rows:
            continue

        print(f"--- {verb_lemma} → {', '.join(noun_lemmas)} ---")

        for era_name, filt in ERAS:
            # Sum verb freq across era
            verb_total = 0
            noun_total = 0
            total_tokens = era_tokens[era_name]

            for g in gov_meta:
                if not filt(g['year']) or g['num'] in EXCLUDE_GOVS:
                    continue
                col = g['col']
                if verb_row:
                    verb_total += int(verb_row.get(col, 0))
                for nr in noun_rows:
                    noun_total += int(nr.get(col, 0))

            if total_tokens == 0:
                continue

            verb_per_10k = verb_total / total_tokens * 10000
            noun_per_10k = noun_total / total_tokens * 10000
            ratio = noun_per_10k / verb_per_10k if verb_per_10k > 0 else float('inf') if noun_per_10k > 0 else 0

            print(
                f"  {era_name:<12}  "
                f"verb={verb_per_10k:6.1f}/10k  "
                f"noun={noun_per_10k:6.1f}/10k  "
                f"noun/verb={ratio:5.2f}"
            )

            results.append({
                'verb': verb_lemma,
                'nouns': '+'.join(noun_lemmas),
                'era': era_name,
                'verb_freq': verb_total,
                'noun_freq': noun_total,
                'era_tokens': total_tokens,
                'verb_per_10k': round(verb_per_10k, 2),
                'noun_per_10k': round(noun_per_10k, 2),
                'noun_verb_ratio': round(ratio, 3) if ratio != float('inf') else 'inf',
            })

        print()

    # --- Summary: biggest nominalization shifts ---
    print("=" * 90)
    print("BIGGEST NOMINALIZATION SHIFTS (noun/verb ratio change, early → late)")
    print("=" * 90)
    print()

    shifts = []
    for verb_lemma, noun_lemmas in VERB_NOUN_PAIRS:
        early_ratios = [r for r in results if r['verb'] == verb_lemma and r['era'] in ('1917-1944', '1945-1965')]
        late_ratios = [r for r in results if r['verb'] == verb_lemma and r['era'] in ('2015-2023',)]

        if not early_ratios or not late_ratios:
            continue

        # Average early ratio
        early_vals = [r['noun_verb_ratio'] for r in early_ratios if r['noun_verb_ratio'] != 'inf']
        late_vals = [r['noun_verb_ratio'] for r in late_ratios if r['noun_verb_ratio'] != 'inf']

        if not early_vals or not late_vals:
            continue

        early_avg = sum(early_vals) / len(early_vals)
        late_avg = sum(late_vals) / len(late_vals)

        shifts.append({
            'verb': verb_lemma,
            'nouns': '+'.join(noun_lemmas),
            'early_ratio': early_avg,
            'late_ratio': late_avg,
            'shift': late_avg - early_avg,
            'early_verb_10k': sum(r['verb_per_10k'] for r in early_ratios) / len(early_ratios),
            'late_verb_10k': sum(r['verb_per_10k'] for r in late_ratios) / len(late_ratios),
            'early_noun_10k': sum(r['noun_per_10k'] for r in early_ratios) / len(early_ratios),
            'late_noun_10k': sum(r['noun_per_10k'] for r in late_ratios) / len(late_ratios),
        })

    shifts.sort(key=lambda x: x['shift'], reverse=True)

    print(f"{'Verb':<18} {'Noun(s)':<25} {'Early ratio':>12} {'Late ratio':>12} {'Shift':>8}  {'Verb trend':>15} {'Noun trend':>15}")
    print("-" * 115)
    for s in shifts:
        verb_trend = f"{s['early_verb_10k']:.1f}→{s['late_verb_10k']:.1f}"
        noun_trend = f"{s['early_noun_10k']:.1f}→{s['late_noun_10k']:.1f}"
        print(
            f"{s['verb']:<18} {s['nouns']:<25} "
            f"{s['early_ratio']:>12.3f} {s['late_ratio']:>12.3f} "
            f"{s['shift']:>+8.3f}  "
            f"{verb_trend:>15} {noun_trend:>15}"
        )

    # --- Key pattern: nouns that grew FASTER than their verbs ---
    print()
    print("=" * 90)
    print("NOUNS GROWING FASTER THAN VERBS (noun growth rate > verb growth rate)")
    print("=" * 90)
    print()
    print("These are the 'zombisubstantiivi' candidates: the noun form is replacing the verb.")
    print()

    for s in shifts:
        if s['early_verb_10k'] > 0 and s['early_noun_10k'] > 0:
            verb_growth = s['late_verb_10k'] / s['early_verb_10k']
            noun_growth = s['late_noun_10k'] / s['early_noun_10k']
            if noun_growth > verb_growth and noun_growth > 2:
                print(
                    f"  {s['verb']:18s} → {s['nouns']:20s}  "
                    f"verb ×{verb_growth:.1f}  noun ×{noun_growth:.1f}  "
                    f"(noun growing {noun_growth/verb_growth:.1f}× faster)"
                )
        elif s['early_noun_10k'] == 0 and s['late_noun_10k'] > 1:
            # Noun appeared from nothing
            print(
                f"  {s['verb']:18s} → {s['nouns']:20s}  "
                f"verb {s['early_verb_10k']:.1f}→{s['late_verb_10k']:.1f}  "
                f"noun 0→{s['late_noun_10k']:.1f}  (noun EMERGED)"
            )

    # --- Save CSV ---
    csv_path = OUT_DIR / 'nominalization_ratios.csv'
    fields = ['verb', 'nouns', 'era', 'verb_freq', 'noun_freq', 'era_tokens',
              'verb_per_10k', 'noun_per_10k', 'noun_verb_ratio']
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in results:
            writer.writerow(r)
    print(f"\nSaved: {csv_path}")


if __name__ == '__main__':
    main()
