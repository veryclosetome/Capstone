/**
 * Navbar Component
 * =================
 */

export function createNavbar() {
    return `
    <nav class="navbar" id="main-nav">
        <div class="nav-brand" onclick="window.location.hash='#/'">
            <span>GradePredictor</span>
        </div>
        <div class="nav-links" id="nav-links">
            <a class="nav-link active" data-route="/" href="#/">
                Prediksi
            </a>
            <a class="nav-link" data-route="/history" href="#/history">
                Riwayat
            </a>
            <a class="nav-link" data-route="/stats" href="#/stats">
                Statistik
            </a>
            <a class="nav-link" data-route="/model" href="#/model">
                Model
            </a>
            <a class="nav-link" data-route="/browser-ai" href="#/browser-ai">
                Browser AI
            </a>
        </div>
        <div class="nav-hamburger" id="nav-hamburger">
            <span></span>
            <span></span>
            <span></span>
        </div>
    </nav>
    `;
}
