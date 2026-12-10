/**
 * Chipsquirt — per-letter color tinting for HTML headers.
 * Named for Chip Kidd, who understood that design is not decoration.
 *
 * Usage (ES module):
 *   import { colorize, teal } from './chipsquirt.js';
 *   document.querySelectorAll('h1').forEach(el => colorize(el, teal, 'orbit'));
 *
 * Usage (plain script, global Chipsquirt object):
 *   <script src="chipsquirt.js"></script>
 *   <script>Chipsquirt.colorize(el, Chipsquirt.teal, 'orbit');</script>
 */

const PHI  = 1.6180339887;
const PHI2 = 2.6180339887;
const FREQ = 0.45;

// ── Color math ────────────────────────────────────────────────────────────────

function hsvToRgb(h, s, v) {
    h = ((h % 360) + 360) % 360;
    const c = v * s;
    const x = c * (1 - Math.abs((h / 60) % 2 - 1));
    const m = v - c;
    let r, g, b;
    if      (h < 60)  { r = c; g = x; b = 0; }
    else if (h < 120) { r = x; g = c; b = 0; }
    else if (h < 180) { r = 0; g = c; b = x; }
    else if (h < 240) { r = 0; g = x; b = c; }
    else if (h < 300) { r = x; g = 0; b = c; }
    else              { r = c; g = 0; b = x; }
    return [Math.round((r + m) * 255), Math.round((g + m) * 255), Math.round((b + m) * 255)];
}

function hslToRgb01(h, s, l) {
    s /= 100; l /= 100;
    h = ((h % 360) + 360) % 360;
    const c = (1 - Math.abs(2 * l - 1)) * s;
    const x = c * (1 - Math.abs((h / 60) % 2 - 1));
    const m = l - c / 2;
    let r, g, b;
    if      (h < 60)  { r = c; g = x; b = 0; }
    else if (h < 120) { r = x; g = c; b = 0; }
    else if (h < 180) { r = 0; g = c; b = x; }
    else if (h < 240) { r = 0; g = x; b = c; }
    else if (h < 300) { r = x; g = 0; b = c; }
    else              { r = c; g = 0; b = x; }
    return [r + m, g + m, b + m];
}

function clamp(lo, hi, x) { return Math.max(lo, Math.min(hi, x)); }

// ── Color families ────────────────────────────────────────────────────────────

export const teal    = { hc: 172, hd: 12, sat: 70, lc: 28, lr: 8 }; // oceanic, cool
export const magenta = { hc: 312, hd: 10, sat: 65, lc: 26, lr: 8 }; // warm, pressured
export const amber   = { hc:  36, hd:  8, sat: 75, lc: 28, lr: 8 }; // candlelit, ancient
export const violet  = { hc: 268, hd: 14, sat: 60, lc: 26, lr: 8 }; // nocturnal, mathematical
export const slate   = { hc: 215, hd:  8, sat: 40, lc: 28, lr: 8 }; // formal, lapidary
export const forest  = { hc: 140, hd: 10, sat: 60, lc: 25, lr: 8 }; // earthy, patient

export const FAMILIES = { teal, magenta, amber, violet, slate, forest };

// ── Per-letter color ──────────────────────────────────────────────────────────

