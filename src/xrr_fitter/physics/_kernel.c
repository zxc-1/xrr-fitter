/*
 * Single authoritative C11 nogil kernel for ordinary/periodic Parratt
 * reflectivity, analytic forward-tangent Jacobians, and fused adaptive
 * (17 -> 33 -> 65) Gauss-Hermite resolution quadrature.
 *
 * Uses only the standard CPython Py_buffer C-API and <math.h> so no third-party
 * C headers are required and compilation is portable across Apple Clang, GCC,
 * and Windows MSVC.
 */

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <float.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

#if defined(_MSC_VER)
#pragma float_control(precise, on)
#else
#pragma STDC FP_CONTRACT OFF
#endif

#ifdef __APPLE__
extern void __sincos(double, double *, double *);
#endif

#define BRANCH_EPSILON_A2 1e-36
#define K_PI 3.141592653589793238462643383279502884
#define K_DEG2RAD (K_PI / 180.0)
#define K_SQRT2 1.414213562373095048801688724209698079
#define STACK_PARAM_CAP 32
#define STACK_SPAN_CAP 16

typedef struct {
    double re;
    double im;
} cpx;

typedef struct {
    Py_ssize_t start_medium;
    Py_ssize_t layer_count;
    Py_ssize_t repeats;
} SpanSpec;

typedef enum {
    KERR_OK = 0,
    KERR_ZERO_KZ = 1,
    KERR_ZERO_FRESNEL = 2,
    KERR_ZERO_PARRATT = 3,
    KERR_ZERO_PERIODIC = 4,
    KERR_INVALID_MOBIUS = 5,
    KERR_NONFINITE_ARITH = 6,
    KERR_NONFINITE_QUERY = 7,
    KERR_NONFINITE_GH_AVG = 8,
    KERR_THETA_QZ_DOMAIN = 9,
    KERR_NONFINITE_QZ_JAC = 10,
    KERR_OOM = 11
} KernelErr;

static inline int cpx_isfinite(cpx z) {
    return isfinite(z.re) && isfinite(z.im);
}

static inline cpx cpx_add(cpx a, cpx b) {
    return (cpx){a.re + b.re, a.im + b.im};
}

static inline cpx cpx_sub(cpx a, cpx b) {
    return (cpx){a.re - b.re, a.im - b.im};
}

static inline cpx cpx_mul(cpx a, cpx b) {
    return (cpx){a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re};
}

static inline cpx cpx_mul_real(cpx a, double s) {
    return (cpx){a.re * s, a.im * s};
}

static inline cpx cpx_neg_2j_mul(cpx a) {
    /* -2i * (re + i*im) = 2*im - 2i*re */
    return (cpx){2.0 * a.im, -2.0 * a.re};
}

static inline double cpx_abs(cpx z) {
    double ar = fabs(z.re);
    double ai = fabs(z.im);
    double mx = (ar >= ai) ? ar : ai;
    if (mx > 1e-150 && mx < 1e150) {
        return sqrt(z.re * z.re + z.im * z.im);
    }
    return hypot(z.re, z.im);
}

static inline double cpx_abs2(cpx z) {
    double ar = fabs(z.re);
    double ai = fabs(z.im);
    double mx = (ar >= ai) ? ar : ai;
    if (mx > 1e-150 && mx < 1e150) {
        return z.re * z.re + z.im * z.im;
    }
    double h = hypot(z.re, z.im);
    return h * h;
}

static inline cpx cpx_div(cpx a, cpx b, int *zero_err) {
    if (b.re == 0.0 && b.im == 0.0) {
        *zero_err = 1;
        return (cpx){NAN, NAN};
    }
    double abs_bre = fabs(b.re);
    double abs_bim = fabs(b.im);
    if (abs_bre >= abs_bim) {
        double ratio = b.im / b.re;
        double denom = b.re + b.im * ratio;
        if (denom == 0.0) {
            *zero_err = 1;
            return (cpx){NAN, NAN};
        }
        return (cpx){(a.re + a.im * ratio) / denom, (a.im - a.re * ratio) / denom};
    } else {
        double ratio = b.re / b.im;
        double denom = b.re * ratio + b.im;
        if (denom == 0.0) {
            *zero_err = 1;
            return (cpx){NAN, NAN};
        }
        return (cpx){(a.re * ratio + a.im) / denom, (a.im * ratio - a.re) / denom};
    }
}

static inline cpx cpx_sqrt_raw(cpx z) {
    if (z.re == 0.0 && z.im == 0.0) {
        return (cpx){0.0, 0.0};
    }
    double h = cpx_abs(z);
    if (!isfinite(h)) {
        return (cpx){NAN, NAN};
    }
    if (z.re >= 0.0) {
        double u = sqrt(0.5 * h + 0.5 * z.re);
        double v = (u == 0.0) ? 0.0 : (0.5 * z.im / u);
        return (cpx){u, v};
    } else {
        double v_mag = sqrt(0.5 * h - 0.5 * z.re);
        double v = copysign(v_mag, z.im);
        double u = (v_mag == 0.0) ? 0.0 : (0.5 * fabs(z.im) / v_mag);
        return (cpx){u, v};
    }
}

static inline int cpx_needs_branch_flip(cpx z) {
    return (z.im > 0.0) || (z.im == 0.0 && z.re < 0.0);
}

static inline cpx cpx_select_decaying(cpx raw) {
    if (cpx_needs_branch_flip(raw)) {
        return (cpx){-raw.re, -raw.im};
    }
    return raw;
}

static inline cpx cpx_exp(cpx z) {
    if (!isfinite(z.re) || !isfinite(z.im)) {
        return (cpx){NAN, NAN};
    }
    double r = exp(z.re);
    if (r == 0.0) {
        return (cpx){0.0, 0.0};
    }
    if (!isfinite(r)) {
        return (cpx){NAN, NAN};
    }
#ifdef __APPLE__
    double s = 0.0, c = 0.0;
    __sincos(z.im, &s, &c);
    return (cpx){r * c, r * s};
#else
    return (cpx){r * cos(z.im), r * sin(z.im)};
#endif
}

typedef struct {
    Py_ssize_t medium_count;
    const cpx *sld;
    const double *thickness;
    const double *roughness;
    Py_ssize_t span_count;
    const SpanSpec *spans;
    Py_ssize_t param_count;
    const cpx *sld_jac;        /* shape (M, P) */
    const double *thick_jac;   /* shape (M, P) */
    const double *rough_jac;   /* shape (M-1, P) */
} StackView;

static inline KernelErr compute_kz_primal(double qz, const StackView *st, Py_ssize_t m, cpx *out_kz) {
    cpx rel = cpx_sub(st->sld[m], st->sld[0]);
    if (rel.im == 0.0) {
        rel.im = BRANCH_EPSILON_A2;
    }
    double half_q = 0.5 * qz;
    double q2 = half_q * half_q;
    if (!isfinite(q2)) {
        return KERR_NONFINITE_ARITH;
    }
    cpx rad = {q2 - 4.0 * K_PI * rel.re, -4.0 * K_PI * rel.im};
    cpx kz = cpx_select_decaying(cpx_sqrt_raw(rad));
    if (!cpx_isfinite(kz)) {
        return KERR_NONFINITE_ARITH;
    }
    *out_kz = kz;
    return KERR_OK;
}

static inline cpx compute_interface_factor(cpx upper, cpx lower, double sigma) {
    return cpx_exp(cpx_mul_real(cpx_mul(cpx_mul_real(upper, -2.0), lower), sigma * sigma));
}

static inline cpx compute_layer_phase(cpx kz, double thickness) {
    return cpx_exp(cpx_mul_real(cpx_neg_2j_mul(kz), thickness));
}

static inline KernelErr compute_interface_primal(
    cpx upper,
    cpx lower,
    double sigma,
    cpx *out_refl
) {
    cpx den = cpx_add(upper, lower);
    int zero_err = 0;
    cpx bare = cpx_div(cpx_sub(upper, lower), den, &zero_err);
    if (zero_err) {
        return KERR_ZERO_FRESNEL;
    }
    cpx factor = compute_interface_factor(upper, lower, sigma);
    cpx refl = cpx_mul(bare, factor);
    if (!cpx_isfinite(refl)) {
        return KERR_NONFINITE_ARITH;
    }
    *out_refl = refl;
    return KERR_OK;
}

static inline KernelErr mobius_normalize_primal(cpx mat[2][2]) {
    double s00 = cpx_abs(mat[0][0]);
    double s01 = cpx_abs(mat[0][1]);
    double s10 = cpx_abs(mat[1][0]);
    double s11 = cpx_abs(mat[1][1]);
    double upper = (s00 >= s01) ? s00 : s01;
    double lower = (s10 >= s11) ? s10 : s11;
    double scale = (upper >= lower) ? upper : lower;
    if (!isfinite(scale) || scale == 0.0) {
        return KERR_INVALID_MOBIUS;
    }
    double inv = 1.0 / scale;
    if (!isfinite(inv)) {
        return KERR_NONFINITE_ARITH;
    }
    for (int r = 0; r < 2; ++r) {
        for (int c = 0; c < 2; ++c) {
            mat[r][c] = cpx_mul_real(mat[r][c], inv);
            if (!cpx_isfinite(mat[r][c])) {
                return KERR_INVALID_MOBIUS;
            }
        }
    }
    return KERR_OK;
}

static inline KernelErr mobius_compose_primal(const cpx left[2][2], const cpx right[2][2], cpx out[2][2]) {
    cpx prod[2][2];
    for (int r = 0; r < 2; ++r) {
        for (int c = 0; c < 2; ++c) {
            prod[r][c] = cpx_add(cpx_mul(left[r][0], right[0][c]), cpx_mul(left[r][1], right[1][c]));
        }
    }
    KernelErr err = mobius_normalize_primal(prod);
    if (err != KERR_OK) {
        return err;
    }
    memcpy(out, prod, sizeof(prod));
    return KERR_OK;
}

static KernelErr mobius_power_primal(const cpx base_in[2][2], Py_ssize_t exponent, cpx out[2][2]) {
    if (exponent <= 0) {
        out[0][0] = (cpx){1.0, 0.0};
        out[0][1] = (cpx){0.0, 0.0};
        out[1][0] = (cpx){0.0, 0.0};
        out[1][1] = (cpx){1.0, 0.0};
        return KERR_OK;
    }
    cpx base[2][2];
    memcpy(base, base_in, sizeof(base));
    int have_res = 0;
    cpx res[2][2];
    Py_ssize_t rem = exponent;
    while (rem > 0) {
        if (rem & 1) {
            if (!have_res) {
                memcpy(res, base, sizeof(base));
                have_res = 1;
            } else {
                KernelErr err = mobius_compose_primal(res, base, res);
                if (err != KERR_OK) {
                    return err;
                }
            }
        }
        rem >>= 1;
        if (rem > 0) {
            KernelErr err = mobius_compose_primal(base, base, base);
            if (err != KERR_OK) {
                return err;
            }
        }
    }
    memcpy(out, res, sizeof(res));
    return KERR_OK;
}

static KernelErr apply_periodic_layer_primal(double qz, const StackView *st, Py_ssize_t medium, cpx *amp) {
    cpx kz_up, kz_lo, refl;
    KernelErr err = compute_kz_primal(qz, st, medium - 1, &kz_up);
    if (err != KERR_OK) return err;
    err = compute_kz_primal(qz, st, medium, &kz_lo);
    if (err != KERR_OK) return err;
    err = compute_interface_primal(kz_up, kz_lo, st->roughness[medium - 1], &refl);
    if (err != KERR_OK) return err;
    cpx phase = cpx_exp(cpx_mul_real(cpx_neg_2j_mul(kz_lo), st->thickness[medium]));
    if (!cpx_isfinite(phase)) return KERR_NONFINITE_ARITH;
    cpx prop = cpx_mul(*amp, phase);
    cpx den = cpx_add((cpx){1.0, 0.0}, cpx_mul(refl, prop));
    int zero_err = 0;
    cpx next = cpx_div(cpx_add(refl, prop), den, &zero_err);
    if (zero_err) return KERR_ZERO_PERIODIC;
    if (!cpx_isfinite(next)) return KERR_NONFINITE_ARITH;
    *amp = next;
    return KERR_OK;
}

