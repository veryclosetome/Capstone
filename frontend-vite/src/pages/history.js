/**
 * History Page
 * ==============
 * Full CRUD interface for prediction history.
 * GET, PUT, DELETE /api/predictions
 */

import { getPredictions, updatePrediction, deletePrediction, deleteAllPredictions } from '../api.js';
import { showToast } from '../components/toast.js';
import { showModal } from '../components/modal.js';

let currentPage = 0;
const PAGE_SIZE = 10;
let currentGradeFilter = '';

export async function renderHistoryPage(container) {
    container.innerHTML = `
    <section class="page-section" style="padding-top: 5rem;">
        <div class="section-header">
            <h2>📋 Riwayat Prediksi</h2>
            <p>Lihat, edit, dan hapus semua prediksi yang pernah dibuat.</p>
        </div>

        <div class="glass-card">
            <!-- Controls -->
            <div class="history-controls">
                <div class="search-input-wrapper">
                    <span class="search-icon">🔍</span>
                    <input type="text" id="history-search" placeholder="Cari berdasarkan nama siswa atau catatan...">
                </div>
                <select id="grade-filter">
                    <option value="">Semua Grade</option>
                    <option value="A">Grade A</option>
                    <option value="B">Grade B</option>
                    <option value="C">Grade C</option>
                    <option value="D">Grade D</option>
                    <option value="F">Grade F</option>
                </select>
                <button class="btn btn-danger btn-sm" id="delete-all-btn">🗑️ Hapus Semua</button>
            </div>

            <!-- Table -->
            <div id="history-table-container">
                <div class="empty-state">
                    <div class="skeleton skeleton-card"></div>
                </div>
            </div>

            <!-- Pagination -->
            <div class="pagination" id="pagination"></div>
        </div>
    </section>
    `;

    // Bind events
    document.getElementById('grade-filter').addEventListener('change', (e) => {
        currentGradeFilter = e.target.value;
        currentPage = 0;
        loadHistory();
    });

    document.getElementById('delete-all-btn').addEventListener('click', handleDeleteAll);

    let searchTimeout;
    document.getElementById('history-search').addEventListener('input', () => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => loadHistory(), 300);
    });

    currentPage = 0;
    currentGradeFilter = '';
    await loadHistory();
}

