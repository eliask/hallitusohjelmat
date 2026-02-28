# Hallitusohjelmat Morphological Analysis: Findings

Computational morphological analysis of all Finnish government programs (*hallitusohjelmat*) from 1917 to 2023.

**Corpus:** 71 government programs with >100 tokens, totaling ~230,000 tokens. **Tool:** [libvoikko](https://voikko.puimula.org/) morphological parser. **Eras:** 1917–1944, 1945–1965, 1966–1982, 1983–1994, 1995–2014, 2015–2023. **Excluded:** Governments 71 (Kiviniemi) and 73 (Stubb) — mid-term PM swaps without new programs.

All analyses are reproducible: `make` runs the full pipeline. See [README](README.md) for setup.

---

## 1. Passive Voice Explosion

Passive voice (voikko `PERSON=4`: *selvitetään*, *kehitetään*, *edistetään*) rose from 5% to 35% of all verbs.

| Era | Passive % |
|-----|-----------|
| 1917–1944 | 5% |
| 1945–1965 | 11% |
| 1966–1982 | 26% |
| 1983–1994 | 36% |
| 1995–2014 | 31% |
| 2015–2023 | 33% |

The sharpest transition: 11% → 26% between 1945–1965 and 1966–1982. This is a structural shift, not gradual drift. Stabilizes around 31–36% from 1983 onward.

Finnish impersonal passive is *the* political voice — it removes the actor entirely. "Hallitus kehittää" (the government develops) becomes "Kehitetään" (it is developed / let us develop — actor unspecified).

Peak individual programs: Sorsa 1972 (47%), Koivisto II 1979 (45%), Sorsa IV 1983 (41%).

![Passive voice explosion](figures/en/passive_voice.png)

---

## 2. The Hallitus/Passive Crossover

Sentences opening with "Hallitus [verb]" (the government as named actor) declined from 19% to 4%. Sentences opening with a passive verb ("Selvitetään...", "Edistetään...") rose from 0% to 13%. The crossover occurs around 1995.

| Era | Passive-initial % | "Hallitus [verb]" % |
|-----|-------------------|---------------------|
| 1917–1944 | 0% | 11% |
| 1945–1965 | 1% | 19% |
| 1966–1982 | 12% | 16% |
| 1983–1994 | 7% | 16% |
| 1995–2014 | 9% | 6% |
| 2015–2023 | 13% | 4% |

Before 1995, government programs stated what *the government* does. After 1995, they state what *is done* — without naming who does it.

**Top passive-initial verbs in 2015–2023:**
1. selvittää (313) — investigate/study
2. edistää (202) — promote
3. vahvistaa (200) — strengthen
4. kehittää (145) — develop
5. varmistaa (134) — ensure

These verbs sound active but in passive-initial position function as agentless intent. "Edistetään tasa-arvoa" = "equality shall be promoted" — by whom? when? how? Unspecified.

![Hallitus/Passive crossover](figures/en/hallitus_passive_crossover.png)

---

## 3. The Great Verb Replacement

Active commitment verbs were systematically replaced by passive process verbs. This is specific lexical substitution, not general entropy.

**Dying verbs (per 10k tokens, 1917–44 → 2015–23):**

| Verb | Meaning | Early | Late | Change |
|------|---------|-------|------|--------|
| tulla | "will" (commitment construction) | 108.1 | 18.5 | ×0.17 |
| ryhtyä | undertake | 18.9 | 2.0 | ×0.11 |
| vaatia | demand/require | 19.7 | 2.6 | ×0.13 |
| toivoa | hope | 19.7 | 0.3 | ×0.02 |
| tahtoa | will/want | 11.2 | 0.0 | extinct |
| katsoa | consider ("hallitus katsoo") | 14.6 | 0.6 | ×0.04 |
| aikaansaada | bring about/accomplish | 14.6 | 0.9 | ×0.06 |

**Rising verbs (per 10k tokens):**

| Verb | Meaning | Early | Late |
|------|---------|-------|------|
| varmistaa | ensure | 0 | 31.8 |
| arvioida | evaluate/assess | 0 | 18.5 |
| hyödyntää | utilize | 0 | 14.2 |
| mahdollistaa | enable | 0 | 13.0 |
| huomioida | take into account | 0 | 12.1 |
| tunnistaa | identify/recognize | 0 | 5.8 |

**The stable surface:** The top 5 verbs (excluding *olla*) are nearly identical across all eras: *kehittää*, *edistää*, *turvata*, *parantaa*, *lisätä*. Any naive keyword analysis would conclude "same language." The transformation is entirely in the secondary verb inventory — the action backbone that disappeared underneath an unchanged surface.

![The Great Verb Replacement](figures/en/verb_replacement.png)

---

## 4. The 50× Commitment Collapse

When the government names itself as actor ("Hallitus [verb]"), what kind of verb follows?

| Era | Total | COMMIT% | ACTION% | INTENT% | DEFER% | Density/10k |
|-----|-------|---------|---------|---------|--------|-------------|
| 1917–1944 | 229 | 38% | 4% | 5% | 0% | 187 |
| 1945–1965 | 207 | **54%** | 6% | 3% | 0% | **236** |
| 1966–1982 | 215 | 28% | 10% | 16% | 1% | 216 |
| 1983–1994 | 148 | 22% | 18% | 18% | 6% | 195 |
| 1995–2014 | 908 | 7% | 17% | 25% | 5% | 115 |
| 2015–2023 | 1216 | **3%** | 20% | 23% | **8%** | **84** |

**Categories:** COMMIT = *pyrkiä, ryhtyä, katsoa, tahtoa, aikoa, toivoa, tulla, pitää*. ACTION = *toteuttaa, tehdä, uudistaa, säätää, perustaa, antaa, käynnistää*. INTENT = *edistää, kehittää, tukea, vahvistaa, parantaa, turvata, lisätä*. DEFER = *selvittää, arvioida, seurata, tarkastella*.

**1945–65:** "Hallitus pyrkii / ryhtyy / tahtoo / toivoo" — The government strives, undertakes, wills, hopes.

**2015–23:** "Hallitus edistää / selvittää / varmistaa / sitoutuu" — The government promotes, investigates, ensures, commits-to.

The density also declined 3×: the government names itself as subject 236/10k → 84/10k tokens.

Combined: 236 × 54% = **127 commitment assertions per 10k tokens** (1945–65) vs. 84 × 3% = **2.5 commitments** (2015–23). A **50× collapse**.

A new meta-commitment verb emerged in 2015–2023: "Hallitus sitoutuu" (the government commits to...) at 4.8%. This is commitment *about* commitment — the government commits to promoting, commits to investigating, commits to ensuring. One more layer of indirection.

![Commitment collapse](figures/en/commitment_collapse.png)

---

## 5. Deferral Formulas

"Selvitetään mahdollisuudet" ("let us investigate the possibilities") is the dominant policy formula in modern government programs.

| Era | Count |
|-----|-------|
| 1966–1982 | 6 |
| 1983–1994 | 8 |
| 1995–2014 | 56 |
| 2015–2023 | 108 |

The structure: *selvitetään* (no actor) + *mahdollisuudet* (no commitment to outcome) = appearance of action without action.

The escape modifier is 6–10× more common than the commitment modifier. "Selvitetään mahdollisuudet" vastly outnumbers "selvitetään ja säädetään" (investigate and legislate). The study loop is structurally biased toward non-implementation.

Related patterns:
- **"Hallitus pyrkii"** (the government strives): 35.3/10k (1945–65) → 1.4/10k (2015–23). The dominant commitment formula for 40 years, now nearly extinct.
- **"Tavoitteena on"** (the goal is): peaked at 38.3/10k (1983–94). A goal without subject, mechanism, or deadline.
- **"Asetetaan työryhmä"** (a working group shall be established): delegation without timeline.

![Deferral formulas](figures/en/escape_patterns.png)

---

## 6. Normative Adjective Death

Government programs stopped asserting values.

**Dying normative adjectives (per 10k tokens):**

| Adjective | Meaning | 1917–44 | 2015–23 | Change |
|-----------|---------|---------|---------|--------|
| tärkeä | important | 45.8 | 9.2 | ×0.2 |
| välttämätön | necessary | 24.5 | 1.8 | ×0.07 |
| tarpeellinen | needed | 19.6 | 1.6 | ×0.08 |
| yleinen | general/universal | 31.9 | 3.7 | ×0.12 |
| pyrittävä | to-be-strived-for | 17.8 | 0 | extinct |
| kansanvaltainen | democratic | 7.4 | 0 | extinct |

"Tärkeä" (important) is a claim about priority — it commits the speaker to ranking things. "Välttämätön" (necessary) asserts constraint. Modern programs replaced these with branding adjectives.

**Rising branding adjectives (2015–23):**

| Adjective | Meaning | /10k |
|-----------|---------|------|
| kestävä | sustainable | 37.9 |
| vahva | strong | 25.1 |
| ekologinen | ecological | 17.3 |
| digitaalinen | digital | 7.0 |

These describe process domains without implying hierarchy — everything is equally "sustainable" and "digital" and nothing is more "important" than anything else.

**Era fingerprints:** 1917–1944 = normative (*tarpeellinen*, *tärkeä*, *välttämätön*). 1983–1994 = reform (*joustava* = flexible, *vapaaehtoinen* = voluntary). 2015–2023 = branding (*kestävä*, *digitaalinen*, *ekologinen*). The 1995–2014 era has no distinctive adjective — consistent with "vanilla bureaucratic" language where normative vocabulary died but branding hadn't yet emerged.

![Normative adjective death](figures/en/adjective_death.png)

---

## 7. Nominalization (Zombisubstantiivi)

Verbs became nouns, losing their action quality. Nobody *valvoo* (oversees) — there is *valvonta* (oversight). Nobody *rahoittaa* (funds) — there is *rahoitus* (funding). Nobody *kouluttaa* (educates) — there is *koulutus* (education).

**Domain nominalization (verb dies, noun lives):**

| Verb → Noun | Noun/verb ratio change | Verb trend | Noun trend |
|-------------|----------------------|------------|------------|
| valvoa → valvonta | 0.12 → 5.75 | ×0.2 | ×15.4 |
| kouluttaa → koulutus | ∞ → 57 | ~0/10k | 0.8→19.7/10k |
| rahoittaa → rahoitus | 0 → 7.1 | 0.8→3.0 | 0→21.4 |
| suunnitella → suunnittelu | 1.2 → 12.8 | 3.2→0.4 | 3.1→5.3 |

This is the deepest form of depersonalization — not just removing *who* acts (passive voice) but removing that action occurs *at all*. "Valvontaa tehostetaan" (oversight shall be intensified) is an abstraction operating on an abstraction. Compare: "Hallitus valvoo" (the government oversees).

**Process verbs resist nominalization:** *Selvittää* (investigate), *kehittää* (develop), *uudistaa* (reform) all show the verb form overtaking its noun. The process verb is preferred because it maintains the illusion of ongoing activity without implying completion. "Selvitetään" doesn't need to produce a "selvitys" (report).

**Pure process verbs have no noun form at all:** *Edistää* (promote), *vahvistaa* (strengthen), *parantaa* (improve), *varmistaa* (ensure) — their noun counterparts (*edistys*, *parannus*, etc.) have zero frequency in the corpus. These verbs are inherently intransitive in political context. You cannot point to a concrete "parannus" as an outcome.

**Stable N/V ratio:** The noun-to-verb ratio is constant across all eras (2.35–2.56). Nominalization is not about replacing verbs with nouns in absolute terms — it's about *which* verbs and *which* nouns. The syntactic skeleton is unchanged; the lexical content transformed entirely.

---

## 8. Mood Analysis

**Key negative finding:** Conditional mood (*tulisi*, *voitaisiin*) is vanishingly rare (0–2%) across all eras.

| Era | Indicative % | Conditional % | Ind+Active % | Ind+Passive % |
|-----|-------------|---------------|-------------|--------------|
| 1917–1944 | 53% | 2% | 47% | 5% |
| 1945–1965 | 50% | 2% | 39% | 11% |
| 1966–1982 | 58% | 1% | 26% | 32% |
| 1983–1994 | 60% | 0% | 21% | 39% |
| 1995–2014 | 62% | 0% | 27% | 35% |
| 2015–2023 | 63% | 1% | 30% | 33% |

Finnish government programs don't hedge through conditional mood. The mechanism is passive voice *within* the indicative. "Selvitetään" is indicative present passive ("shall be investigated"), not conditional ("would be investigated"). The entire commitment erosion operates through voice, not mood.

**Methodological note:** Finnish political hedging works differently from English. English uses conditionals ("would", "should", "could") and modal stacking. Finnish uses impersonal passive within the indicative. Comparative political linguistics must account for this structural difference.

Modal verb *pitää* (must/should) collapsed from 22.1/10k to 4.9/10k — the death of obligation language.

---

## 9. Negation and Sentence Structure

**Negation U-curve:**

| Era | Negation/10k |
|-----|-------------|
| 1917–1944 | 35.2 |
| 1945–1965 | 23.9 |
| 1966–1982 | 20.1 |
| 1983–1994 | 15.8 |
| 1995–2014 | 8.5 |
| 2015–2023 | 22.1 |

Negation collapsed to 8.5/10k then bounced back — driven primarily by Sipilä 2015 (36.5/10k). Sipilä's negations are explicit red lines: "Kokonaisveroaste *ei* nouse" (total tax rate will NOT rise). Negation as commitment device — stating what the government will *not* do is a form of binding.

**Sentence length collapse:**

| Era | Avg tokens/sentence |
|-----|---------------------|
| 1917–1944 | 12.4 |
| 1945–1965 | 11.2 |
| 1966–1982 | 9.6 |
| 1983–1994 | 9.1 |
| 1995–2014 | 6.1 |
| 2015–2023 | 5.4 |

Programs went from discursive prose (12+ words) to bullet-point lists (5 words). This is structural, not just formatting — short sentences cannot contain complexity. "Hallitus pyrkii kaikin käytettävissä olevin keinoin edistämään maan teollisuuden kilpailukykyä" (Kekkonen 1962, ~12 words, specifies actor + method + object) → "Edistetään kilpailukykyä" (2015–23, no actor, no method).

**Verb density is stable** (~17–21% across all eras). The syntactic skeleton didn't change — the transformation is purely lexical.

---

## 10. Passive Voice by Policy Domain

Section-level analysis reveals passive voice varies dramatically *within* a single government program. Education and environment sections run 40–53% passive; foreign policy and fiscal sections stay below 30%.

The deferral pattern (DEFER% verbs) is uniformly low (1–4%) across *all* policy domains. The bureaucratic template is applied identically to health, education, security, economy, environment, and labor.

Differentiation is in ACTION vs INTENT:

| Domain | ACTION% | INTENT% | DEFER% |
|--------|---------|---------|--------|
| SOSIAALI | 8% | 32% | 2% |
| TALOUS | 7% | 16% | 3% |
| KOULUTUS | 5% | 29% | 3% |
| TURVALLISUUS | 2% | 35% | 2% |

Security policy is almost pure INTENT (35%) with near-zero ACTION (2%). Education policy ACTION dropped from 19% (1966–82) to 4% (2015–23) — from reform to aspiration.

![Passive by domain](figures/en/passive_by_domain.png)

![Domain × government heatmap](figures/en/domain_era_heatmap.png)

---

## 11. Composite Commitment Index

Seven independent signals combined into a z-scored composite: passive %, indicative active %, hallitus-active %, passive-initial %, *selvittää*/10k, *tulla*/10k, *pyrkiä*/10k, *toteuttaa*/10k.

| Era | Composite | Voice sub-index | Verb sub-index |
|-----|-----------|-----------------|----------------|
| 1917–1944 | +0.28 | +0.47 | +0.10 |
| 1945–1965 | +0.28 | +0.37 | +0.19 |
| 1966–1982 | -0.14 | -0.33 | +0.06 |
| 1983–1994 | -0.80 | -1.04 | -0.55 |
| 1995–2014 | -0.70 | -0.94 | -0.47 |
| 2015–2023 | -0.83 | -1.15 | -0.51 |

The commitment collapse is primarily a **voice** phenomenon (active→passive), not a verb vocabulary phenomenon. Voice sub-index drops 1.6 standard deviations; verb sub-index drops only 0.6. The grammatical change is 3× more important than the lexical change.

**Sorsa 1972 is the inflection point** (-1.52): the most passive program ever written, more passive than any modern program. This is where the bureaucratic template was invented. All subsequent programs oscillate between -0.5 and -1.0, but none reach Sorsa 1972's extremity. The template got normalized.

![Commitment index](figures/en/commitment_index.png)

---

## Synthesis: Three-Layer Depersonalization

The hallitusohjelmat underwent a structural linguistic transformation between 1966–1994 that operated simultaneously on every dimension:

1. **Subject removal** (passive voice): "Hallitus kehittää" → "Kehitetään" — who acts? Unspecified. Strongest signal (1.6σ).
2. **Action removal** (nominalization): "Valvotaan" → "valvonta" — not even an action anymore; an institutional category.
3. **Process without product** (zombie verbs): "Selvitetään" / "Edistetään" — action that never produces a result.

These changes are:
- **Simultaneous** — all concentrated in 1966–1994
- **Cross-cutting** — operate on every word class (verbs, nouns, adjectives) and grammatical dimension (voice, sentence structure)
- **Self-reinforcing** — short sentences can't contain complexity; passive voice enables short sentences; nominalization enables passive voice
- **Irreversible under normal conditions** — only crisis (Aho 1991) or deliberate design (Sipilä 2015) breaks the pattern
- **Domain-independent** — every policy area got the same treatment

### What this is NOT

- NOT gradual drift. The timing is sharp (1966–1994) and the replacements are specific.
- NOT "politicians use vague language." The early programs also had vague language — but vague in a different way (commitments without mechanisms, not process without actors).
- NOT a length effect. The N/V ratio and verb density are stable. The transformation is lexical and grammatical, not structural.
- NOT domain-specific. Every policy area got the same treatment.

---

## Counter-examples

**Aho 1991 (depression):** Partial reversion in all signals. 2% passive-initial (vs 13% modern average), 17% hallitus-active (vs 4%), commitment index -0.54 (vs era average -0.80). Crisis forced agency back into the language. The reversion is in *tone* (sentence openings), not mass — document-level metrics remain high.

**Sipilä 2015 (CEO model):** The deepest structural break. Zero "selvitetään mahdollisuudet." 36.5/10k negation (commitment by red lines). Different verb profile (*ottaa*, *lisätä* instead of *selvittää*). CEO project management language replacing bureaucratic process language. Didn't persist — Rinne reverted immediately.

**Orpo 2023:** Hybrid. More hallitus-active than Marin (7% vs 2%), more negation (25.3 vs 17.0), but also more *selvitetään mahdollisuudet* than any other program (8.1/10k). The document is so long (51k tokens) that it contains more of everything. Net: slightly more committed than Rinne/Marin but within the bureaucratic range.

---

## Methodology

- **Tokenization:** Regex-based word extraction (Finnish word characters including ä, ö, å)
- **Morphological analysis:** libvoikko, first analysis chosen for ambiguous forms
- **Normalization:** All frequencies per 10,000 tokens for cross-era comparability
- **Eras:** 1917–1944, 1945–1965, 1966–1982, 1983–1994, 1995–2014, 2015–2023
- **Passive voice:** Voikko `PERSON=4` (Finnish impersonal passive)
- **Section analysis:** Programs with >2000 tokens split by heading; domain classified by heading keywords

### Known limitations

- First voikko analysis chosen for ambiguous forms (*kestävä* = adjective or present participle of *kestää*)
- Compound words may be split incorrectly
- Old Finnish orthography (pre-1940) may confuse the analyzer
- Context-free: *vahvistaa* = "strengthen" or "confirm/ratify" — voikko cannot distinguish
- Pre-1945 programs are short (100–1000 tokens); small-sample effects are real
- Rinne (2019) and Marin (2019) share the same government program; both are included
- r=0.47 correlation between document length and passive %. Length is a confound but not the primary driver.

---

Source code and data: [GitHub](https://github.com/eliask/hallitusohjelmat) | License: ISC