static KernelErr eval_parratt_point(double qz, const StackView *st, double *out_intensity) {
    Py_ssize_t M = st->medium_count;
    if (st->span_count == 0) {
        cpx kz_lo;
        KernelErr err = compute_kz_primal(qz, st, M - 1, &kz_lo);
        if (err != KERR_OK) return err;
        cpx kz_up;
        err = compute_kz_primal(qz, st, M - 2, &kz_up);
        if (err != KERR_OK) return err;
        cpx amp;
        err = compute_interface_primal(kz_up, kz_lo, st->roughness[M - 2], &amp);
        if (err != KERR_OK) return err;
        for (Py_ssize_t iface = M - 3; iface >= 0; --iface) {
            kz_lo = kz_up;
            err = compute_kz_primal(qz, st, iface, &kz_up);
            if (err != KERR_OK) return err;
            cpx refl;
            err = compute_interface_primal(kz_up, kz_lo, st->roughness[iface], &refl);
            if (err != KERR_OK) return err;
            cpx phase = cpx_exp(cpx_mul_real(cpx_neg_2j_mul(kz_lo), st->thickness[iface + 1]));
            if (!cpx_isfinite(phase)) return KERR_NONFINITE_ARITH;
            cpx prop = cpx_mul(amp, phase);
            cpx den = cpx_add((cpx){1.0, 0.0}, cpx_mul(refl, prop));
            int zero_err = 0;
            amp = cpx_div(cpx_add(refl, prop), den, &zero_err);
            if (zero_err) return KERR_ZERO_PARRATT;
            if (!cpx_isfinite(amp)) return KERR_NONFINITE_ARITH;
        }
        double val = cpx_abs2(amp);
        if (!isfinite(val)) return KERR_NONFINITE_ARITH;
        *out_intensity = val;
        return KERR_OK;
    }

    /* Periodic Mobius traversal */
    cpx kz_up, kz_lo, amp;
    KernelErr err = compute_kz_primal(qz, st, M - 2, &kz_up);
    if (err != KERR_OK) return err;
    err = compute_kz_primal(qz, st, M - 1, &kz_lo);
    if (err != KERR_OK) return err;
    err = compute_interface_primal(kz_up, kz_lo, st->roughness[M - 2], &amp);
    if (err != KERR_OK) return err;

    Py_ssize_t cursor = M - 2;
    for (Py_ssize_t s = st->span_count - 1; s >= 0; --s) {
        SpanSpec sp = st->spans[s];
        Py_ssize_t stop = sp.start_medium + sp.layer_count * sp.repeats;
        for (Py_ssize_t m = cursor; m >= stop; --m) {
            err = apply_periodic_layer_primal(qz, st, m, &amp);
            if (err != KERR_OK) return err;
        }
        Py_ssize_t cell_start = sp.start_medium + sp.layer_count;
        cpx normal[2][2];
        cpx ku;
        err = compute_kz_primal(qz, st, cell_start - 1, &ku);
        if (err != KERR_OK) return err;
        for (Py_ssize_t idx = 0; idx < sp.layer_count; ++idx) {
            Py_ssize_t m = cell_start + idx;
            cpx kl, refl;
            err = compute_kz_primal(qz, st, m, &kl);
            if (err != KERR_OK) return err;
            err = compute_interface_primal(ku, kl, st->roughness[m - 1], &refl);
            if (err != KERR_OK) return err;
            cpx phase = cpx_exp(cpx_mul_real(cpx_neg_2j_mul(kl), st->thickness[m]));
            if (!cpx_isfinite(phase)) return KERR_NONFINITE_ARITH;
            cpx layer_mat[2][2] = {
                {phase, refl},
                {cpx_mul(refl, phase), {1.0, 0.0}}
            };
            if (idx == 0) {
                err = mobius_normalize_primal(layer_mat);
                if (err != KERR_OK) return err;
                memcpy(normal, layer_mat, sizeof(normal));
            } else {
                err = mobius_compose_primal(normal, layer_mat, normal);
                if (err != KERR_OK) return err;
            }
            ku = kl;
        }
        cpx powered[2][2];
        err = mobius_power_primal(normal, sp.repeats - 1, powered);
        if (err != KERR_OK) return err;
        cpx num = cpx_add(cpx_mul(powered[0][0], amp), powered[0][1]);
        cpx den = cpx_add(cpx_mul(powered[1][0], amp), powered[1][1]);
        int zero_err = 0;
        amp = cpx_div(num, den, &zero_err);
        if (zero_err) return KERR_ZERO_PERIODIC;
        if (!cpx_isfinite(amp)) return KERR_NONFINITE_ARITH;

        Py_ssize_t first_stop = sp.start_medium + sp.layer_count - 1;
        for (Py_ssize_t m = first_stop; m >= sp.start_medium; --m) {
            err = apply_periodic_layer_primal(qz, st, m, &amp);
            if (err != KERR_OK) return err;
        }
        cursor = sp.start_medium - 1;
    }
    for (Py_ssize_t m = cursor; m >= 1; --m) {
        err = apply_periodic_layer_primal(qz, st, m, &amp);
        if (err != KERR_OK) return err;
    }
    double val = cpx_abs2(amp);
    if (!isfinite(val)) return KERR_NONFINITE_ARITH;
    *out_intensity = val;
    return KERR_OK;
}

/* --- Analytic Forward-Tangent Evaluation --- */

static inline KernelErr compute_kz_tangent(
    double qz,
    const double *dqz,
    const StackView *st,
    Py_ssize_t m,
    cpx *out_kz,
    cpx *out_dkz
) {
    Py_ssize_t P = st->param_count;
    cpx rel = cpx_sub(st->sld[m], st->sld[0]);
    if (rel.im == 0.0) {
        rel.im = BRANCH_EPSILON_A2;
    }
    double half_q = 0.5 * qz;
    double q2 = half_q * half_q;
    if (!isfinite(q2)) return KERR_NONFINITE_ARITH;
    cpx rad = {q2 - 4.0 * K_PI * rel.re, -4.0 * K_PI * rel.im};
    cpx raw = cpx_sqrt_raw(rad);
    if (!cpx_isfinite(raw)) return KERR_NONFINITE_ARITH;
    if (raw.re == 0.0 && raw.im == 0.0) {
        return KERR_ZERO_KZ;
    }
    int flip = cpx_needs_branch_flip(raw);
    cpx kz = flip ? (cpx){-raw.re, -raw.im} : raw;
    *out_kz = kz;
    if (P == 0) {
        return KERR_OK;
    }
    int zero_err = 0;
    cpx inv_two_kz = cpx_div((cpx){1.0, 0.0}, cpx_mul_real(kz, 2.0), &zero_err);
    int fast_inv = (!zero_err && cpx_isfinite(inv_two_kz) && (inv_two_kz.re != 0.0 || inv_two_kz.im != 0.0));
    cpx two_kz = cpx_mul_real(kz, 2.0);
    const cpx *dsld_m = st->sld_jac + m * P;
    const cpx *dsld_0 = st->sld_jac;
    for (Py_ssize_t p = 0; p < P; ++p) {
        double dqp = dqz[p];
        cpx drel = cpx_sub(dsld_m[p], dsld_0[p]);
        if (dqp == 0.0 && drel.re == 0.0 && drel.im == 0.0) {
            out_dkz[p] = (cpx){0.0, 0.0};
            continue;
        }
        cpx drad = {half_q * dqp - 4.0 * K_PI * drel.re, -4.0 * K_PI * drel.im};
        cpx dt;
        if (fast_inv) {
            dt = cpx_mul(drad, inv_two_kz);
        } else {
            dt = cpx_div(drad, two_kz, &zero_err);
            if (zero_err) return KERR_ZERO_KZ;
        }
        if (!cpx_isfinite(dt)) return KERR_NONFINITE_ARITH;
        out_dkz[p] = dt;
    }
    return KERR_OK;
}

static inline KernelErr compute_interface_tangent(
    cpx upper,
    const cpx *dupper,
    cpx lower,
    const cpx *dlower,
    double sigma,
    const double *dsigma,
    Py_ssize_t P,
    cpx *out_refl,
    cpx *out_drefl
) {
    cpx den = cpx_add(upper, lower);
    int zero_err = 0;
    cpx bare = cpx_div(cpx_sub(upper, lower), den, &zero_err);
    if (zero_err) return KERR_ZERO_FRESNEL;
    cpx ul = cpx_mul(upper, lower);
    double sig2 = sigma * sigma;
    cpx factor = compute_interface_factor(upper, lower, sigma);
    cpx refl = cpx_mul(bare, factor);
    if (!cpx_isfinite(refl)) return KERR_NONFINITE_ARITH;
    *out_refl = refl;
    if (P == 0) {
        return KERR_OK;
    }
    cpx den2 = cpx_mul(den, den);
    cpx quotient;
    if (cpx_isfinite(den2) && (den2.re != 0.0 || den2.im != 0.0)) {
        quotient = cpx_div(cpx_mul_real(factor, 2.0), den2, &zero_err);
    } else {
        cpx tmp = cpx_div(cpx_mul_real(factor, 2.0), den, &zero_err);
        quotient = cpx_div(tmp, den, &zero_err);
    }
    if (zero_err) return KERR_ZERO_FRESNEL;
    cpx damping = cpx_mul_real(refl, -2.0 * sig2);
    cpx upper_partial = cpx_mul(lower, cpx_add(quotient, damping));
    cpx lower_partial = cpx_mul(upper, cpx_sub(damping, quotient));
    cpx sigma_partial = cpx_mul_real(cpx_mul(ul, refl), -4.0 * sigma);
    if (!cpx_isfinite(upper_partial) || !cpx_isfinite(lower_partial) || !cpx_isfinite(sigma_partial)) {
        return KERR_NONFINITE_ARITH;
    }
    for (Py_ssize_t p = 0; p < P; ++p) {
        cpx du = dupper[p];
        cpx dl = dlower[p];
        double ds = dsigma[p];
        if (du.re == 0.0 && du.im == 0.0 && dl.re == 0.0 && dl.im == 0.0 && ds == 0.0) {
            out_drefl[p] = (cpx){0.0, 0.0};
            continue;
        }
        cpx t = cpx_add(
            cpx_add(cpx_mul(upper_partial, du), cpx_mul(lower_partial, dl)),
            cpx_mul_real(sigma_partial, ds)
        );
        if (!cpx_isfinite(t)) return KERR_NONFINITE_ARITH;
        out_drefl[p] = t;
    }
    return KERR_OK;
}

static inline KernelErr quotient_with_tangent(
    cpx num,
    const cpx *dnum,
    cpx den,
    const cpx *dden,
    Py_ssize_t P,
    KernelErr zero_code,
    cpx *out_val,
    cpx *out_dval
) {
    int zero_err = 0;
    cpx val = cpx_div(num, den, &zero_err);
    if (zero_err) return zero_code;
    if (!cpx_isfinite(val)) return KERR_NONFINITE_ARITH;
    *out_val = val;
    if (P == 0) return KERR_OK;
    cpx den2 = cpx_mul(den, den);
    cpx inv_den2 = {0.0, 0.0};
    int fast_den2 = 0;
    if (cpx_isfinite(den2) && (den2.re != 0.0 || den2.im != 0.0)) {
        inv_den2 = cpx_div((cpx){1.0, 0.0}, den2, &zero_err);
        fast_den2 = (!zero_err && cpx_isfinite(inv_den2) && (inv_den2.re != 0.0 || inv_den2.im != 0.0));
    }
    for (Py_ssize_t p = 0; p < P; ++p) {
        cpx dt;
        if (fast_den2) {
            cpx top = cpx_sub(cpx_mul(dnum[p], den), cpx_mul(num, dden[p]));
            dt = cpx_mul(top, inv_den2);
            if (!cpx_isfinite(dt)) {
                zero_err = 0;
                dt = cpx_div(cpx_sub(dnum[p], cpx_mul(val, dden[p])), den, &zero_err);
                if (zero_err) return zero_code;
            }
        } else {
            zero_err = 0;
            dt = cpx_div(cpx_sub(dnum[p], cpx_mul(val, dden[p])), den, &zero_err);
            if (zero_err) return zero_code;
        }
        if (!cpx_isfinite(dt)) return KERR_NONFINITE_ARITH;
        out_dval[p] = dt;
    }
    return KERR_OK;
}

