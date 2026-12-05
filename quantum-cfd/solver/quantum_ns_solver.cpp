// Coupled 2D Multigrid Navier-Stokes + Conjugate Quantum Phonon/Kapitza Multiphysics CFD Solver
// Pipeline: Parametric CAD SDF -> Connected-Pore Audit -> TVD-VanLeer Fractional-Step NS (Multigrid Poisson)
//           -> SSOR-Preconditioned BiCGSTAB Conjugate Energy w/ DMM Kapitza Jump, Casimir Phonon MFP, & Debye Cv(T).

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

namespace {

constexpr double PI = 3.14159265358979323846;

struct SimConfig {
    int nx = 192;
    int ny = 64;
    int geom_mode = 0;          // 0: Graded Gyroid-Tesla, 1: Uniform Gyroid, 2: Straight Pins, 3: Empty Poiseuille
    double length_m = 0.036;
    double width_m = 0.012;
    double height_m = 0.004;

    double cells_x = 5.5;
    double cells_y = 2.5;
    double wall_bias = 0.24;
    double axial_grade = 0.18;
    double tesla_blend = 0.35;
    double chirality_deg = 22.0;

    double re_target = 600.0;      // Channel Reynolds number based on open width W_open
    double t_in_k = 25.0;          // Cryogenic pressurized He inlet [K]
    double p_sys_pa = 1.0e6;       // 1.0 MPa pressurized GHe
    double q_flux_die = 1.4e4;     // Applied chiplet heat flux [W/m^2] (cryo-CMOS / quantum die regime)

    int quantum_on = 1;            // 1: Debye + Casimir + Kapitza DMM; 0: Classical Fourier limit
    double rk0 = 18.0;             // R_K(T) = rk0 / T^3 [m^2 K^4 / W] (~1.15e-3 @ 25K, ~1.8e-5 @ 100K)
    double p_spec = 0.25;          // Phonon specular reflection [0..0.9]
    double mfp_scale = 1.0;

    int max_steps = 2600;
    double cfl = 0.42;
    int outer_couple = 3;
    int transient_probe = 1;

    std::string field_out = "";
};

inline double smoothstep(double e0, double e1, double x) {
    double t = std::clamp((x - e0) / (e1 - e0), 0.0, 1.0);
    return t * t * (3.0 - 2.0 * t);
}

double eval_cad_phi(double x, double y, const SimConfig& c) {
    const double u = x / c.length_m;
    const double v = y / c.width_m;
    const double wall_y = 0.0625; // Matches 4 cells at Ny=64 cleanly
    double shell = std::max(wall_y - v, v - (1.0 - wall_y));

    if (c.geom_mode == 3) {
        return shell > 0.0 ? shell * 4.0 : -0.5;
    }

    double core_mask = smoothstep(0.085, 0.125, u) * smoothstep(0.80, 0.75, u);
    if (core_mask <= 1e-6) {
        return shell > 0.0 ? shell * 4.0 : -0.45;
    }

    const double u_core = (u - 0.10) / 0.68;

    if (c.geom_mode == 2) {
        // Staggered straight rectangular micro-pins baseline
        double cy = std::cos(2.0 * PI * c.cells_y * (v - 0.5));
        double cx = std::cos(2.0 * PI * c.cells_x * u_core);
        double rect = std::min(cx + 0.15, cy + 0.25);
        double lat = (rect - (c.wall_bias - 0.15)) * core_mask - (1.0 - core_mask) * 0.5;
        return std::max(shell * 4.0, lat);
    }

    const double px = 2.0 * PI * c.cells_x * u_core;
    const double py = 2.0 * PI * c.cells_y * (v - 0.5);
    double gyr = std::sin(px) * std::cos(py) + 0.38 * std::sin(py);

    if (c.geom_mode == 1) {
        double lat = (gyr - c.wall_bias) * core_mask - (1.0 - core_mask) * 0.5;
        return std::max(shell * 4.0, lat);
    }

    double ang = c.chirality_deg * PI / 180.0;
    double rx = std::cos(ang) * u_core + std::sin(ang) * (v - 0.5);
    double ry = -std::sin(ang) * u_core + std::cos(ang) * (v - 0.5);
    double qx = 2.0 * PI * c.cells_x * 1.05 * rx;
    double qy = 2.0 * PI * c.cells_y * 1.15 * ry;
    double diamond = std::sin(qx) * std::cos(qy) + 0.32 * std::cos(qx) * std::sin(qy);
    double tpms = (1.0 - c.tesla_blend) * gyr + c.tesla_blend * diamond;
    double local_thresh = c.wall_bias - c.axial_grade * smoothstep(0.25, 0.85, u_core);
    double lat = (tpms - local_thresh) * core_mask - (1.0 - core_mask) * 0.5;
    return std::max(shell * 4.0, lat);
}

inline double he_density(double t_k, double p_pa) {
    const double R_He = 2077.1;
    double z = 1.0 + 0.028 * (25.0 / std::max(t_k, 10.0)) * (p_pa / 1.0e6);
    return p_pa / (R_He * std::max(t_k, 8.0) * z);
}

inline double he_mu(double t_k) {
    return 1.865e-5 * std::pow(std::max(t_k, 8.0) / 273.15, 0.67);
}

inline double he_k(double t_k) {
    return 0.151 * std::pow(std::max(t_k, 8.0) / 273.15, 0.71);
}

double debye_cv_ratio(double t_k, double theta_d = 343.0) {
    static const double xq[8] = {
        0.0950125098376374, 0.2816035507792589, 0.4580167776572274, 0.6178762444026438,
        0.7554044083550030, 0.8656312023878318, 0.9445750230732326, 0.9894009349916499
    };
    static const double wq[8] = {
        0.1894506104550685, 0.1826034150449236, 0.1691565193950025, 0.1495959888165767,
        0.1246289712555339, 0.0951585116824928, 0.0622535239386479, 0.0271524594117541
    };
    double z = theta_d / std::max(t_k, 4.0);
    if (z < 0.05) return 1.0 - (z * z) / 20.0;
    double sum = 0.0, half = 0.5 * z;
    auto integrand = [](double x) {
        if (x < 1e-4) return x * x;
        if (x > 60.0) return 0.0;
        double ex = std::exp(x), em1 = ex - 1.0;
        return (x * x * x * x * ex) / (em1 * em1);
    };
    for (int i = 0; i < 8; ++i)
        sum += wq[i] * (integrand(half * (1.0 - xq[i])) + integrand(half * (1.0 + xq[i])));
    return 3.0 * half * sum / (z * z * z);
}

double solid_k(double t_k, double l_wall_m, const SimConfig& c) {
    double t = std::max(t_k, 8.0);
    double k_bulk = 1.0 / (1.0 / (1.85 * t * std::sqrt(t) * 0.28 + 20.0) + 1.0 / (385.0 * std::pow(293.0 / t, 0.42)));
    k_bulk = std::clamp(k_bulk, 120.0, 1250.0);
    if (!c.quantum_on) return k_bulk;
    double mfp_m = c.mfp_scale * 2.4e-4 * std::pow(25.0 / t, 1.35);
    double spec_factor = (1.0 - c.p_spec) / (1.0 + c.p_spec);
    double kn_ph = mfp_m / std::max(l_wall_m, 4.0e-5);
    return k_bulk / (1.0 + spec_factor * kn_ph);
}

inline double kapitza_rk(double t_iface, const SimConfig& c) {
    if (!c.quantum_on) return 0.0;
    double t = std::max(t_iface, 8.0);
    return c.rk0 / (t * t * t);
}

inline double van_leer(double r) {
    return (r <= 0.0) ? 0.0 : (2.0 * r) / (1.0 + r);
}

struct MGLevel {
    int nx, ny;
    double dx, dy;
    std::vector<double> p, rhs, res, bx, by;
    std::vector<uint8_t> active;
};

void build_mg_hierarchy(std::vector<MGLevel>& lvls, int nx, int ny, double dx, double dy,
                        const std::vector<uint8_t>& fluid_mask) {
    lvls.clear();
    MGLevel L0;
    L0.nx = nx; L0.ny = ny; L0.dx = dx; L0.dy = dy;
    L0.p.assign(nx * ny, 0.0); L0.rhs.assign(nx * ny, 0.0); L0.res.assign(nx * ny, 0.0);
    L0.active = fluid_mask;
    L0.bx.assign((nx + 1) * ny, 0.0); L0.by.assign(nx * (ny + 1), 0.0);

    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i <= nx; ++i) {
            if (i == 0) L0.bx[j * (nx + 1) + i] = 0.0;
            else if (i == nx) L0.bx[j * (nx + 1) + i] = fluid_mask[j * nx + (nx - 1)] ? 2.0 : 0.0;
            else L0.bx[j * (nx + 1) + i] = (fluid_mask[j * nx + (i - 1)] && fluid_mask[j * nx + i]) ? 1.0 : 0.0;
        }
    }
    for (int j = 0; j <= ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            L0.by[j * nx + i] = (j > 0 && j < ny && fluid_mask[(j - 1) * nx + i] && fluid_mask[j * nx + i]) ? 1.0 : 0.0;
        }
    }
    lvls.push_back(std::move(L0));

    while ((lvls.back().nx % 2 == 0) && (lvls.back().ny % 2 == 0) && lvls.back().nx >= 12 && lvls.back().ny >= 8) {
        const auto& f = lvls.back();
        MGLevel c;
        c.nx = f.nx / 2; c.ny = f.ny / 2; c.dx = f.dx * 2.0; c.dy = f.dy * 2.0;
        c.p.assign(c.nx * c.ny, 0.0); c.rhs.assign(c.nx * c.ny, 0.0); c.res.assign(c.nx * c.ny, 0.0);
        c.active.assign(c.nx * c.ny, 0);
        c.bx.assign((c.nx + 1) * c.ny, 0.0); c.by.assign(c.nx * (c.ny + 1), 0.0);

        for (int jc = 0; jc < c.ny; ++jc)
            for (int ic = 0; ic < c.nx; ++ic) {
                int a = f.active[(2 * jc) * f.nx + (2 * ic)] + f.active[(2 * jc) * f.nx + (2 * ic + 1)]
                      + f.active[(2 * jc + 1) * f.nx + (2 * ic)] + f.active[(2 * jc + 1) * f.nx + (2 * ic + 1)];
                c.active[jc * c.nx + ic] = (a > 0) ? 1 : 0;
            }
        for (int jc = 0; jc < c.ny; ++jc)
            for (int ic = 0; ic <= c.nx; ++ic) {
                double m = 0.5 * (f.bx[(2 * jc) * (f.nx + 1) + (2 * ic)] + f.bx[(2 * jc + 1) * (f.nx + 1) + (2 * ic)]);
                c.bx[jc * (c.nx + 1) + ic] = (ic == c.nx) ? (m > 0.0 ? 2.0 : 0.0) : m;
            }
        for (int jc = 0; jc <= c.ny; ++jc)
            for (int ic = 0; ic < c.nx; ++ic)
                c.by[jc * c.nx + ic] = 0.5 * (f.by[(2 * jc) * f.nx + (2 * ic)] + f.by[(2 * jc) * f.nx + (2 * ic + 1)]);
        lvls.push_back(std::move(c));
    }
}

