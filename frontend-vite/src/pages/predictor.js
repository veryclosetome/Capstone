/**
 * Predictor Page
 * ===============
 * Form input 3 fitur → POST /api/predictions → tampilkan hasil.
 */

import { createPrediction } from '../api.js';
import { showToast } from '../components/toast.js';

export async function renderPredictorPage(container) {
    container.innerHTML = `
    <!-- Hero -->
    <header class="hero" id="hero-section">
        <div class="hero-content">
            <div class="hero-badge">
                <span class="hero-badge-dot"></span>
                AI-Powered Prediction
            </div>
            <h1>Prediksi Grade Siswa</h1>
            <p class="hero-subtitle">Masukkan data perilaku akademis dan dapatkan prediksi grade secara instan menggunakan model Deep Learning.</p>
        </div>
        <div class="hero-glow"></div>
    </header>

    <section class="page-section" id="predictor-section">
        <div class="card-grid">
            <!-- Input Form Card -->
            <div class="glass-card glow-hover" id="input-card">
                <div class="card-header">
                    <h2>Input Data Siswa</h2>
                    <p class="card-desc">Masukkan ketiga fitur berikut untuk memprediksi grade.</p>
                </div>
                <form id="prediction-form">
                    <div class="form-group">
                        <label for="study-hours">
                            Jam Belajar Mandiri / Minggu
                        </label>
                        <div class="input-wrapper">
                            <input type="range" id="study-hours-slider" min="0" max="40" step="0.5" value="15">
                            <div class="input-row">
                                <input type="number" id="study-hours" name="study_hours" min="0" max="40" step="0.5" value="15" required>
                                <span class="input-unit">jam</span>
                            </div>
                        </div>
                        <div class="input-hint">Rentang: 0 - 40 jam</div>
                    </div>

                    <div class="form-group">
                        <label for="attendance">
                            Persentase Kehadiran
                        </label>
                        <div class="input-wrapper">
                            <input type="range" id="attendance-slider" min="50" max="100" step="0.5" value="85">
                            <div class="input-row">
                                <input type="number" id="attendance" name="attendance" min="50" max="100" step="0.5" value="85" required>
                                <span class="input-unit">%</span>
                            </div>
                        </div>
                        <div class="input-hint">Rentang: 50% - 100%</div>
                    </div>

                    <div class="form-group">
                        <label for="participation">
                            Skor Partisipasi Kelas
                        </label>
                        <div class="input-wrapper">
                            <input type="range" id="participation-slider" min="0" max="10" step="0.1" value="6">
                            <div class="input-row">
                                <input type="number" id="participation" name="participation" min="0" max="10" step="0.1" value="6" required>
                                <span class="input-unit">/ 10</span>
                            </div>
                        </div>
                        <div class="input-hint">Rentang: 0 - 10</div>
                    </div>

                    <button type="submit" class="btn btn-primary btn-lg" id="predict-btn">
                        <span class="btn-text">Prediksi Grade</span>
                        <span class="btn-loader"></span>
                    </button>
                </form>
            </div>

            <!-- Result Card -->
            <div class="glass-card result-card glow-hover" id="result-card">
                <div class="card-header">
                    <h2>Hasil Prediksi</h2>
                </div>

                <!-- Empty State -->
                <div class="result-empty" id="result-empty">
                    <p>Masukkan data siswa dan klik <strong>"Prediksi Grade"</strong> untuk melihat hasil.</p>
                </div>

                <!-- Result Content -->
                <div class="result-content" id="result-content" style="display:none;">
                    <div class="grade-display" id="grade-display">
                        <div class="grade-letter" id="grade-letter">A</div>
                        <div class="grade-info">
                            <div class="grade-desc" id="grade-desc">—</div>
                            <div class="grade-confidence" id="grade-confidence">—</div>
                        </div>
                    </div>
                    <div class="probability-section">
                        <h3>Distribusi Probabilitas</h3>
                        <div class="probability-bars" id="probability-bars"></div>
                    </div>
                </div>

                <!-- Error State -->
                <div class="result-error" id="result-error" style="display:none;">
                    <p id="error-message">Terjadi kesalahan.</p>
                </div>
            </div>
        </div>
    </section>
    `;

    // === Bind Events ===
    setupSliderSync('study-hours-slider', 'study-hours');
    setupSliderSync('attendance-slider', 'attendance');
    setupSliderSync('participation-slider', 'participation');

    const form = document.getElementById('prediction-form');
    form.addEventListener('submit', handlePrediction);
}