static inline KernelErr compute_phase_tangent(
    cpx kz,
    const cpx *dkz,
    double thickness,
    const double *dthick,
    Py_ssize_t P,
    cpx *out_phase,
    cpx *out_dphase
) {
    cpx phase = compute_layer_phase(kz, thickness);
    if (!cpx_isfinite(phase)) return KERR_NONFINITE_ARITH;
    *out_phase = phase;
    for (Py_ssize_t p = 0; p < P; ++p) {
        cpx dk = dkz[p];
        double dt = dthick[p];
        if (dk.re == 0.0 && dk.im == 0.0 && dt == 0.0) {
            out_dphase[p] = (cpx){0.0, 0.0};
            continue;
        }
        cpx term = cpx_add(cpx_mul_real(dk, thickness), cpx_mul_real(kz, dt));
        cpx dexp = cpx_neg_2j_mul(term);
        cpx dp = cpx_mul(phase, dexp);
        if (!cpx_isfinite(dp)) return KERR_NONFINITE_ARITH;
        out_dphase[p] = dp;
    }
    return KERR_OK;
}

static KernelErr mobius_normalize_tangent(cpx mat[2][2], cpx *dmat, Py_ssize_t P) {
    double s00 = cpx_abs(mat[0][0]);
    double s01 = cpx_abs(mat[0][1]);
    double s10 = cpx_abs(mat[1][0]);
    double s11 = cpx_abs(mat[1][1]);
    double upper = (s00 >= s01) ? s00 : s01;
    double lower = (s10 >= s11) ? s10 : s11;
    double scale = (upper >= lower) ? upper : lower;
    if (!isfinite(scale) || scale == 0.0) {
        return KERR_INVALID_MOBIUS;
    }
    double inv = 1.0 / scale;
    if (!isfinite(inv)) return KERR_NONFINITE_ARITH;
    for (int r = 0; r < 2; ++r) {
        for (int c = 0; c < 2; ++c) {
            mat[r][c] = cpx_mul_real(mat[r][c], inv);
            if (!cpx_isfinite(mat[r][c])) return KERR_INVALID_MOBIUS;
            cpx *row_p = dmat + (r * 2 + c) * P;
            for (Py_ssize_t p = 0; p < P; ++p) {
                row_p[p] = cpx_mul_real(row_p[p], inv);
                if (!cpx_isfinite(row_p[p])) return KERR_NONFINITE_ARITH;
            }
        }
    }
    return KERR_OK;
}

static KernelErr mobius_compose_tangent(
    const cpx left[2][2],
    const cpx *dleft,
    const cpx right[2][2],
    const cpx *dright,
    Py_ssize_t P,
    cpx out[2][2],
    cpx *dout,
    cpx *tmp_d
) {
    cpx prod[2][2];
    for (int r = 0; r < 2; ++r) {
        for (int c = 0; c < 2; ++c) {
            prod[r][c] = cpx_add(cpx_mul(left[r][0], right[0][c]), cpx_mul(left[r][1], right[1][c]));
            cpx *dst = tmp_d + (r * 2 + c) * P;
            const cpx *dl_r0 = dleft + (r * 2 + 0) * P;
            const cpx *dl_r1 = dleft + (r * 2 + 1) * P;
            const cpx *dr_0c = dright + (0 * 2 + c) * P;
            const cpx *dr_1c = dright + (1 * 2 + c) * P;
            cpx l_r0 = left[r][0];
            cpx l_r1 = left[r][1];
            cpx r_0c = right[0][c];
            cpx r_1c = right[1][c];
            for (Py_ssize_t p = 0; p < P; ++p) {
                cpx t1 = cpx_add(cpx_mul(dl_r0[p], r_0c), cpx_mul(dl_r1[p], r_1c));
                cpx t2 = cpx_add(cpx_mul(l_r0, dr_0c[p]), cpx_mul(l_r1, dr_1c[p]));
                dst[p] = cpx_add(t1, t2);
            }
        }
    }
    KernelErr err = mobius_normalize_tangent(prod, tmp_d, P);
    if (err != KERR_OK) return err;
    memcpy(out, prod, sizeof(prod));
    if (P > 0) {
        memcpy(dout, tmp_d, (size_t)(4 * P) * sizeof(cpx));
    }
    return KERR_OK;
}

static KernelErr mobius_power_tangent(
    const cpx base_in[2][2],
    const cpx *dbase_in,
    Py_ssize_t exponent,
    Py_ssize_t P,
    cpx out[2][2],
    cpx *dout,
    cpx *scratch /* needs 12 * P cpx: base_d(4P), res_d(4P), tmp_d(4P) */
) {
    if (exponent <= 0) {
        out[0][0] = (cpx){1.0, 0.0};
        out[0][1] = (cpx){0.0, 0.0};
        out[1][0] = (cpx){0.0, 0.0};
        out[1][1] = (cpx){1.0, 0.0};
        if (P > 0) {
            memset(dout, 0, (size_t)(4 * P) * sizeof(cpx));
        }
        return KERR_OK;
    }
    cpx base[2][2];
    memcpy(base, base_in, sizeof(base));
    cpx *base_d = scratch;
    cpx *res_d = scratch + 4 * P;
    cpx *tmp_d = scratch + 8 * P;
    if (P > 0) {
        memcpy(base_d, dbase_in, (size_t)(4 * P) * sizeof(cpx));
    }
    int have_res = 0;
    cpx res[2][2];
    Py_ssize_t rem = exponent;
    while (rem > 0) {
        if (rem & 1) {
            if (!have_res) {
                memcpy(res, base, sizeof(base));
                if (P > 0) {
                    memcpy(res_d, base_d, (size_t)(4 * P) * sizeof(cpx));
                }
                have_res = 1;
            } else {
                KernelErr err = mobius_compose_tangent(res, res_d, base, base_d, P, res, res_d, tmp_d);
                if (err != KERR_OK) return err;
            }
        }
        rem >>= 1;
        if (rem > 0) {
            KernelErr err = mobius_compose_tangent(base, base_d, base, base_d, P, base, base_d, tmp_d);
            if (err != KERR_OK) return err;
        }
    }
    memcpy(out, res, sizeof(res));
    if (P > 0) {
        memcpy(dout, res_d, (size_t)(4 * P) * sizeof(cpx));
    }
    return KERR_OK;
}

/*
 * Scratch layout for eval_parratt_tangent_point (total 27 * P cpx):
 * [0..P): dkz_up
 * [P..2P): dkz_lo
 * [2P..3P): drefl
 * [3P..4P): dphase
 * [4P..5P): damp
 * [5P..6P): dprop
 * [6P..7P): dnum
 * [7P..8P): dden
 * [8P..12P): dnormal (4P)
 * [12P..16P): dlayer (4P)
 * [16P..28P): power_scratch (12P)
 */
#define TANGENT_SCRATCH_CPX(P) ((size_t)(28 * ((P) > 0 ? (P) : 1)))

static KernelErr apply_layer_tangent_step(
    cpx refl,
    const cpx *drefl,
    cpx phase,
    const cpx *dphase,
    cpx *amp,
    cpx *damp,
    Py_ssize_t P,
    KernelErr zero_code,
    cpx *dprop,
    cpx *dnum,
    cpx *dden
) {
    cpx cur_amp = *amp;
    cpx prop = cpx_mul(cur_amp, phase);
    cpx num = cpx_add(refl, prop);
    cpx den = cpx_add((cpx){1.0, 0.0}, cpx_mul(refl, prop));
    for (Py_ssize_t p = 0; p < P; ++p) {
        dprop[p] = cpx_add(cpx_mul(damp[p], phase), cpx_mul(cur_amp, dphase[p]));
        dnum[p] = cpx_add(drefl[p], dprop[p]);
        dden[p] = cpx_add(cpx_mul(drefl[p], prop), cpx_mul(refl, dprop[p]));
    }
    return quotient_with_tangent(num, dnum, den, dden, P, zero_code, amp, damp);
}

static KernelErr eval_standard_tangent_point(
    double qz,
    const double *dqz,
    const StackView *st,
    cpx *scratch,
    double *out_intensity,
    double *out_jac
) {
    Py_ssize_t M = st->medium_count;
    Py_ssize_t P = st->param_count;
    cpx *dkz_up = scratch;
    cpx *dkz_lo = scratch + P;
    cpx *drefl = scratch + 2 * P;
    cpx *dphase = scratch + 3 * P;
    cpx *damp = scratch + 4 * P;
    cpx *dprop = scratch + 5 * P;
    cpx *dnum = scratch + 6 * P;
    cpx *dden = scratch + 7 * P;

    cpx kz_lo, kz_up, amp;
    KernelErr err = compute_kz_tangent(qz, dqz, st, M - 1, &kz_lo, dkz_lo);
    if (err != KERR_OK) return err;
    err = compute_kz_tangent(qz, dqz, st, M - 2, &kz_up, dkz_up);
    if (err != KERR_OK) return err;
    err = compute_interface_tangent(
        kz_up, dkz_up, kz_lo, dkz_lo, st->roughness[M - 2], st->rough_jac + (M - 2) * P, P, &amp, damp
    );
    if (err != KERR_OK) return err;

    for (Py_ssize_t iface = M - 3; iface >= 0; --iface) {
        kz_lo = kz_up;
        cpx *swap = dkz_lo;
        dkz_lo = dkz_up;
        dkz_up = swap;

        err = compute_kz_tangent(qz, dqz, st, iface, &kz_up, dkz_up);
        if (err != KERR_OK) return err;
        cpx refl;
        err = compute_interface_tangent(
            kz_up, dkz_up, kz_lo, dkz_lo, st->roughness[iface], st->rough_jac + iface * P, P, &refl, drefl
        );
        if (err != KERR_OK) return err;
        cpx phase;
        err = compute_phase_tangent(
            kz_lo, dkz_lo, st->thickness[iface + 1], st->thick_jac + (iface + 1) * P, P, &phase, dphase
        );
        if (err != KERR_OK) return err;
        err = apply_layer_tangent_step(
            refl, drefl, phase, dphase, &amp, damp, P, KERR_ZERO_PARRATT, dprop, dnum, dden
        );
        if (err != KERR_OK) return err;
    }

    double intensity = cpx_abs2(amp);
    if (!isfinite(intensity)) return KERR_NONFINITE_ARITH;
    *out_intensity = intensity;
    for (Py_ssize_t p = 0; p < P; ++p) {
        /* 2 * Re(conj(amp) * damp[p]) = 2 * (amp.re * damp.re + amp.im * damp.im) */
        double jv = 2.0 * (amp.re * damp[p].re + amp.im * damp[p].im);
        if (!isfinite(jv)) return KERR_NONFINITE_ARITH;
        out_jac[p] = jv;
    }
    return KERR_OK;
}

