# Hallitusohjelmat Morphological Analysis

> **[Tulokset suomeksi (Finnish results with figures)](TULOKSET.md)** | **[Full analysis in English](ANALYSIS.md)**

Morphological analysis of all Finnish government programs (hallitusohjelmat) from 1917 to 2023, using [libvoikko](https://voikko.puimula.org/) for Finnish-language morphological parsing.

The corpus contains 77 government programs totaling ~230,000 tokens. The analysis tracks how the *linguistic structure* of Finnish governance language changed over a century.

## Key Findings

**1. The Great Verb Replacement.** Active commitment verbs (*ryhtyä*, *vaatia*, *tahtoa* — "to undertake", "to demand", "to will") were systematically replaced by passive process verbs (*varmistaa*, *arvioida*, *mahdollistaa* — "to ensure", "to evaluate", "to enable"). This is not entropy — it is specific lexical substitution.

**2. Passive voice explosion.** Passive voice (voikko PERSON=4) rose from 5% of verbs (1917-1944) to 35% (1995-2023). The sharpest jump: 11% → 26% between 1945-1965 and 1966-1982.

**3. The Hallitus/Passive crossover.** Sentences starting with "Hallitus [verb]" (the government as named actor) declined from 19% to 4%. Sentences opening with a passive verb ("Selvitetään...", "Edistetään...") rose from 0% to 13%. The crossover occurs around 1995.

![Hallitus/Passive crossover](figures/hallitus_passive_crossover.png)

**4. "Selvitetään mahdollisuudet" as deferral formula.** "Let us investigate the possibilities" — the most common policy formula in modern programs. 108 occurrences in 2015-2023 alone. The study loop is structurally biased toward non-implementation.

**5. Normative adjective death.** *Tärkeä* ("important") fell from 45.8 to 9.2 per 10k tokens. *Välttämätön* ("necessary") fell from 24.5 to 1.8. Replaced by branding adjectives (*kestävä*, *ekologinen*, *digitaalinen*) that do not commit the speaker to priorities.

**6. Three-layer depersonalization stack:**
1. Subject removal (passive voice): *Hallitus kehittää* → *Kehitetään*
2. Action removal (nominalization): *Valvotaan* → *valvonta*
3. Process without product (zombie verbs): *Selvitetään* / *Edistetään*

**7. 50x commitment collapse.** When the government names itself as actor, commitment verbs (*pyrkiä*, *ryhtyä*, *tahtoa*) fell from 54% to 3% of associated verbs, while the rate of self-naming also fell 3x. Combined: ~50x fewer commitment assertions per unit of text.

![Commitment collapse](figures/commitment_collapse.png)

**8. Passive voice varies by policy domain.** Education and environment sections run 40-53% passive; foreign policy and fiscal sections stay below 30%. The heatmap below shows per-government detail.

![Domain heatmap](figures/domain_era_heatmap.png)

## Requirements

- Python >= 3.11
- [libvoikko](https://voikko.puimula.org/) with Finnish dictionary (`voikko-fi`)
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- numpy, matplotlib (installed automatically via `uv sync`)

### Installing libvoikko

```bash
# Debian/Ubuntu
sudo apt install libvoikko-dev voikko-fi

# macOS (Homebrew)
brew install libvoikko
```

## Setup

```bash
git clone https://github.com/eliask/hallitusohjelmat.git
cd hallitusohjelmat-analysis
uv sync
```

## Usage

Run all analyses in dependency order:

```bash
make
```

Or run individual scripts:

```bash
uv run python scripts/01_extract_lemmas.py    # Lemma frequency matrices (foundation)
uv run python scripts/02_indices.py            # Per-government morphological indices
uv run python scripts/03_verb_trends.py        # Era-based verb frequency trends
uv run python scripts/04_sentence_initial.py   # Sentence-initial verb patterns
uv run python scripts/05_bigrams.py            # Collocations and escape patterns
uv run python scripts/06_nominalization.py     # Verb-to-noun ratio analysis
uv run python scripts/07_adj_trends.py         # Adjective era signatures
uv run python scripts/08_mood_analysis.py      # Mood x voice cross-tabulation
uv run python scripts/09_negation_complexity.py # Negation, sentence length, TTR
uv run python scripts/10_verb_domains.py       # Policy domain x verb class profiles
uv run python scripts/11_hallitus_verbs.py     # "Hallitus" as subject verb analysis
uv run python scripts/12_commitment_index.py   # Composite z-scored commitment index
uv run python scripts/13_section_analysis.py   # Section-level domain analysis
```

### Generate figures

```bash
make figures    # runs full pipeline + generates all charts
```

Or manually:

```bash
uv run jupyter nbconvert --to notebook --execute \
    notebooks/figures.ipynb --output figures_executed.ipynb
```

Charts are generated in `figures/` (Finnish, primary) and `figures/en/` (English). Set `LANG = 'en'` in cell 1 of the notebook to generate English versions.

### Dependencies between scripts

```
01_extract_lemmas ──┬──→ 03_verb_trends
                    ├──→ 06_nominalization
                    ├──→ 07_adj_trends
                    └──┐
04_sentence_initial ──┤
08_mood_analysis ─────┴──→ 12_commitment_index

02, 05, 09, 10, 11, 13: standalone (no inter-script dependencies)
```

## Data

`data/` contains 77 text files (`hallitus01.txt` through `hallitus77.txt`) — the full text of every Finnish government program from Svinhufvud I (1917) to Orpo (2023). Source: [valtioneuvosto.fi](https://valtioneuvosto.fi/hallitusohjelmat). Boilerplate (website navigation, PDF metadata) has been removed; see `scripts/clean_data.py`.

`data/metadata.json` maps government numbers to names and years.

**Excluded:** Governments 71 (Kiviniemi 2010) and 73 (Stubb 2014) are mid-term PM swaps with *tiedonanto*, not new government programs. They are excluded from all analyses.

## Results

All output goes to `results/`. Key files:

| File | Description |
|------|-------------|
| `voikko_hallitusohjelmat.json` | Per-government indices (passive ratio, procrastination, builder/hospice, etc.) |
| `voikko_hallitusohjelmat.csv` | Same as above, tabular format |
| `lemmas_verbs.csv` | Full verb lemma x government frequency matrix |
| `lemmas_verbs_passive.csv` | Passive-only verb frequencies |
| `lemmas_nouns.csv` | Top 1000 noun lemmas x government |
| `lemmas_adjs.csv` | Top 500 adjective lemmas x government |
| `lemma_gov_metadata.csv` | Per-government token counts |
| `verb_trends.csv` | Per-era normalized frequencies with rise/fall ratios |
| `sentence_initial_patterns.csv` | Sentence-opening patterns per government |
| `escape_patterns.csv` | Collocation and escape pattern frequencies |
| `nominalization_ratios.csv` | Verb:noun derivation ratios by era |
| `mood_analysis.csv` | Mood x voice cross-tabulation per government |
| `commitment_index.csv` | Composite z-scored commitment index |
| `section_analysis.csv` | Per-section verb profiles by policy domain |

## Methodology

- **Tokenization:** Regex-based word extraction (Finnish word characters including ä, ö, å)
- **Morphological analysis:** libvoikko, first analysis chosen for ambiguous forms
- **Normalization:** All frequencies per 10,000 tokens for cross-era comparability
- **Eras:** 1917-1944, 1945-1965, 1966-1982, 1983-1994, 1995-2014, 2015-2023
- **Passive voice:** Voikko `PERSON=4` (Finnish impersonal passive, e.g. *selvitetään*, *kehitetään*)

### Known limitations

- First voikko analysis chosen for ambiguous forms (*kestävä* = adjective or present participle of *kestää*)
- Compound words may be split incorrectly
- Old Finnish orthography (pre-1940) may confuse the analyzer
- Context-free: *vahvistaa* = "strengthen" or "confirm/ratify" — voikko cannot distinguish
- Pre-1945 programs are short (100-1000 tokens); small-sample effects are real
- Rinne (2019) and Marin (2019) share the same government program (PM swap); both are included

## License

ISC. See [LICENSE](LICENSE).
