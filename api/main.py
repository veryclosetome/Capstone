"""
Sprint 4 — Full Stack: Enhanced RESTful API
=============================================
FastAPI backend dengan:
- Full CRUD untuk prediction history
- File-based JSON persistence (tanpa database)
- RESTful URL conventions (/api/predictions)
- Model inference via TensorFlow SavedModel
- Scaler params endpoint untuk on-device browser inference
"""

import os
import json
import uuid
import threading
from datetime import datetime, timezone

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import pandas as pd

# ============================================================
# Konfigurasi Path
# ============================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, 'model')
SAVED_MODEL_DIR = os.path.join(MODEL_DIR, 'saved_model')
SCALER_PATH = os.path.join(MODEL_DIR, 'artifacts', 'scaler_params.json')
EVAL_REPORT_PATH = os.path.join(MODEL_DIR, 'artifacts', 'evaluation_report.json')
CLEAN_DATA_PATH = os.path.join(BASE_DIR, 'data', 'clean', 'student_performance_clean.csv')
PREDICTIONS_FILE = os.path.join(BASE_DIR, 'data', 'predictions.json')
WEIGHTS_PATH = os.path.join(MODEL_DIR, 'artifacts', 'model_weights.json')
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend-vite', 'dist')

# Label mapping
INT_TO_GRADE = {0: 'F', 1: 'D', 2: 'C', 3: 'B', 4: 'A'}
GRADE_DESCRIPTION = {
    'A': 'Sangat Memuaskan (Skor 85-100)',
    'B': 'Memuaskan (Skor 70-85)',
    'C': 'Cukup (Skor 55-70)',
    'D': 'Lulus Minimal (Skor 40-55)',
    'F': 'Tidak Lulus / Gagal (Skor < 40)'
}

# ============================================================
# Load Model & Scaler saat Startup
# ============================================================
print("Loading SavedModel...")
model = tf.saved_model.load(SAVED_MODEL_DIR)
infer_fn = model.signatures['serving_default']
print("Model loaded successfully!")

with open(SCALER_PATH, 'r') as f:
    scaler_params = json.load(f)
scaler_mean = np.array(scaler_params['mean'], dtype=np.float32)
scaler_scale = np.array(scaler_params['scale'], dtype=np.float32)

# ============================================================
# File-based JSON Persistence (Thread-safe)
# ============================================================
_file_lock = threading.Lock()


def _load_predictions() -> list:
    """Load prediction history dari file JSON."""
    with _file_lock:
        if not os.path.exists(PREDICTIONS_FILE):
            return []
        try:
            with open(PREDICTIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, IOError):
            return []


