# Dokumentasi Model — Student Grade Classifier

## 1. Ringkasan

Model ini adalah **Deep Neural Network (DNN) klasifikasi multi-kelas** yang memprediksi grade siswa (A/B/C/D/F) berdasarkan 3 fitur perilaku akademis. Model dibangun dari scratch menggunakan **TensorFlow Functional API** tanpa menggunakan model pre-trained, TF Hub, AutoML, atau API pihak ketiga.

- **Framework**: TensorFlow 2.21.0
- **Task**: Multi-class Classification (5 kelas)
- **Input**: 3 fitur numerik
- **Output**: Probabilitas untuk 5 kelas grade

---

## 2. Arsitektur Model

### Diagram Arsitektur

```
Input (3 fitur)
    │
    ├── weekly_self_study_hours
    ├── attendance_percentage
    └── class_participation
    │
    ▼
┌─────────────────────────┐
│  Dense(128, ReLU)       │
│  BatchNormalization     │
│  Dropout(0.3)           │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Dense(64, ReLU)        │
│  BatchNormalization     │
│  Dropout(0.2)           │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Dense(32, ReLU)        │
│  BatchNormalization     │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Dense(5, Softmax)      │
│  → Output: [F, D, C, B, A]
└─────────────────────────┘
```

### Alasan Pemilihan Arsitektur

| Komponen | Pilihan | Alasan |
|:---|:---|:---|
| **API** | TF Functional API | Lebih fleksibel dari Sequential, memungkinkan arsitektur bercabang jika diperlukan di masa depan |
| **Hidden Layers** | 3 layer (128→64→32) | Arsitektur piramidal yang secara bertahap mengkompresi representasi fitur |
| **Activation** | ReLU | Standar untuk hidden layers, mencegah vanishing gradient |
| **BatchNormalization** | Setelah setiap Dense | Menstabilkan training, mempercepat konvergensi, mengatasi perbedaan skala fitur |
| **Dropout** | 0.3 dan 0.2 | Regularisasi untuk mencegah overfitting pada dataset 1 juta baris |
| **Output Activation** | Softmax (5 unit) | Sesuai untuk multi-class classification, menghasilkan distribusi probabilitas |
| **Optimizer** | Adam (lr=0.001) | Optimizer adaptif yang efisien dan robust untuk berbagai jenis masalah |
| **Loss** | Sparse Categorical Crossentropy | Cocok untuk label integer multi-kelas |

### Custom Component: `TrainingMonitorCallback`

Callback kustom yang menggabungkan 3 fungsi:
1. **Early Stopping Manual** — Menghentikan training jika `val_loss` tidak membaik selama 5 epoch berturut-turut. Mengembalikan bobot terbaik.
2. **Learning Rate Scheduler** — Mengurangi learning rate 50% jika `val_loss` stagnant selama 3 epoch.
3. **CSV Logger** — Mencatat metrik per epoch ke file CSV untuk audit dan analisis.

---

## 3. Data Pipeline

### Preprocessing
1. **Load** `X.csv` (3 fitur) dan `y.csv` (label grade)
2. **Encode** grade → integer: F=0, D=1, C=2, B=3, A=4
3. **Split** data: 80% Train / 10% Validation / 10% Test (stratified)
4. **StandardScaler**: Fit pada train set, transform pada val/test
5. **Class Weights**: Dihitung menggunakan `sklearn.utils.class_weight.compute_class_weight('balanced')` untuk menangani ketidakseimbangan kelas

### Distribusi Kelas (Imbalanced)

| Grade | Jumlah | Persentase | Class Weight |
|:---:|---:|---:|---:|
| A | 548,644 | 54.9% | ~0.36 |
| B | 258,174 | 25.8% | ~0.77 |
| C | 141,980 | 14.2% | ~1.41 |
| D | 44,998 | 4.5% | ~4.44 |
| F | 6,204 | 0.6% | ~32.24 |

---

## 4. Hasil Training

- **Epochs**: 9 (dihentikan oleh Early Stopping, dari maks 50)
- **Best Val Loss**: 0.7660

---

## 5. Hasil Evaluasi (Test Set: 100,000 samples)

