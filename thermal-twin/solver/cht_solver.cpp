// Coupled 2.5D Conjugate Heat Transfer (CHT) Solver for a Split-Flow
// Manifold Microchannel Cold Plate cooling a Multi-Die AI Accelerator + HBM Package.
//
// Physics modeled:
//   1. Anisotropic / graded copper cold-plate base conduction (2D FVM, insulated edges).
//   2. Parallel-channel hydraulic network with pressure-balanced flow redistribution
//      (Shah-London developing laminar + turbulent friction + manifold minor losses).
//   3. Developing-flow Nusselt number (Shah-London + thermal entrance + Gnielinski)
//      with temperature-dependent water properties and rectangular fin efficiency.
//   4. Conservative upwind enthalpy advection along left/right split-flow branches.
//   5. Multi-die + 4-HBM non-uniform power map with localized TIM delamination
//      and microchannel particulate fouling fault modes.
//
// Compile: g++-16 -O3 -std=c++17 -Wall -Wextra cht_solver.cpp -o cht_solver
// CLI:     ./cht_solver --nx 72 --ny 72 --power 1500 ... [--field out.json]

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {

constexpr double PI = 3.14159265358979323846;

struct Params {
    int nx = 72;                  // must be even (left/right split branches)
    int ny = 72;
    double Lx = 0.070;            // 70 mm plate width (flow direction)
    double Ly = 0.070;            // 70 mm plate height
    double t_base = 0.0012;       // 1.2 mm Cu base thickness
    double H_ch = 0.0016;         // 1.6 mm microchannel height
    double k_solid = 398.0;       // Cu thermal conductivity [W/(m*K)]
    double R_tim0 = 3.5e-6;       // baseline TIM resistance [m^2*K/W] (3.5 mm^2 K/W, PTM/solder class)
    double R_si = 2.0e-6;         // silicon die stack [m^2*K/W]

    // Design & operating parameters
    double Q_total = 1800.0;      // total package heat load [W] (900..2800)
    double V_lpm = 3.2;           // total coolant volumetric flow [L/min] (1.2..5.0)
    double T_in = 32.0;           // coolant inlet temperature [C] (20..50)
    double pitch_mm = 0.32;       // nominal microchannel pitch [mm] (0.24..0.55)
    double void_frac = 0.56;      // channel width / pitch
    double fin_grade = 0.25;      // hotspot-targeted fin pitch reduction [0..0.40]
    double hot_ratio = 2.8;       // intra-die hotspot concentration [1.2..4.2]
    double die_skew = 0.0;        // power skew between Die 1 and Die 2 [-0.35..0.35]

    // Hidden operational / fault parameters
    double tim_fault = 0.0;       // localized TIM voiding multiplier on Die 1 [0..3.0]
    double foul_fault = 0.0;      // channel Dh blockage fraction on Die 1 left branch [0..0.48]
    double split_maldist = 0.0;   // manifold split bias [-0.30..0.30]

    // Outputs
    std::string field_json = "";
    std::string batch_file = "";
    int max_outer = 450;
    double tol = 1e-8;
};

struct FluidProps {
    double rho;   // kg/m^3
    double mu;    // Pa*s
    double kf;    // W/(m*K)
    double cp;    // J/(kg*K)
    double pr;    // Prandtl
};

// Temperature-dependent pure water properties valid over 15..95 C.
FluidProps water_props(double T_c) {
    double T = std::clamp(T_c, 15.0, 95.0);
    double rho = 1000.0 * (1.0 - ((T + 288.9414) / (508929.2 * (T + 68.12963))) * (T - 3.9863) * (T - 3.9863));
    double mu = 2.414e-5 * std::pow(10.0, 247.8 / (T + 273.15 - 140.0));
    double kf = 0.569 + 0.00188 * T - 7.7e-6 * T * T;
    double cp = 4217.0 - 3.35 * T + 0.095 * T * T - 0.0009 * T * T * T + 3.2e-6 * T * T * T * T;
    double pr = mu * cp / kf;
    return {rho, mu, kf, cp, pr};
}

double shah_london_fRe(double alpha) {
    double a = std::clamp(alpha, 0.02, 1.0);
    return 96.0 * (1.0 - 1.3553 * a + 1.9467 * a * a - 1.7012 * a * a * a
                   + 0.9564 * a * a * a * a - 0.2537 * a * a * a * a * a);
}

double shah_london_Nu(double alpha) {
    double a = std::clamp(alpha, 0.02, 1.0);
    return 8.235 * (1.0 - 2.0421 * a + 3.0853 * a * a - 2.4765 * a * a * a
                    + 1.0578 * a * a * a * a - 0.1861 * a * a * a * a * a);
}

// Smooth transition blending weight in [0, 1] around Re in [2100, 3200]
double turb_blend(double Re) {
    if (Re <= 2000.0) return 0.0;
    if (Re >= 3400.0) return 1.0;
    double z = (Re - 2000.0) / 1400.0;
    return z * z * (3.0 - 2.0 * z);
}

// Apparent friction factor (developing laminar blended to Petukhov/Blasius)
double friction_factor(double Re, double alpha, double Dh, double L_ch) {
    double Re_safe = std::max(Re, 1.0);
    double x_plus = std::max(L_ch / (Dh * Re_safe), 1e-7);
    double fRe_fd = shah_london_fRe(alpha);
    double f_lam = std::sqrt(std::pow(3.44 / std::sqrt(x_plus), 2) + fRe_fd * fRe_fd) / Re_safe;

    double Re_t = std::max(Re_safe, 2300.0);
    double f_turb = std::pow(0.790 * std::log(Re_t) - 1.64, -2);
    double w = turb_blend(Re_safe);
    return (1.0 - w) * f_lam + w * f_turb;
}

// Local Nusselt number at axial distance s from manifold inlet
double local_nusselt(double Re, double Pr, double alpha, double Dh, double s) {
    double Re_safe = std::max(Re, 1.0);
    double s_safe = std::max(s, 0.25 * Dh);
    double Gz = Re_safe * Pr * Dh / s_safe;
    double Nu_fd = shah_london_Nu(alpha);
    double Nu_lam = std::cbrt(Nu_fd * Nu_fd * Nu_fd + std::pow(1.61 * std::cbrt(Gz), 3));

    double Re_t = std::max(Re_safe, 2400.0);
    double f_t = std::pow(0.790 * std::log(Re_t) - 1.64, -2);
    double Nu_gn = (f_t / 8.0) * (Re_t - 1000.0) * Pr / (1.0 + 12.7 * std::sqrt(f_t / 8.0) * (std::cbrt(Pr * Pr) - 1.0));
    double Nu_turb = Nu_gn * (1.0 + std::pow(Dh / s_safe, 2.0 / 3.0) * 0.25);

    double w = turb_blend(Re_safe);
    return (1.0 - w) * Nu_lam + w * Nu_turb;
}

struct RowGeom {
    double pitch;     // local channel pitch [m]
    double wc;        // clean channel width [m]
    double tf;        // fin thickness [m]
    double Dh;        // effective hydraulic diameter [m]
    double area_ch;   // effective flow area per channel [m^2]
    double n_ch;      // number of channels in row dy
    double alpha;     // channel aspect ratio
    double foul_w;    // spatial fouling severity in this row [0..1]
};

struct SolveResult {
    double T_j_max = 0.0;
    double T_s_max = 0.0;
    double T_s_mean = 0.0;
    double T_die1_max = 0.0;
    double T_die2_max = 0.0;
    double T_hbm_max = 0.0;
    double T_out_mean = 0.0;
    double R_th = 0.0;          // (T_j_max - T_in) / Q_total [K/W]
    double dp_kpa = 0.0;        // manifold-to-outlet pressure drop [kPa]
    double q_peak_wcm2 = 0.0;   // peak heat flux [W/cm^2]
    double energy_err = 0.0;    // |Q_in - Q_fluid| / Q_in
    double re_mean = 0.0;
    double solve_ms = 0.0;
    std::vector<double> sensors_T;  // 6 noisy-free boundary/base sensor temps
    std::vector<double> Ts;
    std::vector<double> Tf;
    std::vector<double> Tj;
    std::vector<double> qflux;      // W/m^2
    std::vector<double> row_flow_L; // kg/s per row (left branch)
    std::vector<double> row_flow_R; // kg/s per row (right branch)
};

// Smooth box indicator over [a, b]
double smooth_rect(double x, double a, double b, double eps = 0.0008) {
    return 0.5 * (std::tanh((x - a) / eps) - std::tanh((x - b) / eps));
}

void build_power_and_tim(const Params& p, std::vector<double>& qflux, std::vector<double>& r_tim) {
    const int nx = p.nx, ny = p.ny;
    const double dx = p.Lx / nx, dy = p.Ly / ny;
    qflux.assign(nx * ny, 0.0);
    r_tim.assign(nx * ny, p.R_tim0);

    double raw_sum = 0.0;
    std::vector<double> raw_q(nx * ny, 0.0);

    // Base split: 85% across two compute dies (modulated by die_skew), 15% across 4 HBM stacks.
    double w1 = 0.425 * (1.0 + p.die_skew);
    double w2 = 0.425 * (1.0 - p.die_skew);
    double wh = 0.15 / 4.0;

    // Integrate raw shape weights per zone separately so total power matches Q_total exactly
    std::vector<double> z1(nx * ny, 0.0), z2(nx * ny, 0.0), zh(nx * ny, 0.0);
    double s1 = 0.0, s2 = 0.0, sh = 0.0;

    for (int j = 0; j < ny; ++j) {
        double y = (j + 0.5) * dy;
        for (int i = 0; i < nx; ++i) {
            double x = (i + 0.5) * dx;
            int idx = j * nx + i;

            // Die 1: x in [13, 31] mm, y in [21, 49] mm
            double m1 = smooth_rect(x, 0.013, 0.031) * smooth_rect(y, 0.021, 0.049);
            // Localized compute core hotspot inside Die 1
            double g1 = 1.0 + (p.hot_ratio - 1.0) * std::exp(-((x - 0.021) * (x - 0.021) / (2.0 * 0.0038 * 0.0038)
                                                             + (y - 0.035) * (y - 0.035) / (2.0 * 0.0052 * 0.0052)));
            z1[idx] = m1 * g1;
            s1 += z1[idx] * dx * dy;

            // Die 2: x in [39, 57] mm, y in [21, 49] mm
            double m2 = smooth_rect(x, 0.039, 0.057) * smooth_rect(y, 0.021, 0.049);
            double g2 = 1.0 + (p.hot_ratio - 1.0) * std::exp(-((x - 0.049) * (x - 0.049) / (2.0 * 0.0038 * 0.0038)
                                                             + (y - 0.035) * (y - 0.035) / (2.0 * 0.0052 * 0.0052)));
            z2[idx] = m2 * g2;
            s2 += z2[idx] * dx * dy;

            // 4 HBM3e stacks
            double mh = (smooth_rect(x, 0.014, 0.025) + smooth_rect(x, 0.045, 0.056))
                      * (smooth_rect(y, 0.007, 0.018) + smooth_rect(y, 0.052, 0.063));
            zh[idx] = mh;
            sh += zh[idx] * dx * dy;

            // Localized TIM voiding/delamination fault on Die 1
            double d2 = (x - 0.021) * (x - 0.021) + (y - 0.035) * (y - 0.035);
            r_tim[idx] = p.R_tim0 * (1.0 + p.tim_fault * std::exp(-d2 / (2.0 * 0.0065 * 0.0065)));
        }
    }

    for (int idx = 0; idx < nx * ny; ++idx) {
        double q1 = (s1 > 0.0) ? (w1 * p.Q_total / s1) * z1[idx] : 0.0;
        double q2 = (s2 > 0.0) ? (w2 * p.Q_total / s2) * z2[idx] : 0.0;
        double qh = (sh > 0.0) ? (4.0 * wh * p.Q_total / sh) * zh[idx] : 0.0;
        qflux[idx] = q1 + q2 + qh;
        raw_sum += qflux[idx] * dx * dy;
    }
    (void)raw_sum;
}

// Compute channel pressure drop for a single row given row mass flow m_row [kg/s]
double row_pressure_drop(double m_row, const RowGeom& g, const FluidProps& fp, double L_ch) {
    if (m_row <= 1e-12) return 0.0;
    double m_ch = m_row / g.n_ch;
    double u = m_ch / (fp.rho * g.area_ch);
    double Re = fp.rho * u * g.Dh / fp.mu;
    double f = friction_factor(Re, g.alpha, g.Dh, L_ch);
    double K_minor = 2.2;
    return (f * (L_ch / g.Dh) + K_minor) * 0.5 * fp.rho * u * u;
}

// Invert row_pressure_drop for m_row given target dp [Pa] via damped secant + bisection
double solve_row_flow(double dp_target, const RowGeom& g, const FluidProps& fp, double L_ch) {
    if (dp_target <= 0.0) return 0.0;
    // Analytic Poiseuille initial guess
    double fRe = shah_london_fRe(g.alpha);
    double m_guess = g.n_ch * dp_target * 2.0 * fp.rho * g.area_ch * g.Dh * g.Dh / (fRe * fp.mu * L_ch);
    double lo = 0.0, hi = std::max(1e-6, m_guess * 2.5);
    while (row_pressure_drop(hi, g, fp, L_ch) < dp_target) { lo = hi; hi *= 2.0; }
    for (int it = 0; it < 22; ++it) {
        double mid = 0.5 * (lo + hi);
        if (row_pressure_drop(mid, g, fp, L_ch) < dp_target) lo = mid;
        else hi = mid;
        if (hi - lo <= 1e-10 * hi) break;
    }
    return 0.5 * (lo + hi);
}

// Balance parallel channels across a branch to hit total branch mass flow m_branch
double balance_branch_flows(double m_branch, const std::vector<RowGeom>& geoms,
                            const FluidProps& fp, double L_ch, std::vector<double>& m_rows) {
    int ny = static_cast<int>(geoms.size());
    m_rows.assign(ny, m_branch / ny);
    double dp_est = row_pressure_drop(m_branch / ny, geoms[ny / 2], fp, L_ch);
    double dp_lo = std::max(1.0, dp_est * 0.2), dp_hi = std::max(100.0, dp_est * 4.0);
    auto total_flow = [&](double dp) {
        double s = 0.0;
        for (int j = 0; j < ny; ++j) s += solve_row_flow(dp, geoms[j], fp, L_ch);
        return s;
    };
    while (total_flow(dp_lo) > m_branch) { dp_hi = dp_lo; dp_lo *= 0.25; }
    while (total_flow(dp_hi) < m_branch) { dp_lo = dp_hi; dp_hi *= 2.5; }
    for (int it = 0; it < 24; ++it) {
        double mid = 0.5 * (dp_lo + dp_hi);
        if (total_flow(mid) < m_branch) dp_lo = mid;
        else dp_hi = mid;
        if (dp_hi - dp_lo <= 1e-7 * dp_hi) break;
    }
    double dp_sol = 0.5 * (dp_lo + dp_hi);
    for (int j = 0; j < ny; ++j) m_rows[j] = solve_row_flow(dp_sol, geoms[j], fp, L_ch);
    return dp_sol;
}

SolveResult solve_cht(const Params& p) {
    auto t0 = std::chrono::steady_clock::now();
    const int nx = p.nx, ny = p.ny;
    const int nx_half = nx / 2;
    const double dx = p.Lx / nx, dy = p.Ly / ny;
    const double L_ch = 0.5 * p.Lx;
    const double dA = dx * dy;

    SolveResult res;
    std::vector<double> r_tim;
    build_power_and_tim(p, res.qflux, r_tim);

    // Build microchannel geometry per y-row for Left and Right branches
    std::vector<RowGeom> geom_L(ny), geom_R(ny);
    double p0 = p.pitch_mm * 1e-3;
    for (int j = 0; j < ny; ++j) {
        double y = (j + 0.5) * dy;
        double die_band = smooth_rect(y, 0.019, 0.051, 0.0025);
        double pitch = p0 * (1.0 - p.fin_grade * die_band);
        double wc = p.void_frac * pitch;
        double tf = (1.0 - p.void_frac) * pitch;
        double Dh_clean = 2.0 * wc * p.H_ch / (wc + p.H_ch);
        double alpha = std::min(wc, p.H_ch) / std::max(wc, p.H_ch);
        double n_ch = dy / pitch;

        // Right branch (clean unless symmetric; fouling fault targets left branch over Die 1)
        geom_R[j] = {pitch, wc, tf, Dh_clean, wc * p.H_ch, n_ch, alpha, 0.0};

        // Left branch: particulate fouling narrows hydraulic diameter over Die 1 y-band
        double foul_band = smooth_rect(y, 0.022, 0.048, 0.003);
        double beta = std::clamp(p.foul_fault * foul_band, 0.0, 0.52);
        double wc_eff = wc * (1.0 - beta);
        double H_eff = p.H_ch * (1.0 - 0.5 * beta);
        double Dh_eff = 2.0 * wc_eff * H_eff / (wc_eff + H_eff);
        double alpha_eff = std::min(wc_eff, H_eff) / std::max(wc_eff, H_eff);
        geom_L[j] = {pitch, wc, tf, Dh_eff, wc_eff * H_eff, n_ch, alpha_eff, beta};
    }

    // Initial fluid properties at estimated bulk mean temperature
    double fp_T = p.T_in + 4.0;
    FluidProps fp = water_props(fp_T);
    double m_total = (p.V_lpm / 60000.0) * fp.rho;

    // Split flow between left and right branches:
    // Endogenous hydraulic balancing + optional manifold maldistribution bias
    double m_L_frac = 0.5 * (1.0 - p.split_maldist);
    // Find split flow fraction when balanced at common manifold dp (if split_maldist == 0, still accounts for fouling!)
    double dp_L = 0.0, dp_R = 0.0;
    if (std::abs(p.split_maldist) < 1e-6) {
        // Equal header pressure drop between Left and Right branches
        double lo = 0.25, hi = 0.75;
        for (int it = 0; it < 20; ++it) {
            double mid = 0.5 * (lo + hi);
            std::vector<double> tmpL, tmpR;
            double dL = balance_branch_flows(mid * m_total, geom_L, fp, L_ch, tmpL);
            double dR = balance_branch_flows((1.0 - mid) * m_total, geom_R, fp, L_ch, tmpR);
            if (std::abs(dL - dR) <= 1e-5 * (dL + dR)) { lo = hi = mid; break; }
            if (dL < dR) lo = mid;
            else hi = mid;
        }
        m_L_frac = 0.5 * (lo + hi);
    }
    dp_L = balance_branch_flows(m_L_frac * m_total, geom_L, fp, L_ch, res.row_flow_L);
    dp_R = balance_branch_flows((1.0 - m_L_frac) * m_total, geom_R, fp, L_ch, res.row_flow_R);
    // Add central inlet plenum & quick-disconnect manifold port loss (~ 0.65 * v_port^2)
    double A_port = PI * 0.0045 * 0.0045; // 9 mm ID manifold port
    double u_port = (p.V_lpm / 60000.0) / A_port;
    double dp_manifold = 2.4 * 0.5 * fp.rho * u_port * u_port;
    res.dp_kpa = (std::max(dp_L, dp_R) + dp_manifold) * 1e-3;

    // Compute local effective heat transfer coefficient h_eff(x, y) [W/(m^2 K)]
    // Solid conduction conductance Gx, Gy for copper base
    double Gx = p.k_solid * p.t_base * dy / dx;
    double Gy = p.k_solid * p.t_base * dx / dy;

    std::vector<double> heff(nx * ny, 0.0);
    double re_accum = 0.0;
    auto update_physics_coeffs = [&](const FluidProps& cur_fp) {
        re_accum = 0.0;
        for (int j = 0; j < ny; ++j) {
            // Left branch: cells i = nx_half - 1 down to 0
            {
                const auto& g = geom_L[j];
                double m_ch = res.row_flow_L[j] / g.n_ch;
                double u = m_ch / (cur_fp.rho * g.area_ch);
                double Re = cur_fp.rho * u * g.Dh / cur_fp.mu;
                re_accum += Re;
                for (int i = 0; i < nx_half; ++i) {
                    double s = (nx_half - 1 - i + 0.5) * dx;
                    double Nu = local_nusselt(Re, cur_fp.pr, g.alpha, g.Dh, s);
                    double h_conv = Nu * cur_fp.kf / g.Dh;
                    double m_fin = std::sqrt(2.0 * h_conv / (p.k_solid * g.tf));
                    double eta_f = std::tanh(m_fin * p.H_ch) / std::max(m_fin * p.H_ch, 1e-9);
                    double h_base = h_conv * (g.wc * (1.0 - 0.65 * g.foul_w) + 2.0 * eta_f * p.H_ch) / g.pitch;
                    heff[j * nx + i] = h_base;
                }
            }
            // Right branch: cells i = nx_half up to nx - 1
            {
                const auto& g = geom_R[j];
                double m_ch = res.row_flow_R[j] / g.n_ch;
                double u = m_ch / (cur_fp.rho * g.area_ch);
                double Re = cur_fp.rho * u * g.Dh / cur_fp.mu;
                re_accum += Re;
                for (int i = nx_half; i < nx; ++i) {
                    double s = (i - nx_half + 0.5) * dx;
                    double Nu = local_nusselt(Re, cur_fp.pr, g.alpha, g.Dh, s);
                    double h_conv = Nu * cur_fp.kf / g.Dh;
                    double m_fin = std::sqrt(2.0 * h_conv / (p.k_solid * g.tf));
                    double eta_f = std::tanh(m_fin * p.H_ch) / std::max(m_fin * p.H_ch, 1e-9);
                    double h_base = h_conv * (g.wc + 2.0 * eta_f * p.H_ch) / g.pitch;
                    heff[j * nx + i] = h_base;
                }
            }
        }
        res.re_mean = re_accum / (2.0 * ny);
    };

    update_physics_coeffs(fp);

    res.Ts.assign(nx * ny, p.T_in + 5.0);
    res.Tf.assign(nx * ny, p.T_in);

    // Coupled Picard + Red-Black SOR iteration
    double omega = 1.82;
    for (int outer = 0; outer < p.max_outer; ++outer) {
        // Refresh fluid properties once after initial convergence
        if (outer == 6) {
            double T_f_avg = 0.0;
            for (double v : res.Tf) T_f_avg += v;
            T_f_avg /= (nx * ny);
            fp = water_props(T_f_avg);
            m_total = (p.V_lpm / 60000.0) * fp.rho;
            dp_L = balance_branch_flows(m_L_frac * m_total, geom_L, fp, L_ch, res.row_flow_L);
            dp_R = balance_branch_flows((1.0 - m_L_frac) * m_total, geom_R, fp, L_ch, res.row_flow_R);
            double A_port = PI * 0.0045 * 0.0045;
            double u_port = (p.V_lpm / 60000.0) / A_port;
            double dp_manifold = 2.4 * 0.5 * fp.rho * u_port * u_port;
            res.dp_kpa = (std::max(dp_L, dp_R) + dp_manifold) * 1e-3;
            update_physics_coeffs(fp);
        }

        // Exact upwind fluid advection sweeps along both branches
        for (int j = 0; j < ny; ++j) {
            double mcp_L = res.row_flow_L[j] * fp.cp;
            double T_up = p.T_in;
            for (int i = nx_half - 1; i >= 0; --i) {
                int idx = j * nx + i;
                double UA = heff[idx] * dA;
                double Tf_new = (mcp_L * T_up + UA * res.Ts[idx]) / (mcp_L + UA);
                res.Tf[idx] = Tf_new;
                T_up = Tf_new;
            }

            double mcp_R = res.row_flow_R[j] * fp.cp;
            T_up = p.T_in;
            for (int i = nx_half; i < nx; ++i) {
                int idx = j * nx + i;
                double UA = heff[idx] * dA;
                double Tf_new = (mcp_R * T_up + UA * res.Ts[idx]) / (mcp_R + UA);
                res.Tf[idx] = Tf_new;
                T_up = Tf_new;
            }
        }

        // Solid conduction Red-Black SOR sweeps
        double max_upd = 0.0;
        for (int inner = 0; inner < 30; ++inner) {
            max_upd = 0.0;
            for (int color = 0; color < 2; ++color) {
                for (int j = 0; j < ny; ++j) {
                    for (int i = (j + color) & 1; i < nx; i += 2) {
                        int idx = j * nx + i;
                        double diag = heff[idx] * dA;
                        double rhs = heff[idx] * dA * res.Tf[idx] + res.qflux[idx] * dA;

                        if (i > 0) { diag += Gx; rhs += Gx * res.Ts[idx - 1]; }
                        if (i + 1 < nx) { diag += Gx; rhs += Gx * res.Ts[idx + 1]; }
                        if (j > 0) { diag += Gy; rhs += Gy * res.Ts[idx - nx]; }
                        if (j + 1 < ny) { diag += Gy; rhs += Gy * res.Ts[idx + nx]; }

                        double target = rhs / diag;
                        double next = (1.0 - omega) * res.Ts[idx] + omega * target;
                        max_upd = std::max(max_upd, std::abs(next - res.Ts[idx]));
                        res.Ts[idx] = next;
                    }
                }
            }
            if (max_upd < 1e-9) break;
        }

        // Check global energy conservation residual
        double Q_fluid = 0.0;
        for (int j = 0; j < ny; ++j) {
            Q_fluid += res.row_flow_L[j] * fp.cp * (res.Tf[j * nx + 0] - p.T_in);
            Q_fluid += res.row_flow_R[j] * fp.cp * (res.Tf[j * nx + (nx - 1)] - p.T_in);
        }
        res.energy_err = std::abs(p.Q_total - Q_fluid) / std::max(p.Q_total, 1e-9);
        if (outer > 10 && max_upd < p.tol && res.energy_err < 1e-8) break;
    }

    // Post-process junction temperatures, metrics, and 6 sparse embedded sensors
    res.Tj.resize(nx * ny);
    res.T_j_max = -1e9;
    res.T_s_max = -1e9;
    res.T_die1_max = -1e9;
    res.T_die2_max = -1e9;
    res.T_hbm_max = -1e9;
    res.q_peak_wcm2 = 0.0;
    double ts_sum = 0.0;

    for (int j = 0; j < ny; ++j) {
        double y = (j + 0.5) * dy;
        for (int i = 0; i < nx; ++i) {
            double x = (i + 0.5) * dx;
            int idx = j * nx + i;
            double tj = res.Ts[idx] + res.qflux[idx] * (r_tim[idx] + p.R_si);
            res.Tj[idx] = tj;
            res.T_j_max = std::max(res.T_j_max, tj);
            res.T_s_max = std::max(res.T_s_max, res.Ts[idx]);
            res.q_peak_wcm2 = std::max(res.q_peak_wcm2, res.qflux[idx] * 1e-4);
            ts_sum += res.Ts[idx];

            if (x >= 0.013 && x <= 0.031 && y >= 0.021 && y <= 0.049)
                res.T_die1_max = std::max(res.T_die1_max, tj);
            else if (x >= 0.039 && x <= 0.057 && y >= 0.021 && y <= 0.049)
                res.T_die2_max = std::max(res.T_die2_max, tj);
            else if ((y < 0.019 || y > 0.051) && res.qflux[idx] > 1e4)
                res.T_hbm_max = std::max(res.T_hbm_max, tj);
        }
    }
    res.T_s_mean = ts_sum / (nx * ny);
    res.T_out_mean = p.T_in + p.Q_total / (m_total * fp.cp);
    res.R_th = (res.T_j_max - p.T_in) / p.Q_total;

    // 4 embedded cold-plate base thermistors (Ts) + 2 offset on-die thermal diodes (Tj)
    auto sample_field = [&](const std::vector<double>& fld, double xm, double ym) {
        int i = std::clamp(static_cast<int>(xm / dx), 0, nx - 1);
        int j = std::clamp(static_cast<int>(ym / dy), 0, ny - 1);
        return fld[j * nx + i];
    };
    res.sensors_T = {
        sample_field(res.Ts, 0.021, 0.035), // S1: cold-plate base under Die 1
        sample_field(res.Ts, 0.049, 0.035), // S2: cold-plate base under Die 2
        sample_field(res.Ts, 0.011, 0.035), // S3: left outlet edge near Die 1
        sample_field(res.Ts, 0.059, 0.035), // S4: right outlet edge near Die 2
        sample_field(res.Tj, 0.025, 0.032), // S5: offset on-die diode on Die 1
        sample_field(res.Tj, 0.045, 0.032)  // S6: offset on-die diode on Die 2
    };

    auto t1 = std::chrono::steady_clock::now();
    res.solve_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    return res;
}

void write_field_json(const std::string& path, const Params& p, const SolveResult& r) {
    std::ofstream out(path);
    out << std::fixed << std::setprecision(5);
    out << "{\n"
        << "  \"nx\": " << p.nx << ", \"ny\": " << p.ny << ",\n"
        << "  \"Lx_mm\": " << p.Lx * 1e3 << ", \"Ly_mm\": " << p.Ly * 1e3 << ",\n"
        << "  \"T_j_max\": " << r.T_j_max << ", \"T_s_max\": " << r.T_s_max << ",\n"
        << "  \"T_die1_max\": " << r.T_die1_max << ", \"T_die2_max\": " << r.T_die2_max << ",\n"
        << "  \"T_hbm_max\": " << r.T_hbm_max << ", \"T_out_mean\": " << r.T_out_mean << ",\n"
        << "  \"R_th\": " << r.R_th << ", \"dp_kpa\": " << r.dp_kpa << ",\n"
        << "  \"q_peak_wcm2\": " << r.q_peak_wcm2 << ", \"energy_err\": " << std::scientific << r.energy_err << std::fixed << ",\n"
        << "  \"re_mean\": " << r.re_mean << ", \"solve_ms\": " << r.solve_ms << ",\n";

    auto dump_vec = [&](const char* name, const std::vector<double>& v, double scale = 1.0) {
        out << "  \"" << name << "\": [";
        for (size_t k = 0; k < v.size(); ++k) {
            if (k) out << ",";
            out << v[k] * scale;
        }
        out << "]";
    };
    dump_vec("sensors_T", r.sensors_T); out << ",\n";
    dump_vec("Ts", r.Ts); out << ",\n";
    dump_vec("Tf", r.Tf); out << ",\n";
    dump_vec("Tj", r.Tj); out << ",\n";
    dump_vec("qflux_wcm2", r.qflux, 1e-4); out << "\n";
    out << "}\n";
}

} // namespace

