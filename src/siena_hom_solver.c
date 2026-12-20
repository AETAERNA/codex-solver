#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define V 20
#define V2 (V*V)
#define V3 (V2*V)
#define V4 (V3*V)
#define V5 (V4*V)
#define MAX_TOKS 1024
#define MAX_SYMS 128
#define MAX_SEGS 64

static const char ALPHA[V+1] = "abcdefghilmnopqrstuz";

static float *p1, *p2, *p3, *p4, *p5;

static void load_lm(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "Cannot open LM %s\n", path); exit(1); }
    p1 = (float*)malloc(V * sizeof(float));
    p2 = (float*)malloc(V2 * sizeof(float));
    p3 = (float*)malloc(V3 * sizeof(float));
    p4 = (float*)malloc(V4 * sizeof(float));
    p5 = (float*)malloc(V5 * sizeof(float));
    if (fread(p1, sizeof(float), V, f) != V ||
        fread(p2, sizeof(float), V2, f) != V2 ||
        fread(p3, sizeof(float), V3, f) != V3 ||
        fread(p4, sizeof(float), V4, f) != V4 ||
        fread(p5, sizeof(float), V5, f) != V5) {
        fprintf(stderr, "Short read on LM %s\n", path); exit(1);
    }
    fclose(f);
}

static uint64_t rng_state = 88172645463325252ULL;
static inline uint64_t xrand(void) {
    uint64_t x = rng_state;
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    rng_state = x;
    return x * 2685821657736338717ULL;
}
static inline double rand01(void) {
    return (xrand() >> 11) * (1.0 / 9007199254740992.0);
}

static int char_to_idx(char c) {
    for (int i = 0; i < V; i++) if (ALPHA[i] == c) return i;
    return -1;
}

// Problem instance
static int n_syms = 0;
static char sym_names[MAX_SYMS][32];
static int sym_freq[MAX_SYMS];
static int n_segs = 0;
static int seg_start[MAX_SEGS];
static int seg_len[MAX_SEGS];
static int toks[MAX_TOKS];
static int n_toks = 0;

static int crib_val[MAX_SYMS];
static int is_locked[MAX_SYMS];
static int can_split[MAX_SYMS];
static int split_candidates[MAX_SYMS];
static int n_split_candidates = 0;

static int find_or_add_sym(const char *s) {
    for (int i = 0; i < n_syms; i++) if (strcmp(sym_names[i], s) == 0) return i;
    int id = n_syms++;
    strncpy(sym_names[id], s, 31);
    sym_names[id][31] = 0;
    sym_freq[id] = 0;
    crib_val[id] = -1;
    is_locked[id] = 0;
    can_split[id] = 0;
    return id;
}

static void load_cipher(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "Cannot open cipher %s\n", path); exit(1); }
    char line[4096];
    n_syms = 0; n_segs = 0; n_toks = 0;
    while (fgets(line, sizeof(line), f)) {
        char *p = strtok(line, " \t\r\n");
        if (!p) continue;
        seg_start[n_segs] = n_toks;
        int cnt = 0;
        while (p) {
            int sid = find_or_add_sym(p);
            toks[n_toks++] = sid;
            sym_freq[sid]++;
            cnt++;
            p = strtok(NULL, " \t\r\n");
        }
        seg_len[n_segs++] = cnt;
    }
    fclose(f);
}

static void load_cribs(const char *crib_csv, int hard_lock) {
    if (!crib_csv || !crib_csv[0]) return;
    char buf[2048];
    strncpy(buf, crib_csv, sizeof(buf)-1);
    buf[sizeof(buf)-1] = 0;
    char *tok = strtok(buf, ",");
    while (tok) {
        char *eq = strchr(tok, '=');
        if (eq) {
            *eq = 0;
            const char *sname = tok;
            int ci = char_to_idx(eq[1]);
            for (int i = 0; i < n_syms; i++) {
                if (strcmp(sym_names[i], sname) == 0 && ci >= 0) {
                    crib_val[i] = ci;
                    if (hard_lock) is_locked[i] = 1;
                }
            }
        }
        tok = strtok(NULL, ",");
    }
}

