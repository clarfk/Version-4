/* Independent recomputation of a point's time, written from the definition (not translated from the Python).
   Filter per position: P(z | a,b) proportional to 2^(c_z + A_z[a] + B_z[b]), z = 0 fixed at 0, K = 3 labels.
   alpha = I(XY;Z), beta_x = I(X;Z), beta_y = I(Y;Z), summed over parts weighted by part size.
   join time = max(L + alpha - beta_x, L + alpha - beta_y, 2L - ell + alpha - beta_x - beta_y, Lout) + delta.
   total = max over joins, plus runs.   compile: gcc -O2 -o time time.c -lm      run: ./time inputs.txt */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define N 7
#ifndef K
#define K 3
#endif
static double mi_terms(double J[N][N], double th[], double *bx, double *by) {
    double pz[K] = {0}, pza[K][N] = {{0}}, pzb[K][N] = {{0}}, pa[N] = {0}, pb[N] = {0}, cond[K][N][N];
    for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) {
        double l[K], mx, s = 0; l[0] = 0;
        for (int z = 1; z < K; z++) { double *t = th + (z - 1) * (1 + 2 * N); l[z] = t[0] + t[1 + a] + t[1 + N + b]; }
        mx = l[0]; for (int z = 1; z < K; z++) if (l[z] > mx) mx = l[z];
        for (int z = 0; z < K; z++) { cond[z][a][b] = pow(2.0, l[z] - mx); s += cond[z][a][b]; }
        for (int z = 0; z < K; z++) cond[z][a][b] /= s;
        pa[a] += J[a][b]; pb[b] += J[a][b];
    }
    for (int z = 0; z < K; z++) for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) {
        double p = cond[z][a][b] * J[a][b]; pz[z] += p; pza[z][a] += p; pzb[z][b] += p; }
    double al = 0, x = 0, y = 0;
    for (int z = 0; z < K; z++) {
        for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) {
            double p = cond[z][a][b] * J[a][b]; if (p > 1e-300) al += p * log2(p / (pz[z] * J[a][b])); }
        for (int a = 0; a < N; a++) if (pza[z][a] > 1e-300) x += pza[z][a] * log2(pza[z][a] / (pz[z] * pa[a]));
        for (int b = 0; b < N; b++) if (pzb[z][b] > 1e-300) y += pzb[z][b] * log2(pzb[z][b] / (pz[z] * pb[b]));
    }
    *bx = x; *by = y; return al;
}
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); char w[64]; int joins; double runs, total = 0;
    fscanf(f, "%s %d %s %lf", w, &joins, w, &runs);
    for (int i = 0; i < joins; i++) {
        fscanf(f, "%s", w);
        if (!strcmp(w, "fixed")) { double t; fscanf(f, "%lf", &t); if (t > total) total = t; continue; }
        double L, ell, delta, Lout; int parts;
        fscanf(f, "%s %lf %s %lf %s %lf %s %lf %s %d", w, &L, w, &ell, w, &delta, w, &Lout, w, &parts);
        double A = 0, BX = 0, BY = 0;
        for (int p = 0; p < parts; p++) {
            double size, J[N][N], th[(K - 1) * (1 + 2 * N)], bx, by;
            fscanf(f, "%s %s %lf", w, w, &size);
            for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) fscanf(f, "%lf", &J[a][b]);
            for (int t = 0; t < (K - 1) * (1 + 2 * N); t++) fscanf(f, "%lf", &th[t]);
            double al = mi_terms(J, th, &bx, &by); A += size * al; BX += size * bx; BY += size * by;
        }
        double t = fmax(fmax(L + A - BX, L + A - BY), 2 * L - ell + A - BX - BY);
        if (Lout >= 0) t = fmax(t, Lout);
        t += delta; if (t > total) total = t;
    }
    printf("%.10f\n", total + runs);
    return 0;
}
