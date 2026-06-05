# Kamus Data (Data Dictionary) - Student Performance Dataset

Kamus data ini mendefinisikan seluruh variabel/fitur yang ada di dalam dataset Kinerja Siswa (*Student Performance*), baik untuk data mentah maupun data yang telah dibersihkan.

## Daftar Kolom/Fitur

| No | Nama Kolom | Tipe Data (Raw) | Tipe Data (Cleaned) | Batasan Nilai (Constraints) | Deskripsi | Keterangan Tambahan |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `student_id` | `int64` | `int32` | `1` s.d. `1,000,000` (Unik) | Identifikasi unik untuk setiap siswa. | Berfungsi sebagai Primary Key. |
| 2 | `weekly_self_study_hours` | `float64` | `float32` | `0.0` s.d. `40.0` | Jumlah jam belajar mandiri siswa per minggu. | Fitur numerik kontinu. |
| 3 | `attendance_percentage` | `float64` | `float32` | `50.0` s.d. `100.0` | Persentase tingkat kehadiran siswa di kelas. | Fitur numerik kontinu. Batas minimum 50%. |
| 4 | `class_participation` | `float64` | `float32` | `0.0` s.d. `10.0` | Skor partisipasi siswa di kelas. | Fitur numerik kontinu. |
| 5 | `total_score` | `float64` | `float32` | `0.0` s.d. `100.0` | Nilai total akhir siswa dalam bentuk angka. | Fitur numerik kontinu yang menjadi basis penentuan `grade`. |
| 6 | `grade` | `str` (object) | `category` | `A`, `B`, `C`, `D`, `F` | Nilai huruf siswa berdasarkan `total_score`. | Fitur kategorikal ordinal. |
| 7 | `grade_encoded` | - (Baru) | `int8` | `0`, `1`, `2`, `3`, `4` | Hasil pengodean (*encoding*) ordinal dari `grade`. | `A`=4, `B`=3, `C`=2, `D`=1, `F`=0. |

---

## Logika Pemetaan Grade ke Nilai Huruf dan Kode

Berikut adalah aturan pemetaan matematis dari `total_score` ke kolom `grade` dan nilai `grade_encoded`:

| Rentang Skor (`total_score`) | Nilai Huruf (`grade`) | Nilai Hasil Pengodean (`grade_encoded`) | Kategori Kelulusan |
| :---: | :---: | :---: | :--- |
| `85.0` s.d. `100.0` | **A** | `4` | Lulus (Sangat Memuaskan) |
| `70.0` s.d. `85.0` (tidak termasuk 85) | **B** | `3` | Lulus (Memuaskan) |
| `55.0` s.d. `70.0` (tidak termasuk 70) | **C** | `2` | Lulus (Cukup) |
| `40.0` s.d. `55.0` (tidak termasuk 55) | **D** | `1` | Lulus Minimal |
| `0.0` s.d. `40.0` (tidak termasuk 40) | **F** | `0` | Tidak Lulus (Gagal) |

> [!WARNING]
> **Peringatan Data Leakage!**
> Karena `grade` dan `grade_encoded` diturunkan secara langsung dari `total_score` secara deterministik menggunakan aturan rentang di atas, jangan gunakan `total_score` bersama-sama dengan `grade`/`grade_encoded` dalam model prediksi (misalnya jika target prediksi adalah `grade` maka `total_score` wajib dikeluarkan dari fitur input).
