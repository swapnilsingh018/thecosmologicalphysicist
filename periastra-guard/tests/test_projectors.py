import math
import random
import unittest

from periastra_guard import (
    DykstraAdmissibleProjector,
    MACCurl2D,
    NonlinearEnthalpyProjector,
    OrthogonalConservationProjector,
    YeeCurl3D,
    discrete_div_mac_2d,
    discrete_div_yee_3d,
)
from periastra_guard.lawbench import debye_cp_he, debye_enthalpy_he


class TestProjectors(unittest.TestCase):
    def test_mac_curl_2d_exact_nonperiodic(self):
        rng = random.Random(42)
        nx, ny = 24, 16
        dx, dy = 0.0025, 0.0018
        psi = [
            [math.sin(3.1 * i / nx) * math.cos(2.7 * j / ny) + 0.4 * (j / ny) + 0.08 * rng.uniform(-1, 1) for j in range(ny + 1)]
            for i in range(nx + 1)
        ]
        u, v = MACCurl2D(dx, dy)(psi)
        div = discrete_div_mac_2d(u, v, dx, dy)
        psi_inf = max(abs(val) for row in psi for val in row)
        dimless = max(abs(val) for row in div for val in row) * dx * dy / psi_inf
        self.assertLess(dimless, 1e-15)

        net_flux = (
            sum(u[nx][j] * dy for j in range(ny))
            - sum(u[0][j] * dy for j in range(ny))
            + sum(v[i][ny] * dx for i in range(nx))
            - sum(v[i][0] * dx for i in range(nx))
        )
        self.assertLess(abs(net_flux), 1e-15)

    def test_yee_curl_3d_exact(self):
        rng = random.Random(7)
        Nx, Ny, Nz = 6, 5, 4
        dx, dy, dz = 0.11, 0.13, 0.17
        Ax = [[[rng.uniform(-1, 1) for _ in range(Nz + 1)] for _ in range(Ny + 1)] for _ in range(Nx)]
        Ay = [[[rng.uniform(-1, 1) for _ in range(Nz + 1)] for _ in range(Ny)] for _ in range(Nx + 1)]
        Az = [[[rng.uniform(-1, 1) for _ in range(Nz)] for _ in range(Ny + 1)] for _ in range(Nx + 1)]
        Bx, By, Bz = YeeCurl3D(dx, dy, dz)(Ax, Ay, Az)
        div = discrete_div_yee_3d(Bx, By, Bz, dx, dy, dz)
        max_div = max(abs(val) for pl in div for row in pl for val in row)
        self.assertLess(max_div, 1e-13)

    def test_orthogonal_projection_pythagorean_reduction(self):
        rng = random.Random(99)
        N = 100
        t_in, t_out = 300.0, 308.075
        a1 = [0.1 if i < 10 else 0.0 for i in range(N)]
        a2 = [0.1 if i >= 90 else 0.0 for i in range(N)]
        weights = [1.0 + 0.3 * (i / N) for i in range(N)]
        proj = OrthogonalConservationProjector([a1, a2], [t_in, t_out], weights=weights)

        t_true = [t_in if i < 10 else (t_out if i >= 90 else t_in + (t_out - t_in) * (i / N)) for i in range(N)]
        t_hat = [t_true[i] + 1.9 + 0.8 * rng.gauss(0, 1) for i in range(N)]
        t_star = proj(t_hat)

        self.assertLess(max(abs(r) for r in proj.residual(t_star)), 1e-12)
        err_hat = proj.weighted_norm([t_hat[i] - t_true[i] for i in range(N)]) ** 2
        err_star = proj.weighted_norm([t_star[i] - t_true[i] for i in range(N)]) ** 2
        shift = proj.weighted_norm([t_star[i] - t_hat[i] for i in range(N)]) ** 2
        self.assertLessEqual(err_star, err_hat)
        self.assertAlmostEqual(err_hat, err_star + shift, places=9)

    def test_dykstra_joint_conservation_and_positivity(self):
        N = 80
        t_in, t_out = 300.0, 308.0
        a1 = [0.1 if i < 10 else 0.0 for i in range(N)]
        a2 = [0.1 if i >= 70 else 0.0 for i in range(N)]
        aff = OrthogonalConservationProjector([a1, a2], [t_in, t_out])
        dyk = DykstraAdmissibleProjector(aff, y_min=t_in)

        t_bad = [t_in - 4.0 if i in (70, 71, 72) else t_in + 10.0 for i in range(N)]
        t_ok = dyk(t_bad)
        self.assertLess(max(abs(r) for r in aff.residual(t_ok)), 1e-11)
        self.assertGreaterEqual(min(t_ok), t_in - 1e-12)

    def test_nonlinear_debye_enthalpy_projection(self):
        out_w = [1.0 if i >= 48 else 0.0 for i in range(64)]
        proj = NonlinearEnthalpyProjector(out_w, debye_cp_he, debye_enthalpy_he, inlet_indices=list(range(8)))
        t_raw = [24.0 + 20.0 * (i / 63.0) + 3.0 for i in range(64)]
        q_w, m_dot, t_in = 450.0, 0.009, 24.0
        t_safe = proj(t_raw, q_w, m_dot, t_in)
        h_in = debye_enthalpy_he(t_in)
        h_out_exact = h_in + q_w / m_dot
        h_out_got = sum(debye_enthalpy_he(t_safe[i]) for i in range(48, 64)) / 16.0
        self.assertLess(abs(h_out_got - h_out_exact) / abs(h_out_exact - h_in), 1e-12)


if __name__ == "__main__":
    unittest.main()
