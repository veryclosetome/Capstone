/**
 * Browser AI Page — On-Device Inference
 * ========================================
 * Melakukan inference neural network langsung di browser (on-device)
 * tanpa mengirim data ke server.
 *
 * Pipeline:
 * 1. Load model weights + scaler params dari API (sekali saja)
 * 2. StandardScaler normalization di JavaScript
 * 3. Forward pass neural network (Dense + BatchNorm + ReLU + Softmax)
 * 4. Output prediksi grade
 */

import { getModelScaler } from '../api.js';
import { showToast } from '../components/toast.js';

let modelData = null;
let isLoaded = false;

export async function renderBrowserAIPage(container) {
    container.innerHTML = `
    <section class="page-section" style="padding-top: 5rem;">
        <div class="section-header">
            <h2>🤖 Browser AI — On-Device Inference</h2>
            <p>Prediksi grade langsung di browser tanpa mengirim data ke server. Model berjalan sepenuhnya di perangkat Anda.</p>
        </div>

        <div class="card-grid">
            <!-- Status & Input -->
            <div class="glass-card glow-hover">
                <div class="card-header">
                    <h2>⚡ Prediksi Lokal</h2>
                    <p class="card-desc">Data tidak dikirim ke server — semua komputasi terjadi di browser Anda.</p>
                </div>

                <!-- Status -->
                <div class="browser-ai-status loading" id="ai-status">
                    <span class="status-dot"></span>
                    <span id="ai-status-text">Memuat model weights...</span>
                </div>

                <!-- Form -->
                <form id="browser-ai-form">
                    <div class="form-group">
                        <label for="bai-study">
                            <span class="label-icon">📚</span>
                            Jam Belajar Mandiri / Minggu
                        </label>
                        <div class="input-wrapper">
                            <input type="range" id="bai-study-slider" min="0" max="40" step="0.5" value="15">
                            <div class="input-row">
                                <input type="number" id="bai-study" min="0" max="40" step="0.5" value="15" required>
                                <span class="input-unit">jam</span>
                            </div>
                        </div>
                    </div>

                    <div class="form-group">
                        <label for="bai-attendance">
                            <span class="label-icon">📋</span>
                            Persentase Kehadiran
                        </label>
                        <div class="input-wrapper">
                            <input type="range" id="bai-attendance-slider" min="50" max="100" step="0.5" value="85">
                            <div class="input-row">
                                <input type="number" id="bai-attendance" min="50" max="100" step="0.5" value="85" required>
                                <span class="input-unit">%</span>
                            </div>
                        </div>
                    </div>

                    <div class="form-group">
                        <label for="bai-participation">
                            <span class="label-icon">🙋</span>
                            Skor Partisipasi Kelas
                        </label>
                        <div class="input-wrapper">
                            <input type="range" id="bai-participation-slider" min="0" max="10" step="0.1" value="6">
                            <div class="input-row">
                                <input type="number" id="bai-participation" min="0" max="10" step="0.1" value="6" required>
                                <span class="input-unit">/ 10</span>
                            </div>
                        </div>
                    </div>

                    <button type="submit" class="btn btn-primary btn-lg" id="bai-predict-btn" disabled>
                        <span class="btn-text">⚡ Prediksi di Browser</span>
                        <span class="btn-loader"></span>
                    </button>
                </form>
            </div>

            <!-- Result -->
            <div class="glass-card result-card glow-hover">
                <div class="card-header">
                    <h2>🎯 Hasil (On-Device)</h2>
                </div>

                <div class="result-empty" id="bai-empty">
                    <div class="empty-icon">🧠</div>
                    <p>Model neural network berjalan langsung di browser Anda menggunakan JavaScript.</p>
                </div>

                <div class="result-content" id="bai-result" style="display:none;">
                    <div class="grade-display">
                        <div class="grade-letter" id="bai-grade-letter">A</div>
                        <div class="grade-info">
                            <div class="grade-desc" id="bai-grade-desc">—</div>
                            <div class="grade-confidence" id="bai-grade-conf">—</div>
                        </div>
                    </div>
                    <div class="probability-section">
                        <h3>Distribusi Probabilitas</h3>
                        <div class="probability-bars" id="bai-prob-bars"></div>
                    </div>
                    <div style="margin-top:1rem; padding:0.5rem 0.75rem; background:rgba(34,197,94,0.08); border-radius:var(--radius-xs); font-size:0.75rem; color:var(--success);">
                        ✅ Diprediksi sepenuhnya di browser — <span id="bai-time">0</span>ms
                    </div>
                </div>
            </div>
        </div>

        <!-- Info Box -->
        <div class="glass-card" style="margin-top:1.5rem;">
            <div class="card-header">
                <h2>ℹ️ Bagaimana Ini Bekerja?</h2>
            </div>
            <div class="info-card">
                <p><strong>On-Device Inference</strong> berarti model AI berjalan sepenuhnya di browser Anda tanpa mengirim data ke server.</p>
                <br>
                <p>Prosesnya:</p>
                <ol style="margin-left:1.25rem; margin-top:0.5rem; line-height:1.8;">
                    <li><strong>Load Weights</strong> — Weights neural network (251 KB) dimuat dari server sekali saja.</li>
                    <li><strong>StandardScaler</strong> — Input dinormalisasi menggunakan mean & scale dari training data.</li>
                    <li><strong>Forward Pass</strong> — Komputasi layer-by-layer: Dense (matrix multiply + bias), BatchNorm, ReLU, dan Softmax.</li>
                    <li><strong>Decode Output</strong> — Probabilitas 5 kelas (A/B/C/D/F) didekode menjadi prediksi final.</li>
                </ol>
                <br>
                <p>Keuntungan: <strong>Privasi data terjaga</strong> (data tidak meninggalkan perangkat), <strong>latensi rendah</strong> (tanpa network roundtrip), dan bisa bekerja <strong>offline</strong> setelah weights dimuat.</p>
            </div>
        </div>
    </section>
    `;

    // Slider sync
    setupSync('bai-study-slider', 'bai-study');
    setupSync('bai-attendance-slider', 'bai-attendance');
    setupSync('bai-participation-slider', 'bai-participation');

    // Form submit
    document.getElementById('browser-ai-form').addEventListener('submit', handleBrowserPredict);

    // Load model weights
    await loadModelWeights();
}