static KernelErr apply_periodic_medium_tangent(
    double qz,
    const double *dqz,
    const StackView *st,
    Py_ssize_t medium,
    cpx *amp,
    cpx *damp,
    cpx *scratch
) {
    Py_ssize_t P = st->param_count;
    cpx *dkz_up = scratch;
    cpx *dkz_lo = scratch + P;
    cpx *drefl = scratch + 2 * P;
    cpx *dphase = scratch + 3 * P;
    cpx *dprop = scratch + 5 * P;
    cpx *dnum = scratch + 6 * P;
    cpx *dden = scratch + 7 * P;

    cpx kz_up, kz_lo, refl, phase;
    KernelErr err = compute_kz_tangent(qz, dqz, st, medium - 1, &kz_up, dkz_up);
    if (err != KERR_OK) return err;
    err = compute_kz_tangent(qz, dqz, st, medium, &kz_lo, dkz_lo);
    if (err != KERR_OK) return err;
    err = compute_interface_tangent(
        kz_up, dkz_up, kz_lo, dkz_lo, st->roughness[medium - 1], st->rough_jac + (medium - 1) * P, P, &refl, drefl
    );
    if (err != KERR_OK) return err;
    err = compute_phase_tangent(
        kz_lo, dkz_lo, st->thickness[medium], st->thick_jac + medium * P, P, &phase, dphase
    );
    if (err != KERR_OK) return err;
    return apply_layer_tangent_step(
        refl, drefl, phase, dphase, amp, damp, P, KERR_ZERO_PERIODIC, dprop, dnum, dden
    );
}

static KernelErr eval_periodic_tangent_point(
    double qz,
    const double *dqz,
    const StackView *st,
    cpx *scratch,
    double *out_intensity,
    double *out_jac
) {
    Py_ssize_t M = st->medium_count;
    Py_ssize_t P = st->param_count;
    cpx *dkz_up = scratch;
    cpx *dkz_lo = scratch + P;
    cpx *drefl = scratch + 2 * P;
    cpx *dphase = scratch + 3 * P;
    cpx *damp = scratch + 4 * P;
    cpx *dnum = scratch + 6 * P;
    cpx *dden = scratch + 7 * P;
    cpx *dnormal = scratch + 8 * P;
    cpx *dlayer = scratch + 12 * P;
    cpx *pow_scratch = scratch + 16 * P;

    cpx kz_up, kz_lo, amp;
    KernelErr err = compute_kz_tangent(qz, dqz, st, M - 2, &kz_up, dkz_up);
    if (err != KERR_OK) return err;
    err = compute_kz_tangent(qz, dqz, st, M - 1, &kz_lo, dkz_lo);
    if (err != KERR_OK) return err;
    err = compute_interface_tangent(
        kz_up, dkz_up, kz_lo, dkz_lo, st->roughness[M - 2], st->rough_jac + (M - 2) * P, P, &amp, damp
    );
    if (err != KERR_OK) return err;

    Py_ssize_t cursor = M - 2;
    for (Py_ssize_t s = st->span_count - 1; s >= 0; --s) {
        SpanSpec sp = st->spans[s];
        Py_ssize_t stop = sp.start_medium + sp.layer_count * sp.repeats;
        for (Py_ssize_t m = cursor; m >= stop; --m) {
            err = apply_periodic_medium_tangent(qz, dqz, st, m, &amp, damp, scratch);
            if (err != KERR_OK) return err;
        }

        Py_ssize_t cell_start = sp.start_medium + sp.layer_count;
        cpx normal[2][2];
        for (Py_ssize_t idx = 0; idx < sp.layer_count; ++idx) {
            Py_ssize_t m = cell_start + idx;
            cpx ku, kl, refl, phase;
            err = compute_kz_tangent(qz, dqz, st, m - 1, &ku, dkz_up);
            if (err != KERR_OK) return err;
            err = compute_kz_tangent(qz, dqz, st, m, &kl, dkz_lo);
            if (err != KERR_OK) return err;
            err = compute_interface_tangent(
                ku, dkz_up, kl, dkz_lo, st->roughness[m - 1], st->rough_jac + (m - 1) * P, P, &refl, drefl
            );
            if (err != KERR_OK) return err;
            err = compute_phase_tangent(
                kl, dkz_lo, st->thickness[m], st->thick_jac + m * P, P, &phase, dphase
            );
            if (err != KERR_OK) return err;

            cpx layer_mat[2][2] = {
                {phase, refl},
                {cpx_mul(refl, phase), {1.0, 0.0}}
            };
            if (P > 0) {
                memcpy(dlayer + 0 * P, dphase, (size_t)P * sizeof(cpx));
                memcpy(dlayer + 1 * P, drefl, (size_t)P * sizeof(cpx));
                cpx *dl10 = dlayer + 2 * P;
                cpx *dl11 = dlayer + 3 * P;
                for (Py_ssize_t p = 0; p < P; ++p) {
                    dl10[p] = cpx_add(cpx_mul(drefl[p], phase), cpx_mul(refl, dphase[p]));
                    dl11[p] = (cpx){0.0, 0.0};
                }
            }
            if (idx == 0) {
                err = mobius_normalize_tangent(layer_mat, dlayer, P);
                if (err != KERR_OK) return err;
                memcpy(normal, layer_mat, sizeof(normal));
                if (P > 0) {
                    memcpy(dnormal, dlayer, (size_t)(4 * P) * sizeof(cpx));
                }
            } else {
                err = mobius_compose_tangent(normal, dnormal, layer_mat, dlayer, P, normal, dnormal, pow_scratch);
                if (err != KERR_OK) return err;
            }
        }

        cpx powered[2][2];
        if (sp.repeats > 2 && P > 1 && P <= STACK_PARAM_CAP) {
            Py_ssize_t col_map[STACK_PARAM_CAP];
            Py_ssize_t p_act = 0;
            for (Py_ssize_t p = 0; p < P; ++p) {
                int nz = 0;
                for (int cell_i = 0; cell_i < 4; ++cell_i) {
                    cpx v = dnormal[cell_i * P + p];
                    if (v.re != 0.0 || v.im != 0.0) {
                        nz = 1;
                        break;
                    }
                }
                if (nz) {
                    col_map[p_act++] = p;
                }
            }
            if (p_act < P) {
                cpx packed_in[4 * STACK_PARAM_CAP];
                cpx packed_out[4 * STACK_PARAM_CAP];
                for (int cell_i = 0; cell_i < 4; ++cell_i) {
                    for (Py_ssize_t k = 0; k < p_act; ++k) {
                        packed_in[cell_i * p_act + k] = dnormal[cell_i * P + col_map[k]];
                    }
                }
                err = mobius_power_tangent(normal, packed_in, sp.repeats - 1, p_act, powered, packed_out, pow_scratch);
                if (err != KERR_OK) return err;
                memset(dlayer, 0, (size_t)(4 * P) * sizeof(cpx));
                for (int cell_i = 0; cell_i < 4; ++cell_i) {
                    for (Py_ssize_t k = 0; k < p_act; ++k) {
                        dlayer[cell_i * P + col_map[k]] = packed_out[cell_i * p_act + k];
                    }
                }
            } else {
                err = mobius_power_tangent(normal, dnormal, sp.repeats - 1, P, powered, dlayer, pow_scratch);
                if (err != KERR_OK) return err;
            }
        } else {
            err = mobius_power_tangent(normal, dnormal, sp.repeats - 1, P, powered, dlayer, pow_scratch);
            if (err != KERR_OK) return err;
        }

        cpx cur_amp = amp;
        cpx num = cpx_add(cpx_mul(powered[0][0], cur_amp), powered[0][1]);
        cpx den = cpx_add(cpx_mul(powered[1][0], cur_amp), powered[1][1]);
        const cpx *dm00 = dlayer + 0 * P;
        const cpx *dm01 = dlayer + 1 * P;
        const cpx *dm10 = dlayer + 2 * P;
        const cpx *dm11 = dlayer + 3 * P;
        for (Py_ssize_t p = 0; p < P; ++p) {
            dnum[p] = cpx_add(cpx_add(cpx_mul(dm00[p], cur_amp), cpx_mul(powered[0][0], damp[p])), dm01[p]);
            dden[p] = cpx_add(cpx_add(cpx_mul(dm10[p], cur_amp), cpx_mul(powered[1][0], damp[p])), dm11[p]);
        }
        err = quotient_with_tangent(num, dnum, den, dden, P, KERR_ZERO_PERIODIC, &amp, damp);
        if (err != KERR_OK) return err;

        Py_ssize_t first_stop = sp.start_medium + sp.layer_count - 1;
        for (Py_ssize_t m = first_stop; m >= sp.start_medium; --m) {
            err = apply_periodic_medium_tangent(qz, dqz, st, m, &amp, damp, scratch);
            if (err != KERR_OK) return err;
        }
        cursor = sp.start_medium - 1;
    }

    for (Py_ssize_t m = cursor; m >= 1; --m) {
        err = apply_periodic_medium_tangent(qz, dqz, st, m, &amp, damp, scratch);
        if (err != KERR_OK) return err;
    }

    double intensity = cpx_abs2(amp);
    if (!isfinite(intensity)) return KERR_NONFINITE_ARITH;
    *out_intensity = intensity;
    for (Py_ssize_t p = 0; p < P; ++p) {
        double jv = 2.0 * (amp.re * damp[p].re + amp.im * damp[p].im);
        if (!isfinite(jv)) return KERR_NONFINITE_ARITH;
        out_jac[p] = jv;
    }
    return KERR_OK;
}

static KernelErr eval_parratt_tangent_point(
    double qz,
    const double *dqz,
    const StackView *st,
    int use_periodic_tangents,
    cpx *scratch,
    double *out_intensity,
    double *out_jac
) {
    if (st->span_count > 0) {
        if (use_periodic_tangents) {
            return eval_periodic_tangent_point(qz, dqz, st, scratch, out_intensity, out_jac);
        }
        double unused = 0.0;
        KernelErr err = eval_standard_tangent_point(qz, dqz, st, scratch, &unused, out_jac);
        if (err != KERR_OK) return err;
        return eval_parratt_point(qz, st, out_intensity);
    }
    return eval_standard_tangent_point(qz, dqz, st, scratch, out_intensity, out_jac);
}

/* --- Gauss-Hermite Weighted Average & Convergence --- */

static inline int gh_is_converged(double coarse, double fine) {
    double tol = 1e-4 * fabs(fine);
    if (tol < 1e-12) tol = 1e-12;
    return fabs(fine - coarse) <= tol;
}

static KernelErr gh_weighted_average(
    const double *values,
    const double *weights,
    double weight_sum,
    int order,
    double *out
) {
    double acc = 0.0;
    for (int k = 0; k < order; ++k) {
        acc += values[k] * weights[k];
    }
    double res = acc / weight_sum;
    if (isfinite(res)) {
        *out = res;
        return KERR_OK;
    }
    double scale = 0.0;
    for (int k = 0; k < order; ++k) {
        double a = fabs(values[k]);
        if (!isfinite(a)) return KERR_NONFINITE_GH_AVG;
        if (a > scale) scale = a;
    }
    if (scale == 0.0) {
        *out = 0.0;
        return KERR_OK;
    }
    double scaled_acc = 0.0;
    for (int k = 0; k < order; ++k) {
        scaled_acc += (values[k] / scale) * (weights[k] / weight_sum);
    }
    res = scale * scaled_acc;
    if (!isfinite(res)) return KERR_NONFINITE_GH_AVG;
    *out = res;
    return KERR_OK;
}

/* --- Python Buffer & Exception Helpers --- */

