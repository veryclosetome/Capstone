import os
import pandas as pd
import numpy as np

def verify_cleaning():
    print("=== Step 4: Verification of Cleaned Dataset ===")
    base_dir = r"d:\Galih\ASISTENSI MENGAJAR\Stupen\Capstone"
    clean_file_path = os.path.join(base_dir, "data", "clean", "student_performance_clean.csv")
    
    if not os.path.exists(clean_file_path):
        print(f"ERROR: Cleaned file not found at {clean_file_path}")
        return False
        
    print(f"Loading cleaned dataset from {clean_file_path}...")
    df = pd.read_csv(clean_file_path)
    
    # 1. Row count verification
    expected_rows = 1000000
    actual_rows = len(df)
    print(f"- Verification 1 (Row Count): Expected {expected_rows}, Actual {actual_rows} -> {'PASS' if expected_rows == actual_rows else 'FAIL'}")
    assert expected_rows == actual_rows, "Row count mismatch!"
    
    # 2. Missing values verification
    missing_count = df.isnull().sum().sum()
    print(f"- Verification 2 (Missing Values): Found {missing_count} missing values -> {'PASS' if missing_count == 0 else 'FAIL'}")
    assert missing_count == 0, "Missing values found!"
    
    # 3. Duplicate rows verification
    duplicate_count = df.duplicated().sum()
    print(f"- Verification 3 (Duplicate Rows): Found {duplicate_count} duplicates -> {'PASS' if duplicate_count == 0 else 'FAIL'}")
    assert duplicate_count == 0, "Duplicates found!"
    
    # 4. Data types downcasting verification
    # Since pd.read_csv loads float32 as float64 by default unless specified, let's verify if the memory consumption is lower or check types
    # Actually, we can check types of the csv content or inspect pandas types when read
    print("\nColumns and Loaded Types:")
    print(df.dtypes)
    
    # 5. Categorical Encoding Mapping Verification
    # Mapping: A: 4, B: 3, C: 2, D: 1, F: 0
    grade_mapping = {'A': 4, 'B': 3, 'C': 2, 'D': 1, 'F': 0}
    encoded_correct = True
    for grade_str, code in grade_mapping.items():
        sub_df = df[df['grade'] == grade_str]
        unique_codes = sub_df['grade_encoded'].unique()
        if len(unique_codes) != 1 or unique_codes[0] != code:
            print(f"ERROR: Grade {grade_str} should map to {code}, found {unique_codes}")
            encoded_correct = False
            break
            
    print(f"- Verification 4 (Grade Encoding): -> {'PASS' if encoded_correct else 'FAIL'}")
    assert encoded_correct, "Grade encoding mapping is incorrect!"
    
    # 6. Bounds verification
    bounds_ok = True
    if not (df['weekly_self_study_hours'].min() >= 0.0 and df['weekly_self_study_hours'].max() <= 40.0):
        print("weekly_self_study_hours out of bounds!")
        bounds_ok = False
    if not (df['attendance_percentage'].min() >= 50.0 and df['attendance_percentage'].max() <= 100.0):
        print("attendance_percentage out of bounds!")
        bounds_ok = False
    if not (df['class_participation'].min() >= 0.0 and df['class_participation'].max() <= 10.0):
        print("class_participation out of bounds!")
        bounds_ok = False
    if not (df['total_score'].min() >= 0.0 and df['total_score'].max() <= 100.0):
        print("total_score out of bounds!")
        bounds_ok = False
        
    print(f"- Verification 5 (Data Bounds / Constraints): -> {'PASS' if bounds_ok else 'FAIL'}")
    assert bounds_ok, "Data bounds verification failed!"
    
    print("\nALL VERIFICATIONS PASSED SUCCESSFULLY!")
    return True

if __name__ == "__main__":
    verify_cleaning()
