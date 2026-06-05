"""
Sprint 3 — AI Engineer: Training Script
========================================
Model klasifikasi multi-kelas untuk memprediksi grade siswa (A/B/C/D/F)
menggunakan TensorFlow Functional API, dibangun dari scratch.

Fitur:
- TF Functional API architecture
- Custom Callback (Early Stopping + LR Scheduler + CSV Logger)
- Class Weights untuk menangani data imbalanced
- StandardScaler pada fitur input
- Evaluasi lengkap: Accuracy, Precision, Recall, F1, Confusion Matrix
"""

import os
import csv
import json
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

# ============================================================
# 0. Konfigurasi & Seed
# ============================================================
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
tf.random.set_seed(RANDOM_SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'model_ready')
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
SAVED_MODEL_DIR = os.path.join(MODEL_DIR, 'saved_model')
ARTIFACTS_DIR = os.path.join(MODEL_DIR, 'artifacts')
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Label mapping (ordinal)
GRADE_TO_INT = {'F': 0, 'D': 1, 'C': 2, 'B': 3, 'A': 4}
INT_TO_GRADE = {v: k for k, v in GRADE_TO_INT.items()}
NUM_CLASSES = len(GRADE_TO_INT)

print("=" * 60)
print("Sprint 3 — AI Engineer: Training Pipeline")
print("=" * 60)
print(f"TensorFlow version : {tf.__version__}")
print(f"Base directory      : {BASE_DIR}")
print(f"Data directory      : {DATA_DIR}")
print(f"Model output        : {SAVED_MODEL_DIR}")
print()

# ============================================================
# 1. Data Loading & Preprocessing
# ============================================================
print("[1/6] Loading data...")
X = pd.read_csv(os.path.join(DATA_DIR, 'X.csv'))
y = pd.read_csv(os.path.join(DATA_DIR, 'y.csv'))

print(f"  X shape: {X.shape}, columns: {list(X.columns)}")
print(f"  y shape: {y.shape}")

# Encode grade -> integer
y_encoded = y['grade'].map(GRADE_TO_INT).values
print(f"  Label distribution: {dict(zip(*np.unique(y_encoded, return_counts=True)))}")
print()

# ============================================================
# 2. Train / Validation / Test Split (80/10/10)
# ============================================================
print("[2/6] Splitting data (80/10/10)...")
X_train_val, X_test, y_train_val, y_test = train_test_split(
    X.values, y_encoded, test_size=0.10, random_state=RANDOM_SEED, stratify=y_encoded
)
X_train, X_val, y_train, y_val = train_test_split(
    X_train_val, y_train_val, test_size=0.1111,  # 0.1111 of 90% ≈ 10% of total
    random_state=RANDOM_SEED, stratify=y_train_val
)
print(f"  Train : {X_train.shape[0]:,} samples")
print(f"  Val   : {X_val.shape[0]:,} samples")
print(f"  Test  : {X_test.shape[0]:,} samples")
print()

