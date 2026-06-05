"""
Export Model Weights to JSON
==============================
Mengekstrak weights dari TensorFlow SavedModel/.keras
ke format JSON agar bisa digunakan untuk on-device inference
di browser (JavaScript forward pass).
"""

import os
import json
import numpy as np
import tensorflow as tf

# Konfigurasi
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(MODEL_DIR)
MODEL_DIR = os.path.join(BASE_DIR, 'model')
KERAS_MODEL_PATH = os.path.join(MODEL_DIR, 'student_grade_classifier.keras')
OUTPUT_PATH = os.path.join(MODEL_DIR, 'artifacts', 'model_weights.json')

print("=" * 60)
print("Export Model Weights to JSON")
print("=" * 60)

# Load model (keras format lebih mudah diekstrak)
print(f"Loading model from: {KERAS_MODEL_PATH}")
model = tf.keras.models.load_model(KERAS_MODEL_PATH)
model.summary()

# Ekstrak weights per layer
weights_data = {"layers": []}

for layer in model.layers:
    layer_weights = layer.get_weights()
    if len(layer_weights) == 0:
        continue  # Skip Input layer, Dropout (no weights)

    layer_info = {
        "name": layer.name,
        "type": layer.__class__.__name__,
        "weights": []
    }

    for i, w in enumerate(layer_weights):
        weight_entry = {
            "shape": list(w.shape),
            "data": w.tolist()
        }
        layer_info["weights"].append(weight_entry)

    weights_data["layers"].append(layer_info)
    print(f"  Extracted: {layer.name} ({layer.__class__.__name__}) - "
          f"{len(layer_weights)} weight arrays")

# Simpan ke JSON
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with open(OUTPUT_PATH, 'w') as f:
    json.dump(weights_data, f)

file_size = os.path.getsize(OUTPUT_PATH)
print(f"\nWeights exported to: {OUTPUT_PATH}")
print(f"File size: {file_size / 1024:.1f} KB")
print("=" * 60)
print("DONE!")
