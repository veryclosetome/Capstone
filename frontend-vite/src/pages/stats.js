/**
 * Statistics Page
 * =================
 * Displays dataset statistics from GET /api/students/stats
 * with KPI cards and grade distribution chart.
 */

import { getStudentStats } from '../api.js';
import { renderBarChart } from '../components/chart.js';

export async function renderStatsPage(container) {
    container.innerHTML = `
    <section class="page-section" style="padding-top: 5rem;">
        <div class="section-header">
            <h2>📊 Statistik Dataset</h2>
            <p>Ringkasan statistik dari dataset Student Performance (1 juta siswa).</p>
        </div>

        <!-- KPI Cards -->
        <div class="stats-grid" id="stats-kpi-grid">
            <div class="glass-card stat-card skeleton skeleton-card"></div>
            <div class="glass-card stat-card skeleton skeleton-card"></div>
            <div class="glass-card stat-card skeleton skeleton-card"></div>
            <div class="glass-card stat-card skeleton skeleton-card"></div>
        </div>

        <!-- Charts -->
        <div class="card-grid">
            <div class="glass-card" id="chart-grade-dist"></div>
            <div class="glass-card" id="chart-ranges"></div>
        </div>
    </section>
    `;

    await loadStats();
}

async function loadStats() {
    try {
        const stats = await getStudentStats();
        renderKPIs(stats);
        renderGradeDistChart(stats);
        renderRangesInfo(stats);
    } catch (err) {
        document.getElementById('stats-kpi-grid').innerHTML = `
            <div class="glass-card stat-card" style="grid-column: 1/-1; text-align:center;">
                <div class="empty-state-icon">⚠️</div>
                <h3 style="color:var(--error);">Gagal memuat statistik</h3>
                <p style="color:var(--text-muted)">${err.message}</p>
            </div>
        `;
    }
}

function renderKPIs(stats) {
    const kpis = [
        { icon: '👥', value: (stats.total_students || 0).toLocaleString(), label: 'Total Siswa' },
        { icon: '📊', value: (stats.averages?.total_score || 0).toFixed(1), label: 'Rata-rata Skor' },
        { icon: '📋', value: (stats.averages?.attendance_percentage || 0).toFixed(1) + '%', label: 'Rata-rata Kehadiran' },
        { icon: '📚', value: (stats.averages?.weekly_self_study_hours || 0).toFixed(1) + 'h', label: 'Jam Belajar Rata-rata' },
    ];

    const grid = document.getElementById('stats-kpi-grid');
    grid.innerHTML = kpis.map((kpi, i) => `
        <div class="glass-card stat-card glow-hover" style="animation: fadeInUp 0.4s ease ${i * 0.08}s both;">
            <div class="stat-icon">${kpi.icon}</div>
            <div class="stat-value">${kpi.value}</div>
            <div class="stat-label">${kpi.label}</div>
        </div>
    `).join('');
}

function renderGradeDistChart(stats) {
    const chartContainer = document.getElementById('chart-grade-dist');
    if (!chartContainer) return;

    chartContainer.innerHTML = '<div class="card-header"><h2>📈 Distribusi Grade</h2><p class="card-desc">Jumlah siswa per kategori grade.</p></div><div id="grade-chart-target"></div>';

    const dist = stats.grade_distribution || {};
    const grades = ['A', 'B', 'C', 'D', 'F'];
    const values = grades.map(g => dist[g] || 0);
    const colors = ['#22c55e', '#3b82f6', '#f59e0b', '#f97316', '#ef4444'];

    renderBarChart(document.getElementById('grade-chart-target'), {
        labels: grades,
        values,
        colors,
        valueFormatter: 'k',
    });
}

function renderRangesInfo(stats) {
    const rangesContainer = document.getElementById('chart-ranges');
    if (!rangesContainer) return;

    const ranges = stats.ranges || {};
    const features = [
        { key: 'weekly_self_study_hours', label: 'Jam Belajar/Minggu', icon: '📚', unit: 'jam' },
        { key: 'attendance_percentage', label: 'Kehadiran', icon: '📋', unit: '%' },
        { key: 'class_participation', label: 'Partisipasi Kelas', icon: '🙋', unit: '/10' },
        { key: 'total_score', label: 'Total Skor', icon: '📝', unit: 'pts' },
    ];

    rangesContainer.innerHTML = `
        <div class="card-header">
            <h2>📐 Rentang Data</h2>
            <p class="card-desc">Nilai minimum dan maksimum setiap fitur.</p>
        </div>
        <div style="display:flex; flex-direction:column; gap:0.85rem;">
            ${features.map(f => {
                const r = ranges[f.key] || { min: 0, max: 0 };
                const avg = stats.averages?.[f.key] ?? 0;
                const pct = r.max > r.min ? ((avg - r.min) / (r.max - r.min)) * 100 : 50;
                return `
                    <div style="padding:0.85rem 1rem; background:rgba(30,41,59,0.35); border-radius:var(--radius-sm); border:1px solid var(--border-subtle);">
                        <div style="display:flex; justify-content:space-between; margin-bottom:0.5rem;">
                            <span style="font-weight:600; font-size:0.85rem;">${f.icon} ${f.label}</span>
                            <span style="color:var(--text-muted); font-size:0.78rem;">Avg: ${avg.toFixed(1)} ${f.unit}</span>
                        </div>
                        <div style="position:relative; height:6px; background:rgba(51,65,85,0.4); border-radius:3px;">
                            <div style="position:absolute; left:0; top:0; height:100%; width:${pct}%; background:var(--accent-gradient); border-radius:3px;"></div>
                        </div>
                        <div style="display:flex; justify-content:space-between; margin-top:0.3rem;">
                            <span style="font-size:0.72rem; color:var(--text-dim);">${r.min} ${f.unit}</span>
                            <span style="font-size:0.72rem; color:var(--text-dim);">${r.max} ${f.unit}</span>
                        </div>
                    </div>
                `;
            }).join('')}
        </div>
    `;
}