def _save_predictions(predictions: list):
    """Simpan prediction history ke file JSON."""
    with _file_lock:
        os.makedirs(os.path.dirname(PREDICTIONS_FILE), exist_ok=True)
        with open(PREDICTIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(predictions, f, indent=2, ensure_ascii=False)


# ============================================================
# FastAPI App
# ============================================================
app = FastAPI(
    title="Student Grade Prediction API",
    description="RESTful API untuk memprediksi grade siswa menggunakan model Deep Learning, "
                "dengan riwayat prediksi (CRUD) dan persistence berbasis file JSON.",
    version="2.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# Pydantic Models
# ============================================================
class PredictionInput(BaseModel):
    """Schema input untuk prediksi grade."""
    weekly_self_study_hours: float = Field(
        ..., ge=0.0, le=40.0,
        description="Jam belajar mandiri per minggu (0-40)"
    )
    attendance_percentage: float = Field(
        ..., ge=50.0, le=100.0,
        description="Persentase kehadiran (50-100)"
    )
    class_participation: float = Field(
        ..., ge=0.0, le=10.0,
        description="Skor partisipasi kelas (0-10)"
    )


class PredictionUpdate(BaseModel):
    """Schema untuk update catatan prediksi."""
    notes: str = Field(
        ..., max_length=500,
        description="Catatan/komentar untuk prediksi ini"
    )
    student_name: str = Field(
        default="", max_length=100,
        description="Nama siswa (opsional)"
    )


class HealthResponse(BaseModel):
    """Schema response health check."""
    status: str
    model_loaded: bool
    tensorflow_version: str
    total_predictions: int


# ============================================================
# API Endpoints — RESTful Conventions
# ============================================================

# ----------------------------------------------------------
# GET /api/health — Health Check
# ----------------------------------------------------------
@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """
    Health check endpoint.
    Mengembalikan status API, informasi model, dan jumlah prediksi tersimpan.
    """
    predictions = _load_predictions()
    return HealthResponse(
        status="healthy",
        model_loaded=model is not None,
        tensorflow_version=tf.__version__,
        total_predictions=len(predictions)
    )


# ----------------------------------------------------------
# POST /api/predictions — Buat prediksi baru + simpan
# ----------------------------------------------------------
@app.post("/api/predictions", tags=["Predictions"], status_code=201)
def create_prediction(input_data: PredictionInput):
    """
    Buat prediksi grade baru dan simpan ke riwayat.

    - **weekly_self_study_hours**: Jam belajar mandiri per minggu (0-40)
    - **attendance_percentage**: Persentase kehadiran (50-100)
    - **class_participation**: Skor partisipasi kelas (0-10)
    """
    try:
        # 1. Preprocess — StandardScaler
        raw_input = np.array([[
            input_data.weekly_self_study_hours,
            input_data.attendance_percentage,
            input_data.class_participation
        ]], dtype=np.float32)

        scaled_input = (raw_input - scaler_mean) / scaler_scale

        # 2. Predict
        input_tensor = tf.constant(scaled_input)
        output = infer_fn(inputs=input_tensor)
        output_key = list(output.keys())[0]
        probabilities = output[output_key].numpy()[0]

        # 3. Decode
        predicted_class = int(np.argmax(probabilities))
        predicted_grade = INT_TO_GRADE[predicted_class]
        confidence = float(probabilities[predicted_class])

        all_probs = {
            INT_TO_GRADE[i]: round(float(probabilities[i]), 4)
            for i in range(len(probabilities))
        }

        # 4. Buat record prediksi
        prediction_record = {
            "id": str(uuid.uuid4()),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "input": {
                "weekly_self_study_hours": input_data.weekly_self_study_hours,
                "attendance_percentage": input_data.attendance_percentage,
                "class_participation": input_data.class_participation
            },
            "result": {
                "predicted_grade": predicted_grade,
                "description": GRADE_DESCRIPTION[predicted_grade],
                "confidence": round(confidence, 4),
                "probabilities": all_probs
            },
            "notes": "",
            "student_name": ""
        }

        # 5. Simpan ke file
        predictions = _load_predictions()
        predictions.insert(0, prediction_record)  # Terbaru di atas
        _save_predictions(predictions)

        return prediction_record

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# ----------------------------------------------------------
# GET /api/predictions — Ambil semua riwayat prediksi
# ----------------------------------------------------------
@app.get("/api/predictions", tags=["Predictions"])
def get_all_predictions(
    grade: str = Query(None, description="Filter by grade (A/B/C/D/F)"),
    limit: int = Query(50, ge=1, le=200, description="Jumlah maksimum hasil"),
    offset: int = Query(0, ge=0, description="Offset untuk paginasi")
):
    """
    Ambil semua riwayat prediksi dengan filter dan paginasi opsional.
    """
    predictions = _load_predictions()

    # Filter by grade
    if grade and grade.upper() in ('A', 'B', 'C', 'D', 'F'):
        predictions = [
            p for p in predictions
            if p.get('result', {}).get('predicted_grade') == grade.upper()
        ]

    total = len(predictions)
    paginated = predictions[offset:offset + limit]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": paginated
    }


# ----------------------------------------------------------
# GET /api/predictions/{id} — Ambil detail 1 prediksi
# ----------------------------------------------------------
@app.get("/api/predictions/{prediction_id}", tags=["Predictions"])
def get_prediction(prediction_id: str):
    """
    Ambil detail prediksi berdasarkan ID.
    """
    predictions = _load_predictions()
    for p in predictions:
        if p.get('id') == prediction_id:
            return p
    raise HTTPException(status_code=404, detail="Prediksi tidak ditemukan")


# ----------------------------------------------------------
# PUT /api/predictions/{id} — Update catatan prediksi
# ----------------------------------------------------------
@app.put("/api/predictions/{prediction_id}", tags=["Predictions"])
def update_prediction(prediction_id: str, update_data: PredictionUpdate):
    """
    Update catatan/notes pada prediksi tertentu.
    """
    predictions = _load_predictions()
    for i, p in enumerate(predictions):
        if p.get('id') == prediction_id:
            predictions[i]['notes'] = update_data.notes
            predictions[i]['student_name'] = update_data.student_name
            predictions[i]['updated_at'] = datetime.now(timezone.utc).isoformat()
            _save_predictions(predictions)
            return predictions[i]
    raise HTTPException(status_code=404, detail="Prediksi tidak ditemukan")


# ----------------------------------------------------------
# DELETE /api/predictions/{id} — Hapus 1 prediksi
# ----------------------------------------------------------
@app.delete("/api/predictions/{prediction_id}", tags=["Predictions"])
def delete_prediction(prediction_id: str):
    """
    Hapus prediksi tertentu dari riwayat.
    """
    predictions = _load_predictions()
    original_len = len(predictions)
    predictions = [p for p in predictions if p.get('id') != prediction_id]

    if len(predictions) == original_len:
        raise HTTPException(status_code=404, detail="Prediksi tidak ditemukan")

    _save_predictions(predictions)
    return {"message": "Prediksi berhasil dihapus", "id": prediction_id}


# ----------------------------------------------------------
# DELETE /api/predictions — Hapus semua prediksi
# ----------------------------------------------------------
@app.delete("/api/predictions", tags=["Predictions"])
def delete_all_predictions():
    """
    Hapus seluruh riwayat prediksi.
    """
    predictions = _load_predictions()
    count = len(predictions)
    _save_predictions([])
    return {"message": f"{count} prediksi berhasil dihapus", "deleted_count": count}


# ----------------------------------------------------------
# GET /api/students/stats — Statistik dataset
# ----------------------------------------------------------
@app.get("/api/students/stats", tags=["Data"])
def get_student_stats():
    """
    Mengembalikan statistik ringkasan dataset siswa.
    """
    try:
        df = pd.read_csv(CLEAN_DATA_PATH)

        stats = {
            "total_students": int(len(df)),
            "grade_distribution": df['grade'].value_counts().to_dict(),
            "averages": {
                "total_score": round(float(df['total_score'].mean()), 2),
                "attendance_percentage": round(float(df['attendance_percentage'].mean()), 2),
                "weekly_self_study_hours": round(float(df['weekly_self_study_hours'].mean()), 2),
                "class_participation": round(float(df['class_participation'].mean()), 2)
            },
            "ranges": {
                col: {
                    "min": round(float(df[col].min()), 2),
                    "max": round(float(df[col].max()), 2)
                }
                for col in ['weekly_self_study_hours', 'attendance_percentage',
                            'class_participation', 'total_score']
            }
        }
        return stats

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data error: {str(e)}")


# ----------------------------------------------------------
# GET /api/model/info — Info arsitektur & metrik model
# ----------------------------------------------------------
@app.get("/api/model/info", tags=["Model"])
def get_model_info():
    """
    Mengembalikan informasi arsitektur dan metrik evaluasi model.
    """
    try:
        eval_report = {}
        if os.path.exists(EVAL_REPORT_PATH):
            with open(EVAL_REPORT_PATH, 'r') as f:
                eval_report = json.load(f)

        return {
            "model_name": "Student Grade Classifier",
            "framework": f"TensorFlow {tf.__version__}",
            "architecture": "DNN (Functional API): Input(3) → Dense(128) → BN → Dropout → "
                            "Dense(64) → BN → Dropout → Dense(32) → BN → Dense(5, softmax)",
            "layers": [
                {"name": "Input", "shape": "(None, 3)", "params": 0},
                {"name": "Dense 1 (ReLU)", "shape": "(None, 128)", "params": 512},
                {"name": "BatchNorm 1", "shape": "(None, 128)", "params": 512},
                {"name": "Dropout 1 (0.3)", "shape": "(None, 128)", "params": 0},
                {"name": "Dense 2 (ReLU)", "shape": "(None, 64)", "params": 8256},
                {"name": "BatchNorm 2", "shape": "(None, 64)", "params": 256},
                {"name": "Dropout 2 (0.2)", "shape": "(None, 64)", "params": 0},
                {"name": "Dense 3 (ReLU)", "shape": "(None, 32)", "params": 2080},
                {"name": "BatchNorm 3", "shape": "(None, 32)", "params": 128},
                {"name": "Output (Softmax)", "shape": "(None, 5)", "params": 165},
            ],
            "total_params": 11909,
            "input_features": scaler_params['feature_names'],
            "output_classes": list(INT_TO_GRADE.values()),
            "training_config": {
                "optimizer": "Adam (lr=0.001)",
                "loss": "Sparse Categorical Crossentropy",
                "epochs_trained": 9,
                "batch_size": 512,
                "early_stopping_patience": 5,
                "lr_scheduler_patience": 3
            },
            "evaluation_metrics": eval_report
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model info error: {str(e)}")


# ----------------------------------------------------------
# GET /api/model/scaler — Parameter scaler untuk browser AI
# ----------------------------------------------------------
@app.get("/api/model/scaler", tags=["Model"])
def get_scaler_params():
    """
    Mengembalikan parameter StandardScaler + model weights
    untuk on-device inference di browser.
    """
    try:
        result = {"scaler": scaler_params}

        # Juga kirim model weights jika tersedia
        if os.path.exists(WEIGHTS_PATH):
            with open(WEIGHTS_PATH, 'r') as f:
                weights = json.load(f)
            result["weights"] = weights

        result["grade_mapping"] = INT_TO_GRADE
        result["grade_descriptions"] = GRADE_DESCRIPTION

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scaler error: {str(e)}")


# ----------------------------------------------------------
# GET / — Serve Front-End (Vite build)
# ----------------------------------------------------------
@app.get("/", tags=["Front-End"])
def serve_frontend():
    """Serve halaman utama front-end dari Vite build."""
    index_path = os.path.join(FRONTEND_DIR, 'index.html')
    if os.path.exists(index_path):
        return FileResponse(index_path)
    # Fallback ke frontend lama
    old_frontend = os.path.join(BASE_DIR, 'frontend', 'index.html')
    if os.path.exists(old_frontend):
        return FileResponse(old_frontend)
    raise HTTPException(status_code=404, detail="Frontend not found. Run 'npm run build' first.")


# Mount static assets dari Vite build
if os.path.exists(os.path.join(FRONTEND_DIR, 'assets')):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, 'assets')), name="assets")

# Fallback: mount old frontend statics
old_frontend_dir = os.path.join(BASE_DIR, 'frontend')
if os.path.exists(old_frontend_dir):
    app.mount("/static", StaticFiles(directory=old_frontend_dir), name="static")


# ============================================================
# Run Server
# ============================================================
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