// Scoring parameters
static int g_allow_null = 1;
static double g_null_pen_per_tok = 0.015;
static double g_crib_pen = 0.0;
static double g_kl_weight = 1.5;
static int g_max_null_syms = 6;
static int g_max_null_toks = 40;
static int g_max_split_syms = 6;
static int g_min_split_freq = 6;
static double g_split_sym_pen = 0.02;  // bpc penalty per split symbol
static double g_split_bit_pen = 0.50;  // bits penalty per occurrence of a split symbol (MDL cost of latent choice)

static void setup_split_candidates(const char *split_csv) {
    n_split_candidates = 0;
    for (int s = 0; s < n_syms; s++) can_split[s] = 0;
    if (split_csv && split_csv[0]) {
        char buf[2048];
        strncpy(buf, split_csv, sizeof(buf)-1);
        buf[sizeof(buf)-1] = 0;
        char *tok = strtok(buf, ",");
        while (tok) {
            for (int s = 0; s < n_syms; s++) {
                if (strcmp(sym_names[s], tok) == 0 && !is_locked[s]) {
                    if (!can_split[s]) {
                        can_split[s] = 1;
                        split_candidates[n_split_candidates++] = s;
                    }
                }
            }
            tok = strtok(NULL, ",");
        }
    } else {
        for (int s = 0; s < n_syms; s++) {
            if (!is_locked[s] && sym_freq[s] >= g_min_split_freq) {
                can_split[s] = 1;
                split_candidates[n_split_candidates++] = s;
            }
        }
    }
}

// Key representation:
// key1[s] in 0..19 (letter) or 20 (NULL)
// key2[s] in -1 (unsplit) or 0..19 (secondary letter, must != key1[s], only allowed if key1[s] < 20 and can_split[s])

