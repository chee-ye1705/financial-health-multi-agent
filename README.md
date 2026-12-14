# Financial health analysis of Vietnamese banks

**Đồ án 2 · Research in progress · 14 December 2026**

[Phương pháp và kết quả bằng tiếng Việt](research/DO_AN_2.md) · [Aggregate counts](research/agreement.csv) · [Evaluation script](research/reconcile.py)

How often does a difference between a bank filing and a financial data platform change the assessment of a bank? This project traces discrepancies back to source documents and checks whether AI-generated commentary is supported by the inputs.

## Findings from the banking study

The study aligns **103,350 bank–period–variable keys across 30 banks** using financial statements, disclosures and two FireAnt data tiers. The key count includes missing observations. The scorecard uses publicly observable indicators inspired by CAMELS.

- **Data quality.** Of 287 comparable annual assessments, six differed. Missing indicators explained five differences and the choice of filing version explained one. Check coverage before treating a rating change as a change in risk.
- **Reconciliation.** On 12,593 comparable estimates from 2023 onward, the prototype gained 1,081 matches and lost 62 after aligning reporting conventions. That is a net gain of 1,019 matches.
- **AI verification.** A pilot traced 102 numbers from four generated reports on MBB and STB. Manual review resolved eight exceptions. The pilot tested the review process and was too small to rank prompting strategies.

| Comparable estimates | Before normalization | After normalization |
| --- | ---: | ---: |
| Through 2022 | 16,554 / 21,151 (78.3%) | 18,157 / 21,151 (85.8%) |
| From 2023 | 10,292 / 12,593 (81.7%) | 11,311 / 12,593 (89.8%) |
| All periods | 26,846 / 33,744 (79.6%) | 29,468 / 33,744 (87.3%) |

Agreement measures consistency with reference values and labels. Some source checks used the same provider. The percentages cannot establish independent accuracy, predict default or validate an official supervisory rating.

### Recalculate the published rates

From the repository root, run these commands with Python 3.10 or newer. Both use only the standard library.

```sh
python research/reconcile.py
python -m unittest tests.test_reconciliation
```

The [CSV](research/agreement.csv) groups observations by year, reference type and paired before/after match flags. The script recalculates rates from counts and accepts a private row-level evaluation export via `--input`. The original filings, provider exports, extraction pipeline, grading keys and model logs are outside this release. The [research note](research/DO_AN_2.md) documents the denominators and limitations.

## Run the earlier five-company prototype

The original app is a separate demonstration of statement analysis and multi-agent reasoning. Its SQLite database contains **HPG, MWG, NVL, VCB and VNM** for 2021–2023. It does not contain the 30-bank study.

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
