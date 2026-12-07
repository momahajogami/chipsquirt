#!/usr/bin/env python3
"""
Chipsquirt — per-letter color tinting for HTML headers.
Named for Chip Kidd, who understood that design is not decoration.

Each letter gets its own shade — all within the same dark hue family,
shifting by a mathematical rule. The effect is barely perceptible at a
glance. Quietly alive on inspection.

Usage:
    from chipsquirt import teal, apply_to_headers
    html = apply_to_headers(html, teal, levels=['h1', 'h2'])

Run directly to generate a demo of every family and mode:
    python3 chipsquirt.py > demo.html && open demo.html
"""

import colorsys
import math
import random
import re


# ── Color math ────────────────────────────────────────────────────────────────

def _hsl_to_rgb01(h_deg, s_pct, l_pct):
    """HSL (degrees, percent, percent) → RGB as floats in [0, 1]."""
    r, g, b = colorsys.hls_to_rgb(h_deg / 360.0, l_pct / 100.0, s_pct / 100.0)
    return r, g, b


# ── Core colorizer ────────────────────────────────────────────────────────────

def colorize_letters(text, hue_center=170, hue_drift=10, sat=58,
                     light_center=8, light_range=3,
                     mode='sine', freq=0.45, seed=None):
    """
    Return HTML where each non-whitespace character is wrapped in a
    <span style="color: …"> with a slightly varying shade.

    Parameters
    ----------
    hue_center   : center of the hue zone (0–360)
    hue_drift    : maximum hue deviation from center
    sat          : saturation %
    light_center : center lightness %
    light_range  : how much lightness oscillates
    mode         : 'sine' | 'random' | 'walk' | 'unit-squared' |
                   'fourth-power-interval' | 'orbit'
    freq         : oscillation frequency for sine and orbit modes
    seed         : fix the random seed for reproducible output
    """
    if seed is not None:
        random.seed(seed)

    phase  = random.uniform(0, math.tau)
    walk_h = float(hue_center)
    walk_l = float(light_center)

    PHI  = 1.6180339887
    PHI2 = 2.6180339887

    result = []
    i = 0

    for ch in text:
        if ch in ' \t\n\r':
            result.append(ch)
            continue

        if mode == 'sine':
            h = hue_center + hue_drift * math.sin(i * freq * 0.71 + phase)
            l = light_center + light_range * math.sin(i * freq + phase + 1.0)
            l = max(10.0, min(45.0, l))
            color = f"hsl({h:.1f},{sat}%,{l:.1f}%)"

        elif mode == 'random':
            h = hue_center + random.uniform(-hue_drift, hue_drift)
            l = light_center + random.uniform(-light_range, light_range)
            l = max(10.0, min(45.0, l))
            color = f"hsl({h:.1f},{sat}%,{l:.1f}%)"

        elif mode == 'walk':
            walk_h += random.uniform(-hue_drift * 0.25, hue_drift * 0.25)
            walk_l += random.uniform(-light_range * 0.25, light_range * 0.25)
            walk_h  = max(hue_center - hue_drift,  min(hue_center + hue_drift,  walk_h))
            walk_l  = max(light_center - light_range, min(light_center + light_range, walk_l))
            l = max(10.0, min(45.0, walk_l))
            color = f"hsl({walk_h:.1f},{sat}%,{l:.1f}%)"

        elif mode == 'unit-squared':
            anchor = _hsl_to_rgb01(hue_center, sat, max(light_center - light_range, 6.0))
            bh = hue_center + random.uniform(-hue_drift, hue_drift)
            bs = min(sat + random.uniform(0, 15), 100.0)
            bl = min(light_center + random.uniform(8, light_range * 3 + 8), 60.0)
            bright = _hsl_to_rgb01(bh, bs, bl)
            t  = random.random() ** 2
            r  = anchor[0] + t * (bright[0] - anchor[0])
            g  = anchor[1] + t * (bright[1] - anchor[1])
            b  = anchor[2] + t * (bright[2] - anchor[2])
            color = f"rgb({int(r*255)},{int(g*255)},{int(b*255)})"

        elif mode == 'fourth-power-interval':
            anchor = _hsl_to_rgb01(hue_center, sat, max(light_center - light_range, 6.0))
            bh = hue_center + random.uniform(-hue_drift, hue_drift)
            bs = min(sat + random.uniform(0, 15), 100.0)
            bl = min(light_center + random.uniform(8, light_range * 3 + 8), 60.0)
            bright = _hsl_to_rgb01(bh, bs, bl)
            t  = random.random() ** 4
            r  = anchor[0] + t * (bright[0] - anchor[0])
            g  = anchor[1] + t * (bright[1] - anchor[1])
            b  = anchor[2] + t * (bright[2] - anchor[2])
            color = f"rgb({int(r*255)},{int(g*255)},{int(b*255)})"

        elif mode == 'orbit':
            h = hue_center + hue_drift * math.sin(i * freq + phase)
            s = max(0.0, min(1.0,  sat / 100 + 0.18 * math.sin(i * freq * PHI  + phase + 1.1)))
            v = max(0.08, min(0.60, 0.30     + 0.18 * math.sin(i * freq * PHI2 + phase + 2.3)))
            r, g, b = colorsys.hsv_to_rgb(h / 360.0, s, v)
            color = f"rgb({int(r*255)},{int(g*255)},{int(b*255)})"

        else:
            color = f"hsl({hue_center},{sat}%,{light_center}%)"

        escaped = ch.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        result.append(f'<span style="color:{color}">{escaped}</span>')
        i += 1

    return ''.join(result)


