import pandas as pd
import numpy as np
import os
from datetime import datetime
# Directory containing raw data files
RAW_DATA_PATH = '../Raw_data/'

# Directory to save cleaned data
CLEANED_DATA_PATH = '../Cleaned_data/'

# Whenever the script runs, create the cleaned data directory if it doesn't exist
os.makedirs(CLEANED_DATA_PATH, exist_ok=True)

# Initialize cleaning log file
Log_FILE = 'data_cleaning_log.txt'

"""
TODO
1. Create a log message function
2. Start new log 
3. Load raw data
4. inspect data for missing values, duplicates, inconsistencies
5. Clean schools data
6. Clean students baseline data
7.clean students follow up data
8. Merge datasets
9.Create analysis variables
10. Final validation 
11. save final analysis ready data
12. Generate data summary

"""

def log_message(message):
    # write message to log file and print to console
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {message} \n"
    print(message)
    with open(Log_FILE, 'a') as f:
        f.write(log_entry)
        
        
# Start new log
with open(Log_FILE, 'w') as f:
    f.write("-"*80 + "\n")
    f.write("DATA CLEANING LOG\n")
    f.write("-"*80 + "\n\n")

log_message("Data cleaning process started.")


# load raw data 

log_message("\n" + "-"*80)
log_message("STEP 1: LOADING RAW DATA")
log_message("-"*80)


try:
    schools = pd.read_csv(os.path.join(RAW_DATA_PATH, 'schools.csv'))
    log_message(f"Loaded schools.csv: {schools.shape[0]} rows, {schools.shape[1]} columns")
    
    visits = pd.read_csv(os.path.join(RAW_DATA_PATH, 'school_visits_log.csv'))
    log_message(f"Loaded school_visits_log.csv: {visits.shape[0]} rows, {visits.shape[1]} columns")
    
    baseline = pd.read_csv(os.path.join(RAW_DATA_PATH, 'student_baseline.csv'))
    log_message(f"Loaded student_baseline.csv: {baseline.shape[0]} rows, {baseline.shape[1]} columns")
    
    followups = pd.read_csv(os.path.join(RAW_DATA_PATH, 'student_follow_ups.csv'))
    log_message(f"Loaded student_follow_ups.csv: {followups.shape[0]} rows, {followups.shape[1]} columns")
    
except FileNotFoundError as e:
    log_message(f"ERROR: Could not find file - {e}")
    raise
                                        
log_message("Raw data loading completed successfully.")

# INITIAL DATA INSPECTION
log_message("\n" + "-"*80)
log_message("STEP 2: INITIAL DATA INSPECTION")
log_message("-"*80)
                    
def inspect_dataframe(df, name):
    log_message(f"\n--- {name} ---")
    log_message(f"Shape: {df.shape}")
    log_message(f"Columns: {list(df.columns)}")
    log_message(f"\nData types:")
    for col in df.columns:
        log_message(f"  {col}: {df[col].dtype}")
    log_message(f"\nMissing values:")
    missing = df.isnull().sum()
    if missing.sum() > 0:
        for col in missing[missing > 0].index:
            pct = 100 * missing[col] / len(df)
            log_message(f"  {col}: {missing[col]} ({pct:.1f}%)")
    else:
        log_message("  No missing values")
        
inspect_dataframe(schools, "SCHOOLS")
inspect_dataframe(baseline, "STUDENT BASELINE")
inspect_dataframe(followups, "STUDENT FOLLOW-UPS")
inspect_dataframe(visits, "SCHOOL VISITS LOG")

#1. Clean Schools Data
log_message("\n" + "-"*80)
log_message("STEP 3: CLEANING SCHOOLS DATA")
log_message("-"*80)

schools_clean = schools.copy()

# start by checking for duplicates
duplicates = schools_clean.duplicated(subset=['school_id']).sum()
if duplicates > 0:
    log_message(f"Found {duplicates} duplicate school_id entries. Removing duplicates.")
    schools_clean = schools_clean.drop_duplicates(subset=['school_id'], keep='first')
    
else:
    log_message("No duplicate school_id entries found.")
    
    
# VERIFY TREATMENT VARIABLE

# Count treatment and control schools
log_message(f"\n Treatment variable distribution:")
treatment_dist = schools_clean['treatment'].value_counts().sort_index()
# log the distribution
log_message(f"  Control (0): {treatment_dist.get(0, 0)} schools")
log_message(f"  Treatment (1): {treatment_dist.get(1, 0)} schools")

