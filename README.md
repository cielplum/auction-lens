# Auction Lens

Analyzes whether the language in art auction catalogue descriptions correlates with sale outcomes. Uses NLP to extract keywords and entities from 250 synthetic auction lot entries, then checks if certain terms predict higher prices.

## Setup

```
pip install -r requirements.txt
bash setup_spacy.sh
```

## Usage

```
python run.py
```

Runs the full pipeline (data generation, NLP analysis, charts, report) and writes the output to `output/index.html`.

## Dependencies

- pandas
- spaCy (en_core_web_sm)
- matplotlib / seaborn
- jinja2
