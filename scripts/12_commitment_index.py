#!/usr/bin/env python3
"""
Composite commitment index per government.

Combines multiple independent signals into a single "commitment score"
that measures how much the government's program commits to action.

Signals (z-scored then averaged):
1. Passive voice % (inverted — more passive = less commitment)
2. Hallitus-active sentence % (from sentence_initial_patterns)
3. Negation rate (from negation analysis — MORE negation = MORE commitment,
   because negation = drawing lines)
4. Sentence length (longer = more discursive = more commitment? Or bureaucratic?)
5. "Selvittää" frequency (inverted — more procrastination = less commitment)
6. tulla frequency (archaic commitment construction)
7. pitää frequency (obligation language)

Usage: uv run python scripts/12_commitment_index.py
"""

import csv
from pathlib import Path

from common import (
    OUT_DIR,
    ERAS,
    EXCLUDE_GOVS,
    load_csv,
    get_gov_columns,
    parse_gov_col,
    z_score,
    ensure_output_dir,
)


def main():
    ensure_output_dir()

    # Load all data sources
    sentence_data = {
        int(r['number']): r
        for r in load_csv(OUT_DIR / 'sentence_initial_patterns.csv')
    }

    mood_data = {
        int(r['number']): r
        for r in load_csv(OUT_DIR / 'mood_analysis.csv')
    }

    # Load the main voikko analysis for passive % and verb frequencies
    verb_data = load_csv(OUT_DIR / 'lemmas_verbs.csv')
    verb_lookup = {r['lemma']: r for r in verb_data}

    meta_data = load_csv(OUT_DIR / 'lemma_gov_metadata.csv')
    gov_meta = {int(r['number']): r for r in meta_data}

    # Get government column names
    sample_row = verb_data[0]
    gov_cols = get_gov_columns(list(sample_row.keys()))

    # Build per-government metrics
    governments = []
    for col in gov_cols:
        num, year, name = parse_gov_col(col)
        total_tokens = int(gov_meta[num]['total_tokens']) if num in gov_meta else 0

        if total_tokens < 100:
            continue

        # Skip excluded
        if num in EXCLUDE_GOVS:
            continue

        gov = {
            'number': num,
            'year': year,
            'name': name,
            'tokens': total_tokens,
            'col': col,
        }

        # 1. Passive voice % (from mood analysis)
        if num in mood_data:
            md = mood_data[num]
            verbs = int(md['verbs'])
            if verbs > 0:
                gov['passive_pct'] = int(md['ind_passive']) / verbs
                gov['ind_active_pct'] = int(md['ind_active']) / verbs
            else:
                gov['passive_pct'] = 0
                gov['ind_active_pct'] = 0
        else:
            gov['passive_pct'] = 0
            gov['ind_active_pct'] = 0

        # 2. Hallitus-active % and passive-initial %
        if num in sentence_data:
            sd = sentence_data[num]
            n_sent = int(sd['n_sentences'])
            if n_sent > 0:
                gov['hallitus_active_pct'] = int(sd['hallitus_active']) / n_sent
                gov['passive_initial_pct'] = int(sd['passive_initial']) / n_sent
            else:
                gov['hallitus_active_pct'] = 0
                gov['passive_initial_pct'] = 0
        else:
            gov['hallitus_active_pct'] = 0
            gov['passive_initial_pct'] = 0

        # 3. Key verb frequencies (per 10k tokens)
        selvittaa_row = verb_lookup.get('selvittää')
        tulla_row = verb_lookup.get('tulla')
        pitaa_row = verb_lookup.get('pitää')
        pyrkia_row = verb_lookup.get('pyrkiä')
        ryhtya_row = verb_lookup.get('ryhtyä')
        toteuttaa_row = verb_lookup.get('toteuttaa')

        def get_per_10k(row, col, tokens):
            if row and col in row:
                return int(row[col]) / tokens * 10000
            return 0

        gov['selvittaa_10k'] = get_per_10k(selvittaa_row, col, total_tokens)
        gov['tulla_10k'] = get_per_10k(tulla_row, col, total_tokens)
        gov['pyrkia_10k'] = get_per_10k(pyrkia_row, col, total_tokens)
        gov['toteuttaa_10k'] = get_per_10k(toteuttaa_row, col, total_tokens)

        governments.append(gov)

    governments.sort(key=lambda x: (x['year'], x['number']))

    # Filter to governments with enough data for meaningful comparison
    # (at least sentence-initial data available)
    govs_with_data = [g for g in governments if g.get('hallitus_active_pct', 0) > 0 or g.get('passive_initial_pct', 0) > 0 or g['tokens'] > 200]

    # Compute z-scores for each signal
    signals = {
        'passive_pct': {'values': [g['passive_pct'] for g in govs_with_data], 'invert': True},
        'ind_active_pct': {'values': [g['ind_active_pct'] for g in govs_with_data], 'invert': False},
        'hallitus_active_pct': {'values': [g['hallitus_active_pct'] for g in govs_with_data], 'invert': False},
        'passive_initial_pct': {'values': [g['passive_initial_pct'] for g in govs_with_data], 'invert': True},
        'selvittaa_10k': {'values': [g['selvittaa_10k'] for g in govs_with_data], 'invert': True},
        'tulla_10k': {'values': [g['tulla_10k'] for g in govs_with_data], 'invert': False},
        'pyrkia_10k': {'values': [g['pyrkia_10k'] for g in govs_with_data], 'invert': False},
        'toteuttaa_10k': {'values': [g['toteuttaa_10k'] for g in govs_with_data], 'invert': False},
    }

    # Z-score each signal
    for sig_name, sig in signals.items():
        z_vals = z_score(sig['values'])
        if sig['invert']:
            z_vals = [-z for z in z_vals]
        sig['z_scores'] = z_vals

    # Compute composite index (average of z-scores)
    for i, g in enumerate(govs_with_data):
        z_sum = sum(signals[s]['z_scores'][i] for s in signals)
        g['commitment_index'] = z_sum / len(signals)

        # Also compute sub-indices
        voice_signals = ['passive_pct', 'ind_active_pct', 'hallitus_active_pct', 'passive_initial_pct']
        verb_signals = ['selvittaa_10k', 'tulla_10k', 'pyrkia_10k', 'toteuttaa_10k']
        g['voice_index'] = sum(signals[s]['z_scores'][i] for s in voice_signals) / len(voice_signals)
        g['verb_index'] = sum(signals[s]['z_scores'][i] for s in verb_signals) / len(verb_signals)

    # --- Print results ---
    print("=" * 100)
    print("COMMITMENT INDEX PER GOVERNMENT (composite z-score)")
    print("Higher = more committed language. 0 = average. Negative = more bureaucratic/passive.")
    print("=" * 100)
    print(f"{'Year':<5} {'Name':<22} {'Tokens':>6} {'Index':>7} {'Voice':>7} {'Verb':>7}  {'Key signals'}")
    print("-" * 95)

    for g in govs_with_data:
        # Key signals summary
        keys = []
        if g['passive_pct'] > 0.3:
            keys.append(f"pass={g['passive_pct']:.0%}")
        if g['hallitus_active_pct'] > 0.1:
            keys.append(f"hall={g['hallitus_active_pct']:.0%}")
        if g['selvittaa_10k'] > 30:
            keys.append(f"selv={g['selvittaa_10k']:.0f}")
        if g['tulla_10k'] > 30:
            keys.append(f"tulla={g['tulla_10k']:.0f}")
        key_str = ", ".join(keys) if keys else ""

        print(
            f"{g['year']:<5} {g['name']:<22} {g['tokens']:>6} "
            f"{g['commitment_index']:>+7.2f} "
            f"{g['voice_index']:>+7.2f} "
            f"{g['verb_index']:>+7.2f}  "
            f"{key_str}"
        )

    # --- Top/bottom 10 ---
    sorted_by_index = sorted(govs_with_data, key=lambda x: x['commitment_index'])

    print(f"\n{'=' * 80}")
    print("MOST COMMITTED (top 10)")
    print(f"{'=' * 80}")
    for g in sorted_by_index[-10:][::-1]:
        print(f"  {g['year']} {g['name']:<22} index={g['commitment_index']:>+.2f}")

    print(f"\n{'=' * 80}")
    print("LEAST COMMITTED (bottom 10)")
    print(f"{'=' * 80}")
    for g in sorted_by_index[:10]:
        print(f"  {g['year']} {g['name']:<22} index={g['commitment_index']:>+.2f}")

    # --- Era averages ---
    print(f"\n{'=' * 80}")
    print("ERA AVERAGES")
    print(f"{'=' * 80}")
    for era_name, filt in ERAS:
        era_govs = [g for g in govs_with_data if filt(g['year'])]
        if not era_govs:
            continue
        avg_idx = sum(g['commitment_index'] for g in era_govs) / len(era_govs)
        avg_voice = sum(g['voice_index'] for g in era_govs) / len(era_govs)
        avg_verb = sum(g['verb_index'] for g in era_govs) / len(era_govs)
        print(f"  {era_name:<12} N={len(era_govs):>2}  index={avg_idx:>+.2f}  voice={avg_voice:>+.2f}  verb={avg_verb:>+.2f}")

    # Save CSV
    csv_path = OUT_DIR / 'commitment_index.csv'
    fields = ['number', 'year', 'name', 'tokens',
              'commitment_index', 'voice_index', 'verb_index',
              'passive_pct', 'ind_active_pct',
              'hallitus_active_pct', 'passive_initial_pct',
              'selvittaa_10k', 'tulla_10k', 'pyrkia_10k', 'toteuttaa_10k']
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for g in govs_with_data:
            writer.writerow(g)
    print(f"\nSaved: {csv_path}")


if __name__ == '__main__':
    main()