# ensure treatment variable is of integer type
schools_clean['treatment'] = schools_clean['treatment'].astype(int)


# VERIFY LOCATION VARIABLE

log_message(f"\n Location variable distribution:")
location_dist = schools_clean['location'].value_counts().sort_index()
# log the distribution
log_message(f"  Urban (1): {location_dist.get(1, 0)} schools")
log_message(f"  Rural (2): {location_dist.get(2, 0)} schools")

# HANDLE MISSING VALUES IN SCHOOLS DATA (-99 Value codes)
missing_code_vars = ['av_teacher_age', 'av_student_score', 'n_latrines']
log_message(f"\n Handling -99 missing codes in: {missing_code_vars}")

for var in missing_code_vars:
    if var in schools_clean.columns:
        missing_count = (schools_clean[var] == -99).sum()
        if missing_count > 0:
            log_message(f"  Found {missing_count} entries in {var} coded as -99. Replacing with NaN.")
            schools_clean.loc[schools_clean[var] == -99, var] = np.nan
        # else:
        #     log_message(f"  No -99 entries found in {var}.")

# Now that missing values have been handled, need to check whether there exist any other negative or impossible values in numeric columns

numeric_cols = ['n_teachers', 'n_teachers_fem', 'n_students_fem', 'n_students_male', 
                'n_schools_2km', 'av_teacher_age', 'av_student_score', 'n_latrines']

log_message(f"\n Validating numeric columns for negative or impossible values:")

for col in numeric_cols:
    if col not in schools_clean.columns:
        continue
    
    negative_count = (schools_clean[col] < 0).sum()
    if negative_count > 0:
        log_message(f"  {col}: {negative_count} negative values (excluding -99 codes)")
    
    # Log summary statistics
    log_message(f"  {col}: mean={schools_clean[col].mean():.2f}, "
                f"min={schools_clean[col].min():.2f}, "
                f"max={schools_clean[col].max():.2f}, "
                f"missing={schools_clean[col].isnull().sum()} \n\n")

# Create total students variable
schools_clean['total_n_students'] = schools_clean['n_students_fem'] + schools_clean['n_students_male']
log_message("Created n_students variable as sum of n_students_fem and n_students_male.")

# create proportion female students variable
schools_clean['prop_students_fem'] = schools_clean['n_students_fem'] / schools_clean['total_n_students']
log_message("Created prop_students_fem variable as proportion of female students.") 
# mean of prop_students_fem
log_message(f"  Mean proportion female: {schools_clean['prop_students_fem'].mean():.3f}")


# create proportion femaile_teachers variable
schools_clean['prop_teachers_fem'] = schools_clean['n_teachers_fem'] / schools_clean['n_teachers']
log_message("Created prop_teachers_fem variable as proportion of female teachers.")
# mean of prop_teachers_fem
log_message(f"  Mean proportion female teachers: {schools_clean['prop_teachers_fem'].mean():.3f}")

# Handle any remaining missing values in school characteristics
missing_cols = schools_clean.columns[schools_clean.isnull().any()].tolist()

if missing_cols:
    log_message(f"\n Handling remaining missing values in columns: {missing_cols}")
    for col in missing_cols:
       if col in numeric_cols or col in ['n_students_total', 'prop_students_fem', 'prop_teachers_fem']:
            median_val = schools_clean[col].median()
            n_missing = schools_clean[col].isnull().sum()
            schools_clean[col] = schools_clean[col].fillna(median_val)
            log_message(f"  {col}: Imputed {n_missing} missing values with median ({median_val:.2f})")

# Save cleaned schools data
schools_output = os.path.join(CLEANED_DATA_PATH, 'schools_cleaned.csv')
schools_clean.to_csv(schools_output, index=False)
log_message(f"Saved cleaned schools data: {schools_output}")
log_message(f"Final shape: {schools_clean.shape}")

# 4. CLEAN STUDENT BASELINE DATA
log_message("\n" + "-"*80)
log_message("STEP 4: CLEANING STUDENT BASELINE DATA")
log_message("-"*80)

baseline_clean = baseline.copy()

# Display column names to verify structure
log_message(f" Student baseline columns: {list(baseline_clean.columns)}")

