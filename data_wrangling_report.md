# Laporan Data Wrangling - Student Performance Dataset

Laporan ini mendokumentasikan langkah-langkah *gathering*, *assessing*, dan *cleaning data* untuk memenuhi kriteria evaluasi Sprint 2.

## 1. Gathering Data (Pengumpulan Data)

- **Sumber Dataset**: Kaggle (`nabeelqureshitiii/student-performance-dataset`)
- **Penyimpanan Dataset Mentah**: Tersimpan sebagai file CSV mentah di [`data/raw/student_performance.csv`](file:///d:/Galih/ASISTENSI%20MENGAJAR/Stupen/Capstone/data/raw/student_performance.csv)
- **Banyak Data**: 1,000,000 baris dan 6 kolom.

## 2. Assessing Data (Penilaian Data)

### Evaluasi Kualitas Data

- **Missing Values**: Tidak ditemukan data yang kosong (*missing values*) pada kolom mana pun.
| Kolom | Jumlah Missing Values | Persentase |
| :--- | :---: | :---: |
| `student_id` | 0 | 0.0% |
| `weekly_self_study_hours` | 0 | 0.0% |
| `attendance_percentage` | 0 | 0.0% |
| `class_participation` | 0 | 0.0% |
| `total_score` | 0 | 0.0% |
| `grade` | 0 | 0.0% |

- **Duplicate Rows**: Tidak terdapat baris duplikat dalam dataset (Jumlah duplikat = 0).

### Deteksi Outlier (Metode IQR)

Pendeteksian outlier dilakukan menggunakan metode *Interquartile Range* (IQR) dengan batas bawah `Q1 - 1.5 * IQR` dan batas atas `Q3 + 1.5 * IQR`.

| Fitur Numerik | Min | Max | Q1 | Q3 | IQR | Batas Bawah | Batas Atas | Jumlah Outlier | Persentase Outlier |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `weekly_self_study_hours` | 0.0 | 40.0 | 10.3 | 19.7 | 9.4 | -3.80 | 33.80 | 3,541 | 0.354% |
| `attendance_percentage` | 50.0 | 100.0 | 78.3 | 91.8 | 13.5 | 58.05 | 112.05 | 3,518 | 0.352% |
| `class_participation` | 0.0 | 10.0 | 4.7 | 7.3 | 2.6 | 0.80 | 11.20 | 4,927 | 0.493% |
| `total_score` | 9.4 | 100.0 | 73.9 | 100.0 | 26.1 | 34.75 | 139.15 | 2,027 | 0.203% |

> [!NOTE]
> Outlier yang terdeteksi di atas (misalnya study hours > 33.8 atau attendance < 58.05%) merupakan nilai-nilai ekstrem yang masih masuk akal (valid) dalam konteks akademis siswa (misalnya siswa yang belajar sangat lama atau tingkat kehadiran rendah). Nilai-nilai ini tidak dihapus karena mewakili variasi riil dari populasi siswa.

### Analisis Data Leakage (Kebocoran Data)

Terdapat hubungan deterministik (langsung) antara skor total (`total_score`) dengan nilai huruf (`grade`):

| Grade | Batas Minimum total_score | Batas Maksimum total_score | Jumlah Siswa |
| :---: | :---: | :---: | :---: |
| **A** | 85.0 | 100.0 | 548,644.0 |
| **B** | 70.0 | 85.0 | 258,174.0 |
| **C** | 55.0 | 70.0 | 141,980.0 |
| **D** | 40.0 | 55.0 | 44,998.0 |
| **F** | 9.4 | 40.0 | 6,204.0 |

> [!WARNING]
> **Data Leakage Terdeteksi!** Kolom `grade` diturunkan secara langsung melalui pemisahan (*binning*) nilai `total_score`. Apabila kita ingin melatih model klasifikasi untuk memprediksi `grade`, kita **TIDAK BOLEH** menggunakan `total_score` sebagai fitur, karena hal ini merupakan kebocoran data (*data leakage*).

## 3. Cleaning Data (Pembersihan Data)

Langkah-langkah pembersihan yang dilakukan:

1. **Duplikat & Missing Values**: Terverifikasi aman (0 missing, 0 duplikat). Kode pembersihan tetap ditulis untuk penanganan preventif.
2. **Normalisasi Tipe Data (Downcasting)**: Mengurangi beban memori dengan mengonversi tipe data default Pandas ke tipe data yang lebih efisien:
   - `student_id` (`int64` -> `int32`)
   - Kolom float (`float64` -> `float32`)
   - `grade` (`object` -> `category`)
3. **Categorical Encoding**: Membuat fitur baru `grade_encoded` bertipe `int8` dengan pemetaan ordinal: A=4, B=3, C=2, D=1, F=0.
4. **Penyimpanan**: Dataset bersih disimpan di [`data/clean/student_performance_clean.csv`](file:///d:/Galih/ASISTENSI%20MENGAJAR/Stupen/Capstone/data/clean/student_performance_clean.csv).

---
*Laporan ini dibuat secara otomatis oleh script data wrangling pada tanggal 2026-06-03.*
