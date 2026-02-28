#!/usr/bin/env python3
"""
Analyze sentence-initial verb patterns in hallitusohjelmat.

In Finnish political documents, the first verb of a sentence/bullet point
carries most of the political signal:
  "Selvitetään..." = defer
  "Toteutetaan..." = implement
  "Hallitus toteuttaa..." = active commitment

This script extracts the first verb of each sentence and tracks patterns by era.

Usage: uv run python scripts/04_sentence_initial.py
"""

import csv
from collections import Counter

import libvoikko

from common import (
    OUT_DIR, ERAS, iterate_governments,
    extract_sentences, TOKEN_RE, ensure_output_dir
)


def get_first_verb(voikko: libvoikko.Voikko, sentence: str) -> dict | None:
    """Extract the first verb in a sentence and classify it."""
    tokens = TOKEN_RE.findall(sentence)
    # Look at first 6 tokens to find the verb
    for i, token in enumerate(tokens[:6]):
        analyses = voikko.analyze(token.lower())
        if not analyses:
            continue
        a = analyses[0]
        if a.get('CLASS') == 'teonsana':
            baseform = a.get('BASEFORM', token.lower())
            person = a.get('PERSON', '')
            mood = a.get('MOOD', '')
            is_passive = (person == '4')
            # Check if "hallitus" precedes (within first 3 tokens)
            has_hallitus_subject = any(
                'hallitus' in t.lower() for t in tokens[:i]
            )
            return {
                'token': token.lower(),
                'baseform': baseform,
                'position': i,  # 0 = first word is the verb
                'is_passive': is_passive,
                'is_sentence_initial': (i == 0),
                'has_hallitus_subject': has_hallitus_subject,
                'mood': mood,
            }
    return None


def classify_opening(verb_info: dict) -> str:
    """Classify the sentence opening pattern."""
    if verb_info is None:
        return 'no_verb_found'
    if verb_info['is_sentence_initial'] and verb_info['is_passive']:
        return 'passive_initial'  # "Selvitetään...", "Toteutetaan..."
    if verb_info['has_hallitus_subject']:
        return 'hallitus_active'  # "Hallitus toteuttaa..."
    if verb_info['is_sentence_initial'] and not verb_info['is_passive']:
        return 'active_initial'  # Active verb as first word (imperative-like)
    if verb_info['is_passive']:
        return 'passive_later'  # Passive but not first word
    return 'active_later'  # Active verb but not first word and no hallitus


