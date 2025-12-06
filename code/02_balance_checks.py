"""
02_balance_checks.py 
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# Paths
CLEANED_DATA_PATH = '../Cleaned_data/'
REPORT_PATH = '../Report/'
os.makedirs(os.path.join(REPORT_PATH, 'Tables'), exist_ok=True)
os.makedirs(os.path.join(REPORT_PATH, 'Figures'), exist_ok=True)

# Load
df = pd.read_csv(os.path.join(CLEANED_DATA_PATH, 'analysis_ready.csv'))
print(f"Loaded {df['student_id'].nunique()} students, {df['school_id'].nunique()} schools")

# School-level balance
school_data = df.groupby('school_id').first().reset_index()
school_vars = [v for v in ['n_teachers', 'female_head_teacher', 'n_students_fem', 'n_students_male', 'rural'] if v in school_data.columns]

balance = []
for var in school_vars:
    c = school_data[school_data['treatment']==0][var].dropna()
    t = school_data[school_data['treatment']==1][var].dropna()
    diff = t.mean() - c.mean()
    
    # Simple t-test
    se = np.sqrt(t.var()/len(t) + c.var()/len(c))
    t_stat = diff / se
    p_val = 2 * (1 - 0.5 * (1 + np.sign(t_stat) * (1 - np.exp(-0.717 * t_stat - 0.416 * t_stat**2))))
    
    balance.append({
        'Variable': var,
        'Control': f"{c.mean():.2f}",
        'Treatment': f"{t.mean():.2f}",
        'Difference': f"{diff:.3f}",
        'P-value': f"{p_val:.3f}"
    })

school_bal = pd.DataFrame(balance)
print("\nSCHOOL BALANCE:")
print(school_bal)
school_bal.to_csv(os.path.join(REPORT_PATH, 'Tables', 'balance_schools.csv'), index=False)

# Student balance
student_data = df.groupby('student_id').first().reset_index()
balance = []
for var in ['age', 'female']:
    c = student_data[student_data['treatment']==0][var].dropna()
    t = student_data[student_data['treatment']==1][var].dropna()
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var()/len(t) + c.var()/len(c))
    t_stat = diff / se
    p_val = 2 * (1 - 0.5 * (1 + np.sign(t_stat) * (1 - np.exp(-0.717 * t_stat - 0.416 * t_stat**2))))
    
    balance.append({
        'Variable': var,
        'Control': f"{c.mean():.2f}",
        'Treatment': f"{t.mean():.2f}",
        'Difference': f"{diff:.3f}",
        'P-value': f"{p_val:.3f}"
    })

student_bal = pd.DataFrame(balance)
print("\nSTUDENT BALANCE:")
print(student_bal)
student_bal.to_csv(os.path.join(REPORT_PATH, 'Tables', 'balance_students.csv'), index=False)

print("\n✓ DONE - Use balance_schools.csv and balance_students.csv in report")