static double eval_key_viterbi(
    const int *key1, const int *key2,
    double *out_raw_bpc, int *out_emitted, int *out_null_toks,
    int *out_split_syms, int *out_split_toks, int *out_crib_hits,
    int print_segs
) {
    int null_syms = 0, null_toks = 0;
    int split_syms = 0, split_toks = 0;
    int crib_hits = 0, crib_miss = 0;
    for (int s = 0; s < n_syms; s++) {
        int v1 = key1[s];
        int v2 = key2[s];
        if (v1 == V) {
            null_syms++;
            null_toks += sym_freq[s];
        } else if (v2 >= 0) {
            split_syms++;
            split_toks += sym_freq[s];
        }
        if (crib_val[s] >= 0) {
            if (v1 == crib_val[s] && v2 < 0) crib_hits++;
            else if (v1 == crib_val[s] || v2 == crib_val[s]) crib_hits++;
            else crib_miss++;
        }
    }
    if (null_syms > g_max_null_syms || null_toks > g_max_null_toks ||
        split_syms > g_max_split_syms) {
        return -1e9;
    }

    int ch_cnt[V] = {0};
    double total_logp = 0.0;
    int total_chars = 0;

    int c0[MAX_TOKS], c1[MAX_TOKS];
    double dp[MAX_TOKS][16];
    uint8_t back[MAX_TOKS][16];
    int act_prev[16], act_cur[16];
    uint8_t seen[16];
    int dec_buf[MAX_TOKS];

    for (int sg = 0; sg < n_segs; sg++) {
        int st = seg_start[sg];
        int sl = seg_len[sg];
        int m = 0;
        for (int i = 0; i < sl; i++) {
            int sid = toks[st + i];
            int v1 = key1[sid];
            if (v1 == V) continue; // NULL
            c0[m] = v1;
            c1[m] = key2[sid];
            m++;
        }
        if (m == 0) {
            if (print_segs) printf("SEG %02d: \n", sg);
            continue;
        }
        total_chars += m;

        // Exact 5-gram Viterbi over 4-bit history mask
        int n_act_prev = 0;
        // j = 0
        dp[0][0] = p1[c0[0]];
        act_prev[n_act_prev++] = 0;
        if (c1[0] >= 0) {
            dp[0][1] = p1[c1[0]];
            act_prev[n_act_prev++] = 1;
        }

        for (int j = 1; j < m; j++) {
            int n_act_cur = 0;
            memset(seen, 0, 16);
            int max_b = (c1[j] >= 0) ? 2 : 1;
            for (int ai = 0; ai < n_act_prev; ai++) {
                int pm = act_prev[ai];
                double base = dp[j-1][pm];
                int ch1 = (pm & 1) ? c1[j-1] : c0[j-1];
                int ch2 = (j >= 2) ? (((pm >> 1) & 1) ? c1[j-2] : c0[j-2]) : 0;
                int ch3 = (j >= 3) ? (((pm >> 2) & 1) ? c1[j-3] : c0[j-3]) : 0;
                int ch4 = (j >= 4) ? (((pm >> 3) & 1) ? c1[j-4] : c0[j-4]) : 0;
                int h = 0;
                if (j == 1) h = ch1 * V;
                else if (j == 2) h = (ch2 * V + ch1) * V;
                else if (j == 3) h = ((ch3 * V + ch2) * V + ch1) * V;
                else h = (((ch4 * V + ch3) * V + ch2) * V + ch1) * V;

                for (int b = 0; b < max_b; b++) {
                    int ch = b ? c1[j] : c0[j];
                    double step = (j == 1) ? p2[h + ch] :
                                  (j == 2) ? p3[h + ch] :
                                  (j == 3) ? p4[h + ch] :
                                             p5[h + ch];
                    double sc = base + step;
                    int nm = ((pm << 1) | b) & 15;
                    if (!seen[nm] || sc > dp[j][nm]) {
                        if (!seen[nm]) {
                            seen[nm] = 1;
                            act_cur[n_act_cur++] = nm;
                        }
                        dp[j][nm] = sc;
                        back[j][nm] = (uint8_t)pm;
                    }
                }
            }
            n_act_prev = n_act_cur;
            memcpy(act_prev, act_cur, n_act_cur * sizeof(int));
        }

        // Best final state
        int best_m = act_prev[0];
        double best_sc = dp[m-1][best_m];
        for (int ai = 1; ai < n_act_prev; ai++) {
            int mk = act_prev[ai];
            if (dp[m-1][mk] > best_sc) {
                best_sc = dp[m-1][mk];
                best_m = mk;
            }
        }
        total_logp += best_sc;

        // Backtrack
        int cur = best_m;
        for (int j = m - 1; j >= 0; j--) {
            int b = cur & 1;
            int ch = b ? c1[j] : c0[j];
            dec_buf[j] = ch;
            ch_cnt[ch]++;
            if (j > 0) cur = back[j][cur];
        }
        if (print_segs) {
            printf("SEG %02d: ", sg);
            for (int j = 0; j < m; j++) putchar(ALPHA[dec_buf[j]]);
            putchar('\n');
        }
    }

    if (total_chars < 50) return -1e9;
    double bpc = -total_logp / (double)total_chars;
    double kl = 0.0;
    if (g_kl_weight > 0.0) {
        for (int c = 0; c < V; c++) {
            double q = (ch_cnt[c] + 0.5) / ((double)total_chars + 0.5 * V);
            double log_p = p1[c];
            double p = pow(2.0, log_p);
            kl += q * (log2(q) - log_p) + p * (log_p - log2(q));
        }
        kl *= 0.5;
    }

    // MDL-regularized objective:
    // Penalize split tokens by g_split_bit_pen bits per occurrence (divided by total_chars to be in bpc units)
    double split_tok_cost = g_split_bit_pen * ((double)split_toks / (double)total_chars);
    double obj = -bpc
                 - g_null_pen_per_tok * ((double)null_toks / (double)n_toks)
                 - g_split_sym_pen * split_syms
                 - split_tok_cost
                 - g_crib_pen * crib_miss
                 - g_kl_weight * kl;

    if (out_raw_bpc) *out_raw_bpc = bpc;
    if (out_emitted) *out_emitted = total_chars;
    if (out_null_toks) *out_null_toks = null_toks;
    if (out_split_syms) *out_split_syms = split_syms;
    if (out_split_toks) *out_split_toks = split_toks;
    if (out_crib_hits) *out_crib_hits = crib_hits;
    return obj;
}