void rb_smooth(MGLevel& L, int sweeps, double omega = 1.0) {
    const int nx = L.nx, ny = L.ny;
    const double idx2 = 1.0 / (L.dx * L.dx), idy2 = 1.0 / (L.dy * L.dy);
    for (int s = 0; s < sweeps; ++s) {
        for (int color = 0; color < 2; ++color) {
            for (int j = 0; j < ny; ++j) {
                for (int i = (j + color) & 1; i < nx; i += 2) {
                    int c = j * nx + i;
                    if (!L.active[c]) { L.p[c] = 0.0; continue; }
                    double bW = L.bx[j * (nx + 1) + i] * idx2, bE = L.bx[j * (nx + 1) + (i + 1)] * idx2;
                    double bS = L.by[j * nx + i] * idy2, bN = L.by[(j + 1) * nx + i] * idy2;
                    double diag = bW + bE + bS + bN;
                    if (diag < 1e-18) { L.p[c] = 0.0; continue; }
                    double pW = (i > 0) ? L.p[c - 1] : 0.0;
                    double pE = (i + 1 < nx) ? L.p[c + 1] : 0.0;
                    double pS = (j > 0) ? L.p[c - nx] : 0.0;
                    double pN = (j + 1 < ny) ? L.p[c + nx] : 0.0;
                    double gs = (bW * pW + bE * pE + bS * pS + bN * pN - L.rhs[c]) / diag;
                    L.p[c] = (1.0 - omega) * L.p[c] + omega * gs;
                }
            }
        }
    }
}

double compute_residual(MGLevel& L) {
    const int nx = L.nx, ny = L.ny;
    const double idx2 = 1.0 / (L.dx * L.dx), idy2 = 1.0 / (L.dy * L.dy);
    double sum2 = 0.0; int cnt = 0;
    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            int c = j * nx + i;
            if (!L.active[c]) { L.res[c] = 0.0; continue; }
            double bW = L.bx[j * (nx + 1) + i] * idx2, bE = L.bx[j * (nx + 1) + (i + 1)] * idx2;
            double bS = L.by[j * nx + i] * idy2, bN = L.by[(j + 1) * nx + i] * idy2;
            double pC = L.p[c];
            double pW = (i > 0) ? L.p[c - 1] : 0.0, pE = (i + 1 < nx) ? L.p[c + 1] : 0.0;
            double pS = (j > 0) ? L.p[c - nx] : 0.0, pN = (j + 1 < ny) ? L.p[c + nx] : 0.0;
            double Ap = bW * (pW - pC) + bE * (pE - pC) + bS * (pS - pC) + bN * (pN - pC);
            double r = L.rhs[c] - Ap;
            L.res[c] = r; sum2 += r * r; cnt++;
        }
    }
    return cnt > 0 ? std::sqrt(sum2 / cnt) : 0.0;
}