# check for duplicate student_id entries
duplicates = baseline_clean.duplicated(subset=['student_id']).sum()
if duplicates > 0:
    log_message(f"Found {duplicates} duplicate student_id entries. Removing duplicates.")
    baseline_clean = baseline_clean.drop_duplicates(subset=['student_id'], keep='first')
else:
    log_message("No duplicate student_id entries found.")
    
# Students usually inherit treatment from their school
# check whether treatment variable exists in baseline data
# if not merge from schools data (will need to do this later after merging with schools data)

# Check if we need to merge with schools to get treatment assignment
if 'treatment' not in baseline_clean.columns and 'school_id' in baseline_clean.columns:
    log_message("Treatment not in baseline - will be added during merge with schools")


# handle sex variable that is convert to binary 'female' (1=Male, 2=Female in raw data)
if 'sex' in baseline_clean.columns:
    log_message(f"\n Converting 'sex' to binary 'female' variable")
    sex_dist = baseline_clean['sex'].value_counts().sort_index()
    log_message(f" Original sex distribution: {sex_dist.to_dict()}")
    log_message(f"    (1=Male, 2=Female)")
    
    # Now convert: Male (1) -> 0, Female (2) -> 1
    baseline_clean['female'] = (baseline_clean['sex'] == 2).astype(int)
    
    female_dist = baseline_clean['female'].value_counts().sort_index()
    log_message(f"  Converted to 'female': Male (0): {female_dist.get(0, 0)}, Female (1): {female_dist.get(1, 0)}")
    
    # verify no unexpected values
    unexpected = baseline_clean[~baseline_clean['sex'].isin([1, 2])]['sex'].unique()
    
    if len(unexpected) > 0:
        log_message(f"WARNING: Found unexpected sex values: {unexpected}")
# in the case where the column is already named female, just ensure it's binary 0/1
elif 'female' in baseline_clean.columns:
    baseline_clean['female'] = baseline_clean['female'].astype(int)
    female_dist = baseline_clean['female'].value_counts().sort_index()
    log_message(f"  Gender distribution: Male (0): {female_dist.get(0, 0)}, Female (1): {female_dist.get(1, 0)}")
else:
    log_message(f" WARNING: No gender/sex variable found in baseline data!")

# quick check that sum of males and females equal total students that is unique students id
# (highly inefficient but just for logging purposes and sanity check). we could have had a global variable to keep count of total unique students and we can reuse 
# it but for now this is fine
total_students = baseline_clean['student_id'].nunique()
print(f" Total unique students in baseline: {total_students}")
n_females = baseline_clean['female'].sum()
n_males = total_students - n_females
print(f"  Females: {n_females}, Males: {n_males}, Sum: {n_females + n_males}")

# In the case that say we have less males + females than total students, log a warning should be given alerting
# that there may be some students with unassigned gender
if (n_females + n_males) != total_students:
    log_message(f" WARNING: Gender counts do not sum to total unique students!")