int main(int argc, char **argv) {
    const char *lm_path = NULL;
    const char *cipher_path = NULL;
    const char *crib_csv = "";
    const char *split_csv = "";
    int restarts = 30;
    int iters = 40000;
    int hard_cribs = 1;
    uint64_t seed = 14541454ULL;
    double t_start = 0.5;
    double t_end = 0.008;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--lm") && i+1 < argc) lm_path = argv[++i];
        else if (!strcmp(argv[i], "--cipher") && i+1 < argc) cipher_path = argv[++i];
        else if (!strcmp(argv[i], "--cribs") && i+1 < argc) crib_csv = argv[++i];
        else if (!strcmp(argv[i], "--split-syms") && i+1 < argc) split_csv = argv[++i];
        else if (!strcmp(argv[i], "--max-split-syms") && i+1 < argc) g_max_split_syms = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--min-split-freq") && i+1 < argc) g_min_split_freq = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--split-sym-pen") && i+1 < argc) g_split_sym_pen = atof(argv[++i]);
        else if (!strcmp(argv[i], "--split-bit-pen") && i+1 < argc) g_split_bit_pen = atof(argv[++i]);
        else if (!strcmp(argv[i], "--restarts") && i+1 < argc) restarts = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--iters") && i+1 < argc) iters = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--allow-null") && i+1 < argc) g_allow_null = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--hard-cribs") && i+1 < argc) hard_cribs = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--crib-pen") && i+1 < argc) g_crib_pen = atof(argv[++i]);
        else if (!strcmp(argv[i], "--kl-weight") && i+1 < argc) g_kl_weight = atof(argv[++i]);
        else if (!strcmp(argv[i], "--seed") && i+1 < argc) seed = strtoull(argv[++i], NULL, 10);
    }
    if (!lm_path || !cipher_path) {
        fprintf(stderr, "Usage: hom_split_solver --lm <bin> --cipher <tok> ...\n");
        return 1;
    }

    rng_state = seed;
    load_lm(lm_path);
    load_cipher(cipher_path);
    load_cribs(crib_csv, hard_cribs);
    setup_split_candidates(split_csv);

    int free_syms[MAX_SYMS], n_free = 0;
    for (int s = 0; s < n_syms; s++) if (!is_locked[s]) free_syms[n_free++] = s;

    int best_key1[MAX_SYMS], best_key2[MAX_SYMS];
    double best_obj = -1e9;
    double best_bpc = 99.0;
    int best_emitted = 0, best_nulls = 0, best_ssyms = 0, best_stoks = 0, best_chits = 0;

    int n_vals = g_allow_null ? (V + 1) : V;

    for (int r = 0; r < restarts; r++) {
        int key1[MAX_SYMS], key2[MAX_SYMS];
        for (int s = 0; s < n_syms; s++) {
            if (is_locked[s] && crib_val[s] >= 0) {
                key1[s] = crib_val[s];
            } else {
                key1[s] = (int)(xrand() % V);
            }
            key2[s] = -1;
        }
        double cur_obj = eval_key_viterbi(key1, key2, NULL, NULL, NULL, NULL, NULL, NULL, 0);
        double log_ratio = log(t_end / t_start);

        for (int it = 0; it < iters; it++) {
            double T = t_start * exp(log_ratio * ((double)it / (double)iters));
            int mv = (int)(xrand() % 100);

            if (mv < 55) {
                // Change primary value of a free symbol
                int s = free_syms[xrand() % n_free];
                int old1 = key1[s], old2 = key2[s];
                int nv = (int)(xrand() % n_vals);
                if (nv == old1) continue;
                key1[s] = nv;
                if (nv == V || nv == key2[s]) key2[s] = -1;
                double nxt = eval_key_viterbi(key1, key2, NULL, NULL, NULL, NULL, NULL, NULL, 0);
                double d = nxt - cur_obj;
                if (d >= 0 || rand01() < exp(d / T)) cur_obj = nxt;
                else { key1[s] = old1; key2[s] = old2; }
            } else if (mv < 75 && n_free >= 2) {
                // Swap primary values of two free symbols
                int s1 = free_syms[xrand() % n_free];
                int s2 = free_syms[xrand() % n_free];
                if (s1 == s2) continue;
                int o1a = key1[s1], o1b = key2[s1], o2a = key1[s2], o2b = key2[s2];
                key1[s1] = o2a; key1[s2] = o1a;
                if (key1[s1] == V || key1[s1] == key2[s1]) key2[s1] = -1;
                if (key1[s2] == V || key1[s2] == key2[s2]) key2[s2] = -1;
                double nxt = eval_key_viterbi(key1, key2, NULL, NULL, NULL, NULL, NULL, NULL, 0);
                double d = nxt - cur_obj;
                if (d >= 0 || rand01() < exp(d / T)) cur_obj = nxt;
                else { key1[s1] = o1a; key2[s1] = o1b; key1[s2] = o2a; key2[s2] = o2b; }
            } else if (g_max_split_syms > 0 && n_split_candidates > 0) {
                // Toggle or mutate secondary split letter on a candidate symbol
                int s = split_candidates[xrand() % n_split_candidates];
                if (key1[s] == V) continue;
                int old2 = key2[s];
                int nv;
                if (old2 < 0) {
                    nv = (int)(xrand() % V);
                    if (nv == key1[s]) continue;
                } else {
                    if ((xrand() % 3) == 0) nv = -1; // unsplit
                    else {
                        nv = (int)(xrand() % V);
                        if (nv == key1[s] || nv == old2) continue;
                    }
                }
                key2[s] = nv;
                double nxt = eval_key_viterbi(key1, key2, NULL, NULL, NULL, NULL, NULL, NULL, 0);
                double d = nxt - cur_obj;
                if (d >= 0 || rand01() < exp(d / T)) cur_obj = nxt;
                else key2[s] = old2;
            }
        }

        double bpc; int em, nt, ss, st, ch;
        double fobj = eval_key_viterbi(key1, key2, &bpc, &em, &nt, &ss, &st, &ch, 0);
        if (fobj > best_obj) {
            best_obj = fobj; best_bpc = bpc; best_emitted = em; best_nulls = nt;
            best_ssyms = ss; best_stoks = st; best_chits = ch;
            memcpy(best_key1, key1, sizeof(key1));
            memcpy(best_key2, key2, sizeof(key2));
        }
    }

    printf("RESULT obj=%.5f bpc=%.5f emitted=%d null_toks=%d split_syms=%d split_toks=%d crib_hits=%d\n",
           best_obj, best_bpc, best_emitted, best_nulls, best_ssyms, best_stoks, best_chits);
    printf("KEY");
    for (int s = 0; s < n_syms; s++) {
        if (best_key1[s] == V) printf(" %s=NULL", sym_names[s]);
        else if (best_key2[s] >= 0) printf(" %s=%c|%c", sym_names[s], ALPHA[best_key1[s]], ALPHA[best_key2[s]]);
        else printf(" %s=%c", sym_names[s], ALPHA[best_key1[s]]);
    }
    putchar('\n');
    eval_key_viterbi(best_key1, best_key2, NULL, NULL, NULL, NULL, NULL, NULL, 1);
    return 0;
}
