#!/usr/bin/env python3
"""
demo_code.py — syntax highlighting + chipsquirt shading.

Color scheme: GitHub Light (https://github.com/primer/github-syntax-light)
Chipsquirt nudges each letter a few degrees around the token's base color.
The result should look like normal, readable syntax highlighting — just alive.

Run:
    python3 demo_code.py > code_demo.html && open code_demo.html
"""

import re
import sys
import os
import math
import random
import colorsys

sys.path.insert(0, os.path.dirname(__file__))
from chipsquirt import colorize_letters


# ── GitHub Light token colors ─────────────────────────────────────────────────
# Source: https://github.com/primer/github-syntax-light
# These are the colors GitHub uses when displaying code on github.com.

GITHUB_LIGHT = {
    'bg':        '#ffffff',
    'keyword':   '#d73a49',   # red      — control flow, declarations
    'string':    '#032f62',   # dark blue — string literals
    'comment':   '#6a737d',   # gray      — comments
    'number':    '#005cc5',   # blue      — numeric literals
    'function':  '#6f42c1',   # purple    — function/method names
    'name':      '#24292e',   # near-black — identifiers, variables
    'operator':  '#24292e',   # near-black — operators, punctuation
    'other':     '#24292e',
    '_source':   'https://github.com/primer/github-syntax-light',
    '_name':     'GitHub Light',
}

# Token display names for the legend
LEGEND_LABELS = {
    'keyword':  'keyword',
    'string':   'string',
    'comment':  'comment',
    'number':   'number',
    'function': 'function',
    'name':     'identifier',
    'operator': 'operator',
}


# ── Color math ────────────────────────────────────────────────────────────────

def hex_to_hsl(h):
    r = int(h[1:3], 16) / 255
    g = int(h[3:5], 16) / 255
    b = int(h[5:7], 16) / 255
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    return hue * 360, sat * 100, light * 100

def nudge(text, hex_color, hue_drift=3, light_range=2):
    """
    Per-letter sine drift around a base color.
    Stays within ±hue_drift degrees and ±light_range percent of the input.
    The legend color and the rendered color are the same color.
    """
    if not text.strip():
        return text
    h_base, s_base, l_base = hex_to_hsl(hex_color)
    phase = random.uniform(0, math.tau)
    result = []
    i = 0
    for ch in text:
        if ch in ' \t\n\r':
            result.append(ch)
            continue
        h = h_base + hue_drift  * math.sin(i * 0.45 * 0.71 + phase)
        l = l_base + light_range * math.sin(i * 0.45        + phase + 1.0)
        escaped = ch.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        result.append(f'<span style="color:hsl({h:.1f},{s_base:.1f}%,{l:.1f}%)">{escaped}</span>')
        i += 1
    return ''.join(result)


# ── Tokenizers ────────────────────────────────────────────────────────────────

PYTHON_KEYWORDS = {
    'False','None','True','and','as','assert','async','await','break','class',
    'continue','def','del','elif','else','except','finally','for','from',
    'global','if','import','in','is','lambda','nonlocal','not','or','pass',
    'raise','return','try','while','with','yield',
}
C_KEYWORDS = {
    'auto','break','case','char','const','continue','default','do','double',
    'else','enum','extern','float','for','goto','if','inline','int','long',
    'register','return','short','signed','sizeof','static','struct','switch',
    'typedef','union','unsigned','void','volatile','while',
}
HASKELL_KEYWORDS = {
    'case','class','data','default','deriving','do','else','forall','foreign',
    'hiding','if','import','in','infix','infixl','infixr','instance','let',
    'module','newtype','of','qualified','then','type','where',
}

def tokenize(source, keyword_set):
    patterns = [
        ('comment',    r'(?://[^\n]*|/\*[\s\S]*?\*/|#[^\n]*|--[^\n]*|\{-[\s\S]*?-\})'),
        ('string',     r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\''),
        ('number',     r'\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b'),
        ('name',       r'\b[A-Za-z_]\w*\b'),
        ('operator',   r'[=+\-*/<>!&|^~%@:,.()\[\]{}\\;]'),
        ('newline',    r'\n'),
        ('whitespace', r'[ \t]+'),
        ('other',      r'.'),
    ]
    combined = '|'.join(f'(?P<{n}>{p})' for n, p in patterns)
    for m in re.finditer(combined, source, re.DOTALL):
        kind = m.lastgroup
        text = m.group()
        if kind == 'name' and text in keyword_set:
            kind = 'keyword'
        yield kind, text

def colorize_source(source, keyword_set, palette):
    result = []
    for kind, text in tokenize(source, keyword_set):
        if kind in ('whitespace', 'newline'):
            result.append(text)
            continue
        hex_color = palette.get(kind, palette['other'])
        result.append(nudge(text, hex_color, hue_drift=10, light_range=6))
    return ''.join(result)


# ── Legend ────────────────────────────────────────────────────────────────────

def render_legend(palette):
    items = []
    for token, label in LEGEND_LABELS.items():
        color = palette.get(token, palette['other'])
        h, s, l = hex_to_hsl(color)
        items.append(
            f'<span class="key-item">'
            f'<span class="key-swatch" style="background:{color}"></span>'
            f'<span class="key-label" style="color:{color}">{label}</span>'
            f'</span>'
        )
    return '<div class="legend">' + ''.join(items) + '</div>'