# Handle year of birth and calculate age
if 'yob' in baseline_clean.columns:
    log_message(f"\n✓ Year of birth (yob) found - calculating age at baseline")
    baseline_year = 2010  # Program started in 2010
    
    # Store original yob for reference
    baseline_clean['yob_original'] = baseline_clean['yob'].copy()
    
    # check initial distribution
    log_message(f"\n  Original YOB distribution:")
    yob_counts = baseline_clean['yob'].value_counts().sort_index()
    log_message(f"    {yob_counts.to_dict()}")
    log_message(f"    Range: {baseline_clean['yob'].min()} to {baseline_clean['yob'].max()}")
    

    # Fix "impossible" years like 9999
    
    log_message(f"\n  Detecting and correcting impossible YOB values")
    
    # first, define reasonable range for human birth years
    # for a study in 2010, reasonable range might be 1900-2010
    MIN_REASONABLE_YOB = 1900
    MAX_REASONABLE_YOB = 2010
    
    # find impossible values
    impossible_mask = ((baseline_clean['yob'] < MIN_REASONABLE_YOB) | 
                       (baseline_clean['yob'] > MAX_REASONABLE_YOB))
    n_impossible = impossible_mask.sum()
    
    if n_impossible > 0:
        log_message(f"    Found {n_impossible} impossible YOB values (outside {MIN_REASONABLE_YOB}-{MAX_REASONABLE_YOB})")
        impossible_values = baseline_clean.loc[impossible_mask, 'yob'].value_counts().sort_index()
        log_message(f"    Impossible values: {impossible_values.to_dict()}")
        
        # calculate median/mode of valid years for imputation
        valid_yob = baseline_clean.loc[~impossible_mask, 'yob']
        median_yob = valid_yob.median()
        mode_yob = valid_yob.mode()[0]  
        mode_count = (valid_yob == mode_yob).sum()
        
        log_message(f"\n    Valid YOB statistics (for imputation):")
        log_message(f"      Median: {int(median_yob)}")
        log_message(f"      Mode: {int(mode_yob)} (n={mode_count}, {100*mode_count/len(valid_yob):.1f}%)")
        log_message(f"      Range: {int(valid_yob.min())} to {int(valid_yob.max())}")
        
        log_message(f"\n    Correction strategy:")
        log_message(f"      CONSERVATIVE APPROACH: Replace impossible values with MEDIAN")
        log_message(f"      Rationale: Since We don't know true values, use central tendency")
        
        # Replace impossible values with median
        baseline_clean.loc[impossible_mask, 'yob'] = median_yob
        
        log_message(f"\n    Replaced {n_impossible} impossible values with median ({int(median_yob)})")
        log_message(f"      These {n_impossible} students will have age {int(baseline_year - median_yob)} at baseline")
    else:
        log_message(f"    No impossible YOB values found - all within reasonable range")
    
    # show distribution after fixing impossible values
    log_message(f"\n  YOB distribution after fixing impossible values:")
    yob_counts_fixed = baseline_clean['yob'].value_counts().sort_index()
    log_message(f"    {yob_counts_fixed.to_dict()}")
    log_message(f"    Range: {baseline_clean['yob'].min()} to {baseline_clean['yob'].max()}")
    
    # Calculate age with corrected yob
    baseline_clean['age'] = baseline_year - baseline_clean['yob']
    
    log_message(f"\n  Minimal correction (impossible values only)")
    log_message(f"    Mean age: {baseline_clean['age'].mean():.2f}")
    log_message(f"    Median age: {baseline_clean['age'].median():.2f}")
    log_message(f"    Std: {baseline_clean['age'].std():.2f}")
    log_message(f"    Range: {baseline_clean['age'].min():.0f} - {baseline_clean['age'].max():.0f}")
    
    # Report age distribution
    age_dist = baseline_clean['age'].value_counts().sort_index()
    log_message(f"\n  Age distribution:")
    for age, count in age_dist.items():
        pct = 100 * count / len(baseline_clean)
        log_message(f"    Age {int(age)}: {count} students ({pct:.1f}%)")
    
    # Handle any missing ages
    if baseline_clean['age'].isnull().sum() > 0:
        n_missing = baseline_clean['age'].isnull().sum()
        log_message(f"\n    Found {n_missing} missing ages (after corrections)")
        log_message(f"      Imputing with overall mean")
        overall_mean = baseline_clean['age'].mean()
        baseline_clean['age'] = baseline_clean['age'].fillna(overall_mean)
        log_message(f"    → Imputed with mean age: {overall_mean:.2f}")
        
# Save cleaned baseline data
baseline_output = os.path.join(CLEANED_DATA_PATH, 'student_baseline_cleaned.csv')
baseline_clean.to_csv(baseline_output, index=False)
log_message(f"\n Saved cleaned baseline data: {baseline_output}")
log_message(f"  Final shape: {baseline_clean.shape}")



# 5. CLEAN STUDENT FOLLOW-UP DATA

followups_clean = followups.copy()

log_message(f" Follow-up structure:")
log_message(f"  Total observations: {len(followups_clean)}")
log_message(f"  Unique students: {followups_clean['student_id'].nunique()}")
log_message(f"  Observations per student: {followups_clean.groupby('student_id').size().value_counts().to_dict()}")
log_message(f"  Years measured: {sorted(followups_clean['year'].unique())}")

# Handle -99 "Don't know" codes in outcome variables
outcome_vars = ['died', 'married', 'children', 'pregnant']
log_message(f"\n Handling -99 'Don't know' codes in outcomes:")

for var in outcome_vars:
    n_dk = (followups_clean[var] == -99).sum()
    if n_dk > 0:
        log_message(f"  {var}: Found {n_dk} values = -99 (Don't know)")
        followups_clean.loc[followups_clean[var] == -99, var] = np.nan
        log_message(f"    → Converted to NaN (represents missing/don't know)")

