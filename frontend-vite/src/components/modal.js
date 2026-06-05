/**
 * Modal Dialog Component
 * =======================
 * Reusable confirmation/dialog modal.
 */

/**
 * Show a confirmation modal.
 * @param {object} options
 * @param {string} options.title
 * @param {string} options.message
 * @param {string} [options.confirmText='Konfirmasi']
 * @param {string} [options.cancelText='Batal']
 * @param {boolean} [options.danger=false]
 * @returns {Promise<boolean>} true if confirmed
 */
export function showModal({ title, message, confirmText = 'Konfirmasi', cancelText = 'Batal', danger = false }) {
    return new Promise((resolve) => {
        const overlay = document.createElement('div');
        overlay.className = 'modal-overlay';
        overlay.innerHTML = `
            <div class="modal-box">
                <h3>${title}</h3>
                <p>${message}</p>
                <div class="modal-actions">
                    <button class="btn btn-ghost" id="modal-cancel">${cancelText}</button>
                    <button class="btn ${danger ? 'btn-danger' : 'btn-primary'}" id="modal-confirm">${confirmText}</button>
                </div>
            </div>
        `;

        function close(result) {
            overlay.style.opacity = '0';
            setTimeout(() => overlay.remove(), 200);
            resolve(result);
        }

        overlay.querySelector('#modal-cancel').addEventListener('click', () => close(false));
        overlay.querySelector('#modal-confirm').addEventListener('click', () => close(true));
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) close(false);
        });

        // Escape key
        function onKey(e) {
            if (e.key === 'Escape') {
                close(false);
                document.removeEventListener('keydown', onKey);
            }
        }
        document.addEventListener('keydown', onKey);

        document.body.appendChild(overlay);
        overlay.querySelector('#modal-confirm').focus();
    });
}