// ============================================================
// Slider ↔ Input Sync
// ============================================================
function setupSliderSync(sliderId, inputId) {
    const slider = document.getElementById(sliderId);
    const input = document.getElementById(inputId);
    if (!slider || !input) return;

    slider.addEventListener('input', () => { input.value = slider.value; });
    input.addEventListener('input', () => { slider.value = input.value; });
}

// ============================================================
// Handle Prediction Submit
// ============================================================
async function handlePrediction(e) {
    e.preventDefault();

    const studyHours = parseFloat(document.getElementById('study-hours').value);
    const attendance = parseFloat(document.getElementById('attendance').value);
    const participation = parseFloat(document.getElementById('participation').value);

    // Client-side validation
    if (isNaN(studyHours) || studyHours < 0 || studyHours > 40) {
        showError('Jam belajar harus antara 0 dan 40.');
        return;
    }
    if (isNaN(attendance) || attendance < 50 || attendance > 100) {
        showError('Persentase kehadiran harus antara 50 dan 100.');
        return;
    }
    if (isNaN(participation) || participation < 0 || participation > 10) {
        showError('Partisipasi kelas harus antara 0 dan 10.');
        return;
    }

    const btn = document.getElementById('predict-btn');
    btn.classList.add('loading');
    btn.disabled = true;

    try {
        const data = await createPrediction(studyHours, attendance, participation);
        displayResult(data.result);
        showToast('Prediksi berhasil! Data tersimpan di riwayat.', 'success');
    } catch (err) {
        showError(err.message || 'Gagal menghubungi server.');
        showToast(err.message, 'error');
    } finally {
        btn.classList.remove('loading');
        btn.disabled = false;
    }
}

// ============================================================
// Display Result
// ============================================================
function displayResult(result) {
    const resultEmpty = document.getElementById('result-empty');
    const resultContent = document.getElementById('result-content');
    const resultError = document.getElementById('result-error');

    resultEmpty.style.display = 'none';
    resultError.style.display = 'none';
    resultContent.style.display = 'block';

    // Grade letter
    const gradeLetter = document.getElementById('grade-letter');
    gradeLetter.textContent = result.predicted_grade;
    gradeLetter.className = `grade-letter grade-${result.predicted_grade}`;

    // Grade info
    document.getElementById('grade-desc').textContent = result.description;
    document.getElementById('grade-confidence').textContent =
        `Confidence: ${(result.confidence * 100).toFixed(1)}%`;

    // Probability bars
    const grades = ['A', 'B', 'C', 'D', 'F'];
    const barsContainer = document.getElementById('probability-bars');
    barsContainer.innerHTML = '';

    grades.forEach(grade => {
        const prob = result.probabilities[grade] || 0;
        const pct = (prob * 100).toFixed(1);

        const row = document.createElement('div');
        row.className = 'prob-row';
        row.innerHTML = `
            <span class="prob-label">${grade}</span>
            <div class="prob-bar-track">
                <div class="prob-bar-fill grade-${grade}" style="width: 0%"></div>
            </div>
            <span class="prob-value">${pct}%</span>
        `;
        barsContainer.appendChild(row);

        // Animate bar
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                row.querySelector('.prob-bar-fill').style.width = `${pct}%`;
            });
        });
    });
}

// ============================================================
// Show Error
// ============================================================
function showError(message) {
    const resultEmpty = document.getElementById('result-empty');
    const resultContent = document.getElementById('result-content');
    const resultError = document.getElementById('result-error');

    if (resultEmpty) resultEmpty.style.display = 'none';
    if (resultContent) resultContent.style.display = 'none';
    if (resultError) {
        resultError.style.display = 'flex';
        document.getElementById('error-message').textContent = message;
    }
}
