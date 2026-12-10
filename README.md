<div align="center">

# Datacenter Thermal Architecture, from the Chip Up

### CFD-driven design of the liquid cold plate and blade plumbing for a 13.44 MW GPU supercomputer

**350 W per GPU on a 25 mm die (56 W/cm²) held at 71.8 C, with 75.4 mW of pumping per 8-GPU blade.**

[![Status](https://img.shields.io/badge/status-complete-2ea44f)](#key-numbers)
[![Ansys Fluent](https://img.shields.io/badge/Ansys%20Fluent-conjugate%20CFD-FFB71B)](docs/07_solver_setup_and_validation.md)
[![Python](https://img.shields.io/badge/Python-hand%20calcs%20%7C%20optimizer-3776AB?logo=python&logoColor=white)](analysis)
[![CadQuery](https://img.shields.io/badge/CadQuery-parametric%20CAD-6a4ce2)](cad)
[![Tests](https://img.shields.io/badge/pytest-21%20passing-2ea44f)](tests)
[![License](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-lightgrey)](LICENSE)

<img src="figures/renders/turntable.gif" width="46%" alt="Rotating view of the copper cold plate and its water domain">
<img src="figures/renders/exploded.gif" width="46%" alt="Exploded view: die, TIM pad, copper cold plate, water domain">

<sub>Geometry V1: copper skived-fin cold plate with isosceles top-centre manifold. Rebuilt in CadQuery from the design parameters. <a href="https://angad-the-thermal-guy.github.io/datacenter-thermal-architecture-chip-heatsink-cfd/site/">Open the interactive 3D viewer</a>.</sub>

</div>

---

## In 30 seconds

- **The problem.** A GPU supercomputer with 38,400 chips at 350 W each. Every decision on one 50 mm cold plate is copied 38,400 times, so the design target was **the lowest pumping power that keeps every chip at or below 73 C**, not the coldest chip.
- **What I did.** Conjugate CFD in Ansys Fluent (laminar flow, copper, silicon, TIM) across about 190 design runs: sized the cold plate one dimension at a time, picked the fins on a temperature-vs-pressure-drop rule, compared **eight inlet/outlet manifold designs**, sized the ports, then fed the CFD maps into a blade-plumbing optimizer and closed the loop when the real manifold and TIM changed the answer.
- **The result.** 4 parallel branches x 2 cold plates in series, **9 LPM of 29.4 C water per blade**, worst chip **71.78 C** in direct CFD, **323.6 Pa** and **75.4 mW** per blade. For the whole machine: 0.36 kW of blade-level pumping to move 13.44 MW of heat.
- **How I know it holds.** First-principles hand calcs predicted the CFD trends (pressure drop within 3 % at design flows), a Python port of our optimizer reproduces every term of the pressure budget to 0.1 Pa, and a ±50 % sensitivity study never changed the chosen layout.

<sub>This was a four-person team project in MIE1242 at the University of Toronto, fall 2025. This repository presents the chip- and blade-level design that I led: report sections 2.1, 2.2, 3.2, 3.3 and 4.1.</sub>

## Key numbers

| | Value | Where |
|---|---|---|
| Heat per GPU, heat flux | 350 W, 56 W/cm² | [01](docs/01_problem_and_constraints.md) |
| Design limit (vendor max 83 C) | 73 C | [01](docs/01_problem_and_constraints.md) |
| Heat leaving through the board instead of the plate | 3.2 W (0.9 %) | [02](docs/02_thermal_path_and_boundary_conditions.md) |
| Cold plate | copper, 50 x 50 mm, 11 fins of 1 mm, 3 mm gaps, 22 mm tall | [03](docs/03_heat_sink_sizing.md) |
| Manifold | isosceles headers, 20 mm top-centre ports | [05](docs/05_manifold_design.md) |
| Port resize 10 to 20 mm | cold-plate pressure drop 55.5 to 5.0 Pa (-91 %) | [05](docs/05_manifold_design.md) |
| Blade layout | 4 parallel x 2 series, 9 LPM, 29.4 C supply | [04](docs/04_operating_map_and_blade_optimizer.md) |
| Worst chip (direct CFD) | 71.78 C, 1.2 K margin | [06](docs/06_tim_material_and_final_design.md) |
| Blade pressure drop, pumping power | 323.6 Pa, 75.4 mW | [04](docs/04_operating_map_and_blade_optimizer.md) |
| Chip-to-water resistance | 0.124 K/W (plate 0.092 + TIM 0.032) | [06](docs/06_tim_material_and_final_design.md) |

## Contents

1. [The problem, and the constraint I designed to](#1-the-problem-and-the-constraint-i-designed-to)
2. [Where the heat goes, and what the model must include](#2-where-the-heat-goes-and-what-the-model-must-include)
3. [Sizing the cold plate](#3-sizing-the-cold-plate)
4. [Manifold design: getting the water to the right fins](#4-manifold-design-getting-the-water-to-the-right-fins)
5. [From one plate to one blade](#5-from-one-plate-to-one-blade)
6. [The final design](#6-the-final-design)
7. [How the design process actually ran](#7-how-the-design-process-actually-ran)
8. [Verification](#8-verification)
9. [Explore and reproduce](#9-explore-and-reproduce)
10. [How AI was used](#10-how-ai-was-used)

---

## 1. The problem, and the constraint I designed to

<p align="center"><img src="figures/diagrams/hierarchy.svg" width="100%" alt="Chip, blade, rack, row and machine heat loads"></p>

The facility rejects heat through evaporative cooling towers, which supply **29.4 C water without a chiller**.
With the water temperature set by the weather, the running cost the blade design controls is pumping power.
So I wrote the problem as:

$$
\min \; P_{\text{pump}} = \frac{\Delta p\,\dot V}{\eta_{\text{pump}}\,\eta_{\text{motor}}}
\qquad\text{subject to}\qquad T_{\text{chip,max}} \le 73\ ^\circ\text{C}
$$

> **73 C is a ceiling, not a target to beat.** Below it, a colder chip earns nothing; a bigger sink or more flow costs on every plate.

That one line explains every trade in this project. [More in 01 &rarr;](docs/01_problem_and_constraints.md)

## 2. Where the heat goes, and what the model must include

Before meshing a chip package, I asked how much of the 350 W can leave downwards through the substrate,
board and air. A 1-D network answers it in a page:

<p align="center"><img src="figures/diagrams/resistance_network.svg" width="85%" alt="Two-path resistance network from the GPU junction"></p>

<details>
<summary><b>The arithmetic</b></summary>

$R = L/(kA)$ per layer, $R = 1/(hA)$ for films. Down: C4 bumps 0.0016 + substrate 1.280 + BGA 0.0128 + PCB 0.593 + natural convection 10.0 = **11.887 K/W**. Up: TIM 0.032 + cold plate 0.092 = **0.124 K/W**.

Junction energy balance, water at 29.4 C and blade air at 35 C:

$$
T_j = \frac{350 + 29.4/0.124 + 35/11.887}{1/0.124 + 1/11.887} = 72.4\ ^\circ\text{C},\qquad
Q_{\text{down}} = \frac{72.4 - 35}{11.887} = 3.2\ \text{W}
$$
</details>

**Under 1 % of the heat goes down**, so the CFD models only the upward path: a uniform 560 kW/m² under the
die, adiabatic outer walls, fixed flow and temperature at the inlet, 0 Pa at the outlet. The TIM pad was left
out of the geometry sweeps (it shifts every candidate by the same 11.2 K) and added for the final design.
Laminar flow is the physics, not a shortcut: **Re = 230** in the fin channels at the design flow.

<p align="center"><img src="figures/diagrams/boundary_conditions.svg" width="75%" alt="Boundary conditions"></p>

[Full derivation and boundary conditions in 02 &rarr;](docs/02_thermal_path_and_boundary_conditions.md)

## 3. Sizing the cold plate

One dimension at a time, in the order that sets the envelope first: **height, width, length, then fins**.

<p align="center"><img src="figures/renders/evolution.gif" width="60%" alt="Geometry evolution from the literature baseline to Geometry V1"></p>

| Step | Change | Result (CFD) | Why |
|---|---|---|---|
| S0 to S1 | fin height 10 to **22 mm** | 57.5 to **55.03 C** | fin efficiency: past 2/m = 18 mm, extra height is at water temperature |
| S1 to S2 | width 75 to **50 mm** | +0.15 K | the base contours showed the outer bands doing nothing; 33 % less copper |
| S2 to S3 | length 100 to **50 mm** | +1.1 K | pressure drop is linear in length and halves (-48 %); temperature is flat past 50 mm |
| S3 to S4 | **1 mm fins, 3 mm gaps** | 71.9 C, 0.73 Pa | 81-run sweep; below 73 C, take the lowest pressure drop |

### The 15 K I chose not to buy

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/charts/fin_choice-dark.png"><img src="figures/charts/fin_choice-light.png" width="80%" alt="Fin options: temperature vs pressure drop"></picture>

A 2 mm pitch ran at 56.9 C, 15 K cooler than my 4 mm pitch. It also needed **4.8 times the pressure drop**.
Both pass 73 C, so the extra 15 K is worth nothing and the pressure drop is paid forever, 38,400 times over.

### The hand calc predicted the diminishing return before the CFD showed it

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/charts/flow_map-dark.png"><img src="figures/charts/flow_map-light.png" width="100%" alt="Hand calc vs CFD over a 40x range of flow"></picture>

<details>
<summary><b>The model and why the curve flattens</b></summary>

$$
\theta = T_{\max} - T_{\text{in}} = Q\left[R_{\text{die}} + R_{\text{plate}}\!\left(h_{\text{eff}}\right)\right] + \tfrac12\,\frac{Q}{\dot m c_p},
\qquad h_{\text{eff}} = \frac{h\,(A_{\text{base}} + \eta_f A_{\text{fins}})}{WL}
$$

$h$ from Stephan's correlation for developing laminar flow between plates, $\eta_f = \tanh(mL_c)/(mL_c)$,
$R_{\text{plate}}$ from the Lee et al. spreading-resistance model (checked against my own finite-difference
solution within 6 %), pressure drop from the Shah & London apparent friction factor plus entry and exit losses.

As flow rises: laminar $Nu$ grows only with the thermal entry length (8.2 to 19.6), fin efficiency falls
(0.61 to 0.43), and base spreading does not care about flow. Net conductance $\propto Q^{0.15}$:
**40 times the flow buys 1.8 times the conductance.** Pressure drop agrees with CFD within 3 % up to 1 LPM and
13 % at 10 LPM; temperature is conservative by 4 to 17 %.
</details>

[Every sweep, compared with the hand calc, in 03 &rarr;](docs/03_heat_sink_sizing.md)

## 4. Manifold design: getting the water to the right fins

Until here every run fed the fins through a perfect, uniform inlet face. Real water arrives through a round
pipe and has to choose a channel. I designed the manifold at the flow the first optimizer pass pointed to
(0.856 LPM per plate) and compared **eight layouts**: three header shapes, four port positions, one attempt with guide vanes.

<p align="center"><img src="figures/diagrams/manifold_architectures.svg" width="90%" alt="Eight manifold layouts"></p>

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/charts/manifold-dark.png"><img src="figures/charts/manifold-light.png" width="80%" alt="Temperature vs pressure drop of the eight manifolds"></picture>

**I read every design three ways, not by one number:** base-plate temperature (is the whole plate working?),
streamlines (where does the water go?) and pressure (where are the losses?).

<p align="center"><img src="figures/cfd/manifold_streamlines.jpg" width="75%" alt="CFD streamlines for the eight manifold options"></p>

| What the CFD showed | Cases | Consequence |
|---|---|---|
| Side entry: the jet's momentum carries the water to the far fins | b, c | diagonal hot spot, over 73 C |
| Face-on entry: the jet over-feeds the centre channels | d | side fins idle, 73.96 C |
| Diagonal ports: flow short-cuts along the diagonal, header swirls | e, f | about 50 Pa, the highest |
| Top-centre entry: the jet turns 90 degrees and spreads before the fins | **a**, g | coolest, hot spot centred on the chip |

**The vanes paradox.** Guide vanes in case (h) gave the **most uniform flow and the lowest pressure drop
(18.5 Pa)**, and ran **4.7 K hotter** than (a). The chip is a 25 mm square in the middle of a 50 mm plate:
perfectly uniform flow sends half the water past it. **Flow where the heat is beats uniform flow.**

**The verdict.** The rectangular header (g) was coolest (63.43 C). I chose the isosceles header (a) at
64.27 C because it is **4.35 Pa (9 %) cheaper**: its chamfers remove the corners where water recirculates.
0.84 K of headroom for 9 % less pressure drop on every plate.

### Sizing the ports: who decides where the water goes, the jet or the fins?

The chosen layout still cost 55.5 Pa with 10 mm pipes, against 1.3 Pa for the fins themselves. The ratio
that explains it:

$$
N = \frac{\Delta p_{\text{fins}}}{\tfrac12 \rho v_{\text{pipe}}^2}
\qquad N \ll 1:\ \text{the jet decides}\qquad N \gtrsim 1:\ \text{the fins decide}
$$

<p align="center"><img src="figures/diagrams/jet_vs_core.svg" width="80%" alt="Jet-dominated vs fin-dominated distribution"></p>

| Port | Jet dynamic pressure | N | Cold-plate pressure drop (CFD) | Max chip temp |
|---|---|---|---|---|
| 10 mm | 16.5 Pa | 0.08 | 55.46 Pa | 75.45 C |
| 15 mm | 3.3 Pa | 0.40 | 42.74 Pa | 75.91 C |
| **20 mm** | **1.0 Pa** | **1.27** | **5.00 Pa** | **76.54 C** |

Dynamic pressure scales as $d^{-4}$, so doubling the port diameter cuts it 16 times. The recirculation zone
disappears and the pressure drop falls **91 %** for +1.1 K.

[The full manifold story, contours and what I would carry forward in 05 &rarr;](docs/05_manifold_design.md)

## 5. From one plate to one blade

The plate's CFD map (60 runs, 0.25 to 10 LPM, 20 to 45 C) feeds an optimizer that tries four ways to plumb
the eight GPUs on a blade, rejects anything above 73 C and keeps the lowest pumping power. Pressure drop
includes quick-disconnects (vendor curves), the plates in series (CFD), fittings (K-factors) and pipe friction (Haaland).

<p align="center"><img src="figures/diagrams/blade_topologies.svg" width="90%" alt="Four plumbing topologies"></p>

The first pass on the bare plate pointed to 8 parallel at 6.85 LPM. Its real job was to set the manifold
design flow. **Adding the manifold and TIM pushed that design over 73 C**, so I re-ran the sweep on the
finished plate and the optimizer on the new map:

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/charts/blade_topologies-dark.png"><img src="figures/charts/blade_topologies-light.png" width="100%" alt="Worst-chip temperature and pumping power vs blade flow"></picture>

**4 parallel x 2 series at 9 LPM wins** (75.4 mW): two in series doubles the flow per plate for one extra
plate's pressure drop and a 2.2 K warmer second inlet.

**Why 9 LPM and not 8.5?** 8.5 LPM would save 14 % pumping, but its margin is 0 to 0.3 K depending on the
interpolation, inside the 0.68 K spread between two CFD runs at the same flow and the 0.45 K mesh
uncertainty. At 9 LPM the direct CFD run gives **71.78 C**.

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/charts/sensitivity-dark.png"><img src="figures/charts/sensitivity-light.png" width="80%" alt="Sensitivity study"></picture>

±50 % on every hydraulic assumption never changed the layout. **The biggest lever is the supply water:**
1 K colder saves 28 % pumping, 1 K warmer costs 53 %.

[Optimizer, loop closure and sensitivity in 04 &rarr;](docs/04_operating_map_and_blade_optimizer.md)

## 6. The final design

<p align="center">
<img src="figures/renders/blade_4Px2S.png" width="49%" alt="Blade render: eight cold plates, 4 parallel x 2 series">
<img src="figures/renders/cutaway.png" width="40%" alt="Section through the cold plate">
</p>

<p align="center"><img src="figures/cfd/final_plate2_contours.jpg" width="80%" alt="Final CFD: temperature, pressure and streamlines of the second plate in series"></p>

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/charts/budgets-dark.png"><img src="figures/charts/budgets-light.png" width="100%" alt="Pressure and temperature budgets"></picture>

- **TIM:** PG150A gap pad, 0.032 K/W (11.2 K), the best of 14 commercial pads, and pick-and-place friendly for 38,400 interfaces.
- **Material:** copper. Aluminium is 19.6 K hotter in CFD (hand calc: 23 K).
- **Where the resistance is:** the cold plate is 74 % of the chip-to-water resistance, the TIM 26 %. The plate
  is already on the flat part of its curve, so the cheapest kelvins left are in the TIM, then a thicker base.

[TIM, material and verification in 06 &rarr;](docs/06_tim_material_and_final_design.md) &middot;
[Solver set-up, validation (0.49 %) and mesh study in 07 &rarr;](docs/07_solver_setup_and_validation.md)

## 7. How the design process actually ran

A fully coupled optimisation of every parameter was out of reach, so the problem was split into stages
that pass information forward, with one deliberate loop back:

```mermaid
flowchart TD
  A["Targets: 350 W, 73 C, 29.4 C water"] --> B["Size the plate<br/>height, width, length"]
  B --> C["Fins: 81-run sweep<br/>1 mm fin, 3 mm gap"]
  C --> D["Operating map<br/>60 runs, 0.25-10 LPM, 20-45 C"]
  D --> E["Blade optimizer, first pass<br/>8P at 6.85 LPM"]
  E -->|"sets the design flow"| F["Manifold: 8 layouts<br/>ports 10 / 15 / 20 mm"]
  F --> G["TIM and material"]
  G --> H{"Worst chip under 73 C<br/>with manifold and TIM?"}
  H -->|"no"| I["Re-run the map on the finished plate<br/>re-run the optimizer"]
  I --> J["4P x 2S at 9 LPM"]
  J --> K["Direct CFD of both plates<br/>71.78 C"]
```

**Looking back** at the sweep tables after the project, I noticed that $T_{\max} - T_{\text{in}}$ does not depend
on the inlet temperature at all (spread 0.001 to 0.37 K). With constant properties the energy equation is linear
in $T$, so the field just shifts: **188 runs carried only 47 independent operating points.** Next time: one inlet
temperature per flow, and the saved compute on finer flow steps and temperature-dependent water properties.
[Lessons and next runs in 08 &rarr;](docs/08_lessons_and_next_steps.md) &middot; [Decision log &rarr;](docs/decision_log.md)

## 8. Verification

| Check | Result |
|---|---|
| CAD rebuild: every body of stages S0 to S6 vs closed-form volume | worst relative error 4e-15 ([`cad/verification.json`](cad/verification.json)) |
| Fin count in CAD = hand-calc model = report figure | 11 = 11 = 11 |
| Python port of the optimizer vs report | 4P x 2S, 9.0 LPM, 323.6 Pa, 75.4 mW; every pressure term within 0.1 Pa |
| Hand-calc pressure drop vs CFD (3 mm gaps) | within 3 % up to 1 LPM, 13 % at 10 LPM |
| Hand-calc temperature rise vs CFD | conservative by 4 to 17 % over 0.25 to 10 LPM |
| Spreading-resistance formula vs my finite-difference solution | within 6 % |
| GCI implementation vs Celik et al. (2008) worked example | p = 1.53, GCI = 2.2 % reproduced |
| Unit tests | 21 passing ([`tests/`](tests)) |

Full tables: [`results/RESULTS.md`](results/RESULTS.md) (generated by the code).

## 9. Explore and reproduce

```bash
pip install -r requirements.txt
python cad/build_heatsink.py        # CAD stages S0-S6, STEP + STL, volume check
python cad/build_blade.py           # blade assembly
python -m analysis.run_all          # hand calcs, optimizer port, sensitivity -> results/
python -m analysis.make_charts      # charts (light + dark)
python -m analysis.make_diagrams    # SVG diagrams
xvfb-run -a python cad/render.py    # renders and GIFs (xvfb on headless Linux)
pytest -q                           # 21 tests
```

```
data/        CFD sweep tables and study results from the project (CSV)
params/      single source of truth for the geometry and blade layout (YAML)
cad/         CadQuery rebuild, STEP/STL, renders, GLB export
analysis/    hand calcs, optimizer port, sensitivity, charts, diagrams
cfd/         Fluent case settings (case.yaml) and a PyFluent re-run script (written, not executed)
results/     generated hand-calc vs CFD tables
docs/        the full write-up, decision log, interview Q&A, case study PDF
site/        GitHub Pages 3D viewer
```

STL files in [`cad/stl`](cad/stl) open as rotatable 3D models directly on GitHub; start with
[`S6_sink.stl`](cad/stl/S6_sink.stl). One-page summary: [`docs/case_study.pdf`](docs/case_study.pdf).

## 10. How AI was used

The CFD, the sweeps, the optimizer method and every design decision come from the project. After it, I used
Claude (Anthropic) to help turn the report into this repository: extracting the tables, writing the CadQuery,
hand-calc, test and chart code, porting the MATLAB optimizer, running the sensitivity study, and drafting the
docs, all of which I reviewed and edited. Details: [09](docs/09_ai_workflow.md).

---

<sub>Independent academic study (MIE1242, University of Toronto). Product names are used only to identify parts and tools; no endorsement is implied. Code MIT, documentation and figures CC BY 4.0 (see [LICENSE](LICENSE)).</sub>