static void raise_kernel_error(KernelErr err, int is_jacobian) {
    switch (err) {
        case KERR_ZERO_KZ:
            PyErr_SetString(PyExc_FloatingPointError, "zero layer wavevector in Parratt Jacobian");
            break;
        case KERR_ZERO_FRESNEL:
            PyErr_SetString(PyExc_FloatingPointError, "zero Fresnel denominator");
            break;
        case KERR_ZERO_PARRATT:
            PyErr_SetString(PyExc_FloatingPointError, "zero Parratt denominator");
            break;
        case KERR_ZERO_PERIODIC:
            PyErr_SetString(PyExc_FloatingPointError, "zero periodic Parratt denominator");
            break;
        case KERR_INVALID_MOBIUS:
            PyErr_SetString(
                PyExc_FloatingPointError,
                is_jacobian ? "invalid periodic Parratt transform"
                            : "invalid periodic Parratt transform: nonfinite matrix"
            );
            break;
        case KERR_NONFINITE_QUERY:
            PyErr_SetString(
                PyExc_ValueError,
                is_jacobian ? "differentiable resolution query must be finite"
                            : "resolution query must be finite"
            );
            break;
        case KERR_NONFINITE_GH_AVG:
            PyErr_SetString(PyExc_ValueError, "Gauss-Hermite weighted average must be finite");
            break;
        case KERR_THETA_QZ_DOMAIN:
            if (is_jacobian) {
                PyErr_SetString(PyExc_FloatingPointError, "nonfinite theta-domain qz conversion");
            } else {
                PyErr_SetString(PyExc_ValueError, "qz_a_inv must be finite and nonnegative");
            }
            break;
        case KERR_NONFINITE_QZ_JAC:
            PyErr_SetString(PyExc_FloatingPointError, "nonfinite qz Jacobian");
            break;
        case KERR_OOM:
            PyErr_NoMemory();
            break;
        case KERR_NONFINITE_ARITH:
        default:
            PyErr_SetString(
                PyExc_FloatingPointError,
                is_jacobian ? "nonfinite Parratt reflectivity or Jacobian"
                            : "nonfinite Parratt reflectivity"
            );
            break;
    }
}

static int parse_spans(
    PyObject *spans_obj,
    Py_ssize_t medium_count,
    SpanSpec *stack_buf,
    SpanSpec **out_spans,
    Py_ssize_t *out_count
) {
    PyObject *seq = PySequence_Fast(spans_obj, "spans must be a sequence");
    if (!seq) return -1;
    Py_ssize_t count = PySequence_Fast_GET_SIZE(seq);
    SpanSpec *buf = stack_buf;
    if (count > STACK_SPAN_CAP) {
        buf = (SpanSpec *)PyMem_Malloc((size_t)count * sizeof(SpanSpec));
        if (!buf) {
            Py_DECREF(seq);
            PyErr_NoMemory();
            return -1;
        }
    }
    Py_ssize_t prev_end = 1;
    for (Py_ssize_t i = 0; i < count; ++i) {
        PyObject *item = PySequence_Fast_GET_ITEM(seq, i);
        Py_ssize_t start = 0, lcount = 0, reps = 0;
        if (!PyArg_ParseTuple(item, "nnn", &start, &lcount, &reps)) {
            if (buf != stack_buf) PyMem_Free(buf);
            Py_DECREF(seq);
            return -1;
        }
        if (start < prev_end || lcount < 1 || reps < 2 || start + lcount * reps > medium_count - 1) {
            if (buf != stack_buf) PyMem_Free(buf);
            Py_DECREF(seq);
            PyErr_SetString(PyExc_ValueError, "invalid periodic span coordinates");
            return -1;
        }
        prev_end = start + lcount * reps;
        buf[i].start_medium = start;
        buf[i].layer_count = lcount;
        buf[i].repeats = reps;
    }
    Py_DECREF(seq);
    *out_spans = buf;
    *out_count = count;
    return 0;
}

static PyObject *alloc_float64_1d(Py_ssize_t n, Py_buffer *out_view) {
    PyObject *np_mod = PyImport_ImportModule("numpy");
    if (!np_mod) return NULL;
    PyObject *arr = PyObject_CallMethod(np_mod, "empty", "ns", n, "float64");
    Py_DECREF(np_mod);
    if (!arr) return NULL;
    if (PyObject_GetBuffer(arr, out_view, PyBUF_WRITABLE | PyBUF_C_CONTIGUOUS) != 0) {
        Py_DECREF(arr);
        return NULL;
    }
    return arr;
}

static PyObject *alloc_float64_2d(Py_ssize_t rows, Py_ssize_t cols, Py_buffer *out_view) {
    PyObject *np_mod = PyImport_ImportModule("numpy");
    if (!np_mod) return NULL;
    PyObject *arr = PyObject_CallMethod(np_mod, "empty", "(nn)s", rows, cols, "float64");
    Py_DECREF(np_mod);
    if (!arr) return NULL;
    if (PyObject_GetBuffer(arr, out_view, PyBUF_WRITABLE | PyBUF_C_CONTIGUOUS) != 0) {
        Py_DECREF(arr);
        return NULL;
    }
    return arr;
}

/* --- Public C Entry Point 1: parratt_reflectivity --- */

static PyObject *py_parratt_reflectivity(PyObject *Py_UNUSED(self), PyObject *args) {
    Py_buffer qz_buf = {0}, sld_buf = {0}, thick_buf = {0}, rough_buf = {0}, out_buf = {0};
    PyObject *spans_obj = NULL;
    if (!PyArg_ParseTuple(
            args,
            "y*y*y*y*O",
            &qz_buf,
            &sld_buf,
            &thick_buf,
            &rough_buf,
            &spans_obj
        )) {
        return NULL;
    }

    PyObject *ret = NULL;
    SpanSpec span_stack[STACK_SPAN_CAP];
    SpanSpec *spans = span_stack;
    Py_ssize_t span_count = 0;

    if (!PyBuffer_IsContiguous(&qz_buf, 'C') || !PyBuffer_IsContiguous(&sld_buf, 'C') ||
        !PyBuffer_IsContiguous(&thick_buf, 'C') || !PyBuffer_IsContiguous(&rough_buf, 'C')) {
        PyErr_SetString(PyExc_ValueError, "kernel buffers must be C-contiguous");
        goto cleanup;
    }

    Py_ssize_t Q = qz_buf.len / (Py_ssize_t)sizeof(double);
    Py_ssize_t M = sld_buf.len / (Py_ssize_t)sizeof(cpx);
    if (M < 2 || thick_buf.len != M * (Py_ssize_t)sizeof(double) ||
        rough_buf.len != (M - 1) * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent stack buffer sizes");
        goto cleanup;
    }

    if (parse_spans(spans_obj, M, span_stack, &spans, &span_count) != 0) {
        goto cleanup;
    }

    PyObject *out_arr = alloc_float64_1d(Q, &out_buf);
    if (!out_arr) goto cleanup;

    const double *qz_ptr = (const double *)qz_buf.buf;
    double *out_ptr = (double *)out_buf.buf;
    StackView st = {
        .medium_count = M,
        .sld = (const cpx *)sld_buf.buf,
        .thickness = (const double *)thick_buf.buf,
        .roughness = (const double *)rough_buf.buf,
        .span_count = span_count,
        .spans = spans,
        .param_count = 0,
        .sld_jac = NULL,
        .thick_jac = NULL,
        .rough_jac = NULL,
    };

    KernelErr err = KERR_OK;
    Py_BEGIN_ALLOW_THREADS
    for (Py_ssize_t i = 0; i < Q; ++i) {
        err = eval_parratt_point(qz_ptr[i], &st, &out_ptr[i]);
        if (err != KERR_OK) break;
    }
    Py_END_ALLOW_THREADS

    PyBuffer_Release(&out_buf);
    out_buf.buf = NULL;
    if (err != KERR_OK) {
        Py_DECREF(out_arr);
        raise_kernel_error(err, 0);
        goto cleanup;
    }
    ret = out_arr;

cleanup:
    if (spans != span_stack) PyMem_Free(spans);
    if (out_buf.buf) PyBuffer_Release(&out_buf);
    PyBuffer_Release(&qz_buf);
    PyBuffer_Release(&sld_buf);
    PyBuffer_Release(&thick_buf);
    PyBuffer_Release(&rough_buf);
    return ret;
}

/* --- Public C Entry Point 2: parratt_jacobian --- */

static PyObject *py_parratt_jacobian(PyObject *Py_UNUSED(self), PyObject *args) {
    Py_buffer qz_buf = {0}, qjac_buf = {0}, sld_buf = {0}, sjac_buf = {0};
    Py_buffer thick_buf = {0}, tjac_buf = {0}, rough_buf = {0}, rjac_buf = {0};
    Py_buffer val_buf = {0}, jac_buf = {0};
    PyObject *spans_obj = NULL;
    int use_periodic_tangents = 1;

    if (!PyArg_ParseTuple(
            args,
            "y*y*y*y*y*y*y*y*Op",
            &qz_buf,
            &qjac_buf,
            &sld_buf,
            &sjac_buf,
            &thick_buf,
            &tjac_buf,
            &rough_buf,
            &rjac_buf,
            &spans_obj,
            &use_periodic_tangents
        )) {
        return NULL;
    }

    PyObject *ret = NULL;
    PyObject *val_arr = NULL;
    PyObject *jac_arr = NULL;
    SpanSpec span_stack[STACK_SPAN_CAP];
    SpanSpec *spans = span_stack;
    Py_ssize_t span_count = 0;

    if (!PyBuffer_IsContiguous(&qz_buf, 'C') || !PyBuffer_IsContiguous(&qjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&sld_buf, 'C') || !PyBuffer_IsContiguous(&sjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&thick_buf, 'C') || !PyBuffer_IsContiguous(&tjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&rough_buf, 'C') || !PyBuffer_IsContiguous(&rjac_buf, 'C')) {
        PyErr_SetString(PyExc_ValueError, "kernel buffers must be C-contiguous");
        goto cleanup;
    }

    Py_ssize_t Q = qz_buf.len / (Py_ssize_t)sizeof(double);
    Py_ssize_t M = sld_buf.len / (Py_ssize_t)sizeof(cpx);
    if (M < 2 || thick_buf.len != M * (Py_ssize_t)sizeof(double) ||
        rough_buf.len != (M - 1) * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent stack buffer sizes");
        goto cleanup;
    }
    Py_ssize_t P = (M > 0) ? (tjac_buf.len / (M * (Py_ssize_t)sizeof(double))) : 0;
    if (qjac_buf.len != Q * P * (Py_ssize_t)sizeof(double) ||
        sjac_buf.len != M * P * (Py_ssize_t)sizeof(cpx) ||
        tjac_buf.len != M * P * (Py_ssize_t)sizeof(double) ||
        rjac_buf.len != (M - 1) * P * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent Jacobian buffer sizes");
        goto cleanup;
    }

    if (parse_spans(spans_obj, M, span_stack, &spans, &span_count) != 0) {
        goto cleanup;
    }

    val_arr = alloc_float64_1d(Q, &val_buf);
    if (!val_arr) goto cleanup;
    jac_arr = alloc_float64_2d(Q, P, &jac_buf);
    if (!jac_arr) goto cleanup;

    const double *qz_ptr = (const double *)qz_buf.buf;
    const double *qjac_ptr = (const double *)qjac_buf.buf;
    double *val_ptr = (double *)val_buf.buf;
    double *jac_ptr = (double *)jac_buf.buf;

    StackView st = {
        .medium_count = M,
        .sld = (const cpx *)sld_buf.buf,
        .thickness = (const double *)thick_buf.buf,
        .roughness = (const double *)rough_buf.buf,
        .span_count = span_count,
        .spans = spans,
        .param_count = P,
        .sld_jac = (const cpx *)sjac_buf.buf,
        .thick_jac = (const double *)tjac_buf.buf,
        .rough_jac = (const double *)rjac_buf.buf,
    };

    cpx stack_scratch[TANGENT_SCRATCH_CPX(STACK_PARAM_CAP)];
    cpx *scratch = stack_scratch;
    if (P > STACK_PARAM_CAP) {
        scratch = (cpx *)malloc(TANGENT_SCRATCH_CPX(P) * sizeof(cpx));
        if (!scratch) {
            PyErr_NoMemory();
            goto cleanup;
        }
    }

    KernelErr err = KERR_OK;
    Py_BEGIN_ALLOW_THREADS
    for (Py_ssize_t i = 0; i < Q; ++i) {
        err = eval_parratt_tangent_point(
            qz_ptr[i], qjac_ptr + i * P, &st, use_periodic_tangents, scratch, &val_ptr[i], jac_ptr + i * P
        );
        if (err != KERR_OK) break;
    }
    Py_END_ALLOW_THREADS

    if (scratch != stack_scratch) free(scratch);
    PyBuffer_Release(&val_buf);
    val_buf.buf = NULL;
    PyBuffer_Release(&jac_buf);
    jac_buf.buf = NULL;

    if (err != KERR_OK) {
        raise_kernel_error(err, 1);
        goto cleanup;
    }
    ret = PyTuple_Pack(2, val_arr, jac_arr);

cleanup:
    Py_XDECREF(val_arr);
    Py_XDECREF(jac_arr);
    if (spans != span_stack) PyMem_Free(spans);
    if (val_buf.buf) PyBuffer_Release(&val_buf);
    if (jac_buf.buf) PyBuffer_Release(&jac_buf);
    PyBuffer_Release(&qz_buf);
    PyBuffer_Release(&qjac_buf);
    PyBuffer_Release(&sld_buf);
    PyBuffer_Release(&sjac_buf);
    PyBuffer_Release(&thick_buf);
    PyBuffer_Release(&tjac_buf);
    PyBuffer_Release(&rough_buf);
    PyBuffer_Release(&rjac_buf);
    return ret;
}