void v_cycle(std::vector<MGLevel>& lvls, size_t d) {
    if (d + 1 == lvls.size()) { rb_smooth(lvls[d], 36, 1.0); return; }
    rb_smooth(lvls[d], 3, 1.0);
    compute_residual(lvls[d]);
    auto& f = lvls[d]; auto& c = lvls[d + 1];
    std::fill(c.p.begin(), c.p.end(), 0.0);
    for (int jc = 0; jc < c.ny; ++jc)
        for (int ic = 0; ic < c.nx; ++ic) {
            if (!c.active[jc * c.nx + ic]) { c.rhs[jc * c.nx + ic] = 0.0; continue; }
            double r_sum = 0.0;
            for (int dj = 0; dj < 2; ++dj)
                for (int di = 0; di < 2; ++di)
                    if (f.active[(2 * jc + dj) * f.nx + (2 * ic + di)]) {
                        r_sum += f.res[(2 * jc + dj) * f.nx + (2 * ic + di)];
                    }
            // Conservative FVM area restriction: divide by 4 fine areas, never w_cnt
            c.rhs[jc * c.nx + ic] = 0.25 * r_sum;
        }
    v_cycle(lvls, d + 1);
    for (int jc = 0; jc < c.ny; ++jc)
        for (int ic = 0; ic < c.nx; ++ic) {
            double pc = c.p[jc * c.nx + ic];
            for (int dj = 0; dj < 2; ++dj)
                for (int di = 0; di < 2; ++di) {
                    int idx = (2 * jc + dj) * f.nx + (2 * ic + di);
                    if (f.active[idx]) f.p[idx] += pc;
                }
        }
    rb_smooth(f, 3, 1.0);
}

// Sparse 5-point matrix structure for ILU(0)-Preconditioned BiCGSTAB Energy Solve
struct EnergyMat {
    int nx, ny, N;
    std::vector<double> aP, aW, aE, aS, aN, b, ilu_d;
};

void build_ilu0(EnergyMat& A) {
    const int nx = A.nx, ny = A.ny;
    A.ilu_d.resize(A.N);
    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            int k = j * nx + i;
            double d = A.aP[k];
            if (i > 0) d -= (A.aW[k] * A.aE[k - 1]) / std::max(A.ilu_d[k - 1], 1e-30);
            if (j > 0) d -= (A.aS[k] * A.aN[k - nx]) / std::max(A.ilu_d[k - nx], 1e-30);
            A.ilu_d[k] = std::max(d, 0.05 * A.aP[k] + 1e-18);
        }
    }
}

void matvec(const EnergyMat& A, const std::vector<double>& x, std::vector<double>& y) {
    const int nx = A.nx, ny = A.ny;
    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            int k = j * nx + i;
            double v = A.aP[k] * x[k];
            if (i > 0) v -= A.aW[k] * x[k - 1];
            if (i + 1 < nx) v -= A.aE[k] * x[k + 1];
            if (j > 0) v -= A.aS[k] * x[k - nx];
            if (j + 1 < ny) v -= A.aN[k] * x[k + nx];
            y[k] = v;
        }
    }
}

// Exact 5-point ILU(0) preconditioner M = L D^{-1} U (with unit-diagonal U / D-scaled L)
void ilu_precond(const EnergyMat& A, const std::vector<double>& r, std::vector<double>& z) {
    const int nx = A.nx, ny = A.ny;
    // Forward solve (D_ilu - L) y = r
    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            int k = j * nx + i;
            double s = r[k];
            if (i > 0) s += A.aW[k] * z[k - 1];
            if (j > 0) s += A.aS[k] * z[k - nx];
            z[k] = s / A.ilu_d[k];
        }
    }
    // Backward solve (I - D_ilu^{-1} U) z = y
    for (int j = ny - 1; j >= 0; --j) {
        for (int i = nx - 1; i >= 0; --i) {
            int k = j * nx + i;
            double s = 0.0;
            if (i + 1 < nx) s += A.aE[k] * z[k + 1];
            if (j + 1 < ny) s += A.aN[k] * z[k + nx];
            z[k] += s / A.ilu_d[k];
        }
    }
}

inline double vdot(const std::vector<double>& a, const std::vector<double>& b) {
    double s = 0.0;
    for (size_t i = 0; i < a.size(); ++i) s += a[i] * b[i];
    return s;
}

double solve_bicgstab(EnergyMat& A, std::vector<double>& x, int max_it = 1200, double tol = 1e-11) {
    build_ilu0(A);
    const int N = A.N;
    std::vector<double> r(N), r0(N), p(N, 0.0), v(N, 0.0), s(N), t(N), phat(N), shat(N);
    matvec(A, x, v);
    for (int i = 0; i < N; ++i) { r[i] = A.b[i] - v[i]; r0[i] = r[i]; }
    double bnorm = std::sqrt(vdot(A.b, A.b));
    if (bnorm < 1e-18) bnorm = 1.0;
    double rnorm = std::sqrt(vdot(r, r));
    if (rnorm / bnorm < tol) return rnorm / bnorm;

    double rho = 1.0, alpha = 1.0, omega = 1.0;
    for (int it = 1; it <= max_it; ++it) {
        double rho_new = vdot(r0, r);
        if (std::abs(rho_new) < 1e-30 || std::abs(omega) < 1e-30) {
            // Restart shadow residual r0 cleanly on breakdown
            matvec(A, x, v);
            for (int i = 0; i < N; ++i) { r[i] = A.b[i] - v[i]; r0[i] = r[i]; p[i] = 0.0; v[i] = 0.0; }
            rho = 1.0; alpha = 1.0; omega = 1.0;
            rho_new = vdot(r0, r);
            if (std::sqrt(rho_new) / bnorm < tol) break;
        }
        double beta = (it == 1 || std::abs(omega) < 1e-30) ? 0.0 : (rho_new / rho) * (alpha / omega);
        for (int i = 0; i < N; ++i) p[i] = r[i] + beta * (p[i] - omega * v[i]);
        ilu_precond(A, p, phat);
        matvec(A, phat, v);
        double denom = vdot(r0, v);
        if (std::abs(denom) < 1e-30) { omega = 0.0; continue; }
        alpha = rho_new / denom;
        for (int i = 0; i < N; ++i) s[i] = r[i] - alpha * v[i];
        double snorm = std::sqrt(vdot(s, s));
        if (snorm / bnorm < tol) {
            for (int i = 0; i < N; ++i) x[i] += alpha * phat[i];
            return snorm / bnorm;
        }
        ilu_precond(A, s, shat);
        matvec(A, shat, t);
        double tt = vdot(t, t);
        omega = (tt > 1e-30) ? (vdot(t, s) / tt) : 0.0;
        for (int i = 0; i < N; ++i) {
            x[i] += alpha * phat[i] + omega * shat[i];
            r[i] = s[i] - omega * t[i];
        }
        rho = rho_new;
        rnorm = std::sqrt(vdot(r, r));
        if (rnorm / bnorm < tol) break;
    }
    return rnorm / bnorm;
}

struct SolverMetrics {
    int nx = 0, ny = 0;
    double porosity = 0.0;
    double u_in_mean = 0.0, rho_in = 0.0, mu_in = 0.0;
    double dp_pa = 0.0, f_darcy = 0.0;
    double q_total_w_per_m = 0.0;
    double t_max_solid_k = 0.0, t_mean_solid_k = 0.0, t_mean_fluid_out_k = 0.0;
    double dt_kapitza_mean_k = 0.0, dt_kapitza_max_k = 0.0;
    double nu_bulk = 0.0, r_th_k_m_per_w = 0.0, pec_j_colburn = 0.0;
    double div_rms = 0.0, energy_bal_err = 0.0, energy_lin_res = 0.0, ns_vel_change = 0.0;
    double strouhal_peak = 0.0, vel_osc_amp = 0.0;
    double mean_ks_eff = 0.0, mean_rk_si = 0.0;
    double debye_ratio_in = 0.0, tau90_debye_s = 0.0, tau90_classical_s = 0.0;
    double runtime_ms = 0.0;
};

