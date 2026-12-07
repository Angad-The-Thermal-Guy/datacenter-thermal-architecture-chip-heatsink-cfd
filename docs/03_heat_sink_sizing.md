# 03. Sizing the cold plate: height, width, length, fins

_Report sections 4.1.1 to 4.1.4. Code: [`analysis/heatsink_model.py`](../analysis/heatsink_model.py),
[`analysis/heatsink_hand_calcs.py`](../analysis/heatsink_hand_calcs.py). Data: [`data/`](../data)._

## Strategy: one variable at a time, cheapest question first

Every dimension is coupled to every other, and a full multi-variable optimisation was out of reach on a
student licence and a term's worth of compute. So I fixed the order in which to ask the questions, from
the one that sets the envelope to the one that fine-tunes it:

```mermaid
flowchart LR
  S0["S0 literature baseline<br/>100 x 75 x 10 mm<br/>1 mm fins, 1 mm gaps"] --> S1["S1 height<br/>10-30 mm sweep<br/>choose 22 mm"]
  S1 --> S2["S2 width<br/>read the base contours<br/>trim 75 to 50 mm"]
  S2 --> S3["S3 length<br/>25-150 mm sweep<br/>choose 50 mm"]
  S3 --> S4["S4 fins<br/>81-run sweep<br/>1 mm fin, 3 mm gap"]
```

<p align="center"><img src="../figures/renders/evolution_strip.png" width="100%" alt="Geometry stages S0 to S6 at the same scale"></p>
<p align="center"><sub>All stages rendered at the same scale. S5 and S6 are the manifold and port changes of <a href="05_manifold_design.md">05</a>.</sub></p>

## The hand-calc model I check the CFD against

For a bare cold plate (no TIM, idealised inlet and outlet faces), the rise of the hottest chip point
above the water inlet is a chain of resistances:

$$
\theta \equiv T_{\max} - T_{\text{in}} = Q\left[R_{\text{die}} + R_{\text{plate}}\right] + x_{\text{ref}}\,\frac{Q}{\dot m c_p}
$$

| Term | Expression | Value at 2.25 LPM |
|---|---|---|
| Die conduction | $R_{\text{die}} = t/(k_{Si} A) = 0.5\ \text{mm} / (150 \times 625\ \text{mm}^2)$ | 0.0053 K/W |
| Film coefficient | Stephan correlation for developing laminar flow between plates, $Nu_m = 7.55 + \dfrac{0.024\,X^{-1.14}}{1 + 0.0358\,Pr^{0.17} X^{-0.64}}$, $X = \dfrac{L}{D_h Re\,Pr}$ | $h \approx 1{,}200$ W/m²K |
| Fin efficiency | $\eta_f = \tanh(mL_c)/(mL_c)$, $m = \sqrt{2h/(k t)}$, $L_c = H + t/2$ | 0.53 |
| Finned-surface conductance | $G = h\,(A_{\text{base}} + \eta_f A_{\text{fins}})$ | 17.7 W/K |
| Base spreading + film | Lee et al. (1995) spreading resistance of a 25 mm source on the 50 x 50 x 3 mm copper base with $h_{\text{eff}} = G/(WL)$ | 0.118 K/W |
| Coolant warm-up | $x_{\text{ref}} = 0.5$: the hot spot sits over the chip centre, about half-way through the heat pick-up | 1.1 K |

Pressure drop is the developing-flow friction of a rectangular duct (Shah & London apparent friction
factor, $fRe = 24(1 - 1.3553\alpha + 1.9467\alpha^2 - \dots)$ with $\alpha = 3/22$) plus entrance contraction and
exit expansion losses. I tested the spreading formula against my own finite-difference solution of the same
disk problem ([`tests/test_spreading.py`](../tests/test_spreading.py)): it agrees within 6 %.

## S0 to S1: the height optimum, predicted from fin efficiency

**CFD:** at a fixed 1 LPM, temperature falls steeply from 10 to about 18 mm, bottoms out at **22 mm
(55.03 C)** and creeps back up by 0.4 K at 30 mm. Pressure drop keeps falling because the channels get bigger.

**Why there is a knee, from the hand calc.** Taller fins add area, but heat has to conduct up the fin to
reach it. The fin parameter for 1 mm copper fins in these channels is

$$
m = \sqrt{\frac{2h}{k t}} \approx 109\ \text{m}^{-1} \qquad\Rightarrow\qquad \frac{2}{m} = 18.3\ \text{mm}
$$

Beyond $mH \approx 2$, $\tanh(mH) > 0.96$: the top of a taller fin is already almost at water
temperature and adds almost nothing. The hand calc predicted the knee at **18.3 mm**; the CFD put the
optimum at **22 mm**, on the flat part of the curve. The small rise past 22 mm is a second-order effect
the 1-D model cannot see: at fixed flow, a taller channel lowers the velocity near the hot fin root.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/height-dark.png"><img src="../figures/charts/height-light.png" alt="Fin height sweep: CFD temperature and hand-calc fin efficiency"></picture>

## S1 to S2: trimming width by reading the contours

The base-temperature contours of the 75 mm wide plate show the outer bands sitting close to the
water temperature: copper that is there but not working. Cutting the width to 50 mm (keeping the same flow):

| Width | Max chip temperature (CFD) | Copper footprint |
|---|---|---|
| 75 mm | 55.06 C | 100 % |
| **50 mm** | **55.21 C** | **67 %** |

**+0.15 K for a third less copper and fin area.** The hand calc predicts +0.39 K: the same small sign and
size, because the lost area is far from the 25 mm heat source and the spreading resistance barely changes.

