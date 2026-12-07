# Chipsquirt

*Each letter, its own color.*

---

Chipsquirt gives each character in a string its own shade — all within the same
dark hue family, shifting by a mathematical rule. The effect is barely
perceptible at a glance. Quietly alive on inspection.

Named for Chip Kidd, who understood that design is not decoration.

---

## See it

```
python3 python/chipsquirt.py > demo.html
open demo.html
```

---

## The idea

A header is not flat. The letters breathe at different rates. Chipsquirt makes
that visible — not loudly, not decoratively, but *structurally*, the way a good
typeface has texture you feel before you see.

The hue stays in one family. The lightness moves. The result is a surface, not
a gradient.

---

## Color families

Six families. Each one dark. Each one hued.

| Family | Character |
|--------|-----------|
| `teal` | oceanic, cool |
| `magenta` | warm, pressured |
| `amber` | candlelit, ancient |
| `violet` | nocturnal, mathematical |
| `slate` | formal, lapidary |
| `forest` | earthy, patient |

---

## Modes

Six ways for the letters to move.

| Mode | Motion |
|------|--------|
| `sine` | smooth wave — meditative, rhythmic |
| `walk` | random drift — wanders, never settles |
| `random` | independent per-letter — speckled, restless |
| `unit-squared` | parabolic — most letters near-black, rare bright flash |
| `fourth-power-interval` | like unit-squared but t⁴ — flashes rarer, more startling |
| `orbit` | 3D Lissajous path through HSV — never repeats |

`orbit` is the signature mode. Three incommensurate frequencies (1, φ, φ²) drive
a quasi-periodic path through color space. Each letter lands at a unique point
on the torus.

---

## Four languages

The same idea in four languages, because the idea is bigger than any one of them.

| Language | File | Run |
|----------|------|-----|
| Python | `python/chipsquirt.py` | `python3 python/chipsquirt.py > demo.html` |
| JavaScript | `javascript/chipsquirt.js` | import or `<script>` tag |
| Haskell | `haskell/` | `cd haskell && cabal run > demo.html` |
| C | `c/` | `cd c && make && ./demo > demo.html` |

Each implementation writes the same output: `<span style="color:…">` elements,
one per character. Drop them anywhere.

Python and JavaScript implement all six modes. Haskell and C implement `sine`
and `orbit` — the two pure modes, with no random state.

---

## Python

```python
from chipsquirt import teal, apply_to_headers

html = apply_to_headers(html, teal, levels=['h1'], mode='orbit')
```

All six color families. All six modes. Reference implementation.

Run the script directly to generate a demo of every family and mode:

```
python3 python/chipsquirt.py > demo.html
```

---

## JavaScript

```javascript
import { colorize, teal } from './chipsquirt.js';

document.querySelectorAll('h1').forEach(el => colorize(el, teal, 'orbit'));
```

No dependencies. Use as an ES module or drop the script into a page and call
`Chipsquirt.colorize(el, Chipsquirt.teal, 'orbit')`. All six modes.

---

## Haskell

```haskell
import Chipsquirt (teal, Orbit, colorize)

main :: IO ()
main = putStr (colorize teal Orbit 0.0 "Eleven million lines you should know.")
```

Pure functions throughout. `Sine` and `Orbit` — the two modes whose color at
position *i* depends only on *i*, not on any prior state.

```
cd haskell && cabal run > demo.html
```

---

## C

```c
#include "chipsquirt.h"

cs_colorize(stdout, CS_TEAL, CS_ORBIT, 0.0, "Eleven million lines.");
```

No dependencies beyond `math.h`. `CS_SINE` and `CS_ORBIT`. Writes HTML to any
`FILE *`. Compile with `gcc -lm`.

```
cd c && make && ./demo > demo.html
```

---

## Using with code

Chipsquirt works on code too — but code has rules that prose does not.

**Use a light background** unless you have a specific reason not to. Syntax
highlighting was designed for light backgrounds, and chipsquirt reads better
against cream or white than against dark.

**Start from a published color scheme.** Don't invent token colors. Use
something established — GitHub Light, Solarized Light, Atom One Light — and
use those colors as the center values for each token type. Chipsquirt's job
is to drift around those centers, not replace them.

```python
# Right approach: published base color, small drift
nudge(text, hex_color='#d73a49', hue_drift=3, light_range=2, mode='orbit')

# Wrong: inventing a color family from scratch for code
colorize_letters(text, hue_center=172, hue_drift=12, ...)
```

**Show the key.** When displaying colorized code, include a legend mapping
each token type to its color. Readers expect to know what the colors mean.

**Keep the drift small.** `hue_drift=3` and `light_range=2` are good starting
values for code. You should barely be able to tell the letters aren't uniform.
If someone notices the variation before they notice the syntax structure,
the drift is too strong.

The `python/demo_code.py` script shows all three rules in action: GitHub Light
colors, light background, legend included, orbit mode at minimum drift.

```
python3 python/demo_code.py > code_demo.html && open code_demo.html
```

---

*For people who love and respect text.*