static void print_result_json(std::ostream& os, const Params& p, const SolveResult& r, bool include_field_24) {
    os << std::fixed << std::setprecision(5)
       << "{"
       << "\"T_j_max\":" << r.T_j_max
       << ",\"T_s_max\":" << r.T_s_max
       << ",\"T_s_mean\":" << r.T_s_mean
       << ",\"T_die1_max\":" << r.T_die1_max
       << ",\"T_die2_max\":" << r.T_die2_max
       << ",\"T_hbm_max\":" << r.T_hbm_max
       << ",\"T_out_mean\":" << r.T_out_mean
       << ",\"R_th\":" << r.R_th
       << ",\"dp_kpa\":" << r.dp_kpa
       << ",\"q_peak_wcm2\":" << r.q_peak_wcm2
       << ",\"re_mean\":" << r.re_mean
       << ",\"energy_err\":" << std::scientific << r.energy_err << std::fixed
       << ",\"solve_ms\":" << r.solve_ms
       << ",\"sensors\":[" << r.sensors_T[0] << "," << r.sensors_T[1] << ","
       << r.sensors_T[2] << "," << r.sensors_T[3] << "," << r.sensors_T[4] << "," << r.sensors_T[5] << "]";
    if (include_field_24) {
        // Block-averaged 24x24 junction temperature & base temperature fields for surrogate training
        const int M = 24;
        int bx = p.nx / M, by = p.ny / M;
        os << ",\"Tj24\":[";
        for (int mj = 0; mj < M; ++mj) {
            for (int mi = 0; mi < M; ++mi) {
                double s = 0.0;
                for (int dj = 0; dj < by; ++dj)
                    for (int di = 0; di < bx; ++di)
                        s += r.Tj[(mj * by + dj) * p.nx + (mi * bx + di)];
                if (mj || mi) os << ",";
                os << std::setprecision(3) << (s / (bx * by));
            }
        }
        os << "],\"Ts24\":[";
        for (int mj = 0; mj < M; ++mj) {
            for (int mi = 0; mi < M; ++mi) {
                double s = 0.0;
                for (int dj = 0; dj < by; ++dj)
                    for (int di = 0; di < bx; ++di)
                        s += r.Ts[(mj * by + dj) * p.nx + (mi * bx + di)];
                if (mj || mi) os << ",";
                os << std::setprecision(3) << (s / (bx * by));
            }
        }
        os << "]" << std::setprecision(5);
    }
    os << "}\n";
}

