#!/usr/bin/env python3
"""Static site generator entrypoint for swapnilsingh.co.in."""
from site_pkg.common import BUILT, REDIRECTS, build_redirects, build_search_index, build_sitemap
from site_pkg.pages_core import (
    build_404, build_about, build_contact, build_home, build_lab,
    build_os, build_privacy, build_private, build_projects, build_publications,
    build_research, build_services, build_work,
)
from site_pkg.pages_coolops import build_coolops
from site_pkg.pages_coolops_vault import build_coolops_vault
from site_pkg.pages_periastra_suite import build_periastra_suite
from site_pkg.pages_why_products import build_all_why_product_pages
from site_pkg.pages_cryo_cfd import build_quantum_cfd_ml
from site_pkg.pages_essays import build_essays
from site_pkg.pages_research_notes import build_research_notes
from site_pkg.pages_fusion_mhd import build_fusion_mhd_ml
from site_pkg.pages_gpu_datacenter import build_gpu_datacenter_physics
from site_pkg.pages_lawbench import build_lawbench
from site_pkg.pages_pnn import build_pnn
from site_pkg.pages_rlvr import build_rlvr
from site_pkg.pages_quantum_worlds import build_quantum_lab, build_quantum_worlds
from site_pkg.pages_solutions import build_solutions
from site_pkg.pages_studio import (
    build_diligence, build_studio, build_tool_bms_auditor, build_tool_buffer_tank,
    build_tool_cdu_hx_ntu, build_tool_cfd_gci,
    build_tool_coldplate_designer, build_tool_coldplate_pareto, build_tool_conformal_calibrator,
    build_tool_dlc_sizer, build_tool_ev_4c, build_tool_fem_beam, build_tool_fvm_peclet, build_tool_hbm4_bifurcation,
    build_tool_lbm_poiseuille, build_tool_mcmc_diagnostics, build_tool_natural_convection, build_tool_openfoam_generator,
    build_tool_openfoam_log, build_tool_pipe_network, build_tool_psychrometric, build_tool_pue_water_tco,
    build_tool_pump_curve_vfd, build_tool_stefan_pcm, build_tool_thermal_tim, build_workbench,
)
from site_pkg.tools.adjoint_coldplate import build_tool_adjoint_coldplate
from site_pkg.tools.cosmo_tensions import build_tool_cosmo_tensions
from site_pkg.tools.hartmann_mhd import build_tool_hartmann_mhd
from site_pkg.tools.hbm4_thermal import build_tool_hbm4_thermal
from site_pkg.tools.heat_equation_cn import build_tool_heat_equation_cn
from site_pkg.tools.hts_quench import build_tool_hts_quench
from site_pkg.tools.kepler_symplectic import build_tool_kepler_symplectic
from site_pkg.tools.kerr_raytracer import build_tool_kerr_raytracer
from site_pkg.tools.navier_stokes_cavity import build_tool_navier_stokes_cavity
from site_pkg.tools.neural_pde_ood import build_tool_neural_pde_ood
from site_pkg.tools.pbh_sigw import build_tool_pbh_sigw
from site_pkg.tools.pinn_checker import build_tool_pinn_checker
from site_pkg.tools.rlvr_auditor import build_tool_rlvr_auditor
from site_pkg.tools.schrodinger_splitstep import build_tool_schrodinger_splitstep
from site_pkg.tools.shock_tube import build_tool_shock_tube
from site_pkg.tools.two_phase_chf import build_tool_two_phase_chf
from site_pkg.tools.hmc_leapfrog import build_tool_hmc_leapfrog


def main():
    build_search_index()
    build_home()
    build_services()
    build_work()
    build_projects()
    build_research()
    build_publications()
    build_about()
    build_contact()
    build_lab()
    build_studio()
    build_workbench()
    build_tool_cfd_gci()
    build_tool_openfoam_log()
    build_tool_openfoam_generator()
    build_tool_bms_auditor()
    build_tool_coldplate_designer()
    build_tool_dlc_sizer()
    build_tool_rlvr_auditor()
    build_tool_pinn_checker()
    build_tool_conformal_calibrator()
    build_tool_hbm4_thermal()
    build_tool_hts_quench()
    build_tool_ev_4c()
    build_tool_kepler_symplectic()
    build_tool_psychrometric()
    build_tool_coldplate_pareto()
    build_tool_mcmc_diagnostics()
    build_tool_pipe_network()
    build_tool_pue_water_tco()
    build_tool_buffer_tank()
    build_tool_cdu_hx_ntu()
    build_tool_pump_curve_vfd()
    build_tool_thermal_tim()
    build_tool_heat_equation_cn()
    build_tool_fvm_peclet()
    build_tool_stefan_pcm()
    build_tool_natural_convection()
    build_tool_lbm_poiseuille()
    build_tool_schrodinger_splitstep()
    build_tool_shock_tube()
    build_tool_fem_beam()
    build_tool_adjoint_coldplate()
    build_tool_kerr_raytracer()
    build_tool_hbm4_bifurcation()
    build_tool_neural_pde_ood()
    build_tool_cosmo_tensions()
    build_tool_pbh_sigw()
    build_tool_navier_stokes_cavity()
    build_tool_two_phase_chf()
    build_tool_hmc_leapfrog()
    build_tool_hartmann_mhd()
    build_diligence()
    build_lawbench()
    build_coolops()
    build_coolops_vault()
    build_periastra_suite()
    build_all_why_product_pages()
    build_pnn()
    build_rlvr()
    build_quantum_worlds()
    build_quantum_lab()
    build_quantum_cfd_ml()
    build_fusion_mhd_ml()
    build_gpu_datacenter_physics()
    build_solutions()
    build_essays()
    build_research_notes()
    build_private()
    build_os()
    build_privacy()
    build_404()
    build_redirects()
    build_sitemap()
    print(f"Built {len(BUILT) + 1} pages, {len(REDIRECTS)} redirects, search-index.json and sitemap.xml")


if __name__ == "__main__":
    main()
