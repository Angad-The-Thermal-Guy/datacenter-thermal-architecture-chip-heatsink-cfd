# Data

All CFD results come from our MIE1242 project runs in Ansys Fluent (Workbench parameter sets).

| File | Contents | Report |
|---|---|---|
| `sweep1_fin_geometry.csv` | 82 runs: fin thickness x gap x flow x inlet temperature | Appendix, sweep 1 |
| `sweep2_flow_inlet_temp.csv` | 60 runs: final fins, 10 flows x 6 inlet temperatures | Appendix, sweep 2 |
| `sweep3_final_module.csv` | 49 runs: final plate with manifold, 20 mm ports and TIM | Table 9 |
| `height_sweep_digitized.csv` | fin height 10-30 mm at 1 LPM (read off the plot) | Fig 9 |
| `length_sweep.csv` | length 25-150 mm at 1 LPM (plot data labels) | Fig 12 |
| `width_study.csv` | 75 vs 50 mm width (contour legend maxima) | Fig 11 |
| `manifold_architectures.csv` | eight manifold designs at 0.856 LPM | 4.1.7 |
| `pipe_diameter_study.csv` | 10, 15, 20 mm ports at 0.856 LPM | 4.1.8 |
| `tim_survey.csv` | 14 commercial gap pads | Table 8 |
| `material_study.csv` | copper vs aluminium | 4.1.9.2 |
| `mesh_study_digitized.csv` | mesh study (temperatures from data labels) | Fig 3 |

Notes:

- Flow per chip in sweeps 1 and 2 is the nominal value the inlet velocity was set from; in sweep 3 it is
  computed from the inlet velocity and the 20 mm port area.
- Two rows repeat another row's outputs, an artefact of copying the parameter tables out of Ansys
  Workbench: sweep 1 DP1 (same inputs as DP0) and sweep 3 DP26 (outputs of DP22). They are kept as exported
  and marked in the `note` column. The blade optimizer picks the same layout and flow (4P x 2S, 9 LPM) with or without them.
- `used_in_blade_optimizer` marks the 46 rows the MATLAB optimizer read (Excel range B4:E49); DP0, DP41 and
  DP48 were verification runs added afterwards.