SolverMetrics run_simulation(const SimConfig& c) {
    auto t0 = std::chrono::steady_clock::now();
    const int nx = c.nx, ny = c.ny;
    const double dx = c.length_m / nx, dy = c.width_m / ny;

    std::vector<double> phi(nx * ny, 0.0);
    std::vector<uint8_t> solid(nx * ny, 0);
    for (int j = 0; j < ny; ++j)
        for (int i = 0; i < nx; ++i) {
            double v = eval_cad_phi((i + 0.5) * dx, (j + 0.5) * dy, c);
            phi[j * nx + i] = v;
            solid[j * nx + i] = (v >= 0.0) ? 1 : 0;
        }

    // Percolation healing
    std::vector<uint8_t> reach_in(nx * ny, 0), reach_out(nx * ny, 0);
    {
        std::deque<int> q;
        for (int j = 0; j < ny; ++j) if (!solid[j * nx]) { reach_in[j * nx] = 1; q.push_back(j * nx); }
        while (!q.empty()) {
            int cur = q.front(); q.pop_front();
            int i = cur % nx, j = cur / nx;
            const int di[4] = {1, -1, 0, 0}, dj[4] = {0, 0, 1, -1};
            for (int k = 0; k < 4; ++k) {
                int ni = i + di[k], nj = j + dj[k];
                if (ni >= 0 && ni < nx && nj >= 0 && nj < ny) {
                    int nidx = nj * nx + ni;
                    if (!solid[nidx] && !reach_in[nidx]) { reach_in[nidx] = 1; q.push_back(nidx); }
                }
            }
        }
        for (int j = 0; j < ny; ++j) {
            int oidx = j * nx + (nx - 1);
            if (!solid[oidx] && reach_in[oidx]) { reach_out[oidx] = 1; q.push_back(oidx); }
        }
        while (!q.empty()) {
            int cur = q.front(); q.pop_front();
            int i = cur % nx, j = cur / nx;
            const int di[4] = {1, -1, 0, 0}, dj[4] = {0, 0, 1, -1};
            for (int k = 0; k < 4; ++k) {
                int ni = i + di[k], nj = j + dj[k];
                if (ni >= 0 && ni < nx && nj >= 0 && nj < ny) {
                    int nidx = nj * nx + ni;
                    if (reach_in[nidx] && !reach_out[nidx]) { reach_out[nidx] = 1; q.push_back(nidx); }
                }
            }
        }
        for (int k = 0; k < nx * ny; ++k) if (!solid[k] && !reach_out[k]) solid[k] = 1;
    }

    std::vector<uint8_t> fluid(nx * ny, 0);
    int n_fluid = 0, n_core_fluid = 0, n_core_total = 0;
    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            int idx = j * nx + i;
            fluid[idx] = solid[idx] ? 0 : 1;
            if (fluid[idx]) n_fluid++;
            double vfrac = (j + 0.5) / ny;
            if (vfrac > 0.0625 && vfrac < 0.9375) {
                n_core_total++;
                if (fluid[idx]) n_core_fluid++;
            }
        }
    }

    std::vector<double> l_wall(nx * ny, 1.0e-3);
    {
        std::vector<int> dist(nx * ny, 9999);
        std::deque<int> q;
        for (int k = 0; k < nx * ny; ++k) if (fluid[k]) { dist[k] = 0; q.push_back(k); }
        while (!q.empty()) {
            int cur = q.front(); q.pop_front();
            int i = cur % nx, j = cur / nx;
            const int di[4] = {1, -1, 0, 0}, dj[4] = {0, 0, 1, -1};
            for (int m = 0; m < 4; ++m) {
                int ni = i + di[m], nj = j + dj[m];
                if (ni >= 0 && ni < nx && nj >= 0 && nj < ny) {
                    int nidx = nj * nx + ni;
                    if (dist[nidx] > dist[cur] + 1) { dist[nidx] = dist[cur] + 1; q.push_back(nidx); }
                }
            }
        }
        for (int k = 0; k < nx * ny; ++k) if (solid[k]) l_wall[k] = std::max(2.0 * dist[k] * dx, 4.0e-5);
    }

    int j_open_min = ny, j_open_max = -1;
    for (int j = 0; j < ny; ++j) {
        if (fluid[j * nx]) { j_open_min = std::min(j_open_min, j); j_open_max = std::max(j_open_max, j); }
    }
    const double w_open = (j_open_max - j_open_min + 1) * dy;
    const double rho0 = he_density(c.t_in_k, c.p_sys_pa);
    const double mu0 = he_mu(c.t_in_k);
    const double cp_f = 5193.0;
    const double u_in_mean = (c.re_target * mu0) / (rho0 * w_open);

    std::vector<double> u_in_prof(ny, 0.0);
    double u_prof_sum = 0.0;
    for (int j = j_open_min; j <= j_open_max; ++j) {
        double eta = ((j - j_open_min + 0.5) * dy) / w_open;
        u_in_prof[j] = 6.0 * u_in_mean * eta * (1.0 - eta);
        u_prof_sum += u_in_prof[j];
    }
    double scale_in = (u_in_mean * (j_open_max - j_open_min + 1)) / std::max(u_prof_sum, 1e-12);
    for (int j = j_open_min; j <= j_open_max; ++j) u_in_prof[j] *= scale_in;

    std::vector<double> u((nx + 1) * ny, 0.0), u_star((nx + 1) * ny, 0.0);
    std::vector<double> v(nx * (ny + 1), 0.0), v_star(nx * (ny + 1), 0.0);
    std::vector<double> p(nx * ny, 0.0), T(nx * ny, c.t_in_k);

    for (int j = 0; j < ny; ++j)
        for (int i = 0; i <= nx; ++i) {
            bool fL = (i == 0) ? fluid[j * nx] : fluid[j * nx + (i - 1)];
            bool fR = (i == nx) ? fluid[j * nx + (nx - 1)] : fluid[j * nx + i];
            if (fL && fR) u[j * (nx + 1) + i] = u_in_prof[j];
        }

    std::vector<MGLevel> mg;
    build_mg_hierarchy(mg, nx, ny, dx, dy, fluid);

    std::vector<double> q_vol(nx * ny, 0.0);
    const double die_len = 0.62 * c.length_m;
    const double q_total_w_per_m = c.q_flux_die * die_len;
    int hot_solid_cnt = 0;
    for (int j = 0; j < ny; ++j)
        for (int i = 0; i < nx; ++i) {
            double xf = (i + 0.5) / nx;
            if (solid[j * nx + i] && xf >= 0.16 && xf <= 0.78) hot_solid_cnt++;
        }
    const double q_per_cell = q_total_w_per_m / (std::max(hot_solid_cnt, 1) * dx * dy);
    for (int j = 0; j < ny; ++j)
        for (int i = 0; i < nx; ++i) {
            double xf = (i + 0.5) / nx;
            if (solid[j * nx + i] && xf >= 0.16 && xf <= 0.78) q_vol[j * nx + i] = q_per_cell;
        }

    const int probe_i = static_cast<int>(0.83 * nx), probe_j = ny / 2;
    std::vector<double> probe_t, probe_v;
    double last_div_rms = 1.0, last_vel_change = 1.0;
    const double u_ref = std::max(u_in_mean, 1e-4);

    auto solve_flow = [&](int n_steps) {
        std::vector<double> nu_cell(nx * ny, mu0 / rho0);
        for (int k = 0; k < nx * ny; ++k) nu_cell[k] = he_mu(T[k]) / rho0;
        double nu_max = *std::max_element(nu_cell.begin(), nu_cell.end());
        std::vector<double> u_old(u.size(), 0.0), v_old(v.size(), 0.0);

        for (int step = 0; step < n_steps; ++step) {
            double umax = u_ref, vmax = 0.2 * u_ref;
            for (double val : u) umax = std::max(umax, std::abs(val));
            for (double val : v) vmax = std::max(vmax, std::abs(val));
            double dt = std::min(c.cfl * std::min(dx / umax, dy / vmax), 0.20 * (dx * dy) / std::max(nu_max, 1e-12));
            u_old = u; v_old = v;

            for (int j = 0; j < ny; ++j) {
                u_star[j * (nx + 1) + 0] = fluid[j * nx] ? u_in_prof[j] : 0.0;
                for (int i = 1; i <= nx; ++i) {
                    if (i == nx) {
                        u_star[j * (nx + 1) + nx] = fluid[j * nx + (nx - 1)] ? u[j * (nx + 1) + (nx - 1)] : 0.0;
                        continue;
                    }
                    bool fL = fluid[j * nx + (i - 1)], fR = fluid[j * nx + i];
                    if (!fL || !fR) { u_star[j * (nx + 1) + i] = 0.0; continue; }
                    double uc = u[j * (nx + 1) + i];
                    double uW = u[j * (nx + 1) + (i - 1)], uE = u[j * (nx + 1) + (i + 1)];
                    double uWW = (i >= 2) ? u[j * (nx + 1) + (i - 2)] : uW;
                    double uEE = (i + 2 <= nx) ? u[j * (nx + 1) + (i + 2)] : uE;

                    bool fS = (j > 0) && fluid[(j - 1) * nx + (i - 1)] && fluid[(j - 1) * nx + i];
                    bool fN = (j + 1 < ny) && fluid[(j + 1) * nx + (i - 1)] && fluid[(j + 1) * nx + i];
                    double uS = fS ? u[(j - 1) * (nx + 1) + i] : -uc;
                    double uN = fN ? u[(j + 1) * (nx + 1) + i] : -uc;
                    double uSS = (j >= 2 && fS) ? u[(j - 2) * (nx + 1) + i] : uS;
                    double uNN = (j + 2 < ny && fN) ? u[(j + 2) * (nx + 1) + i] : uN;
                    double vc = 0.25 * (v[j * nx + (i - 1)] + v[j * nx + i] + v[(j + 1) * nx + (i - 1)] + v[(j + 1) * nx + i]);

                    double u_face_r = 0.5 * (uc + uE), u_face_l = 0.5 * (uW + uc);
                    double du_r = (u_face_r >= 0.0)
                        ? uc + 0.5 * van_leer((uc - uW) / (std::abs(uE - uc) < 1e-12 ? 1e-12 : (uE - uc))) * (uE - uc)
                        : uE - 0.5 * van_leer((uEE - uE) / (std::abs(uE - uc) < 1e-12 ? 1e-12 : (uE - uc))) * (uE - uc);
                    double du_l = (u_face_l >= 0.0)
                        ? uW + 0.5 * van_leer((uW - uWW) / (std::abs(uc - uW) < 1e-12 ? 1e-12 : (uc - uW))) * (uc - uW)
                        : uc - 0.5 * van_leer((uE - uc) / (std::abs(uc - uW) < 1e-12 ? 1e-12 : (uc - uW))) * (uc - uW);
                    double adv_x = (u_face_r * du_r - u_face_l * du_l) / dx;

                    double du_dy = (vc >= 0.0) ? (uc - uS) / dy : (uN - uc) / dy;
                    if (vc >= 0.0 && fS) {
                        double r = (uc - uS) / (std::abs(uN - uc) < 1e-12 ? 1e-12 : (uN - uc));
                        double r2 = (uS - uSS) / (std::abs(uc - uS) < 1e-12 ? 1e-12 : (uc - uS));
                        du_dy = ((uc + 0.5 * van_leer(r) * (uN - uc)) - (uS + 0.5 * van_leer(r2) * (uc - uS))) / dy;
                    } else if (vc < 0.0 && fN) {
                        double r = (uN - uc) / (std::abs(uc - uS) < 1e-12 ? 1e-12 : (uc - uS));
                        double r2 = (uNN - uN) / (std::abs(uN - uc) < 1e-12 ? 1e-12 : (uN - uc));
                        du_dy = ((uN - 0.5 * van_leer(r2) * (uN - uc)) - (uc - 0.5 * van_leer(r) * (uc - uS))) / dy;
                    }
                    double nu_loc = 0.5 * (nu_cell[j * nx + (i - 1)] + nu_cell[j * nx + i]);
                    double diff = nu_loc * ((uE - 2.0 * uc + uW) / (dx * dx) + (uN - 2.0 * uc + uS) / (dy * dy));
                    u_star[j * (nx + 1) + i] = uc + dt * (-(adv_x + vc * du_dy) + diff);
                }
            }

            for (int j = 0; j <= ny; ++j) {
                for (int i = 0; i < nx; ++i) {
                    if (j == 0 || j == ny) { v_star[j * nx + i] = 0.0; continue; }
                    bool fS = fluid[(j - 1) * nx + i], fN = fluid[j * nx + i];
                    if (!fS || !fN) { v_star[j * nx + i] = 0.0; continue; }
                    double vc = v[j * nx + i], vS = v[(j - 1) * nx + i], vN = v[(j + 1) * nx + i];
                    bool fW = (i > 0) && fluid[(j - 1) * nx + (i - 1)] && fluid[j * nx + (i - 1)];
                    bool fE = (i + 1 < nx) && fluid[(j - 1) * nx + (i + 1)] && fluid[j * nx + (i + 1)];
                    double vW = fW ? v[j * nx + (i - 1)] : (i == 0 ? 0.0 : -vc);
                    double vE = fE ? v[j * nx + (i + 1)] : (i + 1 == nx ? vc : -vc);
                    double uc = 0.25 * (u[(j - 1) * (nx + 1) + i] + u[(j - 1) * (nx + 1) + (i + 1)]
                                      + u[j * (nx + 1) + i] + u[j * (nx + 1) + (i + 1)]);
                    double adv = uc * ((uc >= 0.0) ? (vc - vW) / dx : (vE - vc) / dx)
                               + vc * ((vc >= 0.0) ? (vc - vS) / dy : (vN - vc) / dy);
                    double nu_loc = 0.5 * (nu_cell[(j - 1) * nx + i] + nu_cell[j * nx + i]);
                    double diff = nu_loc * ((vE - 2.0 * vc + vW) / (dx * dx) + (vN - 2.0 * vc + vS) / (dy * dy));
                    v_star[j * nx + i] = vc + dt * (-adv + diff);
                }
            }

            double flux_in = 0.0, flux_out = 0.0; int out_cnt = 0;
            for (int j = 0; j < ny; ++j) {
                if (fluid[j * nx]) flux_in += u_star[j * (nx + 1) + 0];
                if (fluid[j * nx + (nx - 1)]) { flux_out += u_star[j * (nx + 1) + nx]; out_cnt++; }
            }
            if (out_cnt > 0) {
                double corr = (flux_in - flux_out) / out_cnt;
                for (int j = 0; j < ny; ++j) if (fluid[j * nx + (nx - 1)]) u_star[j * (nx + 1) + nx] += corr;
            }

            auto& L0 = mg[0];
            for (int j = 0; j < ny; ++j)
                for (int i = 0; i < nx; ++i) {
                    int idx = j * nx + i;
                    if (!fluid[idx]) { L0.rhs[idx] = 0.0; continue; }
                    double div = (u_star[j * (nx + 1) + (i + 1)] - u_star[j * (nx + 1) + i]) / dx
                               + (v_star[(j + 1) * nx + i] - v_star[j * nx + i]) / dy;
                    L0.rhs[idx] = (rho0 / dt) * div;
                }
            for (int vc = 0; vc < 3; ++vc) v_cycle(mg, 0);
            if (compute_residual(L0) > 5e-4 * (rho0 * u_ref / dt))
                for (int vc = 0; vc < 3; ++vc) v_cycle(mg, 0);

            for (int j = 0; j < ny; ++j) {
                u[j * (nx + 1) + 0] = u_star[j * (nx + 1) + 0];
                for (int i = 1; i < nx; ++i) {
                    u[j * (nx + 1) + i] = (fluid[j * nx + (i - 1)] && fluid[j * nx + i])
                        ? u_star[j * (nx + 1) + i] - (dt / rho0) * (L0.p[j * nx + i] - L0.p[j * nx + (i - 1)]) / dx : 0.0;
                }
                u[j * (nx + 1) + nx] = fluid[j * nx + (nx - 1)]
                    ? u_star[j * (nx + 1) + nx] - (dt / rho0) * (0.0 - L0.p[j * nx + (nx - 1)]) / (0.5 * dx) : 0.0;
            }
            for (int j = 1; j < ny; ++j)
                for (int i = 0; i < nx; ++i)
                    v[j * nx + i] = (fluid[(j - 1) * nx + i] && fluid[j * nx + i])
                        ? v_star[j * nx + i] - (dt / rho0) * (L0.p[j * nx + i] - L0.p[(j - 1) * nx + i]) / dy : 0.0;

            if (c.transient_probe && fluid[probe_j * nx + probe_i] && step >= n_steps / 2) {
                probe_t.push_back(step * dt);
                probe_v.push_back(v[probe_j * nx + probe_i]);
            }

            if ((step + 1) % 200 == 0 || step + 1 == n_steps) {
                double dv2 = 0.0, v2 = 1e-20;
                for (size_t k = 0; k < u.size(); ++k) { double d = u[k] - u_old[k]; dv2 += d * d; v2 += u[k] * u[k]; }
                for (size_t k = 0; k < v.size(); ++k) { double d = v[k] - v_old[k]; dv2 += d * d; v2 += v[k] * v[k]; }
                last_vel_change = std::sqrt(dv2 / v2);
                if (step > 900 && last_vel_change < 1.0e-5) break;
            }
        }

        double d2 = 0.0;
        for (int j = 0; j < ny; ++j)
            for (int i = 0; i < nx; ++i) {
                if (!fluid[j * nx + i]) continue;
                double div = (u[j * (nx + 1) + (i + 1)] - u[j * (nx + 1) + i]) / dx
                           + (v[(j + 1) * nx + i] - v[j * nx + i]) / dy;
                d2 += div * div;
            }
        last_div_rms = std::sqrt(d2 / std::max(n_fluid, 1));
        p = mg[0].p;
    };

    double last_lin_res = 0.0;
    auto solve_energy_implicit = [&]() {
        // Nonlinear Picard outer loop updating temperature-dependent k_s(T), k_f(T), R_K(T)
        EnergyMat A;
        A.nx = nx; A.ny = ny; A.N = nx * ny;
        A.aP.assign(A.N, 0.0); A.aW.assign(A.N, 0.0); A.aE.assign(A.N, 0.0);
        A.aS.assign(A.N, 0.0); A.aN.assign(A.N, 0.0); A.b.assign(A.N, 0.0);

        for (int nl = 0; nl < 4; ++nl) {
            std::vector<double> k_eff(A.N, 1.0);
            for (int k = 0; k < A.N; ++k) k_eff[k] = fluid[k] ? he_k(T[k]) : solid_k(T[k], l_wall[k], c);

            std::fill(A.aP.begin(), A.aP.end(), 0.0);
            std::fill(A.aW.begin(), A.aW.end(), 0.0);
            std::fill(A.aE.begin(), A.aE.end(), 0.0);
            std::fill(A.aS.begin(), A.aS.end(), 0.0);
            std::fill(A.aN.begin(), A.aN.end(), 0.0);
            std::fill(A.b.begin(), A.b.end(), 0.0);

            for (int j = 0; j < ny; ++j) {
                for (int i = 0; i < nx; ++i) {
                    int idx = j * nx + i;
                    A.b[idx] = q_vol[idx] * dx * dy;

                    auto face_cond = [&](int nidx, double dist) -> double {
                        double R = 0.5 * dist / k_eff[idx] + 0.5 * dist / k_eff[nidx];
                        if (solid[idx] != solid[nidx]) R += kapitza_rk(0.5 * (T[idx] + T[nidx]), c);
                        return 1.0 / R;
                    };

                    if (i == 0) {
                        if (fluid[idx]) {
                            double m_in = rho0 * cp_f * std::max(0.0, u[j * (nx + 1) + 0]) * dy;
                            double kW = k_eff[idx] * dy / (0.5 * dx);
                            // Incoming advection m_in * T_in enters via RHS ONLY; outgoing flux m_E * T[0] is on East aP
                            A.aP[idx] += kW;
                            A.b[idx] += (m_in + kW) * c.t_in_k;
                        }
                    } else {
                        int widx = idx - 1;
                        double G = face_cond(widx, dx) * dy;
                        double uW = u[j * (nx + 1) + i];
                        double cw_pos = (fluid[idx] && fluid[widx]) ? rho0 * cp_f * dy * std::max(uW, 0.0) : 0.0;
                        double cw_neg = (fluid[idx] && fluid[widx]) ? rho0 * cp_f * dy * std::max(-uW, 0.0) : 0.0;
                        A.aW[idx] = G + cw_pos;
                        A.aP[idx] += G + cw_neg;
                    }

                    if (i == nx - 1) {
                        if (fluid[idx]) {
                            double uE = u[j * (nx + 1) + nx];
                            if (uE >= 0.0) {
                                A.aP[idx] += rho0 * cp_f * uE * dy;
                            } else {
                                A.b[idx] += rho0 * cp_f * (-uE) * dy * c.t_in_k;
                            }
                        }
                    } else {
                        int eidx = idx + 1;
                        double G = face_cond(eidx, dx) * dy;
                        double uE = u[j * (nx + 1) + (i + 1)];
                        double ce_pos = (fluid[idx] && fluid[eidx]) ? rho0 * cp_f * dy * std::max(uE, 0.0) : 0.0;
                        double ce_neg = (fluid[idx] && fluid[eidx]) ? rho0 * cp_f * dy * std::max(-uE, 0.0) : 0.0;
                        A.aE[idx] = G + ce_neg;
                        A.aP[idx] += G + ce_pos;
                    }

                    if (j > 0) {
                        int sidx = idx - nx;
                        double G = face_cond(sidx, dy) * dx;
                        double vS = v[j * nx + i];
                        double cs_pos = (fluid[idx] && fluid[sidx]) ? rho0 * cp_f * dx * std::max(vS, 0.0) : 0.0;
                        double cs_neg = (fluid[idx] && fluid[sidx]) ? rho0 * cp_f * dx * std::max(-vS, 0.0) : 0.0;
                        A.aS[idx] = G + cs_pos;
                        A.aP[idx] += G + cs_neg;
                    }

                    if (j + 1 < ny) {
                        int nidx = idx + nx;
                        double G = face_cond(nidx, dy) * dx;
                        double vN = v[(j + 1) * nx + i];
                        double cn_pos = (fluid[idx] && fluid[nidx]) ? rho0 * cp_f * dx * std::max(vN, 0.0) : 0.0;
                        double cn_neg = (fluid[idx] && fluid[nidx]) ? rho0 * cp_f * dx * std::max(-vN, 0.0) : 0.0;
                        A.aN[idx] = G + cn_neg;
                        A.aP[idx] += G + cn_pos;
                    }
                }
            }
            last_lin_res = solve_bicgstab(A, T, 1500, 1e-11);
            for (double& val : T) val = std::clamp(val, 4.0, 800.0);
        }
    };

    for (int oc = 0; oc < c.outer_couple; ++oc) {
        int ns_steps = (oc == 0) ? c.max_steps : std::max(300, c.max_steps / 4);
        if (oc > 0) { probe_t.clear(); probe_v.clear(); }
        solve_flow(ns_steps);
        solve_energy_implicit();
    }

    double cap_debye = 0.0, cap_class = 0.0;
    const double rho_cu = 8960.0, cp_cu_dp = 385.0;
    double sum_ks = 0.0, sum_rk = 0.0, sum_dtk = 0.0, max_dtk = 0.0;
    int n_solid = 0, n_iface = 0;
    double tmax_s = -1e9, tmean_s = 0.0;

    for (int j = 0; j < ny; ++j) {
        for (int i = 0; i < nx; ++i) {
            int idx = j * nx + i;
            if (solid[idx]) {
                n_solid++;
                tmax_s = std::max(tmax_s, T[idx]);
                tmean_s += T[idx];
                sum_ks += solid_k(T[idx], l_wall[idx], c);
                cap_debye += rho_cu * cp_cu_dp * debye_cv_ratio(T[idx]) * dx * dy;
                cap_class += rho_cu * cp_cu_dp * dx * dy;
                const int di[4] = {1, -1, 0, 0}, dj[4] = {0, 0, 1, -1};
                for (int m = 0; m < 4; ++m) {
                    int ni = i + di[m], nj = j + dj[m];
                    if (ni >= 0 && ni < nx && nj >= 0 && nj < ny) {
                        int nidx = nj * nx + ni;
                        if (fluid[nidx]) {
                            double dist = (m < 2) ? dx : dy;
                            double k1 = solid_k(T[idx], l_wall[idx], c), k2 = he_k(T[nidx]);
                            double rk = kapitza_rk(0.5 * (T[idx] + T[nidx]), c);
                            double q_if = (T[idx] - T[nidx]) / (0.5 * dist / k1 + rk + 0.5 * dist / k2);
                            double dtk = std::abs(q_if * rk);
                            sum_rk += rk; sum_dtk += dtk; max_dtk = std::max(max_dtk, dtk);
                            n_iface++;
                        }
                    }
                }
            }
        }
    }

    double h_in = 0.0, h_out = 0.0, m_in = 0.0, m_out = 0.0;
    for (int j = 0; j < ny; ++j) {
        if (fluid[j * nx]) {
            double mf = rho0 * u[j * (nx + 1) + 0] * dy;
            double k_in = he_k(T[j * nx]) * dy / (0.5 * dx);
            m_in += mf;
            h_in += mf * cp_f * c.t_in_k - k_in * (T[j * nx] - c.t_in_k);
        }
        if (fluid[j * nx + (nx - 1)]) {
            double uE = u[j * (nx + 1) + nx];
            double mf = rho0 * uE * dy;
            m_out += mf;
            h_out += mf * cp_f * (uE >= 0.0 ? T[j * nx + (nx - 1)] : c.t_in_k);
        }
    }
    double q_conv = h_out - h_in;
    double ebal_err = std::abs(q_conv - q_total_w_per_m) / std::max(q_total_w_per_m, 1e-12);

    double p_in = 0.0; int p_in_cnt = 0;
    for (int j = 0; j < ny; ++j) if (fluid[j * nx]) { p_in += p[j * nx]; p_in_cnt++; }
    p_in /= std::max(p_in_cnt, 1);
    double dp_pa = p_in;

    // 2D plane channel hydraulic diameter is 2 * W_open for geom 3; reduced cleanly by porosity for porous core
    double eps_core = static_cast<double>(n_core_fluid) / std::max(n_core_total, 1);
    const double dh_eff = (c.geom_mode == 3) ? (2.0 * w_open) : (2.0 * w_open * eps_core / (1.0 + 3.0 * (1.0 - eps_core)));
    const double f_darcy = (dp_pa * dh_eff) / (0.5 * rho0 * u_in_mean * u_in_mean * c.length_m);

    double t_mean_out = h_out / (std::max(m_out, 1e-12) * cp_f);
    double t_bulk = 0.5 * (c.t_in_k + t_mean_out);
    tmean_s /= std::max(n_solid, 1);
    double dt_drive = std::max(tmean_s - t_bulk, 1e-6);
    double h_eff = q_total_w_per_m / (c.length_m * dt_drive);
    double nu_bulk = h_eff * dh_eff / he_k(t_bulk);
    double r_th = (tmax_s - c.t_in_k) / q_total_w_per_m;
    double pec = nu_bulk / std::pow(std::max(f_darcy, 1e-8), 1.0 / 3.0);

    double tau90_debye = 2.302585 * cap_debye * r_th;
    double tau90_class = 2.302585 * cap_class * r_th;

    double vel_amp = 0.0, st_peak = 0.0;
    if (probe_v.size() > 64) {
        double mean_v = std::accumulate(probe_v.begin(), probe_v.end(), 0.0) / probe_v.size();
        double max_dev = 0.0;
        for (double val : probe_v) max_dev = std::max(max_dev, std::abs(val - mean_v));
        vel_amp = max_dev / u_ref;
        if (vel_amp > 1e-4) {
            double T_win = probe_t.back() - probe_t.front();
            int N = static_cast<int>(probe_v.size());
            double best_pow = 0.0; int best_k = 0;
            for (int k = 1; k < N / 2; ++k) {
                double re = 0.0, im = 0.0;
                for (int n = 0; n < N; ++n) {
                    double ang = 2.0 * PI * k * n / N;
                    re += (probe_v[n] - mean_v) * std::cos(ang);
                    im -= (probe_v[n] - mean_v) * std::sin(ang);
                }
                double pwr = re * re + im * im;
                if (pwr > best_pow) { best_pow = pwr; best_k = k; }
            }
            if (best_k > 0 && T_win > 0.0) st_peak = (best_k / T_win) * (w_open * 0.25) / u_ref;
        }
    }

    if (!c.field_out.empty()) {
        std::ofstream fout(c.field_out);
        fout << "i,j,x_mm,y_mm,phi,solid,u_ms,v_ms,p_pa,T_k,vort_sinv,k_eff\n";
        for (int j = 0; j < ny; ++j)
            for (int i = 0; i < nx; ++i) {
                int idx = j * nx + i;
                double uc = 0.5 * (u[j * (nx + 1) + i] + u[j * (nx + 1) + (i + 1)]);
                double vc = 0.5 * (v[j * nx + i] + v[(j + 1) * nx + i]);
                double dvdx = (i + 1 < nx && i > 0)
                    ? (0.5 * (v[j * nx + (i + 1)] + v[(j + 1) * nx + (i + 1)]) - 0.5 * (v[j * nx + (i - 1)] + v[(j + 1) * nx + (i - 1)])) / (2.0 * dx) : 0.0;
                double dudy = (j + 1 < ny && j > 0)
                    ? (0.5 * (u[(j + 1) * (nx + 1) + i] + u[(j + 1) * (nx + 1) + (i + 1)]) - 0.5 * (u[(j - 1) * (nx + 1) + i] + u[(j - 1) * (nx + 1) + (i + 1)])) / (2.0 * dy) : 0.0;
                double ke = fluid[idx] ? he_k(T[idx]) : solid_k(T[idx], l_wall[idx], c);
                fout << i << "," << j << "," << (i + 0.5) * dx * 1e3 << "," << (j + 0.5) * dy * 1e3 << ","
                     << phi[idx] << "," << static_cast<int>(solid[idx]) << ","
                     << uc << "," << vc << "," << p[idx] << "," << T[idx] << ","
                     << (dvdx - dudy) << "," << ke << "\n";
            }
    }

    auto t1 = std::chrono::steady_clock::now();
    SolverMetrics m;
    m.nx = nx; m.ny = ny; m.porosity = eps_core;
    m.u_in_mean = u_in_mean; m.rho_in = rho0; m.mu_in = mu0;
    m.dp_pa = dp_pa; m.f_darcy = f_darcy; m.q_total_w_per_m = q_total_w_per_m;
    m.t_max_solid_k = tmax_s; m.t_mean_solid_k = tmean_s; m.t_mean_fluid_out_k = t_mean_out;
    m.dt_kapitza_mean_k = n_iface > 0 ? sum_dtk / n_iface : 0.0; m.dt_kapitza_max_k = max_dtk;
    m.nu_bulk = nu_bulk; m.r_th_k_m_per_w = r_th; m.pec_j_colburn = pec;
    m.div_rms = last_div_rms; m.energy_bal_err = ebal_err; m.energy_lin_res = last_lin_res;
    m.ns_vel_change = last_vel_change;
    m.strouhal_peak = st_peak; m.vel_osc_amp = vel_amp;
    m.mean_ks_eff = n_solid > 0 ? sum_ks / n_solid : 0.0;
    m.mean_rk_si = n_iface > 0 ? sum_rk / n_iface : 0.0;
    m.debye_ratio_in = debye_cv_ratio(c.t_in_k);
    m.tau90_debye_s = tau90_debye; m.tau90_classical_s = tau90_class;
    m.runtime_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    return m;
}

} // namespace