# ============================================================
# 3. Feature Scaling (StandardScaler)
# ============================================================
print("[3/6] Scaling features (StandardScaler)...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train).astype(np.float32)
X_val_scaled = scaler.transform(X_val).astype(np.float32)
X_test_scaled = scaler.transform(X_test).astype(np.float32)

# Simpan parameter scaler untuk inference nanti
scaler_params = {
    'mean': scaler.mean_.tolist(),
    'scale': scaler.scale_.tolist(),
    'feature_names': list(X.columns)
}
scaler_path = os.path.join(ARTIFACTS_DIR, 'scaler_params.json')
with open(scaler_path, 'w') as f:
    json.dump(scaler_params, f, indent=2)
print(f"  Scaler params saved to: {scaler_path}")
print()

# ============================================================
# 4. Compute Class Weights
# ============================================================
print("[4/6] Computing class weights for imbalanced data...")
class_weights_array = compute_class_weight(
    class_weight='balanced',
    classes=np.unique(y_train),
    y=y_train
)
class_weight_dict = {i: w for i, w in enumerate(class_weights_array)}
print(f"  Class weights: {class_weight_dict}")
print()

# ============================================================
# 5. Custom Callback (KUNCI — Custom Component)
# ============================================================

class TrainingMonitorCallback(tf.keras.callbacks.Callback):
    """
    Custom Callback yang menggabungkan 3 fungsi utama:

    1. Early Stopping manual — menghentikan training jika val_loss
       tidak membaik selama `patience` epoch berturut-turut.
    2. Learning Rate Scheduler — mengurangi learning rate sebesar
       `lr_factor` jika val_loss tidak membaik selama `lr_patience` epoch.
    3. CSV Logger — mencatat metrik training per epoch ke file CSV
       untuk analisis dan dokumentasi.

    Parameter:
    ----------
    patience : int
        Jumlah epoch tanpa perbaikan val_loss sebelum training dihentikan.
    lr_patience : int
        Jumlah epoch tanpa perbaikan val_loss sebelum LR diturunkan.
    lr_factor : float
        Faktor pengali untuk menurunkan learning rate (misal 0.5 = setengah).
    min_lr : float
        Batas minimum learning rate.
    log_path : str
        Path file CSV untuk menyimpan log training.
    """

    def __init__(self, patience=5, lr_patience=3, lr_factor=0.5,
                 min_lr=1e-6, log_path='training_log.csv'):
        super().__init__()
        self.patience = patience
        self.lr_patience = lr_patience
        self.lr_factor = lr_factor
        self.min_lr = min_lr
        self.log_path = log_path

        # Internal state
        self.best_val_loss = np.inf
        self.wait_stop = 0      # counter for early stopping
        self.wait_lr = 0        # counter for LR reduction
        self.best_weights = None
        self.stopped_epoch = 0

    def on_train_begin(self, logs=None):
        """Inisialisasi file log CSV di awal training."""
        with open(self.log_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['epoch', 'loss', 'accuracy', 'val_loss',
                             'val_accuracy', 'learning_rate'])
        print(f"  [CustomCallback] Training log -> {self.log_path}")

    def on_epoch_end(self, epoch, logs=None):
        """Dijalankan di akhir setiap epoch."""
        current_val_loss = logs.get('val_loss')
        current_lr = float(self.model.optimizer.learning_rate)

        # --- CSV Logger ---
        with open(self.log_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                epoch + 1,
                f"{logs.get('loss', 0):.4f}",
                f"{logs.get('accuracy', 0):.4f}",
                f"{current_val_loss:.4f}",
                f"{logs.get('val_accuracy', 0):.4f}",
                f"{current_lr:.2e}"
            ])

        # --- Cek perbaikan ---
        if current_val_loss < self.best_val_loss:
            self.best_val_loss = current_val_loss
            self.best_weights = self.model.get_weights()
            self.wait_stop = 0
            self.wait_lr = 0
        else:
            self.wait_stop += 1
            self.wait_lr += 1

            # --- Learning Rate Scheduler ---
            if self.wait_lr >= self.lr_patience:
                new_lr = max(current_lr * self.lr_factor, self.min_lr)
                if new_lr < current_lr:
                    self.model.optimizer.learning_rate.assign(new_lr)
                    print(f"  [CustomCallback] Epoch {epoch+1}: "
                          f"LR reduced {current_lr:.2e} -> {new_lr:.2e}")
                self.wait_lr = 0

            # --- Early Stopping ---
            if self.wait_stop >= self.patience:
                self.stopped_epoch = epoch + 1
                self.model.stop_training = True
                print(f"  [CustomCallback] Early stopping at epoch {epoch+1} "
                      f"(best val_loss: {self.best_val_loss:.4f})")

    def on_train_end(self, logs=None):
        """Restore best weights setelah training selesai."""
        if self.best_weights is not None:
            self.model.set_weights(self.best_weights)
            print(f"  [CustomCallback] Restored best weights "
                  f"(val_loss: {self.best_val_loss:.4f})")


# ============================================================
# 6. Build Model (TensorFlow Functional API — WAJIB)
# ============================================================
print("[5/6] Building model (TF Functional API)...")

inputs = tf.keras.Input(shape=(3,), name='student_features')

x = tf.keras.layers.Dense(128, activation='relu', name='dense_1')(inputs)
x = tf.keras.layers.BatchNormalization(name='bn_1')(x)
x = tf.keras.layers.Dropout(0.3, name='dropout_1')(x)

x = tf.keras.layers.Dense(64, activation='relu', name='dense_2')(x)
x = tf.keras.layers.BatchNormalization(name='bn_2')(x)
x = tf.keras.layers.Dropout(0.2, name='dropout_2')(x)

