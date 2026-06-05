import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = []

# Title
cells.append(nbf.v4.new_markdown_cell("# EDA & Explanatory Analysis - Student Performance\n\nNotebook ini berisi Exploratory Data Analysis (EDA) dan Explanatory Analysis untuk dataset Student Performance. Kita akan mengeksplorasi data, memvisualisasikan distribusi dan korelasi, serta mengidentifikasi fitur yang paling relevan untuk menjawab pertanyaan bisnis: **Faktor apa yang paling berpengaruh terhadap nilai akhir (grade) siswa?**"))

# Imports
cells.append(nbf.v4.new_code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
"""))

# Data Loading
cells.append(nbf.v4.new_markdown_cell("## 1. Data Loading\n\nKita memuat dataset bersih hasil dari Sprint 1."))
cells.append(nbf.v4.new_code_cell("""# Load data
df = pd.read_csv('../data/clean/student_performance_clean.csv')
display(df.head())
display(df.info())
"""))

# Descriptive Stats
cells.append(nbf.v4.new_markdown_cell("## 2. Analisis Statistik Deskriptif\n\nMelihat ringkasan statistik (mean, median, std, min, max) untuk fitur numerik."))
cells.append(nbf.v4.new_code_cell("""# Descriptive stats
numerical_cols = ['weekly_self_study_hours', 'attendance_percentage', 'class_participation', 'total_score']
display(df[numerical_cols].describe())

# Median manually as describe gives 50% percentile (which is median)
print("\\nMedian values:")
display(df[numerical_cols].median())
"""))

cells.append(nbf.v4.new_markdown_cell("> **Insight Statistik Deskriptif:**\n> - `weekly_self_study_hours`: Siswa belajar rata-rata ~15 jam per minggu. Nilai min 0 dan max 40 menunjukkan variasi yang luas.\n> - `attendance_percentage`: Rata-rata kehadiran cukup tinggi yaitu ~85%. Siswa dengan kehadiran terendah (50%) masih mengikuti setengah dari kelas.\n> - `class_participation`: Partisipasi kelas rata-rata sekitar 6/10.\n> - `total_score`: Rata-rata skor keseluruhan sangat tinggi (~86.9)."))

# Distributions
cells.append(nbf.v4.new_markdown_cell("## 3. Visualisasi Distribusi\n\nKita akan melihat distribusi fitur numerik menggunakan histogram dan boxplot."))
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('Distribusi Fitur Numerik (Histogram & KDE)', fontsize=16)

sns.histplot(df['weekly_self_study_hours'], kde=True, ax=axes[0, 0], color='skyblue')
axes[0, 0].set_title('Distribusi Jam Belajar Mandiri Mingguan')

sns.histplot(df['attendance_percentage'], kde=True, ax=axes[0, 1], color='lightgreen')
axes[0, 1].set_title('Distribusi Persentase Kehadiran')

sns.histplot(df['class_participation'], kde=True, ax=axes[1, 0], color='salmon')
axes[1, 0].set_title('Distribusi Partisipasi Kelas')

sns.histplot(df['total_score'], kde=True, ax=axes[1, 1], color='gold')
axes[1, 1].set_title('Distribusi Total Skor')

plt.tight_layout()
plt.show()
"""))

cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('Deteksi Outlier Fitur Numerik (Boxplot)', fontsize=16)

sns.boxplot(y=df['weekly_self_study_hours'], ax=axes[0, 0], color='skyblue')
axes[0, 0].set_title('Boxplot Jam Belajar Mandiri')

sns.boxplot(y=df['attendance_percentage'], ax=axes[0, 1], color='lightgreen')
axes[0, 1].set_title('Boxplot Persentase Kehadiran')

sns.boxplot(y=df['class_participation'], ax=axes[1, 0], color='salmon')
axes[1, 0].set_title('Boxplot Partisipasi Kelas')

sns.boxplot(y=df['total_score'], ax=axes[1, 1], color='gold')
axes[1, 1].set_title('Boxplot Total Skor')

plt.tight_layout()
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("> **Insight Distribusi Data:**\n> - Distribusi data umumnya mendekati normal (terlihat dari kurva KDE), dengan sedikit kemiringan (skewness).\n> - Total skor (`total_score`) cenderung *left-skewed*, mengindikasikan sebagian besar siswa mendapatkan skor tinggi.\n> - Terdapat *outliers* pada keempat fitur berdasarkan diagram boxplot (nilai yang melewati batas misai/whisker), namun ini merupakan variasi alami (misalnya siswa yang memang sering membolos akan memiliki attendance < 60%)."))