function setupSync(sliderId, inputId) {
    const slider = document.getElementById(sliderId);
    const input = document.getElementById(inputId);
    if (!slider || !input) return;
    slider.addEventListener('input', () => { input.value = slider.value; });
    input.addEventListener('input', () => { slider.value = input.value; });
}

// ============================================================
// Load Model Weights from API
// ============================================================
async function loadModelWeights() {
    const statusEl = document.getElementById('ai-status');
    const statusText = document.getElementById('ai-status-text');
    const btn = document.getElementById('bai-predict-btn');

    try {
        modelData = await getModelScaler();

        if (!modelData.weights || !modelData.weights.layers) {
            throw new Error('Model weights tidak tersedia. Jalankan scripts/export_weights.py terlebih dahulu.');
        }

        isLoaded = true;
        statusEl.className = 'browser-ai-status';
        statusText.textContent = `Model loaded! ${modelData.weights.layers.length} layers siap untuk inference.`;
        btn.disabled = false;
        showToast('Model weights berhasil dimuat ke browser.', 'success');

    } catch (err) {
        statusEl.className = 'browser-ai-status error';
        statusText.textContent = `Gagal memuat model: ${err.message}`;
        showToast(`Gagal load model: ${err.message}`, 'error');
    }
}

// ============================================================
// Handle Browser Prediction
// ============================================================
async function handleBrowserPredict(e) {
    e.preventDefault();
    if (!isLoaded || !modelData) return;

    const studyHours = parseFloat(document.getElementById('bai-study').value);
    const attendance = parseFloat(document.getElementById('bai-attendance').value);
    const participation = parseFloat(document.getElementById('bai-participation').value);

    const startTime = performance.now();

    try {
        // 1. StandardScaler normalization
        const scaler = modelData.scaler;
        const input = [
            (studyHours - scaler.mean[0]) / scaler.scale[0],
            (attendance - scaler.mean[1]) / scaler.scale[1],
            (participation - scaler.mean[2]) / scaler.scale[2],
        ];

        // 2. Forward pass through all layers
        let x = input;
        const layers = modelData.weights.layers;

        for (const layer of layers) {
            if (layer.type === 'Dense') {
                x = denseForward(x, layer.weights[0].data, layer.weights[1].data);
                // Apply ReLU for hidden layers (not last layer)
                if (layer.name !== 'grade_output') {
                    x = relu(x);
                }
            } else if (layer.type === 'BatchNormalization') {
                // BN weights: [gamma, beta, moving_mean, moving_variance]
                x = batchNormForward(
                    x,
                    layer.weights[0].data, // gamma
                    layer.weights[1].data, // beta
                    layer.weights[2].data, // moving_mean
                    layer.weights[3].data  // moving_variance
                );
            }
            // Dropout — skip during inference (no-op)
        }

        // 3. Softmax on output
        const probabilities = softmax(x);

        const elapsed = (performance.now() - startTime).toFixed(1);

        // 4. Decode
        const gradeMap = modelData.grade_mapping || { 0: 'F', 1: 'D', 2: 'C', 3: 'B', 4: 'A' };
        const descriptions = modelData.grade_descriptions || {};
        let maxIdx = 0;
        for (let i = 1; i < probabilities.length; i++) {
            if (probabilities[i] > probabilities[maxIdx]) maxIdx = i;
        }

        const predictedGrade = gradeMap[maxIdx] || '?';
        const confidence = probabilities[maxIdx];

        // Display result
        displayBrowserResult(predictedGrade, descriptions[predictedGrade] || '', confidence, probabilities, gradeMap, elapsed);

    } catch (err) {
        showToast(`Browser inference error: ${err.message}`, 'error');
    }
}

