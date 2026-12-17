# Pharma Sales Analytics

Analysis of 24 months of pharma distributor sales (8 drugs, 4 regions, Jan 2024 to Dec 2025). The project has four parts: data checks and KPIs, an Oct–Dec 2025 forecast per drug, an `ask()` tool that answers plain-English questions only from the data (and refuses when it can't), and a one-page client summary.

## Files
| File | What it is |
|---|---|
| `make_data.py` | The client's script that creates `pharma_sales.csv` (768 rows) |
| `pharma.ipynb` | Part A (data checks, KPIs) and Part B (forecast). Run top to bottom |
| `ask.py` | Part C: `ask(question) -> {answer, evidence, answerable}` |
| `ask_outputs.txt` | Full output of `ask()` for the 8 required questions |
| `client_summary.md` | Part D: one-page summary for managers |
| `requirements.txt` | Python packages |
| `ask_advanced.py` | Optional: a more flexible version of `ask.py` that also reads years, regions and drugs from the text |

## How to run
```
pip install -r requirements.txt
python make_data.py          # creates pharma_sales.csv (prints "768 rows written")
jupyter nbconvert --to notebook --execute pharma.ipynb
python ask.py                # prints answers to all 8 questions
```
Use `ask()` in your own code:
```python
from ask import ask
ask("Which region had the highest revenue in Q3 2025?")
```

## Part A: data check and KPIs
- Data is clean: no missing values, no duplicates, complete grid, and revenue always equals units x price.
- Prices never change in 24 months, so all revenue growth comes from volume.
- 7 KPIs with formula, reason, frequency and 2025 value: revenue (Rs 35.9M), YoY growth (11.5%), net revenue after returns, return rate (1.78%), stock cover (about 1.17 months), therapy-class share, regional share.
- A KPI the data cannot give: gross margin, which needs unit cost per drug.

## Part B: forecast (Oct–Dec 2025, units per drug)
- Train on Jan 2024 to Sep 2025. Test on Oct–Dec 2025, which the model never sees.
- **Baseline:** same month last year. MAPE 11.3%.
- **Model:** same month last year x each drug's growth so far (Jan–Sep 2025 vs Jan–Sep 2024). MAPE 5.4%.
- Patterns: every drug grows about 1% a month; only the two antibiotics are seasonal (peak Dec–Feb, low Jun–Jul).
- Limits: only 3 test months, so the error is noisy. Metformin is the hardest drug to forecast.

## Part C: how `ask()` works (rule-based, no API key)
1. **Refuse first:** if the question needs something not in the data (patients, profit, competitors) or a year outside 2024–2025, it returns `answerable: false` and says what is missing.
2. **Match keywords:** words like "grow", "return rate", "share", "stock cover" pick a short pandas calculation.
3. **Return** a plain sentence plus the formula and numbers used as `evidence`.

All numbers come from pandas running on the CSV.

**Adding an LLM:** send the question and the column names (not the data) to the model, ask it for a pandas or SQL query, run that query, and keep the same refusal check in front. The answer and evidence would still come from the executed code. The API key would be read from an environment variable, for example `os.environ["ANTHROPIC_API_KEY"]`, never written in the code.

**Known limit:** it only handles the question types it was built for. Other wordings return "I don't know how to answer that."

### Outputs for the 8 questions
Full JSON with evidence is in `ask_outputs.txt`.

| # | Question | Answer |
|---|---|---|
| 1 | Region with highest revenue in Q3 2025 | North, Rs 2,403,447 |
| 2 | Top 3 drugs by units in 2025 | Amlodipine 5 (1,121,199), Ibuprofen 400 (1,009,444), Amoxicillin 500 (824,653) |
| 3 | Revenue growth 2025 vs 2024 | 11.5% (Rs 32,191,462 to Rs 35,900,336) |
| 4 | Highest return rate by therapy class, 2025 | Cardiac, 1.81% |
| 5 | 2025 revenue share by therapy class | Antibiotic 47.3%, Cardiac 23.8%, Analgesic 14.9%, Antidiabetic 14.0% |
| 6 | Lowest stock cover, Dec 2025 | Ibuprofen 400, 0.94 months of sales |
| 7 | Patients prescribed Metformin in 2025 | Not answerable: no patient or prescription data |
| 8 | Paracetamol revenue, West, 2023 | Not answerable: data covers only 2024–2025 |

## Part D: client summary
See `client_summary.md`: three key findings and one recommendation (top up antibiotic stock before the January peak).

## Notes
- No API keys are used or stored in the code.
- The data script was not edited, as the case study requires.
