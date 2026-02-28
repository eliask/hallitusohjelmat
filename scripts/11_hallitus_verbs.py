#!/usr/bin/env python3
"""
What does "hallitus" DO? Track all verbs that take "hallitus" as subject.

In Finnish, "Hallitus toteuttaa..." means the government as named agent.
This analysis captures the FULL verb profile of "hallitus" as subject,
not just the pre-defined patterns from bigrams.

Usage: uv run python scripts/11_hallitus_verbs.py
"""

from collections import Counter, defaultdict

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

    # era → Counter(verb_baseform)
    era_hallitus_verbs = defaultdict(Counter)
    # Also track per-gov for key governments
    gov_hallitus_verbs = defaultdict(Counter)
    # Total hallitus+verb per era for normalization
    era_total_hallitus = Counter()
    era_tokens = Counter()

    for gov in iterate_governments():
        era_tokens[gov.era] += len(gov.tokens)

        # Analyze tokens
        analyzed = []
        for token in gov.tokens:
            analyses = voikko.analyze(token.lower())
            if analyses:
                a = analyses[0]
                analyzed.append({
                    'token': token.lower(),
                    'baseform': a.get('BASEFORM', token.lower()),
                    'class': a.get('CLASS', 'unknown'),
                    'person': a.get('PERSON', ''),
                    'mood': a.get('MOOD', ''),
                })
            else:
                analyzed.append({
                    'token': token.lower(),
                    'baseform': token.lower(),
                    'class': 'unknown',
                    'person': '',
                    'mood': '',
                })

        # Find "hallitus" followed by verb within 3 tokens
        for i in range(len(analyzed) - 1):
            if analyzed[i]['baseform'] == 'hallitus':
                for j in range(i + 1, min(i + 4, len(analyzed))):
                    b = analyzed[j]
                    if b['class'] == 'teonsana' and b['person'] != '4':  # active verb only
                        era_hallitus_verbs[gov.era][b['baseform']] += 1
                        era_total_hallitus[gov.era] += 1
                        gov_hallitus_verbs[gov.num][b['baseform']] += 1
                        break
                    elif b['class'] in ('nimisana', 'laatusana'):
                        continue  # skip modifiers
                    else:
                        break  # stop at non-content word

    # --- Print results ---
    print("=" * 90)
    print("WHAT DOES 'HALLITUS' DO? Top verbs by era")
    print("=" * 90)

    for era_name, _ in ERAS:
        verbs = era_hallitus_verbs[era_name]
        if not verbs:
            continue
        total = era_total_hallitus[era_name]
        tokens = era_tokens[era_name]
        print(f"\n  {era_name} ({total} hallitus+verb pairs, {total/tokens*10000:.1f}/10k tokens):")
        for verb, count in verbs.most_common(15):
            print(f"    {verb:25s} {count:>5} ({count/total:>5.1%})")

    # --- Verb category shifts ---
    print(f"\n{'=' * 90}")
    print("HALLITUS VERB CATEGORIES BY ERA")
    print("What kind of verbs does the government take as subject?")
    print(f"{'=' * 90}")

    COMMITMENT_VERBS = {'pyrkiä', 'ryhtyä', 'katsoa', 'tahtoa', 'aikoa', 'toivoa', 'tulla', 'pitää'}
    ACTION_VERBS = {'toteuttaa', 'tehdä', 'uudistaa', 'säätää', 'perustaa', 'antaa', 'käynnistää', 'aloittaa', 'asettaa', 'lähettää', 'valmistella', 'laatia'}
    INTENT_VERBS = {'edistää', 'kehittää', 'tukea', 'vahvistaa', 'parantaa', 'turvata', 'lisätä', 'huolehtia', 'varmistaa', 'luoda'}
    DEFER_VERBS = {'selvittää', 'arvioida', 'seurata', 'tarkastella', 'kartoittaa'}

    era_names = [e[0] for e in ERAS]
    print(f"\n{'Era':<12} {'Total':>5} {'COMMIT%':>9} {'ACTION%':>9} {'INTENT%':>9} {'DEFER%':>8}")
    print("-" * 55)

    for era_name in era_names:
        verbs = era_hallitus_verbs[era_name]
        total = sum(verbs.values())
        if total < 5:
            continue
        commit = sum(verbs.get(v, 0) for v in COMMITMENT_VERBS)
        action = sum(verbs.get(v, 0) for v in ACTION_VERBS)
        intent = sum(verbs.get(v, 0) for v in INTENT_VERBS)
        defer = sum(verbs.get(v, 0) for v in DEFER_VERBS)
        print(
            f"{era_name:<12} {total:>5} "
            f"{commit/total:>8.0%} "
            f"{action/total:>8.0%} "
            f"{intent/total:>8.0%} "
            f"{defer/total:>7.0%}"
        )

    # --- Key governments ---
    print(f"\n{'=' * 90}")
    print("KEY GOVERNMENTS: What 'hallitus' does (top 10 verbs)")
    print(f"{'=' * 90}")

    key_govs = [
        (47, 'Karjalainen 1962'),
        (56, 'Sorsa 1972'),
        (65, 'Aho 1991'),
        (66, 'Lipponen 1995'),
        (72, 'Katainen 2011'),
        (74, 'Sipilä 2015'),
        (76, 'Marin 2019'),
        (77, 'Orpo 2023'),
    ]

    for num, label in key_govs:
        verbs = gov_hallitus_verbs[num]
        if not verbs:
            continue
        total = sum(verbs.values())
        print(f"\n  {label} ({total} pairs):")
        for verb, count in verbs.most_common(10):
            print(f"    {verb:25s} {count:>4}")


if __name__ == '__main__':
    main()
