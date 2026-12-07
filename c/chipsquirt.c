#include "chipsquirt.h"
#include <math.h>
#include <ctype.h>

#define PHI  1.6180339887
#define PHI2 2.6180339887
#define FREQ 0.45

/* ── Color families ─────────────────────────────────────────────────────────── */

const CS_Family CS_TEAL    = { 172, 12, 70, 28, 8 };
const CS_Family CS_MAGENTA = { 312, 10, 65, 26, 8 };
const CS_Family CS_AMBER   = {  36,  8, 75, 28, 8 };
const CS_Family CS_VIOLET  = { 268, 14, 60, 26, 8 };
const CS_Family CS_SLATE   = { 215,  8, 40, 28, 8 };
const CS_Family CS_FOREST  = { 140, 10, 60, 25, 8 };

/* ── Color math ──────────────────────────────────────────────────────────────── */

static double clamp(double lo, double hi, double x) {
    return x < lo ? lo : x > hi ? hi : x;
}

static double fmod360(double x) {
    x = fmod(x, 360.0);
    return x < 0 ? x + 360.0 : x;
}

typedef struct { int r, g, b; } RGB;

static RGB hsl_to_rgb(double h, double s_pct, double l_pct) {
    double s = s_pct / 100.0, l = l_pct / 100.0;
    double c = (1.0 - fabs(2.0 * l - 1.0)) * s;
    double h6 = fmod360(h) / 60.0;
    double x = c * (1.0 - fabs(fmod(h6, 2.0) - 1.0));
    double m = l - c / 2.0;
    double r, g, b;
    int sector = (int)h6;
    switch (sector) {
        case 0: r=c; g=x; b=0; break;
        case 1: r=x; g=c; b=0; break;
        case 2: r=0; g=c; b=x; break;
        case 3: r=0; g=x; b=c; break;
        case 4: r=x; g=0; b=c; break;
        default:r=c; g=0; b=x; break;
    }
    RGB out = { (int)((r+m)*255), (int)((g+m)*255), (int)((b+m)*255) };
    return out;
}

static RGB hsv_to_rgb(double h, double s, double v) {
    double c = v * s;
    double h6 = fmod360(h) / 60.0;
    double x = c * (1.0 - fabs(fmod(h6, 2.0) - 1.0));
    double m = v - c;
    double r, g, b;
    int sector = (int)h6;
    switch (sector) {
        case 0: r=c; g=x; b=0; break;
        case 1: r=x; g=c; b=0; break;
        case 2: r=0; g=c; b=x; break;
        case 3: r=0; g=x; b=c; break;
        case 4: r=x; g=0; b=c; break;
        default:r=c; g=0; b=x; break;
    }
    RGB out = { (int)((r+m)*255), (int)((g+m)*255), (int)((b+m)*255) };
    return out;
}

/* ── Per-letter color ─────────────────────────────────────────────────────────── */

static RGB sine_color(CS_Family f, double phase, int i) {
    double h = f.hc + f.hd * sin(i * FREQ * 0.71 + phase);
    double l = clamp(10, 45, f.lc + f.lr * sin(i * FREQ + phase + 1.0));
    return hsl_to_rgb(h, f.sat, l);
}

static RGB orbit_color(CS_Family f, double phase, int i) {
    double h = f.hc + f.hd * sin(i * FREQ + phase);
    double s = clamp(0, 1,    f.sat / 100.0 + 0.18 * sin(i * FREQ * PHI  + phase + 1.1));
    double v = clamp(0.08, 0.60,        0.30 + 0.18 * sin(i * FREQ * PHI2 + phase + 2.3));
    return hsv_to_rgb(h, s, v);
}

/* ── HTML output ─────────────────────────────────────────────────────────────── */

static void write_escaped(FILE *out, char c) {
    switch (c) {
        case '&': fputs("&amp;", out); break;
        case '<': fputs("&lt;",  out); break;
        case '>': fputs("&gt;",  out); break;
        default:  fputc(c, out);       break;
    }
}

void cs_colorize(FILE *out, CS_Family fam, CS_Mode mode, double phase,
                 const char *text) {
    int i = 0;
    for (const char *p = text; *p; ++p) {
        char c = *p;
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') {
            fputc(c, out);
            continue;
        }
        RGB rgb = (mode == CS_ORBIT)
            ? orbit_color(fam, phase, i)
            : sine_color (fam, phase, i);
        fprintf(out, "<span style=\"color:rgb(%d,%d,%d)\">", rgb.r, rgb.g, rgb.b);
        write_escaped(out, c);
        fputs("</span>", out);
        ++i;
    }
}
