/**
 * Footer Component
 * ==================
 */

export function createFooter() {
    const year = new Date().getFullYear();
    return `
    <footer class="footer" id="main-footer">
        <p>GradePredictor AI &mdash; Capstone Project ${year}</p>
        <p class="footer-sub">Built with Vite + FastAPI + TensorFlow &middot; Vanilla JS</p>
    </footer>
    `;
}
