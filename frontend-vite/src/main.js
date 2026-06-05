/**
 * GradePredictor AI — Main Entry Point
 * =====================================
 * Bootstraps the SPA: imports styles, mounts components, initializes router.
 * Built with Vite module bundler.
 */

import './style.css';
import { createNavbar } from './components/navbar.js';
import { createFooter } from './components/footer.js';
import { initToast } from './components/toast.js';
import { initRouter } from './router.js';

// ============================================================
// Mount Application Shell
// ============================================================
function mountApp() {
    const app = document.getElementById('app');

    // Create layout structure
    app.innerHTML = `
        ${createNavbar()}
        <main class="container" id="main-content">
            <div id="page-container"></div>
        </main>
        ${createFooter()}
    `;

    // Initialize toast notification system
    initToast();

    // Initialize SPA router (handles page navigation)
    initRouter();

    // Navbar scroll effect
    setupScrollEffect();

    // Mobile hamburger menu
    setupMobileMenu();
}

// ============================================================
// Navbar Scroll Effect
// ============================================================
function setupScrollEffect() {
    const navbar = document.getElementById('main-nav');
    if (!navbar) return;

    let lastScrollY = 0;
    window.addEventListener('scroll', () => {
        const currentScrollY = window.scrollY;
        if (currentScrollY > 20) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
        lastScrollY = currentScrollY;
    }, { passive: true });
}

// ============================================================
// Mobile Hamburger Menu
// ============================================================
function setupMobileMenu() {
    const hamburger = document.getElementById('nav-hamburger');
    const navLinks = document.getElementById('nav-links');
    if (!hamburger || !navLinks) return;

    hamburger.addEventListener('click', () => {
        navLinks.classList.toggle('open');
    });

    // Close menu when a link is clicked
    navLinks.addEventListener('click', (e) => {
        if (e.target.classList.contains('nav-link')) {
            navLinks.classList.remove('open');
        }
    });
}

// ============================================================
// Boot
// ============================================================
document.addEventListener('DOMContentLoaded', mountApp);