// ============================================================
// Neural Network Operations (Pure JavaScript)
// ============================================================

/** Dense layer: output = input × W + b */
function denseForward(input, weights, bias) {
    // weights shape: [input_dim, output_dim] (stored as 2D array)
    const outputDim = bias.length;
    const result = new Array(outputDim).fill(0);

    for (let j = 0; j < outputDim; j++) {
        let sum = bias[j];
        for (let i = 0; i < input.length; i++) {
            sum += input[i] * weights[i][j];
        }
        result[j] = sum;
    }
    return result;
}

/** BatchNormalization: output = gamma * (x - mean) / sqrt(var + eps) + beta */
function batchNormForward(input, gamma, beta, movingMean, movingVariance) {
    const eps = 1e-3; // Keras default epsilon
    const result = new Array(input.length);
    for (let i = 0; i < input.length; i++) {
        const normalized = (input[i] - movingMean[i]) / Math.sqrt(movingVariance[i] + eps);
        result[i] = gamma[i] * normalized + beta[i];
    }
    return result;
}

/** ReLU activation */
function relu(input) {
    return input.map(x => Math.max(0, x));
}

/** Softmax activation */
function softmax(input) {
    const max = Math.max(...input);
    const exps = input.map(x => Math.exp(x - max));
    const sum = exps.reduce((a, b) => a + b, 0);
    return exps.map(e => e / sum);
}

// ============================================================
// Display Browser Result
// ============================================================
function displayBrowserResult(grade, description, confidence, probabilities, gradeMap, elapsed) {
    document.getElementById('bai-empty').style.display = 'none';
    document.getElementById('bai-result').style.display = 'block';

    const letterEl = document.getElementById('bai-grade-letter');
    letterEl.textContent = grade;
    letterEl.className = `grade-letter grade-${grade}`;

    document.getElementById('bai-grade-desc').textContent = description;
    document.getElementById('bai-grade-conf').textContent =
        `Confidence: ${(confidence * 100).toFixed(1)}%`;
    document.getElementById('bai-time').textContent = elapsed;

    // Probability bars
    const barsContainer = document.getElementById('bai-prob-bars');
    barsContainer.innerHTML = '';
    const grades = ['A', 'B', 'C', 'D', 'F'];
    const gradeToIdx = { F: 0, D: 1, C: 2, B: 3, A: 4 };

    grades.forEach(g => {
        const idx = gradeToIdx[g];
        const prob = probabilities[idx] || 0;
        const pct = (prob * 100).toFixed(1);

        const row = document.createElement('div');
        row.className = 'prob-row';
        row.innerHTML = `
            <span class="prob-label">${g}</span>
            <div class="prob-bar-track">
                <div class="prob-bar-fill grade-${g}" style="width: 0%"></div>
            </div>
            <span class="prob-value">${pct}%</span>
        `;
        barsContainer.appendChild(row);

        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                row.querySelector('.prob-bar-fill').style.width = `${pct}%`;
            });
        });
    });
}
