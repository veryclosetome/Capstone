/**
 * Bar Chart Component (Canvas API)
 * ==================================
 * Custom bar chart drawn with Canvas 2D API — no external libraries.
 */

/**
 * Render a bar chart into a container element.
 * @param {HTMLElement} container - Target element
 * @param {object} options
 * @param {string[]} options.labels
 * @param {number[]} options.values
 * @param {string[]} options.colors
 * @param {string} [options.title]
 * @param {string} [options.valueFormatter] - e.g. 'k' for thousands
 */
export function renderBarChart(container, { labels, values, colors, title = '', valueFormatter = null }) {
    container.innerHTML = '';

    const wrapper = document.createElement('div');
    wrapper.className = 'chart-container';

    if (title) {
        const h3 = document.createElement('h3');
        h3.textContent = title;
        wrapper.appendChild(h3);
    }

    const canvasWrapper = document.createElement('div');
    canvasWrapper.className = 'chart-canvas-wrapper';
    const canvas = document.createElement('canvas');
    canvasWrapper.appendChild(canvas);
    wrapper.appendChild(canvasWrapper);
    container.appendChild(wrapper);

    // Wait for layout
    requestAnimationFrame(() => {
        const rect = canvasWrapper.getBoundingClientRect();
        const dpr = window.devicePixelRatio || 1;
        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        canvas.style.width = rect.width + 'px';
        canvas.style.height = rect.height + 'px';

        const ctx = canvas.getContext('2d');
        ctx.scale(dpr, dpr);

        drawBars(ctx, rect.width, rect.height, labels, values, colors, valueFormatter);
    });
}

function drawBars(ctx, width, height, labels, values, colors, valueFormatter) {
    const padding = { top: 25, right: 20, bottom: 35, left: 10 };
    const chartW = width - padding.left - padding.right;
    const chartH = height - padding.top - padding.bottom;
    const barCount = values.length;
    const barGap = chartW * 0.12 / barCount;
    const barWidth = (chartW - barGap * (barCount + 1)) / barCount;
    const maxValue = Math.max(...values, 1);

    // Draw bars with animation-like rendering
    values.forEach((val, i) => {
        const x = padding.left + barGap + i * (barWidth + barGap);
        const barH = (val / maxValue) * chartH;
        const y = padding.top + chartH - barH;

        // Bar gradient
        const grad = ctx.createLinearGradient(x, y, x, y + barH);
        const baseColor = colors[i] || '#6366f1';
        grad.addColorStop(0, baseColor);
        grad.addColorStop(1, adjustAlpha(baseColor, 0.6));

        ctx.fillStyle = grad;
        ctx.beginPath();
        roundRect(ctx, x, y, barWidth, barH, 4);
        ctx.fill();

        // Value text on top
        ctx.fillStyle = '#94a3b8';
        ctx.font = '600 11px Inter, sans-serif';
        ctx.textAlign = 'center';
        let valText = val.toLocaleString();
        if (valueFormatter === 'k' && val >= 1000) {
            valText = (val / 1000).toFixed(val >= 10000 ? 0 : 1) + 'k';
        }
        ctx.fillText(valText, x + barWidth / 2, y - 6);

        // Label below
        ctx.fillStyle = colors[i] || '#94a3b8';
        ctx.font = '700 13px Inter, sans-serif';
        ctx.fillText(labels[i], x + barWidth / 2, height - padding.bottom + 18);
    });
}

function roundRect(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, 0);
    ctx.arcTo(x, y + h, x, y, 0);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
}

function adjustAlpha(hex, alpha) {
    // Simple hex to rgba
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return `rgba(${r},${g},${b},${alpha})`;
}