# ── Color families ────────────────────────────────────────────────────────────

def teal(text, mode='sine', **kw):
    """Oceanic, cool."""
    return colorize_letters(text, hue_center=172, hue_drift=12, sat=70,
                             light_center=28, light_range=8, mode=mode, **kw)

def magenta(text, mode='sine', **kw):
    """Warm, pressured."""
    return colorize_letters(text, hue_center=312, hue_drift=10, sat=65,
                             light_center=26, light_range=8, mode=mode, **kw)

def amber(text, mode='sine', **kw):
    """Candlelit, ancient."""
    return colorize_letters(text, hue_center=36, hue_drift=8, sat=75,
                             light_center=28, light_range=8, mode=mode, **kw)

def violet(text, mode='sine', **kw):
    """Nocturnal, mathematical."""
    return colorize_letters(text, hue_center=268, hue_drift=14, sat=60,
                             light_center=26, light_range=8, mode=mode, **kw)

def slate(text, mode='sine', **kw):
    """Formal, lapidary."""
    return colorize_letters(text, hue_center=215, hue_drift=8, sat=40,
                             light_center=28, light_range=8, mode=mode, **kw)

def forest(text, mode='sine', **kw):
    """Earthy, patient."""
    return colorize_letters(text, hue_center=140, hue_drift=10, sat=60,
                             light_center=25, light_range=8, mode=mode, **kw)

FAMILIES = {
    'teal':    teal,
    'magenta': magenta,
    'amber':   amber,
    'violet':  violet,
    'slate':   slate,
    'forest':  forest,
}


# ── HTML application ──────────────────────────────────────────────────────────

def apply_to_headers(html, colorizer, levels=None, mode='sine'):
    """Apply one color family to all instances of the given header tags."""
    if levels is None:
        levels = ['h2']
    for tag in levels:
        def replace(m, tag=tag):
            inner = m.group(2)
            if '<' in inner:
                return m.group(0)
            return f'<{tag}{m.group(1)}>{colorizer(inner, mode=mode)}</{tag}>'
        html = re.sub(rf'<{tag}([^>]*)>(.*?)</{tag}>', replace, html, flags=re.DOTALL)
    return html


def apply_cycle(html, levels=None, mode='sine'):
    """Apply a different color family to each header in sequence, cycling."""
    if levels is None:
        levels = ['h2']
    family_list = list(FAMILIES.values())
    counter = [0]
    tags_pat = '|'.join(re.escape(t) for t in levels)
    def replace(m):
        inner = m.group(3)
        if '<' in inner:
            return m.group(0)
        fn = family_list[counter[0] % len(family_list)]
        counter[0] += 1
        return f'<{m.group(1)}{m.group(2)}>{fn(inner, mode=mode)}</{m.group(1)}>'
    return re.sub(rf'<({tags_pat})([^>]*)>(.*?)</\1>', replace, html, flags=re.DOTALL)


# ── Demo ──────────────────────────────────────────────────────────────────────

DEMO_SENTENCES = [
    "The browser as operating system.",
    "Eleven million lines you should know.",
    "Coding is writing, electrified.",
    "The file. The process. The pipe.",
    "Grothendieck rewrote algebraic geometry from scratch.",
    "Named for Chip Kidd.",
]

if __name__ == '__main__':
    print("""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<title>Chipsquirt — Demo</title>
<style>
  body  { background: #fdfaf5; font-family: Georgia, serif; padding: 3rem 4rem; max-width: 800px; }
  h1   { font-size: 1.1rem; font-weight: normal; color: #bbb; margin-bottom: 3rem; letter-spacing: .08em; text-transform: uppercase; }
  .family { margin-bottom: 3rem; }
  .label  { font-size: 0.72rem; color: #ccc; font-family: monospace; margin-bottom: 0.2rem; }
  h2   { font-size: 1.5rem; font-weight: normal; margin: 0 0 0.1rem; }
  hr   { border: none; border-top: 1px solid #e8e0d4; margin: 2rem 0; }
</style></head><body>
<h1>Chipsquirt</h1>
""")
    sentences = DEMO_SENTENCES.copy()
    for name, fn in FAMILIES.items():
        print('<div class="family">')
        for mode in ('sine', 'walk', 'random', 'unit-squared', 'fourth-power-interval', 'orbit'):
            text    = sentences[0]
            sentences = sentences[1:] + [sentences[0]]
            colored = fn(text, mode=mode)
            print(f'<p class="label">{name} / {mode}</p>')
            print(f'<h2>{colored}</h2>')
        print('</div><hr>')
    print('</body></html>')
