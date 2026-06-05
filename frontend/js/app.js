/**
 * Student Grade Predictor — Application Logic
 * =============================================
 * Vanilla JavaScript (ES Modules) — TANPA module bundler.
 * Komunikasi front-end ↔ API menggunakan Fetch API.
 */

const API_BASE = window.location.origin;

// ============================================================
// DOM Elements
// ============================================================
const form = document.getElementById('prediction-form');
const predictBtn = document.getElementById('predict-btn');
const resultEmpty = document.getElementById('result-empty');
const resultContent = document.getElementById('result-content');
const resultError = document.getElementById('result-error');

const gradeLetter = document.getElementById('grade-letter');
const gradeDesc = document.getElementById('grade-desc');
const gradeConfidence = document.getElementById('grade-confidence');
const probabilityBars = document.getElementById('probability-bars');

// Input elements
const studyInput = document.getElementById('study-hours');
const studySlider = document.getElementById('study-hours-slider');
const attendanceInput = document.getElementById('attendance');
const attendanceSlider = document.getElementById('attendance-slider');
const participationInput = document.getElementById('participation');
const participationSlider = document.getElementById('participation-slider');

// Navigation
const navPredictor = document.getElementById('nav-predictor');
const navStats = document.getElementById('nav-stats');
const sectionPredictor = document.getElementById('predictor');
const sectionStats = document.getElementById('stats');

// ============================================================
// Slider ↔ Input Sync
// ============================================================
function syncInputs(slider, input) {
    slider.addEventListener('input', () => {
        input.value = slider.value;
    });
    input.addEventListener('input', () => {
        slider.value = input.value;
    });
}

syncInputs(studySlider, studyInput);
syncInputs(attendanceSlider, attendanceInput);
syncInputs(participationSlider, participationInput);

// ============================================================
// Navigation
// ============================================================
navPredictor.addEventListener('click', (e) => {
    e.preventDefault();
    showSection('predictor');
});

navStats.addEventListener('click', (e) => {
    e.preventDefault();
    showSection('stats');
    loadStats();
});

function showSection(name) {
    if (name === 'predictor') {
        sectionPredictor.style.display = 'block';
        sectionStats.style.display = 'none';
        navPredictor.classList.add('active');
        navStats.classList.remove('active');
    } else {
        sectionPredictor.style.display = 'none';
        sectionStats.style.display = 'block';
        navStats.classList.add('active');
        navPredictor.classList.remove('active');
    }
}

// ============================================================
// Prediction Form Submit
// ============================================================
form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const studyHours = parseFloat(studyInput.value);
    const attendance = parseFloat(attendanceInput.value);
    const participation = parseFloat(participationInput.value);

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

    // Show loading state
    predictBtn.classList.add('loading');
    predictBtn.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                weekly_self_study_hours: studyHours,
                attendance_percentage: attendance,
                class_participation: participation
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || `HTTP Error ${response.status}`);
        }

        const data = await response.json();
        displayResult(data);

    } catch (err) {
        showError(err.message || 'Gagal menghubungi server. Pastikan API berjalan.');
    } finally {
        predictBtn.classList.remove('loading');
        predictBtn.disabled = false;
    }
});

// ============================================================
// Display Prediction Result
// ============================================================
function displayResult(data) {
    // Hide empty & error, show result
    resultEmpty.style.display = 'none';
    resultError.style.display = 'none';
    resultContent.style.display = 'block';

    // Grade letter
    gradeLetter.textContent = data.predicted_grade;
    gradeLetter.className = `grade-letter grade-${data.predicted_grade}`;

    // Grade info
    gradeDesc.textContent = data.description;
    gradeConfidence.textContent = `Confidence: ${(data.confidence * 100).toFixed(1)}%`;

    // Probability bars
    const grades = ['A', 'B', 'C', 'D', 'F'];
    probabilityBars.innerHTML = '';

    grades.forEach(grade => {
        const prob = data.probabilities[grade] || 0;
        const percentage = (prob * 100).toFixed(1);

        const row = document.createElement('div');
        row.className = 'prob-row';
        row.innerHTML = `
            <span class="prob-label">${grade}</span>
            <div class="prob-bar-track">
                <div class="prob-bar-fill grade-${grade}" style="width: 0%"></div>
            </div>
            <span class="prob-value">${percentage}%</span>
        `;
        probabilityBars.appendChild(row);

        // Animate bar fill
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                row.querySelector('.prob-bar-fill').style.width = `${percentage}%`;
            });
        });
    });
}