function letterColor(i, fam, mode, phase, walkState) {
    const { hc, hd, sat, lc, lr } = fam;

    switch (mode) {
        case 'sine': {
            const h = hc + hd * Math.sin(i * FREQ * 0.71 + phase);
            const l = clamp(10, 45, lc + lr * Math.sin(i * FREQ + phase + 1.0));
            return `hsl(${h.toFixed(1)},${sat}%,${l.toFixed(1)}%)`;
        }

        case 'random': {
            const h = hc + (Math.random() * 2 - 1) * hd;
            const l = clamp(10, 45, lc + (Math.random() * 2 - 1) * lr);
            return `hsl(${h.toFixed(1)},${sat}%,${l.toFixed(1)}%)`;
        }

        case 'walk': {
            walkState.h += (Math.random() * 2 - 1) * hd * 0.25;
            walkState.l += (Math.random() * 2 - 1) * lr * 0.25;
            walkState.h  = clamp(hc - hd, hc + hd, walkState.h);
            walkState.l  = clamp(lc - lr, lc + lr, walkState.l);
            const l = clamp(10, 45, walkState.l);
            return `hsl(${walkState.h.toFixed(1)},${sat}%,${l.toFixed(1)}%)`;
        }

        case 'unit-squared': {
            const anchor = hslToRgb01(hc, sat, Math.max(lc - lr, 6));
            const bh = hc + (Math.random() * 2 - 1) * hd;
            const bs = Math.min(sat + Math.random() * 15, 100);
            const bl = Math.min(lc + Math.random() * (lr * 3 + 8) + 8, 60);
            const bright = hslToRgb01(bh, bs, bl);
            const t = Math.random() ** 2;
            const r = Math.round((anchor[0] + t * (bright[0] - anchor[0])) * 255);
            const g = Math.round((anchor[1] + t * (bright[1] - anchor[1])) * 255);
            const b = Math.round((anchor[2] + t * (bright[2] - anchor[2])) * 255);
            return `rgb(${r},${g},${b})`;
        }

        case 'fourth-power-interval': {
            const anchor = hslToRgb01(hc, sat, Math.max(lc - lr, 6));
            const bh = hc + (Math.random() * 2 - 1) * hd;
            const bs = Math.min(sat + Math.random() * 15, 100);
            const bl = Math.min(lc + Math.random() * (lr * 3 + 8) + 8, 60);
            const bright = hslToRgb01(bh, bs, bl);
            const t = Math.random() ** 4;
            const r = Math.round((anchor[0] + t * (bright[0] - anchor[0])) * 255);
            const g = Math.round((anchor[1] + t * (bright[1] - anchor[1])) * 255);
            const b = Math.round((anchor[2] + t * (bright[2] - anchor[2])) * 255);
            return `rgb(${r},${g},${b})`;
        }

        case 'wiggle-hue': {
            // Pure hue oscillation: saturation and lightness are held constant.
            // Only the hue moves, tracing a sine wave around hue_center.
            // Amplitude: fam.hd (degrees). Frequency: fam.freq ?? FREQ.
            const freq_wh = fam.freq !== undefined ? fam.freq : FREQ;
            const h = hc + hd * Math.sin(i * freq_wh + phase);
            return `hsl(${h.toFixed(1)},${sat}%,${lc}%)`;
        }

        case 'pastel-rainbow': {
            // A faint rainbow cycling through all hues at high lightness.
            // For near-white or neutral text: barely-there spectral shimmer.
            // You'd almost deny it's there — but once you see it, you can't unsee it.
            const h = (i * 23 + phase * 57) % 360;
            return `hsl(${h.toFixed(1)},38%,82%)`;
        }

        case 'orbit':
        default: {
            const h = hc + hd * Math.sin(i * FREQ + phase);
            const s = clamp(0, 1, sat / 100 + 0.18 * Math.sin(i * FREQ * PHI  + phase + 1.1));
            const v = clamp(0.08, 0.60,  0.30 + 0.18 * Math.sin(i * FREQ * PHI2 + phase + 2.3));
            const [r, g, b] = hsvToRgb(h, s, v);
            return `rgb(${r},${g},${b})`;
        }
    }
}

// ── String colorizer (server-side / templating) ───────────────────────────────

/**
 * Colorize a plain text string, returning an HTML string of <span> elements.
 * Whitespace is preserved as-is.
 */
export function colorizeText(text, fam, mode = 'orbit', seed = null) {
    const phase = seed !== null ? (seed * 1.618033) % (Math.PI * 2) : Math.random() * Math.PI * 2;
    const walkState = { h: fam.hc, l: fam.lc };
    let letterIdx = 0;
    return [...text].map(ch => {
        if (/\s/.test(ch)) return ch;
        const color = letterColor(letterIdx++, fam, mode, phase, walkState);
        const esc = ch.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        return `<span style="color:${color}">${esc}</span>`;
    }).join('');
}

// ── DOM colorizer (browser) ───────────────────────────────────────────────────

/**
 * Colorize all text in a DOM element in-place.
 * Walks text nodes; leaves existing child elements untouched.
 */
export function colorize(el, fam, mode = 'orbit') {
    const phase = Math.random() * Math.PI * 2;
    const walkState = { h: fam.hc, l: fam.lc };
    let letterIdx = 0;

    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const textNodes = [];
    let node;
    while ((node = walker.nextNode())) textNodes.push(node);

    textNodes.forEach(textNode => {
        const frag = document.createDocumentFragment();
        for (const ch of textNode.nodeValue) {
            if (/\s/.test(ch)) {
                frag.appendChild(document.createTextNode(ch));
            } else {
                const span = document.createElement('span');
                span.style.color = letterColor(letterIdx++, fam, mode, phase, walkState);
                span.textContent = ch;
                frag.appendChild(span);
            }
        }
        textNode.parentNode.replaceChild(frag, textNode);
    });
}

/**
 * Apply one color family to all matching header elements on the page.
 */
export function applyToHeaders(fam, mode = 'orbit', levels = ['h2']) {
    levels.forEach(tag => {
        document.querySelectorAll(tag).forEach(el => colorize(el, fam, mode));
    });
}

/**
 * Apply a different color family to each header, cycling through all families.
 */
export function applyCycle(mode = 'orbit', levels = ['h2']) {
    const families = Object.values(FAMILIES);
    let idx = 0;
    levels.forEach(tag => {
        document.querySelectorAll(tag).forEach(el => {
            colorize(el, families[idx++ % families.length], mode);
        });
    });
}

// ── Global export (plain <script> tag usage) ──────────────────────────────────

if (typeof window !== 'undefined') {
    window.Chipsquirt = {
        teal, magenta, amber, violet, slate, forest, FAMILIES,
        colorize, colorizeText, applyToHeaders, applyCycle,
    };
}
