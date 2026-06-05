/**
 * Model Info Page
 * =================
 * Displays model architecture, training config, and evaluation metrics
 * from GET /api/model/info
 */

import { getModelInfo } from '../api.js';

export async function renderModelInfoPage(container) {
    container.innerHTML = `
    <section class="page-section" style="padding-top: 5rem;">
        <div class="section-header">
            <h2>🧠 Informasi Model</h2>
            <p>Arsitektur, konfigurasi training, dan metrik evaluasi model Deep Learning.</p>
        </div>

        <div id="model-info-content">
            <div class="glass-card" style="padding:2rem; text-align:center;">
                <div class="skeleton skeleton-card" style="height:200px;"></div>
            </div>
        </div>
    </section>
    `;

    await loadModelInfo();
}

async function loadModelInfo() {
    const content = document.getElementById('model-info-content');
    if (!content) return;

    try {
        const info = await getModelInfo();
        renderModelContent(content, info);
    } catch (err) {
        content.innerHTML = `
            <div class="glass-card empty-state">
                <div class="empty-state-icon">⚠️</div>
                <h3>Gagal memuat info model</h3>
                <p>${err.message}</p>
            </div>
        `;
    }
}

function renderModelContent(content, info) {
    const layers = info.layers || [];
    const eval_metrics = info.evaluation_metrics || {};
    const training = info.training_config || {};

    content.innerHTML = `
        <div class="card-grid">
            <!-- Architecture -->
            <div class="glass-card">
                <div class="card-header">
                    <h2>🏗️ Arsitektur Model</h2>
                    <p class="card-desc">${info.model_name} — ${info.framework}</p>
                </div>

                <div class="architecture-diagram">
                    <div class="layer-flow">
                        ${layers.map((layer, i) => `
                            ${i > 0 ? '<div class="layer-arrow">↓</div>' : ''}
                            <div class="layer-node ${i === 0 ? 'input-node' : ''} ${i === layers.length - 1 ? 'output-node' : ''}">
                                <span class="layer-name">${layer.name}</span>
                                <span class="layer-shape">${layer.shape}</span>
                                <span class="layer-params">${layer.params > 0 ? layer.params.toLocaleString() + ' params' : '—'}</span>
                            </div>
                        `).join('')}
                    </div>
                </div>

                <div style="display:flex; gap:1rem; flex-wrap:wrap;">
                    <div class="metric-card" style="flex:1; min-width:120px;">
                        <div class="metric-value">${(info.total_params || 0).toLocaleString()}</div>
                        <div class="metric-label">Total Params</div>
                    </div>
                    <div class="metric-card" style="flex:1; min-width:120px;">
                        <div class="metric-value">${layers.length}</div>
                        <div class="metric-label">Layers</div>
                    </div>
                    <div class="metric-card" style="flex:1; min-width:120px;">
                        <div class="metric-value">${info.output_classes?.length || 5}</div>
                        <div class="metric-label">Classes</div>
                    </div>
                </div>
            </div>

            <!-- Training Config & Evaluation -->
            <div class="glass-card">
                <div class="card-header">
                    <h2>📈 Training & Evaluasi</h2>
                    <p class="card-desc">Konfigurasi training dan metrik evaluasi pada test set.</p>
                </div>

                <!-- Training Config -->
                <div style="margin-bottom: 1.5rem;">
                    <h3 style="font-size:0.85rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.5px; margin-bottom:0.75rem;">Konfigurasi Training</h3>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.5rem;">
                        ${renderConfigItem('Optimizer', training.optimizer || 'Adam')}
                        ${renderConfigItem('Loss Function', training.loss || 'Sparse Cat. CE')}
                        ${renderConfigItem('Epochs Trained', training.epochs_trained || '-')}
                        ${renderConfigItem('Batch Size', training.batch_size || '-')}
                        ${renderConfigItem('Early Stopping', `patience=${training.early_stopping_patience || 5}`)}
                        ${renderConfigItem('LR Scheduler', `patience=${training.lr_scheduler_patience || 3}`)}
                    </div>
                </div>

                <!-- Evaluation Metrics -->
                <div>
                    <h3 style="font-size:0.85rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.5px; margin-bottom:0.75rem;">Metrik Evaluasi (Test Set)</h3>

                    ${renderEvaluationMetrics(eval_metrics)}
                </div>
            </div>
        </div>

        <!-- Per-class metrics table -->
        <div class="glass-card" style="margin-top:1.5rem;">
            <div class="card-header">
                <h2>📊 Metrik Per Kelas</h2>
                <p class="card-desc">Precision, Recall, dan F1-Score untuk setiap grade.</p>
            </div>
            ${renderClassMetricsTable(eval_metrics)}
        </div>
    `;
}

