#!/usr/bin/env python3
"""
Verb mood analysis: indicative vs conditional vs potential in hallitusohjelmat.

Hypothesis: conditional mood ("tulisi", "voitaisiin", "pitäisi") = weaker
commitment than indicative ("tulee", "voidaan", "pitää"). Track ratio over time.

Also: cross-tabulate mood × voice (active/passive).
  indicative+active = strongest commitment ("hallitus tekee")
  conditional+passive = weakest ("tehtäisiin" / "voitaisiin")

Usage: uv run python scripts/08_mood_analysis.py
"""

import csv
from collections import Counter

import libvoikko

from common import (
    OUT_DIR,
    ERAS,
    iterate_governments,
    ensure_output_dir,
)


def main():
    voikko = libvoikko.Voikko('fi')
    ensure_output_dir()

    all_results = []

    for gov in iterate_governments():
        # Count verb moods
        mood_counts = Counter()  # mood
        mood_voice = Counter()   # (mood, voice) where voice = active/passive
        verb_total = 0

        # Track specific modal verbs
        modal_counts = Counter()  # (baseform, mood)

        # Key modal verbs to track
        MODALS = {'tulla', 'voida', 'pitää', 'saattaa', 'joutua'}

        for token in gov.tokens:
            analyses = voikko.analyze(token.lower())
            if not analyses:
                continue
            a = analyses[0]
            if a.get('CLASS') != 'teonsana':
                continue
            # Skip participles — they're adjectival, not commitment-bearing
            if a.get('PARTICIPLE'):
                continue

            verb_total += 1
            mood = a.get('MOOD', 'unknown')
            person = a.get('PERSON', '')
            is_passive = (person == '4')
            voice = 'passive' if is_passive else 'active'
            baseform = a.get('BASEFORM', token.lower())

            mood_counts[mood] += 1
            mood_voice[(mood, voice)] += 1

            if baseform in MODALS:
                modal_counts[(baseform, mood)] += 1

        result = {
            'number': gov.num, 'name': gov.name, 'year': gov.year,
            'tokens': len(gov.tokens), 'verbs': verb_total,
            'indicative': mood_counts.get('indicative', 0),
            'conditional': mood_counts.get('conditional', 0),
            'potential': mood_counts.get('potential', 0),
            'imperative': mood_counts.get('imperative', 0),
            'ind_active': mood_voice.get(('indicative', 'active'), 0),
            'ind_passive': mood_voice.get(('indicative', 'passive'), 0),
            'cond_active': mood_voice.get(('conditional', 'active'), 0),
            'cond_passive': mood_voice.get(('conditional', 'passive'), 0),
            # Modal verbs
            'tulla_ind': modal_counts.get(('tulla', 'indicative'), 0),
            'tulla_cond': modal_counts.get(('tulla', 'conditional'), 0),
            'voida_ind': modal_counts.get(('voida', 'indicative'), 0),
            'voida_cond': modal_counts.get(('voida', 'conditional'), 0),
            'pitää_ind': modal_counts.get(('pitää', 'indicative'), 0),
            'pitää_cond': modal_counts.get(('pitää', 'conditional'), 0),
        }
        all_results.append(result)

    all_results.sort(key=lambda x: (x['year'], x['number']))

    # --- Print per-government ---
    print("=" * 100)
    print("VERB MOOD DISTRIBUTION (% of all verbs, excl. participles)")
    print("=" * 100)
    print(f"{'Year':<5} {'Name':<20} {'Verbs':>6} {'Indic%':>7} {'Cond%':>7} {'Pot%':>5} {'IndAct%':>8} {'IndPass%':>9} {'CondAct%':>9} {'CondPass%':>10}")
    print("-" * 90)

    for r in all_results:
        v = r['verbs']
        if v == 0:
            continue
        print(
            f"{r['year']:<5} {r['name']:<20} {v:>6} "
            f"{r['indicative']/v:>6.0%} "
            f"{r['conditional']/v:>6.0%} "
            f"{r['potential']/v:>4.0%} "
            f"{r['ind_active']/v:>7.0%} "
            f"{r['ind_passive']/v:>8.0%} "
            f"{r['cond_active']/v:>8.0%} "
            f"{r['cond_passive']/v:>9.0%}"
        )

    # --- Era summary ---
    print(f"\n{'=' * 100}")
    print("ERA SUMMARY: Mood × Voice (% of all verbs)")
    print(f"{'=' * 100}")
    print(f"{'Era':<12} {'N':>3} {'Indic%':>7} {'Cond%':>7} {'IndAct%':>8} {'IndPass%':>9} {'CondAct%':>9} {'CondPass%':>10}")
    print("-" * 70)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        total_v = sum(r['verbs'] for r in docs)
        total_ind = sum(r['indicative'] for r in docs)
        total_cond = sum(r['conditional'] for r in docs)
        total_ia = sum(r['ind_active'] for r in docs)
        total_ip = sum(r['ind_passive'] for r in docs)
        total_ca = sum(r['cond_active'] for r in docs)
        total_cp = sum(r['cond_passive'] for r in docs)
        print(
            f"{era_name:<12} {len(docs):>3} "
            f"{total_ind/total_v:>6.0%} "
            f"{total_cond/total_v:>6.0%} "
            f"{total_ia/total_v:>7.0%} "
            f"{total_ip/total_v:>8.0%} "
            f"{total_ca/total_v:>8.0%} "
            f"{total_cp/total_v:>9.0%}"
        )

    # --- Modal verb trends ---
    print(f"\n{'=' * 100}")
    print("MODAL VERB MOOD TRENDS (per 10k tokens)")
    print("=" * 100)
    print(f"{'Era':<12} {'tulla_ind':>10} {'tulla_cond':>11} {'voida_ind':>10} {'voida_cond':>11} {'pitää_ind':>10} {'pitää_cond':>11}")
    print("-" * 78)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        total_tok = sum(r['tokens'] for r in docs)
        vals = {}
        for key in ['tulla_ind', 'tulla_cond', 'voida_ind', 'voida_cond', 'pitää_ind', 'pitää_cond']:
            vals[key] = sum(r[key] for r in docs) / total_tok * 10000
        print(
            f"{era_name:<12} "
            f"{vals['tulla_ind']:>10.1f} {vals['tulla_cond']:>11.1f} "
            f"{vals['voida_ind']:>10.1f} {vals['voida_cond']:>11.1f} "
            f"{vals['pitää_ind']:>10.1f} {vals['pitää_cond']:>11.1f}"
        )

    # --- Commitment strength index ---
    print(f"\n{'=' * 100}")
    print("COMMITMENT STRENGTH: (indicative+active) / (conditional+passive) ratio")
    print("Higher = stronger commitment language")
    print("=" * 100)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        total_ia = sum(r['ind_active'] for r in docs)
        total_cp = sum(r['cond_passive'] for r in docs)
        total_ip = sum(r['ind_passive'] for r in docs)
        total_ca = sum(r['cond_active'] for r in docs)
        strong = total_ia  # indicative + active = strongest
        weak = total_cp    # conditional + passive = weakest
        ratio = strong / weak if weak > 0 else float('inf')
        total_v = sum(r['verbs'] for r in docs)
        print(
            f"  {era_name:<12}  "
            f"Strong(ind+act)={total_ia:>5} ({total_ia/total_v:.0%})  "
            f"Weak(cond+pass)={total_cp:>5} ({total_cp/total_v:.0%})  "
            f"Ratio={ratio:.1f}"
        )

    # Save CSV
    csv_path = OUT_DIR / 'mood_analysis.csv'
    fields = ['number', 'name', 'year', 'tokens', 'verbs',
              'indicative', 'conditional', 'potential', 'imperative',
              'ind_active', 'ind_passive', 'cond_active', 'cond_passive',
              'tulla_ind', 'tulla_cond', 'voida_ind', 'voida_cond',
              'pitää_ind', 'pitää_cond']
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in all_results:
            writer.writerow(r)
    print(f"\nSaved: {csv_path}")


if __name__ == '__main__':
    main()