def main():
    ensure_output_dir()
    voikko = libvoikko.Voikko('fi')

    all_results = []  # per-government results
    all_initial_verbs = []  # every sentence-initial verb for detailed analysis

    for gov in iterate_governments(min_tokens=5, preserve_newlines=True):
        sentences = extract_sentences(gov.text)

        if len(sentences) < 5:
            continue

        # Analyze each sentence
        pattern_counts = Counter()
        initial_verb_counts = Counter()  # baseform of sentence-initial verbs
        passive_initial_verbs = Counter()
        n_sentences = len(sentences)

        for sent in sentences:
            verb_info = get_first_verb(voikko, sent)
            pattern = classify_opening(verb_info)
            pattern_counts[pattern] += 1

            if verb_info and verb_info['is_sentence_initial']:
                initial_verb_counts[verb_info['baseform']] += 1
                if verb_info['is_passive']:
                    passive_initial_verbs[verb_info['baseform']] += 1
                    all_initial_verbs.append({
                        'gov_num': gov.num, 'year': gov.year, 'name': gov.name,
                        'baseform': verb_info['baseform'],
                        'is_passive': True,
                        'token': verb_info['token'],
                    })
                else:
                    all_initial_verbs.append({
                        'gov_num': gov.num, 'year': gov.year, 'name': gov.name,
                        'baseform': verb_info['baseform'],
                        'is_passive': False,
                        'token': verb_info['token'],
                    })

        result = {
            'number': gov.num, 'name': gov.name, 'year': gov.year,
            'n_sentences': n_sentences,
            'passive_initial': pattern_counts.get('passive_initial', 0),
            'hallitus_active': pattern_counts.get('hallitus_active', 0),
            'active_initial': pattern_counts.get('active_initial', 0),
            'passive_later': pattern_counts.get('passive_later', 0),
            'active_later': pattern_counts.get('active_later', 0),
            'no_verb_found': pattern_counts.get('no_verb_found', 0),
            'passive_initial_pct': pattern_counts.get('passive_initial', 0) / n_sentences if n_sentences else 0,
            'hallitus_active_pct': pattern_counts.get('hallitus_active', 0) / n_sentences if n_sentences else 0,
            'top_passive_initial': passive_initial_verbs.most_common(5),
            'top_initial_verbs': initial_verb_counts.most_common(10),
        }
        all_results.append(result)

        pi_pct = result['passive_initial_pct']
        ha_pct = result['hallitus_active_pct']
        print(
            f"{gov.year} {gov.name:20s}  "
            f"sent={n_sentences:4d}  "
            f"pass_init={pi_pct:4.0%}  "
            f"hall_act={ha_pct:4.0%}  "
            f"top_pass: {', '.join(f'{v}({c})' for v,c in passive_initial_verbs.most_common(3))}"
        )

    all_results.sort(key=lambda x: (x['year'], x['number']))

    # --- Era summary ---
    print(f"\n{'=' * 80}")
    print("ERA SUMMARY: Sentence opening patterns (% of sentences)")
    print(f"{'=' * 80}")
    print(f"{'Era':<12} {'N':>3} {'PassInit%':>10} {'HallAct%':>10} {'ActInit%':>10} {'NoVerb%':>10}")
    print("-" * 60)

    for era_name, filt in ERAS:
        docs = [r for r in all_results if filt(r['year'])]
        if not docs:
            continue
        n = len(docs)
        # Weight by number of sentences
        total_sent = sum(r['n_sentences'] for r in docs)
        total_pi = sum(r['passive_initial'] for r in docs)
        total_ha = sum(r['hallitus_active'] for r in docs)
        total_ai = sum(r['active_initial'] for r in docs)
        total_nv = sum(r['no_verb_found'] for r in docs)
        print(
            f"{era_name:<12} {n:>3} "
            f"{total_pi/total_sent:>9.0%} "
            f"{total_ha/total_sent:>9.0%} "
            f"{total_ai/total_sent:>9.0%} "
            f"{total_nv/total_sent:>9.0%}"
        )

    # --- Top passive-initial verbs by era ---
    print(f"\n{'=' * 80}")
    print("TOP 10 PASSIVE-INITIAL VERBS BY ERA")
    print(f"{'=' * 80}")

    for era_name, filt in ERAS:
        era_verbs = Counter()
        for item in all_initial_verbs:
            if item['is_passive'] and filt(item['year']):
                era_verbs[item['baseform']] += 1
        if not era_verbs:
            continue
        print(f"\n  {era_name}:")
        for verb, count in era_verbs.most_common(10):
            print(f"    {verb:25s} {count:>5}")

    # --- Save CSV ---
    csv_path = OUT_DIR / 'sentence_initial_patterns.csv'
    fields = [
        'number', 'name', 'year', 'n_sentences',
        'passive_initial', 'hallitus_active', 'active_initial',
        'passive_later', 'active_later', 'no_verb_found',
        'passive_initial_pct', 'hallitus_active_pct',
    ]
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for r in all_results:
            writer.writerow(r)
    print(f"\nSaved: {csv_path}")

    # Save all initial verbs for detailed analysis
    detail_path = OUT_DIR / 'sentence_initial_verbs_detail.csv'
    with open(detail_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['gov_num', 'year', 'name', 'baseform', 'is_passive', 'token'])
        writer.writeheader()
        for item in all_initial_verbs:
            writer.writerow(item)
    print(f"Saved: {detail_path}")


if __name__ == '__main__':
    main()