function renderConfigItem(label, value) {
    return `
        <div style="padding:0.55rem 0.75rem; background:rgba(30,41,59,0.35); border-radius:var(--radius-xs); border:1px solid var(--border-subtle);">
            <div style="font-size:0.7rem; color:var(--text-dim); text-transform:uppercase; letter-spacing:0.3px; margin-bottom:0.1rem;">${label}</div>
            <div style="font-size:0.85rem; font-weight:600;">${value}</div>
        </div>
    `;
}

function renderEvaluationMetrics(metrics) {
    const accuracy = metrics?.accuracy;
    const macroAvg = metrics?.['macro avg'];
    const weightedAvg = metrics?.['weighted avg'];

    if (!accuracy && !macroAvg) {
        return '<p style="color:var(--text-muted); font-size:0.85rem;">Metrik evaluasi tidak tersedia.</p>';
    }

    return `
        <div class="metrics-grid">
            ${accuracy != null ? `
                <div class="metric-card">
                    <div class="metric-value">${(accuracy * 100).toFixed(1)}%</div>
                    <div class="metric-label">Accuracy</div>
                </div>
            ` : ''}
            ${macroAvg ? `
                <div class="metric-card">
                    <div class="metric-value">${(macroAvg.precision * 100).toFixed(1)}%</div>
                    <div class="metric-label">Macro Precision</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">${(macroAvg.recall * 100).toFixed(1)}%</div>
                    <div class="metric-label">Macro Recall</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">${(macroAvg['f1-score'] * 100).toFixed(1)}%</div>
                    <div class="metric-label">Macro F1</div>
                </div>
            ` : ''}
            ${weightedAvg ? `
                <div class="metric-card">
                    <div class="metric-value">${(weightedAvg['f1-score'] * 100).toFixed(1)}%</div>
                    <div class="metric-label">Weighted F1</div>
                </div>
            ` : ''}
        </div>
    `;
}

function renderClassMetricsTable(metrics) {
    const grades = ['A', 'B', 'C', 'D', 'F'];
    const gradeColors = {
        A: 'var(--grade-a)', B: 'var(--grade-b)', C: 'var(--grade-c)',
        D: 'var(--grade-d)', F: 'var(--grade-f)'
    };

    const hasData = grades.some(g => metrics[g]);
    if (!hasData) {
        return '<p style="color:var(--text-muted); font-size:0.85rem; text-align:center;">Data metrik per kelas tidak tersedia.</p>';
    }

    return `
        <div class="history-table-wrapper">
            <table class="history-table">
                <thead>
                    <tr>
                        <th>Grade</th>
                        <th>Precision</th>
                        <th>Recall</th>
                        <th>F1-Score</th>
                        <th>Support</th>
                    </tr>
                </thead>
                <tbody>
                    ${grades.map(g => {
                        const m = metrics[g];
                        if (!m) return '';
                        return `
                            <tr>
                                <td><span class="grade-badge grade-${g}">${g}</span></td>
                                <td>${(m.precision * 100).toFixed(2)}%</td>
                                <td>${(m.recall * 100).toFixed(2)}%</td>
                                <td style="font-weight:600; color:${gradeColors[g]};">${(m['f1-score'] * 100).toFixed(2)}%</td>
                                <td style="color:var(--text-muted)">${m.support?.toLocaleString() || '-'}</td>
                            </tr>
                        `;
                    }).join('')}
                </tbody>
            </table>
        </div>
    `;
}
