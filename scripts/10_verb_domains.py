#!/usr/bin/env python3
"""
Which policy domains get which verbs?

For key policy nouns (terveys, koulutus, turvallisuus, talous, etc.),
what verbs appear within a 5-token window? Track by era.

This tests: do some domains consistently get passive/procrastination verbs
while others get action verbs?

Usage: uv run python scripts/10_verb_domains.py
"""

from collections import Counter, defaultdict

import libvoikko

from common import (
    OUT_DIR,
    ERAS,
    iterate_governments,
    ensure_output_dir,
)

# Policy domains (noun lemmas) to track
DOMAIN_NOUNS = {
    'talous': 'TALOUS',
    'verotus': 'TALOUS',
    'vero': 'TALOUS',
    'budjetti': 'TALOUS',
    'velka': 'TALOUS',
    'terveys': 'SOSIAALI',
    'terveydenhuolto': 'SOSIAALI',
    'hoito': 'SOSIAALI',
    'sosiaaliturva': 'SOSIAALI',
    'eläke': 'SOSIAALI',
    'koulutus': 'KOULUTUS',
    'koulu': 'KOULUTUS',
    'opetus': 'KOULUTUS',
    'tutkimus': 'KOULUTUS',
    'yliopisto': 'KOULUTUS',
    'turvallisuus': 'TURVALLISUUS',
    'puolustus': 'TURVALLISUUS',
    'poliisi': 'TURVALLISUUS',
    'maanpuolustus': 'TURVALLISUUS',
    'ympäristö': 'YMPÄRISTÖ',
    'luonto': 'YMPÄRISTÖ',
    'ilmasto': 'YMPÄRISTÖ',
    'energia': 'YMPÄRISTÖ',
    'päästö': 'YMPÄRISTÖ',
    'työ': 'TYÖMARKKINAT',
    'työllisyys': 'TYÖMARKKINAT',
    'työttömyys': 'TYÖMARKKINAT',
    'palkka': 'TYÖMARKKINAT',
    'yritys': 'ELINKEINOT',
    'teollisuus': 'ELINKEINOT',
    'maatalous': 'ELINKEINOT',
    'kilpailu': 'ELINKEINOT',
    'kauppa': 'ELINKEINOT',
    'asunto': 'ASUMINEN',
    'asuminen': 'ASUMINEN',
    'rakentaminen': 'ASUMINEN',
    'liikenne': 'INFRA',
    'tie': 'INFRA',
    'rata': 'INFRA',
    'digitalisaatio': 'DIGI',
    'tieto': 'DIGI',
    'tasa-arvo': 'OIKEUDET',
    'yhdenvertaisuus': 'OIKEUDET',
    'oikeus': 'OIKEUDET',
    'ihmisoikeus': 'OIKEUDET',
}

# Classify verbs by commitment level
VERB_CLASSES = {
    # Strong commitment
    'toteuttaa': 'ACTION', 'tehdä': 'ACTION', 'rakentaa': 'ACTION',
    'perustaa': 'ACTION', 'aloittaa': 'ACTION', 'käynnistää': 'ACTION',
    'säätää': 'ACTION', 'uudistaa': 'ACTION', 'muuttaa': 'ACTION',
    'lopettaa': 'ACTION', 'lakkauttaa': 'ACTION', 'purkaa': 'ACTION',
    'ryhtyä': 'ACTION',
    # Intent without mechanism
    'kehittää': 'INTENT', 'edistää': 'INTENT', 'vahvistaa': 'INTENT',
    'tukea': 'INTENT', 'parantaa': 'INTENT', 'turvata': 'INTENT',
    'lisätä': 'INTENT', 'varmistaa': 'INTENT', 'luoda': 'INTENT',
    'mahdollistaa': 'INTENT',
    # Procrastination
    'selvittää': 'DEFER', 'arvioida': 'DEFER', 'tarkastella': 'DEFER',
    'kartoittaa': 'DEFER', 'tutkia': 'DEFER',
    # Process
    'jatkaa': 'PROCESS', 'osallistua': 'PROCESS', 'seurata': 'PROCESS',
    'huolehtia': 'PROCESS', 'noudattaa': 'PROCESS', 'ylläpitää': 'PROCESS',
}