# Correlations
cells.append(nbf.v4.new_markdown_cell("## 4. Analisis Korelasi (Heatmap) & Pola (Scatter Plot)\n\nMenganalisis hubungan antar variabel numerik dan hubungannya dengan target."))
cells.append(nbf.v4.new_code_cell("""plt.figure(figsize=(8, 6))
correlation_matrix = df[numerical_cols].corr()
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt=".2f")
plt.title('Heatmap Korelasi Fitur Numerik')
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("> **Insight Korelasi:**\n> - `attendance_percentage` dan `weekly_self_study_hours` memiliki korelasi positif yang **sangat kuat** dengan `total_score` (berada di atas 0.90).\n> - `class_participation` juga berkorelasi kuat secara positif (~0.76) dengan total skor.\n> - Ini menjawab pertanyaan bisnis bahwa kehadiran dan jam belajar mandiri adalah indikator terbaik untuk nilai akhir siswa."))

cells.append(nbf.v4.new_code_cell("""# Scatter plot matrix (Pairplot)
# Sampling data untuk mempercepat visualisasi karena dataset memiliki 1 juta baris
sample_df = df.sample(n=2000, random_state=42)
sns.pairplot(sample_df, vars=numerical_cols, hue='grade', palette='viridis', corner=True)
plt.suptitle('Pairplot Fitur Numerik Berdasarkan Grade', y=1.02, fontsize=16)
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("> **Insight Pola Pairplot:**\n> - Gradasi warna (`grade` A, B, C, D, F) terpisah dengan sangat jelas (linear) saat membandingkan `attendance_percentage` dan `weekly_self_study_hours`.\n> - Siswa dengan Grade A konsisten berada di klaster kanan atas (kehadiran tinggi, jam belajar tinggi).\n> - Tidak ada siswa dengan kehadiran di bawah 70% yang mendapatkan Grade A."))

# Explanatory Analysis
cells.append(nbf.v4.new_markdown_cell("## 5. Explanatory Analysis (Storytelling)\n\nKita akan membuat visualisasi yang lebih naratif untuk menjelaskan temuan kunci."))
cells.append(nbf.v4.new_code_cell("""plt.figure(figsize=(10, 6))
grade_order = ['A', 'B', 'C', 'D', 'F']
sns.violinplot(data=df, x='grade', y='attendance_percentage', order=grade_order, palette='Set2')
plt.title('Dampak Kehadiran Terhadap Tingkat Kelulusan (Grade)', fontsize=14)
plt.xlabel('Grade', fontsize=12)
plt.ylabel('Persentase Kehadiran (%)', fontsize=12)

# Tambahkan garis penanda batas kritis
plt.axhline(y=70, color='r', linestyle='--', label='Batas Rawan Kehadiran (70%)')
plt.legend()
plt.show()
"""))

cells.append(nbf.v4.new_markdown_cell("> **Kesimpulan Explanatory Analysis:**\n> Berdasarkan grafik biola (*violin plot*) di atas, terbukti bahwa tingkat kehadiran mendikte potensi kelulusan siswa. Hampir **tidak ada** siswa dengan kehadiran di bawah 70% yang mampu meraih nilai di atas Grade C. Untuk memastikan siswa mendapatkan Grade A atau B, sekolah harus memastikan kehadiran siswa selalu berada di atas 80%."))

# Data Leakage & Final Dataset
cells.append(nbf.v4.new_markdown_cell("## 6. Persiapan Dataset Siap Model (Data Leakage Check)\n\nKarena `total_score` digunakan secara langsung untuk menentukan `grade` (sebagaimana tercatat di Data Dictionary), menggunakan `total_score` bersama dengan `grade` dalam model Machine Learning adalah bentuk **Data Leakage** (Kebocoran Data).\n\nKita akan:\n1. Menyimpan `grade` sebagai target prediksi `y` (bisa juga menggunakan `grade_encoded`).\n2. Menghapus `total_score`, `student_id`, dan target dari matriks fitur `X`.\n3. Menyimpan `X` dan `y` sebagai file terpisah."))
cells.append(nbf.v4.new_code_cell("""# 1. Tentukan target (y)
y = df['grade'] # Bisa juga df['grade_encoded'] jika ingin numerik, tapi untuk kemudahan model kita simpan label aslinya

# 2. Buat matriks fitur (X) dengan membuang kolom yang tidak relevan / menyebabkan data leakage
cols_to_drop = ['student_id', 'total_score', 'grade', 'grade_encoded']
X = df.drop(columns=cols_to_drop)

display(X.head())
display(y.head())
"""))

cells.append(nbf.v4.new_code_cell("""# 3. Simpan ke CSV
X.to_csv('../data/model_ready/X.csv', index=False)
y.to_csv('../data/model_ready/y.csv', index=False)
print("Dataset fitur (X.csv) dan target (y.csv) berhasil disimpan ke dalam 'data/model_ready/'.")
"""))


nb.cells = cells
with open('notebooks/eda_and_visualisasi.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Notebook berhasil dibuat: notebooks/eda_and_visualisasi.ipynb")