int main(int argc, char** argv) {
    SimConfig c;
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--nx") c.nx = std::stoi(v);
        else if (k == "--ny") c.ny = std::stoi(v);
        else if (k == "--geom") c.geom_mode = std::stoi(v);
        else if (k == "--cells_x") c.cells_x = std::stod(v);
        else if (k == "--cells_y") c.cells_y = std::stod(v);
        else if (k == "--wall_bias") c.wall_bias = std::stod(v);
        else if (k == "--axial_grade") c.axial_grade = std::stod(v);
        else if (k == "--tesla_blend") c.tesla_blend = std::stod(v);
        else if (k == "--chirality_deg") c.chirality_deg = std::stod(v);
        else if (k == "--re") c.re_target = std::stod(v);
        else if (k == "--t_in") c.t_in_k = std::stod(v);
        else if (k == "--q_die") c.q_flux_die = std::stod(v);
        else if (k == "--quantum") c.quantum_on = std::stoi(v);
        else if (k == "--rk0") c.rk0 = std::stod(v);
        else if (k == "--p_spec") c.p_spec = std::stod(v);
        else if (k == "--steps") c.max_steps = std::stoi(v);
        else if (k == "--outer") c.outer_couple = std::stoi(v);
        else if (k == "--field_out") c.field_out = v;
    }

    SolverMetrics m = run_simulation(c);
    std::cout << std::fixed << std::setprecision(4)
              << "{\n"
              << "  \"nx\": " << m.nx << ", \"ny\": " << m.ny << ",\n"
              << "  \"geom_mode\": " << c.geom_mode << ", \"quantum_on\": " << c.quantum_on << ",\n"
              << "  \"porosity\": " << m.porosity << ",\n"
              << "  \"re_target\": " << c.re_target << ", \"t_in_k\": " << c.t_in_k << ",\n"
              << "  \"u_in_mean_ms\": " << m.u_in_mean << ", \"rho_in_kgm3\": " << m.rho_in << ",\n"
              << "  \"dp_pa\": " << m.dp_pa << ", \"f_darcy\": " << m.f_darcy << ",\n"
              << "  \"nu_bulk\": " << m.nu_bulk << ", \"pec\": " << m.pec_j_colburn << ",\n"
              << "  \"t_max_solid_k\": " << m.t_max_solid_k << ", \"t_mean_solid_k\": " << m.t_mean_solid_k << ",\n"
              << "  \"t_mean_out_k\": " << m.t_mean_fluid_out_k << ",\n"
              << "  \"dt_kapitza_mean_k\": " << m.dt_kapitza_mean_k << ", \"dt_kapitza_max_k\": " << m.dt_kapitza_max_k << ",\n"
              << "  \"r_th_k_m_per_w\": " << m.r_th_k_m_per_w << ", \"mean_ks_eff\": " << m.mean_ks_eff << ",\n"
              << std::scientific << std::setprecision(3)
              << "  \"mean_rk_m2kw\": " << m.mean_rk_si << ",\n"
              << "  \"debye_cv_ratio_in\": " << m.debye_ratio_in << ",\n"
              << "  \"tau90_debye_s\": " << m.tau90_debye_s << ", \"tau90_classical_s\": " << m.tau90_classical_s << ",\n"
              << "  \"div_rms\": " << m.div_rms << ", \"energy_bal_err\": " << m.energy_bal_err << ",\n"
              << "  \"energy_lin_res\": " << m.energy_lin_res << ", \"ns_vel_change\": " << m.ns_vel_change << ",\n"
              << std::fixed << std::setprecision(4)
              << "  \"strouhal_peak\": " << m.strouhal_peak << ", \"vel_osc_amp\": " << m.vel_osc_amp << ",\n"
              << "  \"runtime_ms\": " << m.runtime_ms << "\n"
              << "}\n";
    return 0;
}