// ============================================================
// Load History Data
// ============================================================
async function loadHistory() {
    const tableContainer = document.getElementById('history-table-container');
    if (!tableContainer) return;

    try {
        const result = await getPredictions({
            grade: currentGradeFilter || null,
            limit: 200,
            offset: 0,
        });

        let data = result.data || [];

        // Client-side search filter
        const searchVal = document.getElementById('history-search')?.value?.toLowerCase() || '';
        if (searchVal) {
            data = data.filter(p =>
                (p.student_name || '').toLowerCase().includes(searchVal) ||
                (p.notes || '').toLowerCase().includes(searchVal) ||
                (p.result?.predicted_grade || '').toLowerCase().includes(searchVal)
            );
        }

        if (data.length === 0) {
            tableContainer.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">📭</div>
                    <h3>Belum ada riwayat prediksi</h3>
                    <p>Buat prediksi pertama di halaman <a href="#/">Prediksi</a>.</p>
                </div>
            `;
            document.getElementById('pagination').innerHTML = '';
            return;
        }

        // Paginate
        const totalPages = Math.ceil(data.length / PAGE_SIZE);
        if (currentPage >= totalPages) currentPage = totalPages - 1;
        const pageData = data.slice(currentPage * PAGE_SIZE, (currentPage + 1) * PAGE_SIZE);

        tableContainer.innerHTML = `
            <div class="history-table-wrapper">
                <table class="history-table">
                    <thead>
                        <tr>
                            <th>Grade</th>
                            <th>Confidence</th>
                            <th>Jam Belajar</th>
                            <th>Kehadiran</th>
                            <th>Partisipasi</th>
                            <th>Nama Siswa</th>
                            <th>Catatan</th>
                            <th>Waktu</th>
                            <th>Aksi</th>
                        </tr>
                    </thead>
                    <tbody id="history-tbody">
                        ${pageData.map(p => renderRow(p)).join('')}
                    </tbody>
                </table>
            </div>
        `;

        // Bind row actions
        pageData.forEach(p => {
            document.getElementById(`edit-${p.id}`)?.addEventListener('click', () => handleEdit(p));
            document.getElementById(`delete-${p.id}`)?.addEventListener('click', () => handleDelete(p.id));
        });

        // Pagination
        renderPagination(data.length, totalPages);

    } catch (err) {
        tableContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">⚠️</div>
                <h3>Gagal memuat riwayat</h3>
                <p>${err.message}</p>
            </div>
        `;
    }
}

// ============================================================
// Render Table Row
// ============================================================
function renderRow(p) {
    const grade = p.result?.predicted_grade || '?';
    const conf = p.result?.confidence || 0;
    const confPct = (conf * 100).toFixed(1);
    const input = p.input || {};
    const date = p.created_at ? new Date(p.created_at) : null;
    const dateStr = date ? date.toLocaleDateString('id-ID', {
        day: '2-digit', month: 'short', year: 'numeric',
        hour: '2-digit', minute: '2-digit'
    }) : '-';

    return `
        <tr>
            <td><span class="grade-badge grade-${grade}">${grade}</span></td>
            <td>
                <div class="confidence-bar">
                    <div class="confidence-bar-track">
                        <div class="confidence-bar-fill" style="width: ${confPct}%"></div>
                    </div>
                    <span style="font-size:0.78rem; color:var(--text-secondary)">${confPct}%</span>
                </div>
            </td>
            <td>${input.weekly_self_study_hours ?? '-'}h</td>
            <td>${input.attendance_percentage ?? '-'}%</td>
            <td>${input.class_participation ?? '-'}</td>
            <td style="max-width:100px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${p.student_name || '<span style="color:var(--text-dim)">—</span>'}</td>
            <td style="max-width:120px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${p.notes || '<span style="color:var(--text-dim)">—</span>'}</td>
            <td style="font-size:0.75rem; color:var(--text-muted); white-space:nowrap;">${dateStr}</td>
            <td>
                <div class="actions-cell">
                    <button class="action-btn" id="edit-${p.id}" title="Edit catatan">✏️</button>
                    <button class="action-btn delete" id="delete-${p.id}" title="Hapus">🗑️</button>
                </div>
            </td>
        </tr>
    `;
}

// ============================================================
// Pagination
// ============================================================
function renderPagination(total, totalPages) {
    const pag = document.getElementById('pagination');
    if (!pag || totalPages <= 1) {
        if (pag) pag.innerHTML = `<span class="pagination-info">${total} prediksi</span>`;
        return;
    }

    pag.innerHTML = `
        <button class="btn btn-ghost btn-sm" id="prev-page" ${currentPage === 0 ? 'disabled' : ''}>← Prev</button>
        <span class="pagination-info">Halaman ${currentPage + 1} / ${totalPages} (${total} total)</span>
        <button class="btn btn-ghost btn-sm" id="next-page" ${currentPage >= totalPages - 1 ? 'disabled' : ''}>Next →</button>
    `;

    document.getElementById('prev-page')?.addEventListener('click', () => {
        if (currentPage > 0) { currentPage--; loadHistory(); }
    });
    document.getElementById('next-page')?.addEventListener('click', () => {
        if (currentPage < totalPages - 1) { currentPage++; loadHistory(); }
    });
}

// ============================================================
// Edit Handler
// ============================================================
async function handleEdit(prediction) {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
        <div class="modal-box">
            <h3>✏️ Edit Prediksi</h3>
            <p style="margin-bottom: 1rem;">Grade: <strong>${prediction.result?.predicted_grade}</strong> (${(prediction.result?.confidence * 100).toFixed(1)}%)</p>
            <div class="form-group" style="margin-bottom: 1rem;">
                <label for="edit-name">Nama Siswa</label>
                <input type="text" id="edit-name" value="${prediction.student_name || ''}" placeholder="Masukkan nama siswa..." maxlength="100">
            </div>
            <div class="form-group" style="margin-bottom: 1.5rem;">
                <label for="edit-notes">Catatan</label>
                <textarea id="edit-notes" placeholder="Tambahkan catatan..." maxlength="500" rows="3">${prediction.notes || ''}</textarea>
            </div>
            <div class="modal-actions">
                <button class="btn btn-ghost" id="edit-cancel">Batal</button>
                <button class="btn btn-primary" id="edit-save">💾 Simpan</button>
            </div>
        </div>
    `;

    document.body.appendChild(overlay);

    overlay.querySelector('#edit-cancel').addEventListener('click', () => overlay.remove());
    overlay.addEventListener('click', (e) => { if (e.target === overlay) overlay.remove(); });

    overlay.querySelector('#edit-save').addEventListener('click', async () => {
        const name = document.getElementById('edit-name').value.trim();
        const notes = document.getElementById('edit-notes').value.trim();
        try {
            await updatePrediction(prediction.id, notes, name);
            showToast('Prediksi berhasil diupdate!', 'success');
            overlay.remove();
            loadHistory();
        } catch (err) {
            showToast(`Gagal update: ${err.message}`, 'error');
        }
    });
}

// ============================================================
// Delete Handlers
// ============================================================
async function handleDelete(id) {
    const confirmed = await showModal({
        title: '🗑️ Hapus Prediksi',
        message: 'Apakah Anda yakin ingin menghapus prediksi ini? Tindakan ini tidak dapat dibatalkan.',
        confirmText: 'Hapus',
        danger: true,
    });
    if (!confirmed) return;

    try {
        await deletePrediction(id);
        showToast('Prediksi berhasil dihapus.', 'success');
        loadHistory();
    } catch (err) {
        showToast(`Gagal menghapus: ${err.message}`, 'error');
    }
}

async function handleDeleteAll() {
    const confirmed = await showModal({
        title: '🗑️ Hapus Semua Prediksi',
        message: 'Apakah Anda yakin ingin menghapus SEMUA riwayat prediksi? Tindakan ini tidak dapat dibatalkan.',
        confirmText: 'Hapus Semua',
        danger: true,
    });
    if (!confirmed) return;

    try {
        const result = await deleteAllPredictions();
        showToast(`${result.deleted_count} prediksi berhasil dihapus.`, 'success');
        currentPage = 0;
        loadHistory();
    } catch (err) {
        showToast(`Gagal menghapus: ${err.message}`, 'error');
    }
}
