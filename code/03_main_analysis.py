"""
03_main_analysis.py - ESSENTIAL ONLY
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
import os

CLEANED_DATA_PATH = '../Cleaned_data/'
REPORT_PATH = '../Report/'
os.makedirs(os.path.join(REPORT_PATH, 'Tables'), exist_ok=True)
os.makedirs(os.path.join(REPORT_PATH, 'Figures'), exist_ok=True)

df = pd.read_csv(os.path.join(CLEANED_DATA_PATH, 'analysis_ready.csv'))

# ============================================================================
# MAIN RESULTS: DROPOUT
# ============================================================================
print("\nDROPOUT RESULTS:")

results = []
for year in [3, 5]:
    data = df[df['year'] == year].dropna(subset=['dropout', 'treatment', 'age', 'female']).copy()
    
    # With controls - robust SE instead of cluster
    model = smf.ols('dropout ~ treatment + age + female', data=data).fit(cov_type='HC1')
    
    coef = model.params['treatment']
    se = model.bse['treatment']
    pval = model.pvalues['treatment']
    
    print(f"Year {year}: {coef:.4f} (SE={se:.4f}, p={pval:.3f})")
    
    results.append({
        'Year': year,
        'Treatment Effect': f"{coef:.4f}",
        'SE': f"({se:.4f})",
        'P-value': f"{pval:.3f}",
        'N': int(model.nobs)
    })

results_df = pd.DataFrame(results)
results_df.to_csv(os.path.join(REPORT_PATH, 'Tables', 'main_results.csv'), index=False)
print("\n✓ Saved: main_results.csv")

# ============================================================================
# GENDER HETEROGENEITY
# ============================================================================
print("\nGENDER HETEROGENEITY:")

gender_results = []
for year in [3, 5]:
    data = df[df['year'] == year].dropna(subset=['dropout', 'treatment', 'female', 'age']).copy()
    
    # Interaction model - robust SE
    model = smf.ols('dropout ~ treatment * female + age', data=data).fit(cov_type='HC1')
    
    # Effect for boys (female=0)
    boys_effect = model.params['treatment']
    # Effect for girls (female=1)
    girls_effect = boys_effect + model.params.get('treatment:female', 0)
    
    print(f"Year {year}: Boys={boys_effect:.4f}, Girls={girls_effect:.4f}")
    
    gender_results.append({
        'Year': year,
        'Boys Effect': f"{boys_effect:.4f}",
        'Girls Effect': f"{girls_effect:.4f}",
        'Difference': f"{model.params.get('treatment:female', 0):.4f}"
    })

gender_df = pd.DataFrame(gender_results)
gender_df.to_csv(os.path.join(REPORT_PATH, 'Tables', 'gender_results.csv'), index=False)
print("✓ Saved: gender_results.csv")

# ============================================================================
# FIGURE
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 6))

summary = df.groupby(['year', 'treatment'])['dropout'].agg(['mean', 'sem']).reset_index()

x = np.array([0, 1])
width = 0.35

for i, treat in enumerate([0, 1]):
    data = summary[summary['treatment'] == treat]
    means = data['mean'].values
    sems = data['sem'].values
    label = 'Control' if treat == 0 else 'Treatment'
    ax.bar(x + i*width, means, width, label=label, yerr=sems, capsize=5)

ax.set_ylabel('Dropout Rate')
ax.set_xlabel('Years After Baseline')
ax.set_title('Treatment Effect on School Dropout')
ax.set_xticks(x + width / 2)
ax.set_xticklabels(['3 Years', '5 Years'])
ax.legend()

plt.tight_layout()
plt.savefig(os.path.join(REPORT_PATH, 'Figures', 'dropout_results.png'), dpi=300, bbox_inches='tight')
print("✓ Saved: dropout_results.png")

print("\n" + "="*80)
print("DONE! Use these files in your report:")
print("  • Tables/main_results.csv")
print("  • Tables/gender_results.csv")  
print("  • Figures/dropout_results.png")