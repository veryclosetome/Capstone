/**
 * API Service Layer
 * ==================
 * Centralized module untuk semua networking calls ke backend RESTful API.
 * Menggunakan Fetch API dengan proper error handling.
 */

const API_BASE = '/api';

// ============================================================
// Helper — fetch wrapper dengan error handling
// ============================================================
async function request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
        ...options,
    };

    try {
        const response = await fetch(url, config);

        if (!response.ok) {
            let errorMsg = `HTTP ${response.status}`;
            try {
                const errorData = await response.json();
                errorMsg = errorData.detail || errorMsg;
            } catch { /* ignore parse errors */ }
            throw new Error(errorMsg);
        }

        // Handle 204 No Content
        if (response.status === 204) return null;

        return await response.json();
    } catch (err) {
        if (err.name === 'TypeError' && err.message.includes('fetch')) {
            throw new Error('Tidak dapat terhubung ke server. Pastikan API berjalan di port 8000.');
        }
        throw err;
    }
}

// ============================================================
// Health Check
// ============================================================
export async function checkHealth() {
    return request('/health');
}

// ============================================================
// Predictions CRUD
// ============================================================

/** POST /api/predictions — Buat prediksi baru */
export async function createPrediction(studyHours, attendance, participation) {
    return request('/predictions', {
        method: 'POST',
        body: JSON.stringify({
            weekly_self_study_hours: studyHours,
            attendance_percentage: attendance,
            class_participation: participation,
        }),
    });
}

/** GET /api/predictions — Ambil semua riwayat prediksi */
export async function getPredictions({ grade = null, limit = 50, offset = 0 } = {}) {
    const params = new URLSearchParams();
    if (grade) params.set('grade', grade);
    params.set('limit', limit);
    params.set('offset', offset);
    return request(`/predictions?${params.toString()}`);
}

/** GET /api/predictions/:id — Ambil detail 1 prediksi */
export async function getPrediction(id) {
    return request(`/predictions/${id}`);
}

/** PUT /api/predictions/:id — Update catatan prediksi */
export async function updatePrediction(id, notes, studentName = '') {
    return request(`/predictions/${id}`, {
        method: 'PUT',
        body: JSON.stringify({ notes, student_name: studentName }),
    });
}

/** DELETE /api/predictions/:id — Hapus 1 prediksi */
export async function deletePrediction(id) {
    return request(`/predictions/${id}`, { method: 'DELETE' });
}

/** DELETE /api/predictions — Hapus semua prediksi */
export async function deleteAllPredictions() {
    return request('/predictions', { method: 'DELETE' });
}

// ============================================================
// Student Stats
// ============================================================

/** GET /api/students/stats */
export async function getStudentStats() {
    return request('/students/stats');
}

// ============================================================
// Model Info
// ============================================================

/** GET /api/model/info */
export async function getModelInfo() {
    return request('/model/info');
}

/** GET /api/model/scaler — Untuk on-device browser inference */
export async function getModelScaler() {
    return request('/model/scaler');
}
