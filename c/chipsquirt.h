/*
 * chipsquirt.h — per-letter color tinting for HTML headers.
 * Named for Chip Kidd, who understood that design is not decoration.
 *
 * Each letter gets its own shade — all within the same dark hue family,
 * shifting by a mathematical rule. Barely perceptible at a glance.
 * Quietly alive on inspection.
 *
 * Implements two modes: CS_SINE and CS_ORBIT.
 * No dependencies beyond math.h.
 * Compile with: gcc -lm chipsquirt.c demo.c -o demo
 */

#ifndef CHIPSQUIRT_H
#define CHIPSQUIRT_H

#include <stdio.h>

/* ── Types ─────────────────────────────────────────────────────────────────── */

typedef struct {
    double hc;   /* hue center, degrees      */
    double hd;   /* hue drift, degrees       */
    double sat;  /* saturation, percent      */
    double lc;   /* lightness center, percent */
    double lr;   /* lightness range, percent  */
} CS_Family;

typedef enum { CS_SINE, CS_ORBIT } CS_Mode;

/* ── Color families ─────────────────────────────────────────────────────────── */

extern const CS_Family CS_TEAL;      /* oceanic, cool         */
extern const CS_Family CS_MAGENTA;   /* warm, pressured       */
extern const CS_Family CS_AMBER;     /* candlelit, ancient    */
extern const CS_Family CS_VIOLET;    /* nocturnal, mathematical */
extern const CS_Family CS_SLATE;     /* formal, lapidary      */
extern const CS_Family CS_FOREST;    /* earthy, patient       */

/* ── API ─────────────────────────────────────────────────────────────────────
 *
 * cs_colorize — write colorized HTML spans for `text` to `out`.
 *
 *   out   : FILE* to write to (stdout, a file, etc.)
 *   fam   : color family (CS_TEAL, CS_MAGENTA, …)
 *   mode  : CS_SINE or CS_ORBIT
 *   phase : oscillation phase in radians — vary between calls for diversity
 *   text  : NUL-terminated UTF-8 string (ASCII characters only colored)
 *
 * Whitespace is passed through unchanged.
 * Each non-whitespace character is wrapped in <span style="color:rgb(…)">.
 */
void cs_colorize(FILE *out, CS_Family fam, CS_Mode mode, double phase,
                 const char *text);

#endif /* CHIPSQUIRT_H */