<p align="center"><img src="../figures/cfd/width_contours.jpg" width="520" alt="Base temperature contours for 50 and 75 mm widths"></p>

## S2 to S3: length, where pressure drop wins

| Length (mm) | 25 | **50** | 75 | 100 | 125 | 150 |
|---|---|---|---|---|---|---|
| Max chip temperature (C) | 62.85 | **56.30** | 55.38 | 55.21 | 55.17 | 55.17 |
| Pressure drop (Pa) | 2.88 | **5.33** | 7.78 | 10.24 | 12.69 | 15.14 |

Pressure drop is linear in length (fully developed laminar friction, $\Delta p \propto L$), while
temperature saturates once the plate is about twice the chip length: the water next to the fins has
already reached the fin temperature. Going from 100 to 50 mm **halves the pressure drop (-48 %) for +1.1 K**.
At 25 mm the plate is no longer than the chip and the heat cannot spread, so it jumps by 6.5 K.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/length-dark.png"><img src="../figures/charts/length-light.png" alt="Length sweep"></picture>

## S3 to S4: fin thickness and gap, 81 runs, one rule

Three fin thicknesses (0.5, 0.7, 1.0 mm) x three gaps (1, 2, 3 mm) x three flows (0.5, 0.75, 1 LPM)
x three inlet temperatures (25, 30, 35 C). The rule, from [01](01_problem_and_constraints.md):
**reject anything above 73 C, then take the lowest pressure drop.**

| Option (0.5 LPM, 25 C) | Max chip temperature | Pressure drop |
|---|---|---|
| **1 mm fin, 3 mm gap (4 mm pitch)** | **71.9 C** | **0.73 Pa** |
| 1 mm fin, 1 mm gap (2 mm pitch) | 56.9 C | 3.49 Pa (4.8x) |

The 2 mm pitch is 15 K cooler, and that 15 K is worth nothing: both designs pass, and the cooler one
costs 4.8 times the pressure drop on every one of 38,400 plates. This is the decision I would point to
first if someone asked what "designing to a constraint" means.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/fin_choice-dark.png"><img src="../figures/charts/fin_choice-light.png" alt="27 fin geometry and flow combinations: temperature vs pressure drop"></picture>

Two cross-checks on that choice:

- **Thicker fins win at a fixed gap.** Going from 0.5 to 1.0 mm raises fin efficiency (more copper
  cross-section to conduct along) for a small pressure penalty. Over the tested range the thermal gain
  outweighs the hydraulic cost.
- **Bejan's optimum spacing** for a plate stack at the operating pressure drop,
  $s_{\text{opt}} = 2.7\,L\,Be^{-1/4}$ with $Be = \Delta p L^2/(\mu\alpha)$, gives **2.3 mm**. That spacing
  maximises heat transfer. I chose 3 mm on purpose: my objective is the least pressure drop that still
  meets 73 C, and that sits on the wide side of the heat-transfer optimum.

## Hand calc against CFD, across every sweep

**Flow sweep, final fins (1 mm / 3 mm), 60 CFD runs:**

| Flow per chip (LPM) | 0.25 | 0.5 | 1 | 2 | 4 | 10 |
|---|---|---|---|---|---|---|
| Re in the fins | 26 | 51 | 102 | 204 | 408 | 1021 |
| theta CFD (K) | 55.5 | 46.9 | 41.7 | 38.6 | 36.8 | 35.7 |
| theta hand calc (K) | 59.9 | 53.5 | 49.0 | 45.1 | 41.6 | 37.1 |
| dp CFD (Pa) | 0.354 | 0.731 | 1.557 | 3.518 | 8.736 | 33.53 |
| dp hand calc (Pa) | 0.365 | 0.749 | 1.574 | 3.451 | 8.103 | 29.24 |

- **Pressure drop:** within 3 % up to 1 LPM and within 13 % at 10 LPM.
- **Temperature:** the hand calc is conservative by 4 to 17 % across a 40x range of flow, and gets the shape right.
- **Copper vs aluminium:** hand calc +23.4 K, CFD +19.6 K.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/flow_map-dark.png"><img src="../figures/charts/flow_map-light.png" alt="Hand calc vs CFD over the flow sweep"></picture>

### The diminishing return was predicted before the CFD showed it

The hand calc says three things happen as flow goes up, and the CFD confirms all three:

1. **The film coefficient grows slowly.** In laminar flow, $h$ only rises because the thermal entry
   region gets longer: $Nu$ goes from 8.2 to 19.6 across the sweep, roughly $Q^{1/3}$ at the high end.
2. **Fin efficiency falls** as $h$ rises, from 0.61 to 0.43: the fins cannot conduct heat up fast enough to use the better film.
3. **What is left is conduction.** Spreading through the 3 mm base and up the fins does not care about flow.

Together, the finned-surface conductance grows only as $Q^{0.15}$: **40 times more flow buys 1.8 times more
conductance.** The CFD curve flattens past 3 to 4 LPM exactly as predicted, while pressure drop keeps
rising faster than linearly. This is why the final design runs at 2.25 LPM per plate and not 10.

### Where the hand calc and CFD part ways

For the 3 mm gaps the hand-calc pressure drop agrees with CFD to 2 to 7 %. For the 2 mm gaps the hand
calc is 1.33 times the CFD, and for the 1 mm gaps 2.6 times. Laminar friction in a narrow slot is
textbook physics, so the likely cause is mesh resolution: a mesh sized for the final 3 mm channels has
few cells across a 1 mm gap, and too few cells across a channel under-predict wall shear. The mesh study
was run on the final geometry only. This does not change any decision (the narrow gaps were already
rejected on pressure drop, and the correction would make them worse), but it is the first thing I would
check if a narrow-gap design were ever reconsidered.