// ============================================================
// Show Error
// ============================================================
function showError(message) {
    resultEmpty.style.display = 'none';
    resultContent.style.display = 'none';
    resultError.style.display = 'flex';
    document.getElementById('error-message').textContent = message;
}

// ============================================================
// Load Stats
// ============================================================
let statsLoaded = false;

async function loadStats() {
    if (statsLoaded) return;

    const statsGrid = document.getElementById('stats-grid');

    try {
        const response = await fetch(`${API_BASE}/students/stats`);
        if (!response.ok) throw new Error('Failed to load stats');
        const data = await response.json();

        statsGrid.innerHTML = '';

        // KPI Cards
        const kpis = [
            { icon: '👥', value: data.total_students.toLocaleString(), label: 'Total Siswa' },
            { icon: '📊', value: data.averages.total_score.toFixed(1), label: 'Rata-rata Skor' },
            { icon: '📋', value: data.averages.attendance_percentage.toFixed(1) + '%', label: 'Rata-rata Kehadiran' },
            { icon: '📚', value: data.averages.weekly_self_study_hours.toFixed(1) + 'h', label: 'Jam Belajar Rata-rata' }
        ];

        kpis.forEach((kpi, i) => {
            const card = document.createElement('div');
            card.className = 'stat-card glass-card';
            card.style.animation = `fadeInUp 0.4s ease ${i * 0.1}s both`;
            card.innerHTML = `
                <div class="stat-icon">${kpi.icon}</div>
                <div class="stat-value">${kpi.value}</div>
                <div class="stat-label">${kpi.label}</div>
            `;
            statsGrid.appendChild(card);
        });

        // Grade Distribution Chart
        const distCard = document.createElement('div');
        distCard.className = 'stat-card glass-card grade-dist-card';
        distCard.style.animation = 'fadeInUp 0.4s ease 0.4s both';

        const grades = ['A', 'B', 'C', 'D', 'F'];
        const colors = {
            A: 'var(--grade-a)', B: 'var(--grade-b)',
            C: 'var(--grade-c)', D: 'var(--grade-d)', F: 'var(--grade-f)'
        };
        const maxCount = Math.max(...grades.map(g => data.grade_distribution[g] || 0));

        let barsHTML = grades.map(g => {
            const count = data.grade_distribution[g] || 0;
            const height = Math.max((count / maxCount) * 140, 4);
            return `
                <div class="grade-bar-col">
                    <div class="grade-bar-count">${(count / 1000).toFixed(0)}k</div>
                    <div class="grade-bar" style="height: ${height}px; background: ${colors[g]};"></div>
                    <div class="grade-bar-label" style="color: ${colors[g]};">${g}</div>
                </div>
            `;
        }).join('');

        distCard.innerHTML = `
            <h3>📈 Distribusi Grade</h3>
            <div class="grade-dist-bars">${barsHTML}</div>
        `;
        statsGrid.appendChild(distCard);

        statsLoaded = true;

    } catch (err) {
        statsGrid.innerHTML = `
            <div class="stat-card glass-card" style="grid-column: 1/-1; text-align: center; color: var(--error);">
                <p>⚠️ Gagal memuat statistik. Pastikan API server berjalan.</p>
                <p style="font-size: 0.8rem; color: var(--text-muted); margin-top: 0.5rem;">${err.message}</p>
            </div>
        `;
    }
}

// ============================================================
// Health Check on Load
// ============================================================
async function checkHealth() {
    try {
        const res = await fetch(`${API_BASE}/health`);
        if (res.ok) {
            console.log('API is healthy');
        }
    } catch {
        console.warn('API server not reachable. Make sure to start the API server.');
    }
}

checkHealth();
