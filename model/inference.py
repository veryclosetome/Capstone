"""
Sprint 3 — AI Engineer: Inference Script
==========================================
Kode inference siap pakai untuk model Student Grade Classifier.
Pipeline: load model → preprocessing input → predict → decode output

Penggunaan:
    python inference.py
    
    Atau impor sebagai modul:
        from inference import predict_grade
        result = predict_grade(study_hours=15.0, attendance=85.0, participation=7.0)
"""

import os
import json
import numpy as np
import tensorflow as tf

# ============================================================
# Konfigurasi Path
# ============================================================
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
SAVED_MODEL_DIR = os.path.join(MODEL_DIR, 'saved_model')
SCALER_PATH = os.path.join(MODEL_DIR, 'artifacts', 'scaler_params.json')

# Label mapping
INT_TO_GRADE = {0: 'F', 1: 'D', 2: 'C', 3: 'B', 4: 'A'}
GRADE_DESCRIPTION = {
    'A': 'Sangat Memuaskan (Skor 85-100)',
    'B': 'Memuaskan (Skor 70-85)',
    'C': 'Cukup (Skor 55-70)',
    'D': 'Lulus Minimal (Skor 40-55)',
    'F': 'Tidak Lulus / Gagal (Skor < 40)'
}


def load_model():
    """Load SavedModel dari direktori."""
    print(f"Loading model from: {SAVED_MODEL_DIR}")
    model = tf.saved_model.load(SAVED_MODEL_DIR)
    return model


def load_scaler_params():
    """Load parameter StandardScaler yang disimpan saat training."""
    with open(SCALER_PATH, 'r') as f:
        params = json.load(f)
    return params


def preprocess_input(study_hours, attendance, participation, scaler_params):
    """
    Preprocessing input sesuai pipeline training.
    
    Parameters:
    -----------
    study_hours : float
        Jam belajar mandiri per minggu (0.0 - 40.0)
    attendance : float
        Persentase kehadiran (50.0 - 100.0)
    participation : float
        Skor partisipasi kelas (0.0 - 10.0)
    scaler_params : dict
        Parameter StandardScaler (mean, scale)
    
    Returns:
    --------
    np.ndarray : Input yang sudah di-scale, shape (1, 3)
    """
    raw_input = np.array([[study_hours, attendance, participation]], dtype=np.float32)
    
    mean = np.array(scaler_params['mean'], dtype=np.float32)
    scale = np.array(scaler_params['scale'], dtype=np.float32)
    
    scaled_input = (raw_input - mean) / scale
    return scaled_input


def predict_grade(study_hours, attendance, participation):
    """
    Fungsi utama inference: dari input mentah ke prediksi grade.
    
    Parameters:
    -----------
    study_hours : float
        Jam belajar mandiri per minggu
    attendance : float
        Persentase kehadiran
    participation : float
        Skor partisipasi kelas
    
    Returns:
    --------
    dict : {
        'predicted_grade': str,
        'description': str,
        'confidence': float,
        'all_probabilities': dict
    }
    """
    # 1. Load model & scaler
    model = load_model()
    scaler_params = load_scaler_params()
    
    # 2. Preprocess
    scaled_input = preprocess_input(study_hours, attendance, participation, scaler_params)
    
    # 3. Predict
    input_tensor = tf.constant(scaled_input)
    
    # SavedModel menggunakan serving signature
    infer = model.signatures['serving_default']
    output = infer(inputs=input_tensor)
    
    # Ambil output tensor (nama key bisa bervariasi)
    output_key = list(output.keys())[0]
    probabilities = output[output_key].numpy()[0]
    
    # 4. Decode output
    predicted_class = int(np.argmax(probabilities))
    predicted_grade = INT_TO_GRADE[predicted_class]
    confidence = float(probabilities[predicted_class])
    
    all_probs = {INT_TO_GRADE[i]: float(probabilities[i]) 
                 for i in range(len(probabilities))}
    
    return {
        'predicted_grade': predicted_grade,
        'description': GRADE_DESCRIPTION[predicted_grade],
        'confidence': confidence,
        'all_probabilities': all_probs
    }


# ============================================================
# Contoh Penggunaan & Self-Test
# ============================================================
if __name__ == '__main__':
    print("=" * 60)
    print("Student Grade Classifier — Inference Demo")
    print("=" * 60)
    
    # Contoh input/output yang jelas
    test_cases = [
        {
            'desc': 'Siswa Rajin (ekspektasi Grade A)',
            'study_hours': 25.0,
            'attendance': 95.0,
            'participation': 8.5
        },
        {
            'desc': 'Siswa Rata-rata (ekspektasi Grade B/C)',
            'study_hours': 12.0,
            'attendance': 75.0,
            'participation': 5.0
        },
        {
            'desc': 'Siswa Kurang Aktif (ekspektasi Grade D/F)',
            'study_hours': 3.0,
            'attendance': 55.0,
            'participation': 2.0
        }
    ]
    
    # Load model & scaler sekali saja
    model = load_model()
    scaler_params = load_scaler_params()
    
    for i, tc in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i}: {tc['desc']} ---")
        print(f"  Input:")
        print(f"    weekly_self_study_hours : {tc['study_hours']}")
        print(f"    attendance_percentage   : {tc['attendance']}")
        print(f"    class_participation     : {tc['participation']}")
        
        # Preprocess
        scaled = preprocess_input(
            tc['study_hours'], tc['attendance'], tc['participation'], scaler_params
        )
        
        # Predict
        input_tensor = tf.constant(scaled)
        infer = model.signatures['serving_default']
        output = infer(inputs=input_tensor)
        output_key = list(output.keys())[0]
        probs = output[output_key].numpy()[0]
        
        pred_class = int(np.argmax(probs))
        pred_grade = INT_TO_GRADE[pred_class]
        conf = float(probs[pred_class])
        
        print(f"  Output:")
        print(f"    Predicted Grade : {pred_grade} ({GRADE_DESCRIPTION[pred_grade]})")
        print(f"    Confidence      : {conf:.2%}")
        print(f"    All Probabilities:")
        for cls_idx in sorted(INT_TO_GRADE.keys(), reverse=True):
            grade = INT_TO_GRADE[cls_idx]
            prob = probs[cls_idx]
            bar = '#' * int(prob * 30)
            print(f"      {grade}: {prob:.4f} {bar}")
    
    print()
    print("=" * 60)
    print("Inference test complete!")
    print("=" * 60)