/* --- Public C Entry Point 3: smear_parratt --- */

static inline KernelErr map_sample_to_qz(double sample, double wavelength_a, double *out_qz) {
    if (wavelength_a == 0.0) {
        if (!isfinite(sample) || sample < 0.0) return KERR_THETA_QZ_DOMAIN;
        *out_qz = sample;
        return KERR_OK;
    }
    double qz = 4.0 * K_PI * sin(sample * K_DEG2RAD) / wavelength_a;
    if (!isfinite(qz) || qz < 0.0) return KERR_THETA_QZ_DOMAIN;
    *out_qz = qz;
    return KERR_OK;
}

static KernelErr smear_parratt_order_point(
    double sample,
    double width,
    double wavelength_a,
    const StackView *st,
    const double *nodes,
    const double *weights,
    double weight_sum,
    int order,
    double *out_val
) {
    double vals[65];
    for (int k = 0; k < order; ++k) {
        double raw = sample + K_SQRT2 * width * nodes[k];
        if (!isfinite(raw)) return KERR_NONFINITE_QUERY;
        double reflected = fabs(raw);
        double qz = 0.0;
        KernelErr err = map_sample_to_qz(reflected, wavelength_a, &qz);
        if (err != KERR_OK) return err;
        err = eval_parratt_point(qz, st, &vals[k]);
        if (err != KERR_OK) return err;
    }
    return gh_weighted_average(vals, weights, weight_sum, order, out_val);
}

static PyObject *py_smear_parratt(PyObject *Py_UNUSED(self), PyObject *args) {
    Py_buffer samp_buf = {0}, wid_buf = {0}, sld_buf = {0}, thick_buf = {0}, rough_buf = {0};
    Py_buffer n17_buf = {0}, w17_buf = {0}, n33_buf = {0}, w33_buf = {0}, n65_buf = {0}, w65_buf = {0};
    Py_buffer out_buf = {0};
    double wavelength_a = 0.0;
    PyObject *spans_obj = NULL;

    if (!PyArg_ParseTuple(
            args,
            "y*y*dy*y*y*Oy*y*y*y*y*y*",
            &samp_buf,
            &wid_buf,
            &wavelength_a,
            &sld_buf,
            &thick_buf,
            &rough_buf,
            &spans_obj,
            &n17_buf,
            &w17_buf,
            &n33_buf,
            &w33_buf,
            &n65_buf,
            &w65_buf
        )) {
        return NULL;
    }

    PyObject *ret = NULL;
    PyObject *out_arr = NULL;
    SpanSpec span_stack[STACK_SPAN_CAP];
    SpanSpec *spans = span_stack;
    Py_ssize_t span_count = 0;
    Py_ssize_t *unresolved = NULL;

    if (!PyBuffer_IsContiguous(&samp_buf, 'C') || !PyBuffer_IsContiguous(&wid_buf, 'C') ||
        !PyBuffer_IsContiguous(&sld_buf, 'C') || !PyBuffer_IsContiguous(&thick_buf, 'C') ||
        !PyBuffer_IsContiguous(&rough_buf, 'C') || !PyBuffer_IsContiguous(&n17_buf, 'C') ||
        !PyBuffer_IsContiguous(&w17_buf, 'C') || !PyBuffer_IsContiguous(&n33_buf, 'C') ||
        !PyBuffer_IsContiguous(&w33_buf, 'C') || !PyBuffer_IsContiguous(&n65_buf, 'C') ||
        !PyBuffer_IsContiguous(&w65_buf, 'C')) {
        PyErr_SetString(PyExc_ValueError, "kernel buffers must be C-contiguous");
        goto cleanup;
    }

    Py_ssize_t N = samp_buf.len / (Py_ssize_t)sizeof(double);
    Py_ssize_t M = sld_buf.len / (Py_ssize_t)sizeof(cpx);
    if (wid_buf.len != N * (Py_ssize_t)sizeof(double) || M < 2 ||
        thick_buf.len != M * (Py_ssize_t)sizeof(double) ||
        rough_buf.len != (M - 1) * (Py_ssize_t)sizeof(double) ||
        n17_buf.len != 17 * (Py_ssize_t)sizeof(double) || w17_buf.len != 17 * (Py_ssize_t)sizeof(double) ||
        n33_buf.len != 33 * (Py_ssize_t)sizeof(double) || w33_buf.len != 33 * (Py_ssize_t)sizeof(double) ||
        n65_buf.len != 65 * (Py_ssize_t)sizeof(double) || w65_buf.len != 65 * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent smearing buffer sizes");
        goto cleanup;
    }

    if (parse_spans(spans_obj, M, span_stack, &spans, &span_count) != 0) {
        goto cleanup;
    }

    out_arr = alloc_float64_1d(N, &out_buf);
    if (!out_arr) goto cleanup;

    if (N > 0) {
        unresolved = (Py_ssize_t *)malloc((size_t)N * sizeof(Py_ssize_t));
        if (!unresolved) {
            PyErr_NoMemory();
            goto cleanup;
        }
    }

    const double *samples = (const double *)samp_buf.buf;
    const double *widths = (const double *)wid_buf.buf;
    const double *n17 = (const double *)n17_buf.buf;
    const double *w17 = (const double *)w17_buf.buf;
    const double *n33 = (const double *)n33_buf.buf;
    const double *w33 = (const double *)w33_buf.buf;
    const double *n65 = (const double *)n65_buf.buf;
    const double *w65 = (const double *)w65_buf.buf;
    double *out_ptr = (double *)out_buf.buf;

    double wsum17 = 0.0, wsum33 = 0.0, wsum65 = 0.0;
    for (int k = 0; k < 17; ++k) wsum17 += w17[k];
    for (int k = 0; k < 33; ++k) wsum33 += w33[k];
    for (int k = 0; k < 65; ++k) wsum65 += w65[k];

    StackView st = {
        .medium_count = M,
        .sld = (const cpx *)sld_buf.buf,
        .thickness = (const double *)thick_buf.buf,
        .roughness = (const double *)rough_buf.buf,
        .span_count = span_count,
        .spans = spans,
        .param_count = 0,
        .sld_jac = NULL,
        .thick_jac = NULL,
        .rough_jac = NULL,
    };

    Py_ssize_t unres_count = 0;
    KernelErr err = KERR_OK;

    Py_BEGIN_ALLOW_THREADS
    for (Py_ssize_t i = 0; i < N; ++i) {
        double s = samples[i];
        double w = widths[i];
        if (w == 0.0) {
            double qz = 0.0;
            err = map_sample_to_qz(s, wavelength_a, &qz);
            if (err != KERR_OK) break;
            err = eval_parratt_point(qz, &st, &out_ptr[i]);
            if (err != KERR_OK) break;
            continue;
        }
        double v17 = 0.0, v33 = 0.0;
        err = smear_parratt_order_point(s, w, wavelength_a, &st, n17, w17, wsum17, 17, &v17);
        if (err != KERR_OK) break;
        err = smear_parratt_order_point(s, w, wavelength_a, &st, n33, w33, wsum33, 33, &v33);
        if (err != KERR_OK) break;
        if (gh_is_converged(v17, v33)) {
            out_ptr[i] = v33;
        } else {
            double v65 = 0.0;
            err = smear_parratt_order_point(s, w, wavelength_a, &st, n65, w65, wsum65, 65, &v65);
            if (err != KERR_OK) break;
            out_ptr[i] = v65;
            if (!gh_is_converged(v33, v65)) {
                unresolved[unres_count++] = i;
            }
        }
    }
    Py_END_ALLOW_THREADS

    PyBuffer_Release(&out_buf);
    out_buf.buf = NULL;

    if (err != KERR_OK) {
        raise_kernel_error(err, 0);
        goto cleanup;
    }

    PyObject *unres_tuple = PyTuple_New(unres_count);
    if (!unres_tuple) goto cleanup;
    for (Py_ssize_t j = 0; j < unres_count; ++j) {
        PyObject *idx_obj = PyLong_FromSsize_t(unresolved[j]);
        if (!idx_obj) {
            Py_DECREF(unres_tuple);
            goto cleanup;
        }
        PyTuple_SET_ITEM(unres_tuple, j, idx_obj);
    }
    ret = PyTuple_Pack(2, out_arr, unres_tuple);
    Py_DECREF(unres_tuple);

cleanup:
    if (unresolved) free(unresolved);
    Py_XDECREF(out_arr);
    if (spans != span_stack) PyMem_Free(spans);
    if (out_buf.buf) PyBuffer_Release(&out_buf);
    PyBuffer_Release(&samp_buf);
    PyBuffer_Release(&wid_buf);
    PyBuffer_Release(&sld_buf);
    PyBuffer_Release(&thick_buf);
    PyBuffer_Release(&rough_buf);
    PyBuffer_Release(&n17_buf);
    PyBuffer_Release(&w17_buf);
    PyBuffer_Release(&n33_buf);
    PyBuffer_Release(&w33_buf);
    PyBuffer_Release(&n65_buf);
    PyBuffer_Release(&w65_buf);
    return ret;
}

/* --- Public C Entry Point 4: smear_parratt_jacobian --- */

static inline KernelErr map_sample_tangent_to_qz(
    double sample,
    const double *dsample,
    double wavelength_a,
    Py_ssize_t P,
    double *out_qz,
    double *out_dqz
) {
    if (wavelength_a == 0.0) {
        if (!isfinite(sample) || sample < 0.0) return KERR_THETA_QZ_DOMAIN;
        *out_qz = sample;
        for (Py_ssize_t p = 0; p < P; ++p) {
            out_dqz[p] = dsample[p];
        }
        return KERR_OK;
    }
    double rad = sample * K_DEG2RAD;
    double qz = 4.0 * K_PI * sin(rad) / wavelength_a;
    if (!isfinite(qz) || qz < 0.0) return KERR_THETA_QZ_DOMAIN;
    *out_qz = qz;
    double c = cos(rad);
    double scale = (4.0 * K_PI / wavelength_a) * c * K_DEG2RAD;
    int scale_ok = isfinite(scale);
    for (Py_ssize_t p = 0; p < P; ++p) {
        double dq = scale_ok ? (scale * dsample[p])
                             : (4.0 * K_PI * K_DEG2RAD * c * dsample[p] / wavelength_a);
        if (!isfinite(dq)) return KERR_NONFINITE_QZ_JAC;
        out_dqz[p] = dq;
    }
    return KERR_OK;
}

