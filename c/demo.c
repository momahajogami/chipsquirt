/*
 * demo.c — generates an HTML demo of all families and both modes.
 * Compile: make
 * Run:     ./demo > demo.html && open demo.html
 */

#include "chipsquirt.h"
#include <stdio.h>
#include <math.h>

static const CS_Family *FAMILIES[]  = {
    &CS_TEAL, &CS_MAGENTA, &CS_AMBER, &CS_VIOLET, &CS_SLATE, &CS_FOREST
};
static const char *FAMILY_NAMES[] = {
    "teal", "magenta", "amber", "violet", "slate", "forest"
};
static const CS_Mode MODES[]      = { CS_SINE, CS_ORBIT };
static const char *MODE_NAMES[]   = { "sine", "orbit" };

static const char *SENTENCES[] = {
    "The browser as operating system.",
    "Eleven million lines you should know.",
    "Coding is writing, electrified.",
    "The file. The process. The pipe.",
    "Grothendieck rewrote algebraic geometry from scratch.",
    "Named for Chip Kidd.",
    "The orbit never repeats.",
    "Each letter, its own color.",
    "Barely perceptible at a glance.",
    "Quietly alive on inspection.",
    "Dark. Hued. Alive.",
    "Design is not decoration.",
};
#define N_SENTENCES (sizeof(SENTENCES) / sizeof(SENTENCES[0]))

int main(void) {
    puts("<!DOCTYPE html>");
    puts("<html lang=\"en\"><head><meta charset=\"UTF-8\">");
    puts("<title>Chipsquirt — C Demo</title>");
    puts("<style>");
    puts("  body  { background:#fdfaf5; font-family:Georgia,serif; padding:3rem 4rem; max-width:800px; }");
    puts("  h1    { font-size:1.1rem; font-weight:normal; color:#bbb; margin-bottom:3rem; letter-spacing:.08em; text-transform:uppercase; }");
    puts("  .family { margin-bottom:3rem; }");
    puts("  .label  { font-size:0.72rem; color:#ccc; font-family:monospace; margin-bottom:0.2rem; }");
    puts("  h2    { font-size:1.5rem; font-weight:normal; margin:0 0 0.1rem; }");
    puts("  hr    { border:none; border-top:1px solid #e8e0d4; margin:2rem 0; }");
    puts("</style></head><body>");
    puts("<h1>Chipsquirt — C</h1>");

    int sent_idx = 0;
    int n_fam    = sizeof(FAMILIES)  / sizeof(FAMILIES[0]);
    int n_modes  = sizeof(MODES)     / sizeof(MODES[0]);

    for (int f = 0; f < n_fam; ++f) {
        puts("<div class=\"family\">");
        for (int m = 0; m < n_modes; ++m) {
            const char *sentence = SENTENCES[sent_idx % N_SENTENCES];
            ++sent_idx;
            printf("<p class=\"label\">%s / %s</p>\n", FAMILY_NAMES[f], MODE_NAMES[m]);
            fputs("<h2>", stdout);
            cs_colorize(stdout, *FAMILIES[f], MODES[m], 1.2, sentence);
            puts("</h2>");
        }
        puts("</div><hr>");
    }

    puts("</body></html>");
    return 0;
}