def main():
    voikko = libvoikko.Voikko('fi')
    ensure_output_dir()

    # domain → era → Counter(verb_baseform)
    domain_verbs = defaultdict(lambda: defaultdict(Counter))
    # domain_group → era → Counter(verb_class)
    domain_class = defaultdict(lambda: defaultdict(Counter))

    for gov in iterate_governments():
        # Analyze all tokens
        analyzed = []
        for token in gov.tokens:
            analyses = voikko.analyze(token.lower())
            if analyses:
                a = analyses[0]
                analyzed.append({
                    'baseform': a.get('BASEFORM', token.lower()),
                    'class': a.get('CLASS', 'unknown'),
                })
            else:
                analyzed.append({'baseform': token.lower(), 'class': 'unknown'})

        # For each domain noun, find nearest verb within ±5 token window
        for i, a in enumerate(analyzed):
            if a['class'] != 'nimisana':
                continue
            bf = a['baseform']
            if bf not in DOMAIN_NOUNS:
                continue

            domain_group = DOMAIN_NOUNS[bf]

            # Look for nearest verb in window
            for j in range(max(0, i - 5), min(len(analyzed), i + 6)):
                if j == i:
                    continue
                b = analyzed[j]
                if b['class'] == 'teonsana':
                    domain_verbs[domain_group][gov.era][b['baseform']] += 1
                    vc = VERB_CLASSES.get(b['baseform'], 'OTHER')
                    domain_class[domain_group][gov.era][vc] += 1
                    break  # take nearest verb only

    # --- Print results ---
    print("=" * 90)
    print("VERB PROFILES BY POLICY DOMAIN (all eras combined, top 8 verbs)")
    print("=" * 90)

    for domain in sorted(domain_verbs.keys()):
        combined = Counter()
        for era_counts in domain_verbs[domain].values():
            combined += era_counts
        if not combined:
            continue
        total = sum(combined.values())
        print(f"\n  {domain} ({total} verb-noun pairs):")
        for verb, count in combined.most_common(8):
            vc = VERB_CLASSES.get(verb, 'OTHER')
            print(f"    {verb:20s} {count:>5} ({count/total:>5.1%})  [{vc}]")

    # --- Verb class distribution by domain ---
    print(f"\n{'=' * 90}")
    print("VERB CLASS DISTRIBUTION BY DOMAIN (% of pairs)")
    print("ACTION=commitment, INTENT=aspiration, DEFER=procrastination, PROCESS=maintenance")
    print(f"{'=' * 90}")

    classes = ['ACTION', 'INTENT', 'DEFER', 'PROCESS', 'OTHER']
    header = f"{'Domain':<15} {'Total':>6} " + " ".join(f"{c:>8}" for c in classes)
    print(header)
    print("-" * len(header))

    for domain in sorted(domain_class.keys()):
        combined = Counter()
        for era_counts in domain_class[domain].values():
            combined += era_counts
        total = sum(combined.values())
        if total < 20:
            continue
        vals = " ".join(f"{combined.get(c, 0)/total:>7.0%}" for c in classes)
        print(f"{domain:<15} {total:>6} {vals}")

    # --- Verb class by domain × era (the key comparison) ---
    print(f"\n{'=' * 90}")
    print("VERB CLASS BY DOMAIN × ERA (ACTION% / INTENT% / DEFER%)")
    print("Does DEFER% rise for some domains more than others?")
    print(f"{'=' * 90}")

    target_domains = ['TALOUS', 'SOSIAALI', 'KOULUTUS', 'TURVALLISUUS', 'YMPÄRISTÖ', 'TYÖMARKKINAT', 'ELINKEINOT']
    era_names = [e[0] for e in ERAS]

    for domain in target_domains:
        print(f"\n  {domain}:")
        print(f"    {'Era':<12} {'N':>4} {'ACTION%':>8} {'INTENT%':>8} {'DEFER%':>8} {'PROCESS%':>9}")
        print(f"    {'-'*46}")
        for era_name in era_names:
            counts = domain_class[domain][era_name]
            total = sum(counts.values())
            if total < 5:
                continue
            act = counts.get('ACTION', 0) / total
            intent = counts.get('INTENT', 0) / total
            defer = counts.get('DEFER', 0) / total
            proc = counts.get('PROCESS', 0) / total
            print(f"    {era_name:<12} {total:>4} {act:>7.0%} {intent:>7.0%} {defer:>7.0%} {proc:>8.0%}")


if __name__ == '__main__':
    main()
