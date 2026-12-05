// Parametric 3D CAD Generator & Watertight STL Surface Triangulator
// Design: Helical Axially-Graded Gyroid + Chiral Tesla Metamaterial Cold Plate
// Ensures interconnected 3D structural ligaments AND open sinuous flow channels for 2D/3D CFD.

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

constexpr double PI = 3.14159265358979323846;

struct CadParams {
    double length_m = 0.036;       // 36 mm streamwise cold-plate core
    double width_m = 0.012;        // 12 mm spanwise width
    double height_m = 0.004;       // 4 mm channel height
    double gyroid_cells_x = 5.5;   // Streamwise unit cells in lattice zone
    double gyroid_cells_y = 2.5;   // Spanwise unit cells
    double gyroid_cells_z = 0.8;   // Helical span along channel height
    double wall_bias = 0.24;       // Base skeletal threshold (lower -> thicker struts, lower porosity)
    double axial_grade = 0.18;     // Axial bias shift toward downstream hotspot (densifies fins downstream)
    double tesla_blend = 0.35;     // Blend fraction of chiral Tesla-Diamond asymmetry
    double chirality_deg = 22.0;   // Asymmetric louver tilt angle (degrees)
    int nx = 144;
    int ny = 48;
    int nz = 20;
    std::string stl_out = "quantum-cfd/data/sample_gyroid_tesla.stl";
    std::string sdf_out = "quantum-cfd/data/sample_cad_slice.csv";
};

struct Vec3 { double x, y, z; };

inline double smoothstep(double edge0, double edge1, double x) {
    double t = std::clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0);
    return t * t * (3.0 - 2.0 * t);
}

// Implicit solid geometry function: phi > 0 => SOLID, phi < 0 => FLUID.
// Both 3D volume and z = 0.5H midplane slice contain streamlined staggered Gyroid-Tesla ligaments
// surrounded by continuous sinuous fluid passages from inlet (x=0) to outlet (x=L).
double eval_cad_phi(double x, double y, double z, const CadParams& p) {
    const double u = x / p.length_m; // [0, 1]
    const double v = y / p.width_m;  // [0, 1]
    const double w = z / p.height_m; // [0, 1]

    // Solid outer chassis walls on y=0, y=W (and optional z floor/roof in 3D, open at x=0, x=L)
    const double wall_y = 0.0625; // Matches 4/64 cells cleanly
    const double wall_z = 0.075;
    double shell_y = std::max(wall_y - v, v - (1.0 - wall_y));
    double shell_z = std::max(wall_z - w, w - (1.0 - wall_z));
    double shell = std::max(shell_y, shell_z);

    // Core region u in [0.10, 0.78] has metamaterial lattice; downstream [0.78, 1.0] acts as wake recovery plenum
    double core_mask = smoothstep(0.085, 0.125, u) * smoothstep(0.80, 0.75, u);
    if (core_mask <= 1e-6) {
        return shell > 0.0 ? shell * 4.0 : -0.45;
    }

    const double u_core = (u - 0.10) / 0.68; // [0, 1] inside core
    const double px = 2.0 * PI * p.gyroid_cells_x * u_core;
    const double py = 2.0 * PI * p.gyroid_cells_y * (v - 0.5);
    const double pz = 2.0 * PI * p.gyroid_cells_z * (w - 0.5);

    // Skeletal helical Gyroid (continuous sinusoidal columns bridged in z)
    double gyr = std::sin(px) * std::cos(py)
               + 0.38 * std::sin(py) * std::cos(pz)
               + 0.38 * std::sin(pz) * std::cos(px);

    // Chiral Tesla-Schwarz-D asymmetric shear component
    double ang = p.chirality_deg * PI / 180.0;
    double rx = std::cos(ang) * u_core + std::sin(ang) * (v - 0.5);
    double ry = -std::sin(ang) * u_core + std::cos(ang) * (v - 0.5);
    double qx = 2.0 * PI * p.gyroid_cells_x * 1.05 * rx;
    double qy = 2.0 * PI * p.gyroid_cells_y * 1.15 * ry;
    double diamond = std::sin(qx) * std::cos(qy) + 0.32 * std::cos(qx - pz) * std::sin(qy + pz);

    double tpms = (1.0 - p.tesla_blend) * gyr + p.tesla_blend * diamond;

    // Higher axial_grade lowers threshold downstream -> denser ligaments over downstream hotspot
    double local_thresh = p.wall_bias - p.axial_grade * smoothstep(0.25, 0.85, u_core);
    double lattice_phi = (tpms - local_thresh) * core_mask - (1.0 - core_mask) * 0.5;

    return std::max(shell * 4.0, lattice_phi);
}

