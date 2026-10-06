# Multi-Agent Financial Health Audit & Adversarial Debate System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Testing](https://img.shields.io/badge/pytest-24%2F24%20Passing-brightgreen.svg)]()
[![Domain](https://img.shields.io/badge/Domain-Corporate%20Credit%20%26%20Banking%20CAMEL-purple.svg)]()
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red.svg)](https://streamlit.io/)

A multi-agent decision support system designed for corporate financial statement analysis, credit health appraisal, and forensic accounting using adversarial debate and cryptographic provenance.

---

## 📌 Architecture & Theoretical Framework

1. **Target Universe (15 Audited Financial Reports across VN30):**
   - **Non-Financial Giants:** `HPG` (Manufacturing/Cyclical), `NVL` (Real Estate), `VNM` (Consumer Goods), `FPT` (Technology).
   - **Banking Sector:** `MBB` (Commercial Banking).

2. **Specialized Quantitative & Forensic Models:**
   - **Banking Analytics (MBB):** Evaluated under **CAMEL & Basel II Frameworks**:
     - Capital Adequacy Ratio (CAR), Non-Performing Loans (NPL), Loan Loss Reserve (LLR), Net Interest Margin (NIM), Cost-to-Income Ratio (CIR), Current Account Savings Account (CASA).
   - **Corporate Forensic & Distress Models (Non-Financial):**
     - **Altman Z-Score** (Bankruptcy Distress Risk)
     - **Beneish M-Score** (Earnings Manipulation & Forensic Detection)
     - **Piotroski F-Score** (Financial Quality Improvement)
     - **DuPont 5-Step Decomposition** (Tax Burden, Interest Burden, EBIT Margin, Asset Turnover, Financial Leverage)
     - **Sloan Accruals** (Cash Flow Quality vs Accrual Accounting)

3. **Adversarial Multi-Agent Debate Arena:**
   - **Bull Agent vs. Bear Agent:** Orthogonal, counterbalanced argument generation based on verified financial facts.
   - **Arbiter Agent (Graham Decision Model):** Synthesizes arguments against institutional value investing rules, cross-referenced with equity research reports from leading investment banks (SSI Research, Vietcap, VNDIRECT).

4. **Cryptographic Provenance & Hallucination Elimination:**
   - **Factor DAG (Tarjan's Algorithm):** Ensures acyclic dependencies across 420+ extracted variables.
   - **Merkle Ledger:** Uses SHA-256 cryptographic hashing to bind every generated conclusion directly to audited footnote source data.

---

## 📂 Repository Structure

```text
financial-health-multi-agent/
├── data/               # SQLite database (stock_knowledge.db) with verified Fact Sheets
├── src/
│   ├── advisory/       # Investment recommendation, risk hedging, and target pricing
│   ├── agents/         # Bull Agent, Bear Agent, Arbiter Director, LLM Client
│   ├── core/           # Epistemic Gates (G1), Factor DAG, Merkle Ledger
│   ├── crypto/         # SHA-256 Hasher and Merkle Tree Pruner
│   ├── db/             # Database schemas and seed data loader
│   ├── models/         # Financial ratios, distress models, and forensic accounting
│   ├── config.py       # Centralized runtime configuration
│   └── pipeline.py     # End-to-end audit execution orchestrator
├── tests/              # 24 automated unit & integration tests (100% pass)
├── app_streamlit.py    # 4-tab interactive Streamlit dashboard
├── main.py             # CLI runner for single or multi-symbol valuation
├── requirements.txt    # Dependencies
└── README.md
```

---

## ⚡ Quickstart Guide

### 1. Installation
```bash
# Clone the repository
git clone https://github.com/[GITHUB_USERNAME]/financial-health-multi-agent.git
cd financial-health-multi-agent

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Automated Test Suite (24 Tests)
```bash
pytest tests/ -v
# Output: 24 passed in ~0.3s
```

### 3. Launch Streamlit Web Dashboard
```bash
streamlit run app_streamlit.py
```
Access `http://localhost:8501` to explore:
- **Tab 1: Screener & Fact Sheet:** 5 target VN30 tickers (2021–2023).
- **Tab 2: DuPont & Quantitative Models:** ROE breakdown, Altman Z, Beneish M.
- **Tab 3: Arena Bull vs Bear:** Adversarial debate confrontation.
- **Tab 4: Merkle Ledger & Graham Ruling:** Cryptographic immutable ledger.

### 4. CLI Runner
```bash
# Analyze single ticker
python main.py --symbol HPG --year 2023

# Comparative analysis
python main.py --compare HPG NVL VNM --year 2023
```

---

## 👤 Author
- **Trịnh Hà Linh Chi** (Hanoi University of Science and Technology - HUST)
- Email: [Your Email]
- LinkedIn: [Your LinkedIn]