static KernelErr smear_parratt_tangent_order_point(
    double sample,
    const double *dsample,
    double width,
    const double *dwidth,
    double wavelength_a,
    const StackView *st,
    int use_periodic_tangents,
    const double *nodes,
    const double *weights,
    double weight_sum,
    int order,
    cpx *cpx_scratch,
    double *dbl_scratch, /* needs (2*P + 65 + 65*P) doubles */
    double *out_val,
    double *out_jac
) {
    Py_ssize_t P = st->param_count;
    double *d_reflected = dbl_scratch;
    double *d_qz = dbl_scratch + P;
    double *node_vals = dbl_scratch + 2 * P;
    double *node_tans = dbl_scratch + 2 * P + 65; /* layout: p * 65 + k for contiguous gh_weighted_average */
    double *one_jac = dbl_scratch + 2 * P + 65 + 65 * P;

    for (int k = 0; k < order; ++k) {
        double node = nodes[k];
        double raw = sample + K_SQRT2 * width * node;
        if (!isfinite(raw)) return KERR_NONFINITE_QUERY;
        double sgn = (raw > 0.0) ? 1.0 : ((raw < 0.0) ? -1.0 : 0.0);
        for (Py_ssize_t p = 0; p < P; ++p) {
            double dq_raw = dsample[p] + K_SQRT2 * dwidth[p] * node;
            if (!isfinite(dq_raw)) return KERR_NONFINITE_QUERY;
            d_reflected[p] = sgn * dq_raw;
        }
        double qz = 0.0;
        KernelErr err = map_sample_tangent_to_qz(fabs(raw), d_reflected, wavelength_a, P, &qz, d_qz);
        if (err != KERR_OK) return err;
        err = eval_parratt_tangent_point(
            qz, d_qz, st, use_periodic_tangents, cpx_scratch, &node_vals[k], one_jac
        );
        if (err != KERR_OK) return err;
        for (Py_ssize_t p = 0; p < P; ++p) {
            node_tans[p * 65 + k] = one_jac[p];
        }
    }
    KernelErr err = gh_weighted_average(node_vals, weights, weight_sum, order, out_val);
    if (err != KERR_OK) return err;
    for (Py_ssize_t p = 0; p < P; ++p) {
        err = gh_weighted_average(node_tans + p * 65, weights, weight_sum, order, &out_jac[p]);
        if (err != KERR_OK) return err;
    }
    return KERR_OK;
}

static PyObject *py_smear_parratt_jacobian(PyObject *Py_UNUSED(self), PyObject *args) {
    Py_buffer samp_buf = {0}, sjac_in_buf = {0}, wid_buf = {0}, wjac_buf = {0};
    Py_buffer sld_buf = {0}, sldjac_buf = {0}, thick_buf = {0}, tjac_buf = {0}, rough_buf = {0}, rjac_buf = {0};
    Py_buffer n17_buf = {0}, w17_buf = {0}, n33_buf = {0}, w33_buf = {0}, n65_buf = {0}, w65_buf = {0};
    Py_buffer val_buf = {0}, jac_buf = {0};
    double wavelength_a = 0.0;
    PyObject *spans_obj = NULL;
    int use_periodic_tangents = 1;

    if (!PyArg_ParseTuple(
            args,
            "y*y*y*y*dy*y*y*y*y*y*Opy*y*y*y*y*y*",
            &samp_buf,
            &sjac_in_buf,
            &wid_buf,
            &wjac_buf,
            &wavelength_a,
            &sld_buf,
            &sldjac_buf,
            &thick_buf,
            &tjac_buf,
            &rough_buf,
            &rjac_buf,
            &spans_obj,
            &use_periodic_tangents,
            &n17_buf,
            &w17_buf,
            &n33_buf,
            &w33_buf,
            &n65_buf,
            &w65_buf
        )) {
        return NULL;
    }

    PyObject *ret = NULL;
    PyObject *val_arr = NULL;
    PyObject *jac_arr = NULL;
    SpanSpec span_stack[STACK_SPAN_CAP];
    SpanSpec *spans = span_stack;
    Py_ssize_t span_count = 0;

    if (!PyBuffer_IsContiguous(&samp_buf, 'C') || !PyBuffer_IsContiguous(&sjac_in_buf, 'C') ||
        !PyBuffer_IsContiguous(&wid_buf, 'C') || !PyBuffer_IsContiguous(&wjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&sld_buf, 'C') || !PyBuffer_IsContiguous(&sldjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&thick_buf, 'C') || !PyBuffer_IsContiguous(&tjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&rough_buf, 'C') || !PyBuffer_IsContiguous(&rjac_buf, 'C') ||
        !PyBuffer_IsContiguous(&n17_buf, 'C') || !PyBuffer_IsContiguous(&w17_buf, 'C') ||
        !PyBuffer_IsContiguous(&n33_buf, 'C') || !PyBuffer_IsContiguous(&w33_buf, 'C') ||
        !PyBuffer_IsContiguous(&n65_buf, 'C') || !PyBuffer_IsContiguous(&w65_buf, 'C')) {
        PyErr_SetString(PyExc_ValueError, "kernel buffers must be C-contiguous");
        goto cleanup;
    }

    Py_ssize_t N = samp_buf.len / (Py_ssize_t)sizeof(double);
    Py_ssize_t M = sld_buf.len / (Py_ssize_t)sizeof(cpx);
    if (wid_buf.len != N * (Py_ssize_t)sizeof(double) || M < 2 ||
        thick_buf.len != M * (Py_ssize_t)sizeof(double) ||
        rough_buf.len != (M - 1) * (Py_ssize_t)sizeof(double) ||
        n17_buf.len != 17 * (Py_ssize_t)sizeof(double) || w17_buf.len != 17 * (Py_ssize_t)sizeof(double) ||
        n33_buf.len != 33 * (Py_ssize_t)sizeof(double) || w33_buf.len != 33 * (Py_ssize_t)sizeof(double) ||
        n65_buf.len != 65 * (Py_ssize_t)sizeof(double) || w65_buf.len != 65 * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent smearing buffer sizes");
        goto cleanup;
    }

    Py_ssize_t P = tjac_buf.len / (M * (Py_ssize_t)sizeof(double));
    if (sjac_in_buf.len != N * P * (Py_ssize_t)sizeof(double) ||
        wjac_buf.len != N * P * (Py_ssize_t)sizeof(double) ||
        sldjac_buf.len != M * P * (Py_ssize_t)sizeof(cpx) ||
        tjac_buf.len != M * P * (Py_ssize_t)sizeof(double) ||
        rjac_buf.len != (M - 1) * P * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent smearing Jacobian buffer sizes");
        goto cleanup;
    }

    if (parse_spans(spans_obj, M, span_stack, &spans, &span_count) != 0) {
        goto cleanup;
    }

    val_arr = alloc_float64_1d(N, &val_buf);
    if (!val_arr) goto cleanup;
    jac_arr = alloc_float64_2d(N, P, &jac_buf);
    if (!jac_arr) goto cleanup;

    const double *samples = (const double *)samp_buf.buf;
    const double *sample_jac = (const double *)sjac_in_buf.buf;
    const double *widths = (const double *)wid_buf.buf;
    const double *width_jac = (const double *)wjac_buf.buf;
    const double *n17 = (const double *)n17_buf.buf;
    const double *w17 = (const double *)w17_buf.buf;
    const double *n33 = (const double *)n33_buf.buf;
    const double *w33 = (const double *)w33_buf.buf;
    const double *n65 = (const double *)n65_buf.buf;
    const double *w65 = (const double *)w65_buf.buf;
    double *val_ptr = (double *)val_buf.buf;
    double *jac_ptr = (double *)jac_buf.buf;

    double wsum17 = 0.0, wsum33 = 0.0, wsum65 = 0.0;
    for (int k = 0; k < 17; ++k) wsum17 += w17[k];
    for (int k = 0; k < 33; ++k) wsum33 += w33[k];
    for (int k = 0; k < 65; ++k) wsum65 += w65[k];

    StackView st = {
        .medium_count = M,
        .sld = (const cpx *)sld_buf.buf,
        .thickness = (const double *)thick_buf.buf,
        .roughness = (const double *)rough_buf.buf,
        .span_count = span_count,
        .spans = spans,
        .param_count = P,
        .sld_jac = (const cpx *)sldjac_buf.buf,
        .thick_jac = (const double *)tjac_buf.buf,
        .rough_jac = (const double *)rjac_buf.buf,
    };

    size_t dbl_need = (size_t)(3 * (P > 0 ? P : 1) + 65 + 65 * (P > 0 ? P : 1));
    cpx cpx_stack[TANGENT_SCRATCH_CPX(STACK_PARAM_CAP)];
    double dbl_stack[3 * STACK_PARAM_CAP + 65 + 65 * STACK_PARAM_CAP];
    cpx *cpx_scratch = cpx_stack;
    double *dbl_scratch = dbl_stack;
    if (P > STACK_PARAM_CAP) {
        cpx_scratch = (cpx *)malloc(TANGENT_SCRATCH_CPX(P) * sizeof(cpx));
        dbl_scratch = (double *)malloc(dbl_need * sizeof(double));
        if (!cpx_scratch || !dbl_scratch) {
            if (cpx_scratch && cpx_scratch != cpx_stack) free(cpx_scratch);
            if (dbl_scratch && dbl_scratch != dbl_stack) free(dbl_scratch);
            PyErr_NoMemory();
            goto cleanup;
        }
    }

    KernelErr err = KERR_OK;
    Py_BEGIN_ALLOW_THREADS
    for (Py_ssize_t i = 0; i < N; ++i) {
        double s = samples[i];
        double w = widths[i];
        const double *ds = sample_jac + i * P;
        const double *dw = width_jac + i * P;
        double *dst_jac = jac_ptr + i * P;
        if (w == 0.0) {
            double qz = 0.0;
            err = map_sample_tangent_to_qz(s, ds, wavelength_a, P, &qz, dbl_scratch);
            if (err != KERR_OK) break;
            err = eval_parratt_tangent_point(
                qz, dbl_scratch, &st, use_periodic_tangents, cpx_scratch, &val_ptr[i], dst_jac
            );
            if (err != KERR_OK) break;
            continue;
        }
        double v17 = 0.0, v33 = 0.0;
        err = smear_parratt_order_point(s, w, wavelength_a, &st, n17, w17, wsum17, 17, &v17);
        if (err != KERR_OK) break;
        err = smear_parratt_tangent_order_point(
            s, ds, w, dw, wavelength_a, &st, use_periodic_tangents,
            n33, w33, wsum33, 33, cpx_scratch, dbl_scratch, &v33, dst_jac
        );
        if (err != KERR_OK) break;
        if (gh_is_converged(v17, v33)) {
            val_ptr[i] = v33;
        } else {
            double v65 = 0.0;
            err = smear_parratt_tangent_order_point(
                s, ds, w, dw, wavelength_a, &st, use_periodic_tangents,
                n65, w65, wsum65, 65, cpx_scratch, dbl_scratch, &v65, dst_jac
            );
            if (err != KERR_OK) break;
            val_ptr[i] = v65;
        }
    }
    Py_END_ALLOW_THREADS

    if (cpx_scratch != cpx_stack) free(cpx_scratch);
    if (dbl_scratch != dbl_stack) free(dbl_scratch);
    PyBuffer_Release(&val_buf);
    val_buf.buf = NULL;
    PyBuffer_Release(&jac_buf);
    jac_buf.buf = NULL;

    if (err != KERR_OK) {
        raise_kernel_error(err, 1);
        goto cleanup;
    }
    ret = PyTuple_Pack(2, val_arr, jac_arr);

cleanup:
    Py_XDECREF(val_arr);
    Py_XDECREF(jac_arr);
    if (spans != span_stack) PyMem_Free(spans);
    if (val_buf.buf) PyBuffer_Release(&val_buf);
    if (jac_buf.buf) PyBuffer_Release(&jac_buf);
    PyBuffer_Release(&samp_buf);
    PyBuffer_Release(&sjac_in_buf);
    PyBuffer_Release(&wid_buf);
    PyBuffer_Release(&wjac_buf);
    PyBuffer_Release(&sld_buf);
    PyBuffer_Release(&sldjac_buf);
    PyBuffer_Release(&thick_buf);
    PyBuffer_Release(&tjac_buf);
    PyBuffer_Release(&rough_buf);
    PyBuffer_Release(&rjac_buf);
    PyBuffer_Release(&n17_buf);
    PyBuffer_Release(&w17_buf);
    PyBuffer_Release(&n33_buf);
    PyBuffer_Release(&w33_buf);
    PyBuffer_Release(&n65_buf);
    PyBuffer_Release(&w65_buf);
    return ret;
}