# ── Snippets ──────────────────────────────────────────────────────────────────

SNIPPET_PYTHON = '''\
def orbit_color(fam, phase, i):
    """3D Lissajous path through HSV. The orbit never repeats."""
    PHI  = 1.6180339887   # golden ratio
    PHI2 = 2.6180339887   # phi + 1
    h = fam.hc + fam.hd * math.sin(i * FREQ + phase)
    s = clamp(0.0, 1.0,
              fam.sat / 100 + 0.18 * math.sin(i * FREQ * PHI + phase + 1.1))
    v = clamp(0.08, 0.60,
              0.30 + 0.18 * math.sin(i * FREQ * PHI2 + phase + 2.3))
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s, v)
    return f"rgb({int(r*255)},{int(g*255)},{int(b*255)})"'''

SNIPPET_C = '''\
/* 3D Lissajous path through HSV. The orbit never repeats. */
static RGB orbit_color(CS_Family f, double phase, int i) {
    double h = f.hc + f.hd * sin(i * FREQ + phase);
    double s = clamp(0, 1,
                     f.sat / 100.0
                     + 0.18 * sin(i * FREQ * PHI  + phase + 1.1));
    double v = clamp(0.08, 0.60,
                     0.30 + 0.18 * sin(i * FREQ * PHI2 + phase + 2.3));
    return hsv_to_rgb(h, s, v);
}'''

SNIPPET_HASKELL = '''\
-- 3D Lissajous path through HSV. The orbit never repeats.
letterColor f Orbit phase i =
    let h = hueCentre f + hueDrift f
              * sin (fromIntegral i * freq + phase)
        s = clamp 0 1
              $ saturation f / 100
              + 0.18 * sin (fromIntegral i * freq * phi + phase + 1.1)
        v = clamp 0.08 0.6
              $ 0.30 + 0.18 * sin (fromIntegral i * freq * phi2 + phase + 2.3)
        (r, g, b) = hsvToRgb h s v
    in printf "rgb(%d,%d,%d)" r g b'''


if __name__ == '__main__':
    blocks = [
        ('Python',  SNIPPET_PYTHON,  PYTHON_KEYWORDS),
        ('C',       SNIPPET_C,       C_KEYWORDS),
        ('Haskell', SNIPPET_HASKELL, HASKELL_KEYWORDS),
    ]

    print(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<title>Chipsquirt — Code Demo</title>
<style>
  body  {{ background:#f6f8fa; font-family:Georgia,serif;
           padding:3rem 4rem; max-width:860px; color:#24292e; }}
  h1   {{ font-size:1.1rem; font-weight:normal; color:#bbb;
          margin-bottom:0.5rem; letter-spacing:.08em; text-transform:uppercase; }}
  .sub {{ font-size:0.85rem; color:#aaa; margin-bottom:3rem; font-style:italic; }}
  .block {{ margin-bottom:2.5rem; }}
  .lang  {{ font-size:0.8rem; color:#888; font-family:monospace;
            margin-bottom:0.5rem; letter-spacing:.04em; }}
  .scheme-link {{ color:#aaa; text-decoration:none; font-family:monospace; }}
  .scheme-link:hover {{ text-decoration:underline; }}
  pre  {{ font-family:'JetBrains Mono','Fira Code','Menlo',monospace;
          font-size:0.88rem; line-height:1.75; background:#fff;
          padding:1.5rem 1.8rem; border:1px solid #e1e4e8; border-radius:6px;
          overflow-x:auto; margin:0 0 0.75rem; white-space:pre; }}
  .legend {{ display:flex; flex-wrap:wrap; gap:1rem 2rem;
             padding:0.6rem 0; margin-bottom:0.5rem; }}
  .key-item  {{ display:flex; align-items:center; gap:0.4rem; }}
  .key-swatch {{ width:10px; height:10px; border-radius:2px; flex-shrink:0; }}
  .key-label  {{ font-family:monospace; font-size:0.75rem; }}
  hr   {{ border:none; border-top:1px solid #e1e4e8; margin:2.5rem 0; }}
  .source {{ font-size:0.72rem; color:#ccc; margin-top:3rem; }}
  .source a {{ color:#ccc; }}
</style></head><body>
<h1>Chipsquirt</h1>
<p class="sub">the same function in three languages — GitHub Light + orbit mode</p>
<hr>""")

    for lang, snippet, keywords in blocks:
        colored = colorize_source(snippet, keywords, GITHUB_LIGHT)
        print(f'<div class="block">')
        source_url  = GITHUB_LIGHT['_source']
        source_name = GITHUB_LIGHT['_name']
        print(f'<p class="lang">{lang} &nbsp;·&nbsp; '
              f'<a class="scheme-link" href="{source_url}">{source_name}</a></p>')
        print(render_legend(GITHUB_LIGHT))
        print(f'<pre>{colored}</pre>')
        print('</div>')
        print('<hr>')

    print('</body></html>')
