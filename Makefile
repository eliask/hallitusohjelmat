# Hallitusohjelmat Morphological Analysis
#
# Dependency order:
#   01_extract_lemmas  (standalone — foundation for 03, 06, 07, 12)
#   02_indices         (standalone)
#   04_sentence_initial (standalone — needed by 12)
#   05_bigrams         (standalone)
#   08_mood_analysis   (standalone — needed by 12)
#   09_negation_complexity (standalone)
#   10_verb_domains    (standalone)
#   11_hallitus_verbs  (standalone)
#   03_verb_trends     (depends on 01)
#   06_nominalization  (depends on 01)
#   07_adj_trends      (depends on 01)
#   12_commitment_index (depends on 01, 04, 08)

PYTHON = uv run python

# Foundation outputs (no dependencies on other scripts)
LEMMAS = results/lemmas_verbs.csv
INDICES = results/voikko_hallitusohjelmat.csv
SENTENCE = results/sentence_initial_patterns.csv
ESCAPE = results/escape_patterns.csv
MOOD = results/mood_analysis.csv

# Derived outputs
VERB_TRENDS = results/verb_trends.csv
NOMINAL = results/nominalization_ratios.csv
COMMITMENT = results/commitment_index.csv
SECTIONS = results/section_analysis.csv

.PHONY: all figures clean

all: $(VERB_TRENDS) $(NOMINAL) $(COMMITMENT) $(SECTIONS) $(INDICES) $(ESCAPE)
	$(PYTHON) scripts/07_adj_trends.py
	$(PYTHON) scripts/09_negation_complexity.py
	$(PYTHON) scripts/10_verb_domains.py
	$(PYTHON) scripts/11_hallitus_verbs.py
	@echo "\nAll analyses complete. Results in results/"

figures: all
	uv run jupyter nbconvert --to notebook --execute \
		--ExecutePreprocessor.timeout=120 \
		notebooks/figures.ipynb --output figures_executed.ipynb
	@echo "Figures saved to figures/"

# --- Foundation stage (no inter-script dependencies) ---

$(LEMMAS): scripts/01_extract_lemmas.py scripts/common.py
	$(PYTHON) scripts/01_extract_lemmas.py

$(INDICES): scripts/02_indices.py scripts/common.py
	$(PYTHON) scripts/02_indices.py

$(SENTENCE): scripts/04_sentence_initial.py scripts/common.py
	$(PYTHON) scripts/04_sentence_initial.py

$(ESCAPE): scripts/05_bigrams.py scripts/common.py
	$(PYTHON) scripts/05_bigrams.py

$(MOOD): scripts/08_mood_analysis.py scripts/common.py
	$(PYTHON) scripts/08_mood_analysis.py

# --- Derived stage (depend on foundation outputs) ---

$(VERB_TRENDS): scripts/03_verb_trends.py scripts/common.py $(LEMMAS)
	$(PYTHON) scripts/03_verb_trends.py

$(NOMINAL): scripts/06_nominalization.py scripts/common.py $(LEMMAS)
	$(PYTHON) scripts/06_nominalization.py

$(COMMITMENT): scripts/12_commitment_index.py scripts/common.py $(LEMMAS) $(SENTENCE) $(MOOD)
	$(PYTHON) scripts/12_commitment_index.py

$(SECTIONS): scripts/13_section_analysis.py scripts/common.py
	$(PYTHON) scripts/13_section_analysis.py

clean:
	rm -rf results/*.csv results/*.json