### Classification Report

| Grade | Precision | Recall | F1-Score | Support |
|:---:|:---:|:---:|:---:|---:|
| F | 0.1362 | 0.7456 | 0.2303 | 621 |
| D | 0.2693 | 0.3462 | 0.3030 | 4,500 |
| C | 0.4422 | 0.3818 | 0.4098 | 14,198 |
| B | 0.4869 | 0.5554 | 0.5189 | 25,817 |
| A | 0.8833 | 0.7906 | 0.8344 | 54,864 |
| **Macro Avg** | **0.4436** | **0.5639** | **0.4593** | 100,000 |
| **Weighted Avg** | **0.6860** | **0.6516** | **0.6650** | 100,000 |

**Overall Test Accuracy: 65.16%**

### Confusion Matrix

|  | Pred F | Pred D | Pred C | Pred B | Pred A |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **Actual F** | **463** | 124 | 32 | 2 | 0 |
| **Actual D** | 1726 | **1558** | 960 | 253 | 3 |
| **Actual C** | 1094 | 3088 | **5421** | 4261 | 334 |
| **Actual B** | 115 | 966 | 5002 | **14338** | 5396 |
| **Actual A** | 1 | 49 | 845 | 10593 | **43376** |

### Analisis Performa

- **Kelas A**: Performa terbaik (F1=0.83), model sangat baik memprediksi siswa berprestasi tinggi.
- **Kelas F**: Recall tinggi (74.5%) berkat class weights, artinya model cukup baik menangkap siswa gagal meskipun datanya sangat sedikit (0.6%).
- **Kelas B/C/D**: Performa lebih rendah karena fitur-fitur ini memiliki overlap signifikan di area tengah distribusi — ini adalah keterbatasan inheren dari hanya menggunakan 3 fitur perilaku tanpa `total_score`.
- **Baseline comparison**: Model naif yang selalu memprediksi Grade A hanya mendapat akurasi 54.9%. Model ini (65.2%) signifikan lebih baik.

---

## 6. Contoh Input/Output Inference

### Test Case 1: Siswa Rajin
```
Input:
  weekly_self_study_hours : 25.0
  attendance_percentage   : 95.0
  class_participation     : 8.5

Output:
  Predicted Grade : A (Sangat Memuaskan, Skor 85-100)
  Confidence      : 99.21%
```

### Test Case 2: Siswa Rata-rata
```
Input:
  weekly_self_study_hours : 12.0
  attendance_percentage   : 75.0
  class_participation     : 5.0

Output:
  Predicted Grade : B (Memuaskan, Skor 70-85)
  Confidence      : 54.59%
```

### Test Case 3: Siswa Kurang Aktif
```
Input:
  weekly_self_study_hours : 3.0
  attendance_percentage   : 55.0
  class_participation     : 2.0

Output:
  Predicted Grade : D (Lulus Minimal, Skor 40-55)
  Confidence      : 41.54%
```

---

## 7. File Output

| File | Deskripsi |
|:---|:---|
| `model/saved_model/` | TensorFlow SavedModel (format produksi) |
| `model/student_grade_classifier.keras` | Model Keras (format alternatif) |
| `model/inference.py` | Script inference siap pakai |
| `model/train.py` | Script training lengkap |
| `model/artifacts/scaler_params.json` | Parameter StandardScaler untuk preprocessing |
| `model/artifacts/evaluation_report.json` | Laporan evaluasi dalam format JSON |
| `model/artifacts/confusion_matrix.png` | Visualisasi confusion matrix |
| `model/artifacts/training_history.png` | Plot loss & accuracy per epoch |
| `model/artifacts/training_log.csv` | Log metrik training per epoch |

---

## 8. Cara Menjalankan

### Training Ulang
```bash
.venv_tf\Scripts\python.exe model\train.py
```

### Inference
```bash
.venv_tf\Scripts\python.exe model\inference.py
```

### Sebagai Module (Python)
```python
from model.inference import predict_grade
result = predict_grade(study_hours=20.0, attendance=90.0, participation=7.5)
print(result['predicted_grade'])  # Output: 'A'
```
