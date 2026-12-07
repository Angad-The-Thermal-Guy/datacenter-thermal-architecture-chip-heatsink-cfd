"""Re-run the final cold plate (Geometry V1, 2nd plate in series) with PyFluent.

STATUS: written after the project for this portfolio, NOT EXECUTED. The original runs used the
Fluent GUI and Workbench parameter sets. Check every setting against cfd/case.yaml before use.

Requires: ansys-fluent-core (PyFluent), Fluent 2025 R2, a meshed case with these named zones:
    fluid, sink, die, tim, inlet, outlet, die-bottom (heat-flux wall)

    python cfd/pyfluent/setup_and_run.py --mesh coldplate_085M.msh.h5 --flow-lpm 2.25 --tin-c 31.48
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import yaml

CASE = yaml.safe_load((Path(__file__).resolve().parents[1] / "case.yaml").read_text())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--flow-lpm", type=float, default=CASE["operating_point"]["flow_per_plate_LPM"])
    ap.add_argument("--tin-c", type=float, default=CASE["operating_point"]["T_in_plate2_K"] - 273.15)
    ap.add_argument("--iterations", type=int, default=1500)
    ap.add_argument("--processes", type=int, default=4)
    a = ap.parse_args()

    import ansys.fluent.core as pyfluent

    d = CASE["boundary_conditions"]["inlet"]["pipe_d_m"]
    v_in = a.flow_lpm / 60000 / (math.pi * d**2 / 4)
    q = CASE["boundary_conditions"]["heat_source"]["q_W_m2"]

    s = pyfluent.launch_fluent(precision="double", processor_count=a.processes, mode="solver", dimension=3)
    s.file.read_mesh(file_name=a.mesh)
    s.mesh.check()

    st = s.setup
    st.general.solver.type = "pressure-based"
    st.general.solver.time = "steady"
    st.models.energy.enabled = True
    st.models.viscous.model = "laminar"

    m = CASE["materials"]
    st.materials.database.copy_by_name(type="fluid", name="water-liquid")
    st.materials.solid.create("copper-report")
    st.materials.solid["copper-report"] = {"density": {"value": m["copper"]["rho"]},
                                          "specific_heat": {"value": m["copper"]["cp"]},
                                          "thermal_conductivity": {"value": m["copper"]["k"]}}
    for name in ("silicon", "tim_pg150a"):
        st.materials.solid.create(name)
        st.materials.solid[name] = {"density": {"value": m[name]["rho"]}, "specific_heat": {"value": m[name]["cp"]},
                                    "thermal_conductivity": {"value": m[name]["k"]}}

    st.cell_zone_conditions.fluid["fluid"].general.material = "water-liquid"
    st.cell_zone_conditions.solid["sink"].general.material = "copper-report"
    st.cell_zone_conditions.solid["die"].general.material = "silicon"
    st.cell_zone_conditions.solid["tim"].general.material = "tim_pg150a"

    bc = st.boundary_conditions
    bc.velocity_inlet["inlet"].momentum.velocity_magnitude.value = v_in
    bc.velocity_inlet["inlet"].thermal.temperature.value = a.tin_c + 273.15
    bc.pressure_outlet["outlet"].momentum.gauge_pressure.value = 0.0
    bc.wall["die-bottom"].thermal.thermal_condition = "Heat Flux"
    bc.wall["die-bottom"].thermal.heat_flux.value = q

    meth = s.solution.methods
    meth.p_v_coupling.flow_scheme = "SIMPLE"
    meth.spatial_discretization.discretization_scheme = {"pressure": "presto!", "mom": "first-order-upwind",
                                                         "temperature": "first-order-upwind"}
    urf = CASE["under_relaxation"]
    s.solution.controls.under_relaxation = {"pressure": urf["pressure"], "density": urf["density"],
                                            "body-force": urf["body_force"], "mom": urf["momentum"],
                                            "temperature": urf["energy"]}
    res = s.solution.monitor.residual.equations
    for eq in ("continuity", "x-velocity", "y-velocity", "z-velocity"):
        res[eq].absolute_criteria = CASE["convergence"]["continuity"]
    res["energy"].absolute_criteria = CASE["convergence"]["energy"]

    s.solution.initialization.hybrid_initialize()
    s.solution.run_calculation.iterate(iter_count=a.iterations)

    tmax = s.solution.report_definitions.volume.create("tmax-die")
    s.solution.report_definitions.volume["tmax-die"] = {"report_type": "volume-max", "field": "temperature",
                                                       "cell_zones": ["die"]}
    pin = s.solution.report_definitions.surface.create("p-in")
    s.solution.report_definitions.surface["p-in"] = {"report_type": "surface-areaavg", "field": "pressure",
                                                     "surface_names": ["inlet"]}
    out = s.solution.report_definitions.compute(report_defs=["tmax-die", "p-in"])
    print(out)
    print("Reference (report Table 9, DP48, 1.35 M cells): Tmax 344.93 K, dp 27.89 Pa.")
    print("If this run used the 0.85 M mesh, expect Tmax about 1 K higher (report mesh study).")
    s.file.write(file_type="case-data", file_name=f"coldplate_{a.flow_lpm:.2f}LPM_{a.tin_c:.2f}C.cas.h5")
    s.exit()


if __name__ == "__main__":
    main()
