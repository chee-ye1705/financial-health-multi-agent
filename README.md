# Financial health assessment of Vietnamese banks

**Đồ án II (Project II), HUST · Work in progress · Updated 29 December 2026**

[Phương pháp và kết quả bằng tiếng Việt](research/DO_AN_2.md) · [Aggregate counts, 13 December](research/agreement.csv) · [Evaluation script](research/reconcile.py)

Financial data platforms turn bank filings into ratios and short verdicts, and readers rarely see which line items and rules produced them. This project rebuilds those verdicts from free data on FireAnt, a Vietnamese financial data platform, and traces each one back to its source fields. It then asks when a reader can rely on the result.

## What the study covers

- **Sample:** 30 tickers in FireAnt's banking group, with 300 ticker-years and 1,290 ticker-quarters up to Q3 2026. The group includes a few finance companies.
- **Data matrix:** 65 variables per ticker and period, or 103,350 cells. Each cell has one of five states, so a missing value is never silently treated as zero.
- **Assessment:** 13 ratios grouped into five CAMELS components (capital, asset quality, management, earnings, liquidity), then one overall rating. Sensitivity to market risk is not covered.

## Results

| Check | Result |
| --- | ---: |
| Formulas for 12 ratios, tested on periods from 2023 | 6,357 / 6,360 values (99.95%) |
| Component labels recomputed from line items vs the paid tier, annual | 1,447 / 1,451 |
| Overall ratings recomputed from line items vs the paid tier, annual | 290 / 291 |
| Figures extracted from PDF filings vs FireAnt, source line items | 29,878 / 35,440 (84.31%) |
| Figures extracted from PDF filings vs FireAnt, all 50 numeric variables | 50,371 / 65,790 (76.56%) |
| Decision trees trained up to 2022, tested from 2023, component labels | 405 / 435 (93.10%) |
| Majority-class baseline on the same test labels | 214 / 435 (49.20%) |

The four component labels that differ each have a known cause: three lack opening balances for 2016, and one follows from a sign convention for operating expenses.

### How to read these numbers

- FireAnt supplies both the inputs and the reference labels. Agreement shows that the platform's rules were reproduced. It does not validate a bank's actual condition or predict default.
- Ratio formulas were identified by comparing candidate formulas with the data, using regression as a check. Classification thresholds were transcribed from the platform's web interface and were not learned, so the rule engine has an advantage over the decision trees.
- Some PDF figures were selected with the help of FireAnt values. The match rates therefore do not measure independent extraction accuracy.
- Periods from 2023 had appeared in earlier versions of the project, so that test is a repeated check.

## Multi-agent debate

An advocate, a challenger and an arbiter review the same case file for a ticker and period. They argue about the evidence and the limits of a rating, and they cannot change the figures or labels computed by the rules. Key line items in six case files have been checked against the original filings. Independent scoring is still pending, so there is no conclusion yet on whether debate works better than a single agent.

## Earlier reconciliation snapshot, 13 December 2026

This snapshot measured how aligning reporting conventions changed the match between estimated values and their reference. It uses a different set of cells from the table above.

| Comparable estimates | Before normalization | After normalization |
| --- | ---: | ---: |
| Through 2022 | 16,554 / 21,151 (78.3%) | 18,157 / 21,151 (85.8%) |
| From 2023 | 10,292 / 12,593 (81.7%) | 11,311 / 12,593 (89.8%) |
| All periods | 26,846 / 33,744 (79.6%) | 29,468 / 33,744 (87.3%) |

To recalculate these rates, run the commands below from the repository root with Python 3.10 or newer. Both use only the standard library.

```sh
python research/reconcile.py
python -m unittest tests.test_reconciliation
```

The [CSV](research/agreement.csv) groups observations by year, reference type and paired before/after match flags. The original filings, FireAnt exports, extraction pipeline, rule engine and grading keys for the 30-ticker study are outside this release.

## Run the earlier five-company prototype

The original app is a separate demonstration of statement analysis and multi-agent reasoning. Its SQLite database contains **HPG, MWG, NVL, VCB and VNM** for 2021–2023. It does not contain the 30-ticker study.

```sh
git clone https://github.com/chee-ye1705/financial-health-multi-agent.git
cd financial-health-multi-agent
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py --symbol VCB --year 2023
python main.py --all --compare
python -m unittest discover -s tests
python -m streamlit run app_streamlit.py
```

| Component | What to inspect |
| --- | --- |
| [Pipeline](src/pipeline.py) and [models](src/models) | Accounting checks, financial ratios, DuPont decomposition and distress indicators |
| [Agents](src/agents) | Positive and negative arguments, synthesis and deterministic fallback when no Gemini credentials are set |
| [Core](src/core) and [hashing](src/crypto) | Dependency checks and hashes to detect changes in recorded inputs |
| [Streamlit app](app_streamlit.py) | Company metrics, model outputs, debate and the audit trail |

For an offline demonstration, leave `GEMINI_API_KEY` and `GOOGLE_API_KEY` unset. Hashes help detect changes to records. The correctness of an interpretation still requires checking the financial evidence. This academic prototype is for research and demonstration only.

## Author

**Linh Chi** · Hanoi University of Science and Technology (HUST) · [thlchi071005@gmail.com](mailto:thlchi071005@gmail.com)