int main(int argc, char** argv) {
    Params p;
    bool batch = false;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--batch") { batch = true; continue; }
        if (i + 1 >= argc) break;
        if (arg == "--nx") p.nx = std::atoi(argv[++i]);
        else if (arg == "--ny") p.ny = std::atoi(argv[++i]);
        else if (arg == "--power") p.Q_total = std::atof(argv[++i]);
        else if (arg == "--flow") p.V_lpm = std::atof(argv[++i]);
        else if (arg == "--tin") p.T_in = std::atof(argv[++i]);
        else if (arg == "--pitch") p.pitch_mm = std::atof(argv[++i]);
        else if (arg == "--grade") p.fin_grade = std::atof(argv[++i]);
        else if (arg == "--hot") p.hot_ratio = std::atof(argv[++i]);
        else if (arg == "--skew") p.die_skew = std::atof(argv[++i]);
        else if (arg == "--tim") p.tim_fault = std::atof(argv[++i]);
        else if (arg == "--foul") p.foul_fault = std::atof(argv[++i]);
        else if (arg == "--split") p.split_maldist = std::atof(argv[++i]);
        else if (arg == "--field") p.field_json = argv[++i];
    }
    if (p.nx % 2 != 0) p.nx += 1;

    if (batch) {
        std::string line;
        while (std::getline(std::cin, line)) {
            if (line.empty()) continue;
            std::istringstream iss(line);
            if (!(iss >> p.Q_total >> p.V_lpm >> p.T_in >> p.pitch_mm >> p.fin_grade
                      >> p.hot_ratio >> p.die_skew >> p.tim_fault >> p.foul_fault >> p.split_maldist)) {
                continue;
            }
            SolveResult r = solve_cht(p);
            print_result_json(std::cout, p, r, (p.nx % 24 == 0 && p.ny % 24 == 0));
        }
        return 0;
    }

    SolveResult r = solve_cht(p);
    print_result_json(std::cout, p, r, false);

    if (!p.field_json.empty()) write_field_json(p.field_json, p, r);
    return 0;
}