const int TET_MAP[6][4] = {
    {0, 5, 1, 6}, {0, 1, 2, 6}, {0, 2, 3, 6},
    {0, 3, 7, 6}, {0, 7, 4, 6}, {0, 4, 5, 6}
};

struct Tri { Vec3 a, b, c; };

inline Vec3 interp_vert(const Vec3& p1, const Vec3& p2, double v1, double v2) {
    double denom = (v2 - v1);
    double t = (std::abs(denom) < 1e-12) ? 0.5 : std::clamp(-v1 / denom, 0.04, 0.96);
    return {p1.x + t * (p2.x - p1.x), p1.y + t * (p2.y - p1.y), p1.z + t * (p2.z - p1.z)};
}

inline Vec3 sub(const Vec3& a, const Vec3& b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline Vec3 cross(const Vec3& a, const Vec3& b) {
    return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
inline double dot(const Vec3& a, const Vec3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline double norm(const Vec3& a) { return std::sqrt(dot(a, a)); }

void push_oriented_tri(std::vector<Tri>& tris, const Vec3& a, const Vec3& b, const Vec3& c, const Vec3& inside_ref) {
    Vec3 n = cross(sub(b, a), sub(c, a));
    if (norm(n) < 1e-16) return;
    Vec3 cent{(a.x + b.x + c.x) / 3.0, (a.y + b.y + c.y) / 3.0, (a.z + b.z + c.z) / 3.0};
    if (dot(n, sub(cent, inside_ref)) < 0.0) tris.push_back({a, c, b});
    else tris.push_back({a, b, c});
}

void polygonize_tet(const std::array<Vec3, 4>& pos, const std::array<double, 4>& val, std::vector<Tri>& tris) {
    int in_idx[4], out_idx[4];
    int n_in = 0, n_out = 0;
    for (int i = 0; i < 4; ++i) {
        if (val[i] >= 0.0) in_idx[n_in++] = i;
        else out_idx[n_out++] = i;
    }
    if (n_in == 0 || n_in == 4) return;
    Vec3 solid_ref{0, 0, 0};
    for (int k = 0; k < n_in; ++k) {
        solid_ref.x += pos[in_idx[k]].x / n_in;
        solid_ref.y += pos[in_idx[k]].y / n_in;
        solid_ref.z += pos[in_idx[k]].z / n_in;
    }
    if (n_in == 1) {
        int a = in_idx[0];
        push_oriented_tri(tris,
            interp_vert(pos[a], pos[out_idx[0]], val[a], val[out_idx[0]]),
            interp_vert(pos[a], pos[out_idx[1]], val[a], val[out_idx[1]]),
            interp_vert(pos[a], pos[out_idx[2]], val[a], val[out_idx[2]]), solid_ref);
    } else if (n_in == 3) {
        int o = out_idx[0];
        push_oriented_tri(tris,
            interp_vert(pos[in_idx[0]], pos[o], val[in_idx[0]], val[o]),
            interp_vert(pos[in_idx[1]], pos[o], val[in_idx[1]], val[o]),
            interp_vert(pos[in_idx[2]], pos[o], val[in_idx[2]], val[o]), solid_ref);
    } else {
        int i0 = in_idx[0], i1 = in_idx[1], o0 = out_idx[0], o1 = out_idx[1];
        Vec3 v00 = interp_vert(pos[i0], pos[o0], val[i0], val[o0]);
        Vec3 v01 = interp_vert(pos[i0], pos[o1], val[i0], val[o1]);
        Vec3 v10 = interp_vert(pos[i1], pos[o0], val[i1], val[o0]);
        Vec3 v11 = interp_vert(pos[i1], pos[o1], val[i1], val[o1]);
        push_oriented_tri(tris, v00, v01, v11, solid_ref);
        push_oriented_tri(tris, v00, v11, v10, solid_ref);
    }
}

void write_binary_stl(const std::string& path, const std::vector<Tri>& tris) {
    std::ofstream out(path, std::ios::binary);
    char header[80] = {};
    std::string tag = "TPMS Gyroid-Tesla Quantum Cryo Cold Plate CAD (mm)";
    std::copy_n(tag.begin(), std::min<size_t>(tag.size(), 79), header);
    out.write(header, 80);
    uint32_t count = static_cast<uint32_t>(tris.size());
    out.write(reinterpret_cast<const char*>(&count), sizeof(count));
    for (const auto& t : tris) {
        Vec3 a{t.a.x * 1e3, t.a.y * 1e3, t.a.z * 1e3};
        Vec3 b{t.b.x * 1e3, t.b.y * 1e3, t.b.z * 1e3};
        Vec3 c{t.c.x * 1e3, t.c.y * 1e3, t.c.z * 1e3};
        Vec3 n = cross(sub(b, a), sub(c, a));
        double nl = norm(n);
        float fn[3] = {
            nl > 0 ? static_cast<float>(n.x / nl) : 0.0f,
            nl > 0 ? static_cast<float>(n.y / nl) : 0.0f,
            nl > 0 ? static_cast<float>(n.z / nl) : 0.0f
        };
        float fa[3] = {static_cast<float>(a.x), static_cast<float>(a.y), static_cast<float>(a.z)};
        float fb[3] = {static_cast<float>(b.x), static_cast<float>(b.y), static_cast<float>(b.z)};
        float fc[3] = {static_cast<float>(c.x), static_cast<float>(c.y), static_cast<float>(c.z)};
        uint16_t attr = 0;
        out.write(reinterpret_cast<const char*>(fn), 12);
        out.write(reinterpret_cast<const char*>(fa), 12);
        out.write(reinterpret_cast<const char*>(fb), 12);
        out.write(reinterpret_cast<const char*>(fc), 12);
        out.write(reinterpret_cast<const char*>(&attr), 2);
    }
}

} // namespace

int main(int argc, char** argv) {
    CadParams p;
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--cells_x") p.gyroid_cells_x = std::stod(v);
        else if (k == "--cells_y") p.gyroid_cells_y = std::stod(v);
        else if (k == "--wall_bias") p.wall_bias = std::stod(v);
        else if (k == "--axial_grade") p.axial_grade = std::stod(v);
        else if (k == "--tesla_blend") p.tesla_blend = std::stod(v);
        else if (k == "--chirality_deg") p.chirality_deg = std::stod(v);
        else if (k == "--nx") p.nx = std::stoi(v);
        else if (k == "--ny") p.ny = std::stoi(v);
        else if (k == "--nz") p.nz = std::stoi(v);
        else if (k == "--stl") p.stl_out = v;
        else if (k == "--slice") p.sdf_out = v;
    }

    const int nx = p.nx, ny = p.ny, nz = p.nz;
    const double dx = p.length_m / nx, dy = p.width_m / ny, dz = p.height_m / nz;
    std::vector<double> phi((nx + 1) * (ny + 1) * (nz + 1), 0.0);
    auto idx = [&](int i, int j, int k) { return (i * (ny + 1) + j) * (nz + 1) + k; };

    for (int i = 0; i <= nx; ++i)
        for (int j = 0; j <= ny; ++j)
            for (int k = 0; k <= nz; ++k)
                phi[idx(i, j, k)] = eval_cad_phi(i * dx, j * dy, k * dz, p);

    std::vector<Tri> tris;
    tris.reserve(150000);
    int solid_voxels = 0, total_voxels = nx * ny * nz;
    int mid_solid = 0, mid_total = nx * ny;

    for (int i = 0; i < nx; ++i) {
        for (int j = 0; j < ny; ++j) {
            if (eval_cad_phi((i + 0.5) * dx, (j + 0.5) * dy, 0.5 * p.height_m, p) >= 0.0) mid_solid++;
            for (int k = 0; k < nz; ++k) {
                Vec3 corner_p[8] = {
                    {i * dx, j * dy, k * dz}, {(i + 1) * dx, j * dy, k * dz},
                    {(i + 1) * dx, (j + 1) * dy, k * dz}, {i * dx, (j + 1) * dy, k * dz},
                    {i * dx, j * dy, (k + 1) * dz}, {(i + 1) * dx, j * dy, (k + 1) * dz},
                    {(i + 1) * dx, (j + 1) * dy, (k + 1) * dz}, {i * dx, (j + 1) * dy, (k + 1) * dz}
                };
                double corner_v[8] = {
                    phi[idx(i, j, k)], phi[idx(i + 1, j, k)], phi[idx(i + 1, j + 1, k)], phi[idx(i, j + 1, k)],
                    phi[idx(i, j, k + 1)], phi[idx(i + 1, j, k + 1)], phi[idx(i + 1, j + 1, k + 1)], phi[idx(i, j + 1, k + 1)]
                };
                double c_avg = 0.0;
                for (double cv : corner_v) c_avg += 0.125 * cv;
                if (c_avg >= 0.0) solid_voxels++;

                for (int t = 0; t < 6; ++t) {
                    std::array<Vec3, 4> tp{corner_p[TET_MAP[t][0]], corner_p[TET_MAP[t][1]], corner_p[TET_MAP[t][2]], corner_p[TET_MAP[t][3]]};
                    std::array<double, 4> tv{corner_v[TET_MAP[t][0]], corner_v[TET_MAP[t][1]], corner_v[TET_MAP[t][2]], corner_v[TET_MAP[t][3]]};
                    polygonize_tet(tp, tv, tris);
                }
            }
        }
    }

    double total_area_m2 = 0.0, min_q = 1.0, mean_q = 0.0;
    for (const auto& t : tris) {
        double a = norm(sub(t.b, t.a)), b = norm(sub(t.c, t.b)), c = norm(sub(t.a, t.c));
        double area = 0.5 * norm(cross(sub(t.b, t.a), sub(t.c, t.a)));
        total_area_m2 += area;
        double q = (a * a + b * b + c * c > 1e-24) ? (4.0 * std::sqrt(3.0) * area / (a * a + b * b + c * c)) : 0.0;
        min_q = std::min(min_q, q);
        mean_q += q;
    }
    if (!tris.empty()) mean_q /= tris.size();

    const double vol_total = p.length_m * p.width_m * p.height_m;
    const double porosity_3d = 1.0 - static_cast<double>(solid_voxels) / total_voxels;
    const double porosity_2d = 1.0 - static_cast<double>(mid_solid) / mid_total;
    const double sv_ratio = total_area_m2 / vol_total;
    const double dh_m = 4.0 * porosity_3d / std::max(sv_ratio, 1.0);

    write_binary_stl(p.stl_out, tris);

    {
        std::ofstream sout(p.sdf_out);
        sout << "i,j,x_mm,y_mm,phi\n";
        for (int j = 0; j < ny; ++j)
            for (int i = 0; i < nx; ++i)
                sout << i << "," << j << "," << (i + 0.5) * dx * 1e3 << "," << (j + 0.5) * dy * 1e3 << ","
                     << eval_cad_phi((i + 0.5) * dx, (j + 0.5) * dy, 0.5 * p.height_m, p) << "\n";
    }

    std::cout << std::fixed << std::setprecision(4)
              << "{\n"
              << "  \"stl_file\": \"" << p.stl_out << "\",\n"
              << "  \"grid\": [" << nx << ", " << ny << ", " << nz << "],\n"
              << "  \"triangle_count\": " << tris.size() << ",\n"
              << "  \"porosity_3d\": " << porosity_3d << ",\n"
              << "  \"porosity_2d_midplane\": " << porosity_2d << ",\n"
              << "  \"wetted_surface_area_mm2\": " << total_area_m2 * 1e6 << ",\n"
              << "  \"surface_area_to_volume_m_inv\": " << sv_ratio << ",\n"
              << "  \"hydraulic_diameter_mm\": " << dh_m * 1e3 << ",\n"
              << "  \"mean_triangle_quality\": " << mean_q << ",\n"
              << "  \"min_triangle_quality\": " << min_q << "\n"
              << "}\n";
    return 0;
}
