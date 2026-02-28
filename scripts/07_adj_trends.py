#!/usr/bin/env python3
"""
Adjective era signatures in hallitusohjelmat.

Which adjectives characterize each era? Track frequency per 10k tokens
and identify era-specific adjectives (high in one era, low/absent in others).

Usage: uv run python scripts/07_adj_trends.py
"""

import csv
from common import (
    OUT_DIR, ERAS, ERA_NAMES, EXCLUDE_GOVS,
    load_csv, get_gov_columns, parse_gov_col,
    ensure_output_dir,
)


def main():
    ensure_output_dir()

    adj_path = OUT_DIR / 'lemmas_adjs.csv'
    meta_path = OUT_DIR / 'lemma_gov_metadata.csv'

    adjs_data = load_csv(adj_path)
    meta_data = load_csv(meta_path)
    token_counts = {int(r['number']): int(r['total_tokens']) for r in meta_data}

    gov_cols = get_gov_columns(list(adjs_data[0].keys()))
    gov_meta = []
    for col in gov_cols:
        num, year, name = parse_gov_col(col)
        gov_meta.append({'col': col, 'num': num, 'year': year, 'name': name})

    era_tokens = {}
    for era_name, filt in ERAS:
        era_tokens[era_name] = sum(
            token_counts.get(g['num'], 0)
            for g in gov_meta
            if filt(g['year']) and g['num'] not in EXCLUDE_GOVS
        )

    # Compute per-era frequency for each adjective
    adj_era_freq = []  # list of {lemma, era_freqs: {era: per_10k}, total_freq}

    for row in adjs_data:
        lemma = row['lemma']
        total = int(row['total_freq'])
        if total < 20:  # skip rare adjectives
            continue

        era_freqs = {}
        for era_name, filt in ERAS:
            era_total = 0
            for g in gov_meta:
                if not filt(g['year']) or g['num'] in EXCLUDE_GOVS:
                    continue
                era_total += int(row.get(g['col'], 0))
            per_10k = era_total / era_tokens[era_name] * 10000 if era_tokens[era_name] else 0
            era_freqs[era_name] = round(per_10k, 2)

        adj_era_freq.append({
            'lemma': lemma,
            'total': total,
            'era_freqs': era_freqs,
        })

    # --- Print top 30 adjectives with era trends ---
    print("=" * 110)
    print("TOP 40 ADJECTIVES WITH ERA TRENDS (per 10k tokens)")
    print("=" * 110)
    header = f"{'Lemma':<22} {'Total':>5}  " + "  ".join(f"{e:>10}" for e in ERA_NAMES)
    print(header)
    print("-" * len(header))

    for item in adj_era_freq[:40]:
        vals = "  ".join(f"{item['era_freqs'][e]:>10.1f}" for e in ERA_NAMES)
        print(f"{item['lemma']:<22} {item['total']:>5}  {vals}")

    # --- Biggest risers (late/early ratio) ---
    print(f"\n{'=' * 110}")
    print("BIGGEST RISERS (adjectives that grew most from early to late eras)")
    print(f"{'=' * 110}")

    risers = []
    for item in adj_era_freq:
        early = item['era_freqs']['1917-1944'] + item['era_freqs']['1945-1965']
        late = item['era_freqs']['2015-2023']
        if late >= 2.0:  # must have meaningful late presence
            if early > 0:
                ratio = late / (early / 2)  # avg early
                risers.append((item['lemma'], early / 2, late, ratio, item['total']))
            elif late > 0:
                risers.append((item['lemma'], 0, late, float('inf'), item['total']))

    risers.sort(key=lambda x: x[3], reverse=True)
    print(f"\n{'Lemma':<22} {'Early avg':>10} {'Late':>10} {'Ratio':>10} {'Total':>6}")
    print("-" * 62)
    for lemma, early, late, ratio, total in risers[:30]:
        ratio_str = f"{ratio:.1f}" if ratio != float('inf') else "NEW"
        print(f"{lemma:<22} {early:>10.1f} {late:>10.1f} {ratio_str:>10} {total:>6}")

    # --- Biggest fallers ---
    print(f"\n{'=' * 110}")
    print("BIGGEST FALLERS (adjectives that declined most)")
    print(f"{'=' * 110}")

    fallers = []
    for item in adj_era_freq:
        early_avg = (item['era_freqs']['1917-1944'] + item['era_freqs']['1945-1965']) / 2
        late = item['era_freqs']['2015-2023']
        if early_avg >= 2.0:  # must have meaningful early presence
            if late > 0:
                ratio = early_avg / late
                fallers.append((item['lemma'], early_avg, late, ratio, item['total']))
            elif late == 0:
                fallers.append((item['lemma'], early_avg, 0, float('inf'), item['total']))

    fallers.sort(key=lambda x: x[3], reverse=True)
    print(f"\n{'Lemma':<22} {'Early avg':>10} {'Late':>10} {'Ratio':>10} {'Total':>6}")
    print("-" * 62)
    for lemma, early, late, ratio, total in fallers[:20]:
        ratio_str = f"{ratio:.1f}" if ratio != float('inf') else "GONE"
        print(f"{lemma:<22} {early:>10.1f} {late:>10.1f} {ratio_str:>10} {total:>6}")

    # --- Era-specific adjectives (high in one era, low in others) ---
    print(f"\n{'=' * 110}")
    print("ERA-SPECIFIC ADJECTIVES (concentrated in one era)")
    print(f"{'=' * 110}")

    for target_era in ERA_NAMES:
        print(f"\n  {target_era}:")
        era_specific = []
        for item in adj_era_freq:
            target_val = item['era_freqs'][target_era]
            other_vals = [item['era_freqs'][e] for e in ERA_NAMES if e != target_era]
            max_other = max(other_vals) if other_vals else 0
            if target_val >= 3.0 and (max_other == 0 or target_val / max_other >= 2.0):
                era_specific.append((item['lemma'], target_val, max_other, item['total']))
        era_specific.sort(key=lambda x: x[1], reverse=True)
        for lemma, val, max_o, total in era_specific[:10]:
            ratio = val / max_o if max_o > 0 else float('inf')
            print(f"    {lemma:<22} {val:>6.1f}/10k  (max other: {max_o:.1f}, ratio: {ratio:.1f}×)")


if __name__ == '__main__':
    main()
