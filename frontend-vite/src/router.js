/**
 * SPA Router (Hash-based)
 * ========================
 * Client-side routing untuk navigasi antar halaman tanpa reload.
 * Menggunakan hash fragment (#/path) untuk kompatibilitas.
 */

import { renderPredictorPage } from './pages/predictor.js';
import { renderHistoryPage } from './pages/history.js';
import { renderStatsPage } from './pages/stats.js';
import { renderModelInfoPage } from './pages/model-info.js';
import { renderBrowserAIPage } from './pages/browser-ai.js';

// ============================================================
// Route Definitions
// ============================================================
const routes = {
    '': renderPredictorPage,
    '/': renderPredictorPage,
    '/history': renderHistoryPage,
    '/stats': renderStatsPage,
    '/model': renderModelInfoPage,
    '/browser-ai': renderBrowserAIPage,
};

// ============================================================
// Router Logic
// ============================================================
let currentCleanup = null;

function getRoute() {
    const hash = window.location.hash.replace('#', '') || '/';
    return hash;
}

async function navigate() {
    const route = getRoute();
    const container = document.getElementById('page-container');
    if (!container) return;

    // Cleanup previous page if needed
    if (typeof currentCleanup === 'function') {
        currentCleanup();
        currentCleanup = null;
    }

    // Find matching route
    const renderer = routes[route] || routes['/'];

    // Update active nav link
    updateActiveNav(route);

    // Render page with fade transition
    container.style.opacity = '0';
    container.style.transform = 'translateY(8px)';

    try {
        const cleanup = await renderer(container);
        if (typeof cleanup === 'function') {
            currentCleanup = cleanup;
        }
    } catch (err) {
        container.innerHTML = `
            <div class="empty-state" style="padding-top: 4rem;">
                <div class="empty-state-icon">⚠️</div>
                <h3>Terjadi Kesalahan</h3>
                <p>${err.message}</p>
            </div>
        `;
    }

    // Fade in
    requestAnimationFrame(() => {
        container.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
        container.style.opacity = '1';
        container.style.transform = 'translateY(0)';
    });

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function updateActiveNav(route) {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        const href = link.getAttribute('data-route');
        if (href === route || (route === '/' && href === '')) {
            link.classList.add('active');
        }
    });
}

// ============================================================
// Public API
// ============================================================
export function initRouter() {
    window.addEventListener('hashchange', navigate);
    navigate(); // Initial render
}

export function navigateTo(route) {
    window.location.hash = `#${route}`;
}