x = tf.keras.layers.Dense(32, activation='relu', name='dense_3')(x)
x = tf.keras.layers.BatchNormalization(name='bn_3')(x)

outputs = tf.keras.layers.Dense(NUM_CLASSES, activation='softmax', name='grade_output')(x)

model = tf.keras.Model(inputs=inputs, outputs=outputs, name='student_grade_classifier')

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()
print()

# ============================================================
# 7. Training
# ============================================================
print("[6/6] Training model...")
log_csv_path = os.path.join(ARTIFACTS_DIR, 'training_log.csv')

custom_callback = TrainingMonitorCallback(
    patience=5,
    lr_patience=3,
    lr_factor=0.5,
    min_lr=1e-6,
    log_path=log_csv_path
)

history = model.fit(
    X_train_scaled, y_train,
    validation_data=(X_val_scaled, y_val),
    epochs=50,
    batch_size=512,
    class_weight=class_weight_dict,
    callbacks=[custom_callback],
    verbose=1
)
print()

# ============================================================
# 8. Evaluation
# ============================================================
print("=" * 60)
print("EVALUATION RESULTS")
print("=" * 60)

# Prediksi pada test set
y_pred_proba = model.predict(X_test_scaled)
y_pred = np.argmax(y_pred_proba, axis=1)

# Classification Report
target_names = [INT_TO_GRADE[i] for i in range(NUM_CLASSES)]
report = classification_report(y_test, y_pred, target_names=target_names, digits=4)
print("\nClassification Report:")
print(report)

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred)
print("Confusion Matrix:")
print(cm)

# Overall accuracy
acc = accuracy_score(y_test, y_pred)
print(f"\nOverall Test Accuracy: {acc:.4f}")

# Simpan classification report ke file
report_dict = classification_report(y_test, y_pred, target_names=target_names, output_dict=True)
report_path = os.path.join(ARTIFACTS_DIR, 'evaluation_report.json')
with open(report_path, 'w') as f:
    json.dump(report_dict, f, indent=2)
print(f"Evaluation report saved: {report_path}")

# Plot Confusion Matrix
fig, ax = plt.subplots(figsize=(8, 6))
im = ax.imshow(cm, interpolation='nearest', cmap='Blues')
ax.figure.colorbar(im, ax=ax)
ax.set(xticks=range(NUM_CLASSES), yticks=range(NUM_CLASSES),
       xticklabels=target_names, yticklabels=target_names,
       ylabel='Label Aktual', xlabel='Label Prediksi',
       title='Confusion Matrix — Student Grade Classifier')
for i in range(NUM_CLASSES):
    for j in range(NUM_CLASSES):
        ax.text(j, i, format(cm[i, j], 'd'),
                ha='center', va='center',
                color='white' if cm[i, j] > cm.max() / 2 else 'black')
plt.tight_layout()
cm_path = os.path.join(ARTIFACTS_DIR, 'confusion_matrix.png')
plt.savefig(cm_path, dpi=150)
print(f"Confusion matrix plot saved: {cm_path}")

# Plot Training History
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.plot(history.history['loss'], label='Train Loss')
ax1.plot(history.history['val_loss'], label='Val Loss')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Loss')
ax1.set_title('Training & Validation Loss')
ax1.legend()

ax2.plot(history.history['accuracy'], label='Train Accuracy')
ax2.plot(history.history['val_accuracy'], label='Val Accuracy')
ax2.set_xlabel('Epoch')
ax2.set_ylabel('Accuracy')
ax2.set_title('Training & Validation Accuracy')
ax2.legend()

plt.tight_layout()
hist_path = os.path.join(ARTIFACTS_DIR, 'training_history.png')
plt.savefig(hist_path, dpi=150)
print(f"Training history plot saved: {hist_path}")

# ============================================================
# 9. Export SavedModel (WAJIB — tf.saved_model.save)
# ============================================================
print()
print("=" * 60)
print("EXPORTING MODEL")
print("=" * 60)

tf.saved_model.save(model, SAVED_MODEL_DIR)
print(f"SavedModel exported to: {SAVED_MODEL_DIR}")

# Juga simpan sebagai .keras untuk kemudahan
keras_path = os.path.join(MODEL_DIR, 'student_grade_classifier.keras')
model.save(keras_path)
print(f"Keras model saved to : {keras_path}")

print()
print("=" * 60)
print("TRAINING COMPLETE!")
print("=" * 60)