/* --- Screen-only relative-q smearing. The exact and derivative paths never use this grid. --- */

#define SCREEN_GRID_LIMIT 1048576  /* At most 8 MiB of ideal intensities per call. */

typedef struct {
    int order;
    Py_buffer nodes;
    Py_buffer weights;
    double weight_sum;
} ScreenRule;

typedef struct {
    double step;
    double substrate_edge;
    Py_ssize_t count;
    double *ideal;
} ScreenGrid;

static int screen_grid_size(
    const double *q, Py_ssize_t n, double relative_sigma, ScreenGrid *grid
) {
    if (!(relative_sigma > 0.0 && relative_sigma <= 0.1)) {
        PyErr_SetString(PyExc_ValueError, "relative_sigma must be in (0, 0.1]");
        return -1;
    }
    if (n < 600) {
        PyErr_SetString(PyExc_ValueError, "screening requires at least 600 points");
        return -1;
    }
    double last = 0.0;
    for (Py_ssize_t i = 0; i < n; ++i) {
        if (!isfinite(q[i]) || q[i] <= last) {
            PyErr_SetString(PyExc_ValueError, "qz_a_inv must be finite, positive and strictly increasing");
            return -1;
        }
        last = q[i];
    }
    /* Sparse queries beyond four widths are cheaper to evaluate directly.
     * No quadrature nodes are dropped, including in the folded tail. */
    double upper = last + 4.0 * (last * relative_sigma);
    grid->step = (last - q[0]) / fmax(7200.0, 6.0 * (n - 1));
    double count = grid->step > 0.0 ? ceil(upper / grid->step) + 4.0 : INFINITY;
    if (!isfinite(count) || count < 6.0 || count > SCREEN_GRID_LIMIT) {
        PyErr_SetString(PyExc_ValueError, "screen grid exceeds the finite grid budget");
        return -1;
    }
    grid->count = (Py_ssize_t)count;
    return 0;
}

static KernelErr screen_order(
    double q, double width, const StackView *st, const ScreenGrid *grid, const ScreenRule *rule,
    double *out, int *reliable
) {
    const double *nodes = (const double *)rule->nodes.buf;
    const double *weights = (const double *)rule->weights.buf;
    double values[65], error = 0.0;
    *reliable = 0;
    for (int k = 0; k < rule->order; ++k) {
        double query = fabs(q + K_SQRT2 * width * nodes[k]);
        if (!isfinite(query)) return KERR_NONFINITE_QUERY;
        double u = query / grid->step;
        /* A substrate cusp can be weak under an absorbing film. Keep the
         * whole stencil clear of the branch point, even for a small fourth difference. */
        if (u < 2.0 || u >= grid->count - 3 || fabs(u - grid->substrate_edge) <= 4.0) {
            KernelErr err = eval_parratt_point(query, st, &values[k]);
            if (err != KERR_OK) return err;
            continue;
        }
        Py_ssize_t i = (Py_ssize_t)u;
        const double *p = grid->ideal + i;
        double a = p[-1], b = p[0], c = p[1], d = p[2], t = u - i;
        double second = (c - 2.0 * b + a) / 2.0;
        double third = (d - 3.0 * c + 3.0 * b - a) / 6.0;
        values[k] = b + t * ((c - b) + (t - 1.0) * (second + (t + 1.0) * third));
        if (!isfinite(values[k]) || values[k] < 0.0) return KERR_OK;

        /* Estimate the cubic remainder from the two adjacent fourth differences.
         * Accumulate magnitudes so opposite signs cannot hide a sharp edge. */
        double left = p[-2] - 4.0 * a + 6.0 * b - 4.0 * c + d;
        double right = a - 4.0 * b + 6.0 * c - 4.0 * d + p[3];
        double fourth = fmax(fabs(left), fabs(right));
        /* A critical edge can invalidate the smooth remainder estimate even
         * in the low-weight tails. Reject that stencil before weighting it. */
        if (fourth > 1e-3 * values[k]) return KERR_OK;
        double product = (t + 1.0) * t * (1.0 - t) * (2.0 - t);
        error += weights[k] * product * fourth;
    }
    KernelErr err = gh_weighted_average(values, weights, rule->weight_sum, rule->order, out);
    if (err != KERR_OK) return err;
    *reliable = isfinite(error) && error / (24.0 * rule->weight_sum) <= 8e-8 * (*out);
    return KERR_OK;
}

static KernelErr screen_point(
    double q, double width, const StackView *st, const ScreenGrid *grid, const ScreenRule *rules, double *out
) {
    double v17 = 0.0;
    for (int i = 0; i < 3; ++i) {
        int reliable;
        KernelErr err = screen_order(q, width, st, grid, &rules[i], out, &reliable);
        if (err != KERR_OK) return err;
        if (!reliable) break;
        if (i == 0) v17 = *out;
        if (i == 1) {
            /* Leave a 10% band on either side of the exact 17 -> 33 acceptance boundary. */
            double tolerance = fmax(1e-12, 1e-4 * fabs(*out));
            if (fabs(fabs(*out - v17) - tolerance) <= 0.1 * tolerance) break;
            if (gh_is_converged(v17, *out)) return KERR_OK;
        }
        if (i == 2) return KERR_OK;
    }

    /* A doubtful interpolation invalidates the order decision too. Restart at 17. */
    for (int i = 0; i < 3; ++i) {
        const ScreenRule *rule = &rules[i];
        KernelErr err = smear_parratt_order_point(
            q, width, 0.0, st, (const double *)rule->nodes.buf, (const double *)rule->weights.buf,
            rule->weight_sum, rule->order, out
        );
        if (err != KERR_OK) return err;
        if (i == 0) v17 = *out;
        if (i == 1 && gh_is_converged(v17, *out)) break;
    }
    return KERR_OK;
}

static KernelErr screen_scan(
    const double *q, Py_ssize_t n, double relative_sigma, const StackView *st,
    ScreenGrid *grid, const ScreenRule *rules, double *out
) {
    double contrast = st->sld[st->medium_count - 1].re - st->sld[0].re;
    grid->substrate_edge = sqrt(16.0 * K_PI * fmax(0.0, contrast)) / grid->step;
    for (Py_ssize_t i = 0; i < grid->count; ++i) {
        KernelErr err = eval_parratt_point(i * grid->step, st, &grid->ideal[i]);
        if (err != KERR_OK) return err;
    }
    for (Py_ssize_t i = 0; i < n; ++i) {
        KernelErr err = screen_point(q[i], q[i] * relative_sigma, st, grid, rules, &out[i]);
        if (err != KERR_OK) return err;
    }
    return KERR_OK;
}

static PyObject *py_screen_grid_reflectivity(PyObject *Py_UNUSED(self), PyObject *args) {
    Py_buffer q = {0}, sld = {0}, thick = {0}, rough = {0}, out = {0};
    PyObject *spans_obj, *result = NULL;
    ScreenRule rules[3] = {{.order = 17}, {.order = 33}, {.order = 65}};
    double relative_sigma;
    if (!PyArg_ParseTuple(
            args, "y*y*y*y*Od((y*y*)(y*y*)(y*y*)):screen_grid_reflectivity",
            &q, &sld, &thick, &rough, &spans_obj, &relative_sigma,
            &rules[0].nodes, &rules[0].weights, &rules[1].nodes, &rules[1].weights,
            &rules[2].nodes, &rules[2].weights
        )) return NULL;

    SpanSpec span_stack[STACK_SPAN_CAP], *spans = span_stack;
    ScreenGrid grid = {0};
    Py_ssize_t n = q.len / (Py_ssize_t)sizeof(double);
    Py_ssize_t m = sld.len / (Py_ssize_t)sizeof(cpx);
    StackView st = {
        .medium_count = m, .sld = (const cpx *)sld.buf,
        .thickness = (const double *)thick.buf, .roughness = (const double *)rough.buf
    };
    if (q.len % sizeof(double) || sld.len % sizeof(cpx) || m < 2 ||
        thick.len != m * (Py_ssize_t)sizeof(double) || rough.len != (m - 1) * (Py_ssize_t)sizeof(double)) {
        PyErr_SetString(PyExc_ValueError, "inconsistent screen buffer sizes");
        goto cleanup;
    }
    for (int i = 0; i < 3; ++i) {
        ScreenRule *rule = &rules[i];
        Py_ssize_t size = rule->order * (Py_ssize_t)sizeof(double);
        if (rule->nodes.len != size || rule->weights.len != size) {
            PyErr_SetString(PyExc_ValueError, "inconsistent screen quadrature buffer sizes");
            goto cleanup;
        }
        for (int k = 0; k < rule->order; ++k) {
            double node = ((const double *)rule->nodes.buf)[k];
            double weight = ((const double *)rule->weights.buf)[k];
            if (!isfinite(node) || !isfinite(weight) || weight <= 0.0) {
                PyErr_SetString(PyExc_ValueError, "invalid screen quadrature rule");
                goto cleanup;
            }
            rule->weight_sum += weight;
        }
    }
    if (screen_grid_size((const double *)q.buf, n, relative_sigma, &grid) != 0) goto cleanup;
    if (parse_spans(spans_obj, m, span_stack, &spans, &st.span_count) != 0) goto cleanup;
    st.spans = spans;
    grid.ideal = PyMem_Malloc((size_t)grid.count * sizeof(double));
    if (!grid.ideal) {
        PyErr_NoMemory();
        goto cleanup;
    }
    result = alloc_float64_1d(n, &out);
    if (!result) goto cleanup;
    KernelErr err;
    Py_BEGIN_ALLOW_THREADS
    err = screen_scan((const double *)q.buf, n, relative_sigma, &st, &grid, rules, (double *)out.buf);
    Py_END_ALLOW_THREADS
    PyBuffer_Release(&out);
    if (err != KERR_OK) {
        Py_CLEAR(result);
        raise_kernel_error(err, 0);
    }

cleanup:
    PyMem_Free(grid.ideal);
    if (spans != span_stack) PyMem_Free(spans);
    for (int i = 0; i < 3; ++i) {
        PyBuffer_Release(&rules[i].nodes);
        PyBuffer_Release(&rules[i].weights);
    }
    PyBuffer_Release(&q);
    PyBuffer_Release(&sld);
    PyBuffer_Release(&thick);
    PyBuffer_Release(&rough);
    return result;
}

static PyMethodDef kernel_methods[] = {
    {
        "parratt_reflectivity",
        py_parratt_reflectivity,
        METH_VARARGS,
        "Evaluate ordinary or periodic Parratt reflectivity without holding the GIL."
    },
    {
        "parratt_jacobian",
        py_parratt_jacobian,
        METH_VARARGS,
        "Evaluate Parratt reflectivity and its analytic forward Jacobian without holding the GIL."
    },
    {
        "smear_parratt",
        py_smear_parratt,
        METH_VARARGS,
        "Evaluate fused adaptive (17/33/65) Gauss-Hermite smeared Parratt reflectivity without holding the GIL."
    },
    {
        "smear_parratt_jacobian",
        py_smear_parratt_jacobian,
        METH_VARARGS,
        "Evaluate fused adaptive (17/33/65) Gauss-Hermite smeared Parratt reflectivity and Jacobian without holding the GIL."
    },
    {
        "screen_grid_reflectivity",
        py_screen_grid_reflectivity,
        METH_VARARGS,
        "Screen with interpolated ideal intensities and guarded adaptive Gauss-Hermite quadrature."
    },
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef kernel_module = {
    PyModuleDef_HEAD_INIT,
    "_kernel",
    "Compiled C11 nogil Parratt, Jacobian, and Gauss-Hermite quadrature kernel.",
    -1,
    kernel_methods,
    NULL,
    NULL,
    NULL,
    NULL
};

PyMODINIT_FUNC PyInit__kernel(void) {
    return PyModule_Create(&kernel_module);
}
