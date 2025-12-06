# Replication Instructions

## How to Reproduce This Analysis

**Author:** Eusila 
**Date:** December 2025

---

## Quick Start

```bash
# 1. Install packages
pip install pandas numpy matplotlib statsmodels

# 2. Run analysis (in order)
cd Code/
python 01_data_cleaning.py
python 02_balance_checks.py
python 03_main_analysis.py
```

**Output:** Tables and figures will appear in `Report/` folder

---

## Files

- **Code:** `01_data_cleaning.py`, `02_balance_checks.py`, `03_main_analysis.py`
- **Data:** `Raw_data/` (original), `Cleaned_data/` (processed)
- **Results:** `Report/Tables/` and `Report/Figures/`

---

## Key Data Decisions

1. **Year of birth 9999 → replaced with median (1990)** - 669 students affected
2. **Missing codes -99 → converted to NaN** - not imputed
3. **Age 18-25 for grade 6** - reflects late enrollment/repetition in this context

See `data_cleaning_log.txt` for full details.

---

## AI Tool Usage

**Tool Used:** Claude AI (Anthropic)

**How I Used It:**
1. Understanding RCT methodology and balance checks
2. Writing Python code for data cleaning and regression analysis
3. Structuring the policy brief
4. Debugging code errors
5. Interpreting statistical results

---

## Main Results

- **Dropout reduction at 3 years:** -2.9pp (p<0.001)
- **Dropout reduction at 5 years:** -5.3pp (p<0.001)
- **Gender difference:** Girls -6.8pp vs Boys -3.8pp at 5 years

All baseline characteristics balanced (p>0.05)