# report missingness by year
log_message(f"\n Outcome availability by year:")
for year in sorted(followups_clean['year'].unique()):
    year_data = followups_clean[followups_clean['year'] == year]
    log_message(f"\n  Year {int(year)} (n={len(year_data)}):")
    for var in outcome_vars + ['dropout']:
        n_valid = year_data[var].notna().sum()
        pct_valid = 100 * n_valid / len(year_data)
        log_message(f"    {var}: {n_valid} valid ({pct_valid:.1f}%)")

# create enrolled variable (inverse of dropout)
followups_clean['enrolled'] = 1 - followups_clean['dropout']
log_message(f"\n created 'enrolled' = 1 - dropout (primary outcome)")

# Report outcome rates
log_message(f"\n Outcome rates by year (among non-missing):")
for year in sorted(followups_clean['year'].unique()):
    year_data = followups_clean[followups_clean['year'] == year]
    log_message(f"\n  Year {int(year)}:")
    
    for var in ['enrolled', 'dropout', 'married', 'children', 'pregnant', 'died']:
        if var in year_data.columns:
            rate = year_data[var].mean()
            n_valid = year_data[var].notna().sum()
            if not pd.isna(rate):
                log_message(f"    {var}: {rate:.3f} ({rate*100:.1f}%) - n={n_valid}")

# Save cleaned follow-up data
followups_output = os.path.join(CLEANED_DATA_PATH, 'student_followups_cleaned.csv')
followups_clean.to_csv(followups_output, index=False)
log_message(f"\n Saved: {followups_output}")


# ============================================================================
# 5. MERGE DATASETS
# ============================================================================

log_message("\n" + "="*80)
log_message("STEP 5: MERGING DATASETS")
log_message("="*80)

# First, check if baseline has school_id
if 'school_id' in baseline_clean.columns:
    log_message("\n✓ school_id found in baseline data")
    # Merge baseline with schools first
    log_message("Merging baseline with schools...")
    df = baseline_clean.merge(schools_clean, on='school_id', how='left', validate='many_to_one')
    log_message(f"✓ Merged: {df.shape[0]} rows")
    
    # Then merge with follow-ups
    log_message("\nMerging with follow-ups...")
    df = df.merge(followups_clean, on='student_id', how='left', suffixes=('', '_followup'))
    
    # Handle duplicate school_id column
    if 'school_id_followup' in df.columns:
        log_message("  Note: Dropping duplicate school_id from follow-ups")
        df = df.drop('school_id_followup', axis=1)
else:
    log_message("\n⚠ school_id NOT in baseline - getting it from follow-ups")
    
    # Get school_id from follow-ups (take first observation per student)
    student_school = followups_clean.groupby('student_id')['school_id'].first().reset_index()
    log_message(f"  Extracted school_id for {len(student_school)} students from follow-ups")
    
    # Merge baseline with school mapping
    log_message("\nMerging baseline with school_id mapping...")
    df = baseline_clean.merge(student_school, on='student_id', how='left')
    log_message(f"✓ Added school_id: {df.shape[0]} rows")
    
    # Check for missing school_id
    missing_school = df['school_id'].isna().sum()
    if missing_school > 0:
        log_message(f"  ⚠ {missing_school} students have no school_id (not in follow-ups)")
    
    # Merge with schools data
    log_message("\nMerging with schools...")
    df = df.merge(schools_clean, on='school_id', how='left', validate='many_to_one')
    log_message(f"✓ Merged: {df.shape[0]} rows")
    
    # Merge with follow-ups
    log_message("\nMerging with follow-ups...")
    df = df.merge(followups_clean, on=['student_id', 'school_id'], how='left')

log_message(f"\n✓ Final merged data: {df.shape[0]} rows")
log_message(f"  Unique students: {df['student_id'].nunique()}")
log_message(f"  Unique schools: {df['school_id'].nunique()}")

# Check attrition
students_with_followup = df[df['year'].notna()]['student_id'].nunique()
total_students = baseline_clean['student_id'].nunique()
attrition_rate = 100 * (1 - students_with_followup / total_students)
log_message(f"  Students with follow-up data: {students_with_followup}/{total_students}")
log_message(f"  Attrition rate: {attrition_rate:.1f}%")


# ============================================================================
# 6. CREATE ANALYSIS VARIABLES
# ============================================================================

log_message("\n" + "-"*80)
log_message("STEP 6: CREATING ANALYSIS VARIABLES")
log_message("-"*80)

