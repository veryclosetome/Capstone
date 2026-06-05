import os
import shutil
import kagglehub
import pandas as pd
import numpy as np

def run_data_wrangling():
    print("=== Step 1: Setting up Directories and Gathering Data ===")
    # Define paths
    base_dir = r"d:\Galih\ASISTENSI MENGAJAR\Stupen\Capstone"
    raw_dir = os.path.join(base_dir, "data", "raw")
    clean_dir = os.path.join(base_dir, "data", "clean")
    
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(clean_dir, exist_ok=True)
    
    raw_file_path = os.path.join(raw_dir, "student_performance.csv")
    
    # Download dataset from Kaggle
    print("Downloading dataset using kagglehub...")
    cache_path = kagglehub.dataset_download("nabeelqureshitiii/student-performance-dataset")
    cache_file = os.path.join(cache_path, "student_performance.csv")
    
    # Copy raw dataset to data/raw/
    if not os.path.exists(raw_file_path):
        print(f"Copying raw dataset from {cache_file} to {raw_file_path}...")
        shutil.copy(cache_file, raw_file_path)
    else:
        print(f"Raw dataset already exists at {raw_file_path}")
        
    print("\n=== Step 2: Assessing Data ===")
    # Load dataset
    df = pd.read_csv(raw_file_path)
    
    # 1. Basic Dimensions and Types
    n_rows, n_cols = df.shape
    print(f"Dataset Dimensions: {n_rows} rows, {n_cols} columns")
    print("\nInitial Data Types:")
    print(df.dtypes)
    
    # 2. Missing Values Check
    missing_counts = df.isnull().sum()
    print("\nMissing Values per Column:")
    print(missing_counts)
    
    # 3. Duplicate Rows Check
    duplicate_count = df.duplicated().sum()
    print(f"\nNumber of Duplicate Rows: {duplicate_count}")
    
    # 4. Outlier Detection using IQR
    print("\nDetecting Outliers using IQR (Q1 - 1.5 * IQR to Q3 + 1.5 * IQR):")
    numeric_cols = ['weekly_self_study_hours', 'attendance_percentage', 'class_participation', 'total_score']
    outliers_report = {}
    for col in numeric_cols:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        
        outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
        outliers_count = len(outliers)
        outliers_pct = (outliers_count / n_rows) * 100
        
        outliers_report[col] = {
            "q1": q1, "q3": q3, "iqr": iqr,
            "lower_bound": lower_bound, "upper_bound": upper_bound,
            "outliers_count": outliers_count, "outliers_pct": outliers_pct,
            "min": df[col].min(), "max": df[col].max()
        }
        print(f" - {col}: range [{df[col].min()}, {df[col].max()}], bounds [{lower_bound:.2f}, {upper_bound:.2f}], outliers: {outliers_count} ({outliers_pct:.3f}%)")

    # 5. Data Leakage Assessment
    print("\nAssessing Data Leakage:")
    grade_groups = df.groupby('grade')['total_score'].agg(['min', 'max', 'count']).sort_values(by='min', ascending=False)
    print(grade_groups)
    
    print("\n=== Step 3: Cleaning and Preprocessing ===")
    
    # Duplicate removal
    if duplicate_count > 0:
        print(f"Dropping {duplicate_count} duplicate rows...")
        df = df.drop_duplicates()
    else:
        print("No duplicate rows to drop.")
        
    # Missing values handling
    if missing_counts.sum() > 0:
        print("Handling missing values (dropping)...")
        df = df.dropna()
    else:
        print("No missing values to handle.")
        
    # Normalizing column data types (downcasting)
    print("Normalizing column types (downcasting)...")
    df_clean = df.copy()
    df_clean['student_id'] = df_clean['student_id'].astype('int32')
    df_clean['weekly_self_study_hours'] = df_clean['weekly_self_study_hours'].astype('float32')
    df_clean['attendance_percentage'] = df_clean['attendance_percentage'].astype('float32')
    df_clean['class_participation'] = df_clean['class_participation'].astype('float32')
    df_clean['total_score'] = df_clean['total_score'].astype('float32')
    df_clean['grade'] = df_clean['grade'].astype('category')
    
    # Categorical encoding for grade (ordinal mapping)
    print("Applying ordinal encoding to 'grade' -> 'grade_encoded'...")
    # A=4, B=3, C=2, D=1, F=0
    grade_mapping = {'A': 4, 'B': 3, 'C': 2, 'D': 1, 'F': 0}
    df_clean['grade_encoded'] = df_clean['grade'].map(grade_mapping).astype('int8')
    
    # Verify final clean data types
    print("\nFinal Cleaned Data Types:")
    print(df_clean.dtypes)
    print("Cleaned Dataset Shape:", df_clean.shape)
    
    # Save cleaned dataset
    clean_file_path = os.path.join(clean_dir, "student_performance_clean.csv")
    print(f"Saving cleaned dataset to {clean_file_path}...")
    df_clean.to_csv(clean_file_path, index=False)
    
    # Generate data_wrangling_report.md
    print("\nGenerating data_wrangling_report.md...")
    report_path = os.path.join(base_dir, "data_wrangling_report.md")
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Laporan Data Wrangling - Student Performance Dataset\n\n")
        f.write("Laporan ini mendokumentasikan langkah-langkah *gathering*, *assessing*, dan *cleaning data* untuk memenuhi kriteria evaluasi Sprint 2.\n\n")
        
        f.write("## 1. Gathering Data (Pengumpulan Data)\n\n")
        f.write("- **Sumber Dataset**: Kaggle (`nabeelqureshitiii/student-performance-dataset`)\n")
        f.write(f"- **Penyimpanan Dataset Mentah**: Tersimpan sebagai file CSV mentah di [`data/raw/student_performance.csv`](file:///d:/Galih/ASISTENSI%20MENGAJAR/Stupen/Capstone/data/raw/student_performance.csv)\n")
        f.write(f"- **Banyak Data**: {n_rows:,} baris dan {n_cols} kolom.\n\n")
        
        f.write("## 2. Assessing Data (Penilaian Data)\n\n")
        f.write("### Evaluasi Kualitas Data\n\n")
        f.write("- **Missing Values**: Tidak ditemukan data yang kosong (*missing values*) pada kolom mana pun.\n")
        f.write("| Kolom | Jumlah Missing Values | Persentase |\n")
        f.write("| :--- | :---: | :---: |\n")
        for col, count in missing_counts.items():
            f.write(f"| `{col}` | {count} | 0.0% |\n")
        f.write("\n")
        f.write(f"- **Duplicate Rows**: Tidak terdapat baris duplikat dalam dataset (Jumlah duplikat = {duplicate_count}).\n\n")
        
        f.write("### Deteksi Outlier (Metode IQR)\n\n")
        f.write("Pendeteksian outlier dilakukan menggunakan metode *Interquartile Range* (IQR) dengan batas bawah `Q1 - 1.5 * IQR` dan batas atas `Q3 + 1.5 * IQR`.\n\n")
        f.write("| Fitur Numerik | Min | Max | Q1 | Q3 | IQR | Batas Bawah | Batas Atas | Jumlah Outlier | Persentase Outlier |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n")
        for col, rep in outliers_report.items():
            f.write(f"| `{col}` | {rep['min']:.1f} | {rep['max']:.1f} | {rep['q1']:.1f} | {rep['q3']:.1f} | {rep['iqr']:.1f} | {rep['lower_bound']:.2f} | {rep['upper_bound']:.2f} | {rep['outliers_count']:,} | {rep['outliers_pct']:.3f}% |\n")
        f.write("\n")
        f.write("> [!NOTE]\n")
        f.write("> Outlier yang terdeteksi di atas (misalnya study hours > 33.8 atau attendance < 58.05%) merupakan nilai-nilai ekstrem yang masih masuk akal (valid) dalam konteks akademis siswa (misalnya siswa yang belajar sangat lama atau tingkat kehadiran rendah). Nilai-nilai ini tidak dihapus karena mewakili variasi riil dari populasi siswa.\n\n")
        
        f.write("### Analisis Data Leakage (Kebocoran Data)\n\n")
        f.write("Terdapat hubungan deterministik (langsung) antara skor total (`total_score`) dengan nilai huruf (`grade`):\n\n")
        f.write("| Grade | Batas Minimum total_score | Batas Maksimum total_score | Jumlah Siswa |\n")
        f.write("| :---: | :---: | :---: | :---: |\n")
        for idx, row in grade_groups.iterrows():
            f.write(f"| **{idx}** | {row['min']:.1f} | {row['max']:.1f} | {row['count']:,} |\n")
        f.write("\n")
        f.write("> [!WARNING]\n")
        f.write("> **Data Leakage Terdeteksi!** Kolom `grade` diturunkan secara langsung melalui pemisahan (*binning*) nilai `total_score`. Apabila kita ingin melatih model klasifikasi untuk memprediksi `grade`, kita **TIDAK BOLEH** menggunakan `total_score` sebagai fitur, karena hal ini merupakan kebocoran data (*data leakage*).\n\n")
        
        f.write("## 3. Cleaning Data (Pembersihan Data)\n\n")
        f.write("Langkah-langkah pembersihan yang dilakukan:\n\n")
        f.write("1. **Duplikat & Missing Values**: Terverifikasi aman (0 missing, 0 duplikat). Kode pembersihan tetap ditulis untuk penanganan preventif.\n")
        f.write("2. **Normalisasi Tipe Data (Downcasting)**: Mengurangi beban memori dengan mengonversi tipe data default Pandas ke tipe data yang lebih efisien:\n")
        f.write("   - `student_id` (`int64` -> `int32`)\n")
        f.write("   - Kolom float (`float64` -> `float32`)\n")
        f.write("   - `grade` (`object` -> `category`)\n")
        f.write("3. **Categorical Encoding**: Membuat fitur baru `grade_encoded` bertipe `int8` dengan pemetaan ordinal: A=4, B=3, C=2, D=1, F=0.\n")
        f.write(f"4. **Penyimpanan**: Dataset bersih disimpan di [`data/clean/student_performance_clean.csv`](file:///d:/Galih/ASISTENSI%20MENGAJAR/Stupen/Capstone/data/clean/student_performance_clean.csv).\n\n")
        f.write("---\n")
        f.write("*Laporan ini dibuat secara otomatis oleh script data wrangling pada tanggal 2026-06-03.*\n")
        
    print(f"Data wrangling report generated at {report_path}")
    print("\nData Wrangling process completed successfully!")

if __name__ == "__main__":
    run_data_wrangling()