# Create evasion variable (same as dropout)
df['evaded'] = df['dropout'].copy()
log_message(f"  Created 'evaded' = dropout")

# Create year indicators
df['year_3'] = (df['year'] == 3).astype(int)
df['year_5'] = (df['year'] == 5).astype(int)
log_message(f"  Created year indicators: year_3, year_5")

# Create treatment × year interactions
df['treatment_year3'] = df['treatment'] * df['year_3']
df['treatment_year5'] = df['treatment'] * df['year_5']
log_message(f" Created treatment × year interactions")

# Create rural dummy
df['rural'] = (df['location'] == 2).astype(int)
log_message(f"  Created 'rural' indicator (1=rural, 0=urban)")

# Report sample sizes
log_message(f"\n Sample composition:")
treatment_counts = df.groupby('treatment')['student_id'].nunique()
school_counts = df.groupby('treatment')['school_id'].nunique()
log_message(f"  Control: {school_counts.get(0, 0)} schools, {treatment_counts.get(0, 0)} students")
log_message(f"  Treatment: {school_counts.get(1, 0)} schools, {treatment_counts.get(1, 0)} students")

# ============================================================================
# 7. SAVE ANALYSIS-READY DATA
# ============================================================================

log_message("\n" + "-"*80)
log_message("STEP 7: SAVING ANALYSIS-READY DATA")
log_message("-"*80)

output_file = os.path.join(CLEANED_DATA_PATH, 'analysis_ready.csv')
df.to_csv(output_file, index=False)
log_message(f"  Saved: {output_file}")
log_message(f"  Shape: {df.shape}")
log_message(f"  Variables: {len(df.columns)}")

# ============================================================================
# 8. GENERATE DATA SUMMARY
# ============================================================================

log_message("\n" + "-"*80)
log_message("STEP 8: GENERATING SUMMARY")
log_message("-"*80)

summary_file = os.path.join(CLEANED_DATA_PATH, 'data_summary.txt')
with open(summary_file, 'w') as f:
    f.write("-"*80 + "\n")
    f.write("DATA SUMMARY\n")
    f.write("-"*80 + "\n\n")
    
    f.write("SAMPLE SIZE\n")
    f.write("-"*80 + "\n")
    f.write(f"Total observations: {len(df)}\n")
    f.write(f"Unique students: {df['student_id'].nunique()}\n")
    f.write(f"Unique schools: {df['school_id'].nunique()}\n")
    f.write(f"Control schools: {school_counts.get(0, 0)}\n")
    f.write(f"Treatment schools: {school_counts.get(1, 0)}\n")
    f.write(f"Control students: {treatment_counts.get(0, 0)}\n")
    f.write(f"Treatment students: {treatment_counts.get(1, 0)}\n\n")
    
    f.write("STUDENT CHARACTERISTICS\n")
    f.write("-"*80 + "\n")
    f.write(df[['age', 'female']].describe().to_string())
    
    f.write("\n\nOUTCOME VARIABLES\n")
    f.write("-"*80 + "\n")
    outcome_cols = ['enrolled', 'dropout', 'married', 'children', 'pregnant', 'died']
    f.write(df[outcome_cols].describe().to_string())

log_message(f"  Saved: {summary_file}")

# ============================================================================
# COMPLETION
# ============================================================================

log_message("\n" + "-"*80)
log_message("DATA CLEANING COMPLETE!")
log_message("-"*80)
log_message(f"\n Output files in: {CLEANED_DATA_PATH}")
log_message(f"  • analysis_ready.csv - Main file for analysis")
log_message(f"  • schools_cleaned.csv")
log_message(f"  • student_baseline_cleaned.csv")
log_message(f"  • student_followups_cleaned.csv")
log_message(f"  • data_cleaning_log.txt")
log_message(f"  • data_summary.txt")

log_message(f"\n Dataset summary:")
log_message(f"  • {df['student_id'].nunique()} students across {df['school_id'].nunique()} schools")
log_message(f"  • {len(df)} total observations (long format)")
log_message(f"  • Age range: {df['age'].min():.0f}-{df['age'].max():.0f} years (mean: {df['age'].mean():.1f})")
log_message(f"  • Treatment: {school_counts.get(1, 0)} schools, Control: {school_counts.get(0, 0)} schools")

log_message(f"\n Next step: Run 02_balance_checks.py")
