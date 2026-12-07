# 06. TIM, material and the final design

_Report sections 4.1.9 and 4.1.10. Data: [`data/tim_survey.csv`](../data/tim_survey.csv),
[`data/material_study.csv`](../data/material_study.csv), [`data/sweep3_final_module.csv`](../data/sweep3_final_module.csv)._

## Choosing the thermal interface pad

The pad is a 1-D resistance over the fixed 25 x 25 mm footprint,

$$
R_{\text{TIM}} = \frac{t}{k\,A}, \qquad \Delta T_{\text{TIM}} = Q\,R_{\text{TIM}}
$$

so with the area fixed the only lever is $k/t$: high conductivity, thin bond line, while still soft enough to
take up package warpage. Of 14 commercial gap pads, the **PG150A-00-30GY** (graphite-filled silicone,
15 W/mK, 0.3 mm compressed) gives

$$
R_{\text{TIM}} = \frac{0.3\times10^{-3}}{15 \times 6.25\times10^{-4}} = 0.032\ \text{K/W}
\quad\Rightarrow\quad \Delta T_{\text{TIM}} = 350 \times 0.032 = 11.2\ \text{K}
$$

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/tim-dark.png"><img src="../figures/charts/tim-light.png" alt="Temperature drop across 14 commercial pads"></picture>

Why a pad and not grease or liquid metal: there are **38,400 interfaces**. A pre-cut pad is placed by
pick-and-place, needs only pressure and alignment control, and reworks cleanly. Greases need metering and
suffer pump-out; liquid metal conducts electricity and corrodes. Research materials (liquid-infused copper
nanowire arrays, graphene/liquid-metal films) can be several times better but are not yet available at
this volume or cost.

## Copper, not aluminium

| Material | k (W/mK) | Max chip temp (CFD) |
|---|---|---|
| **Copper** | 387.6 | **76.54 C** |
| Aluminium | 202.4 | 96.11 C |

Aluminium halves the conductivity, which roughly doubles the spreading resistance of the base and lowers the fin
efficiency. My hand calc predicted a **+23 K** penalty; the CFD gave **+19.6 K**. At 350 W on 25 mm, aluminium
is not an option.

<p align="center"><img src="../figures/cfd/copper_vs_aluminium.jpg" width="560" alt="Copper vs aluminium base temperature"></p>

## The final design and its verification

Adding the manifold and the pad pushed the first-pass blade design over 73 C, so I re-ran the flow sweep on
the finished cold plate and the blade optimizer on the new map ([04](04_operating_map_and_blade_optimizer.md)).
The answer, **4 parallel x 2 series at 9 LPM**, came from an interpolated surrogate, so the two plates of
one branch were then simulated directly:

| Plate in the branch | Inlet water | Max chip temp (CFD) | Pressure drop |
|---|---|---|---|
| 1st | 29.25 C | 70.23 C | 27.9 Pa |
| **2nd (worst)** | **31.48 C** | **71.78 C** | **27.9 Pa** |

<sub>Sweep-3 table values (DP41, DP48). The figure captions in the report quote 69.74 C and 71.93 C for the same runs.</sub>

**Worst chip 71.78 C, 1.2 K under the 73 C limit**, against 72.8 C from the surrogate: the optimizer was
slightly conservative, as it should be.

<p align="center"><img src="../figures/cfd/final_plate2_contours.jpg" width="760" alt="Final design, 2nd plate in series: temperature, pressure and streamlines"></p>
<p align="center"><sub>2nd plate in series: (a) die temperature, (b) base-plate temperature, (c) pressure, (d, e) streamlines.</sub></p>

## Where the remaining temperature sits

The final resistance from blade water to chip, referenced to the 29.4 C supply:

$$
R_{\text{total}} = \frac{72.8 - 29.4}{350} = 0.124\ \text{K/W} = \underbrace{0.032}_{\text{TIM, 26 \%}} + \underbrace{0.092}_{\text{cold plate incl. water warm-up, 74 \%}}
$$

The cold plate (convection plus spreading through the base) is the larger share. The fluid-side term on
its own is tiny: $1/(\dot m c_p) = 1/(0.0374 \times 4180) = 0.0064$ K/W, so the water itself warms only 2.2 K.
Read as a conductance, the finned plate delivers $hA_{\text{eff}} \approx 1/0.092 \approx 11$ W/K.

Which one to attack next is a different question from which one is bigger:

- **The cold plate is already on the flat part of its curve.** 40 times more flow buys 1.8 times more
  conductance ([03](03_heat_sink_sizing.md)), so more flow is an expensive way to win kelvins.
- **The TIM is the cheapest kelvins left.** A next-generation interface at a tenth of the resistance would
  recover about 10 K, which could be spent on lower flow (less pumping) or warmer water (no chiller in a
  hotter climate).
- **The base is an untested lever.** My hand calc says a thicker base spreads heat better: 4.5 mm instead of
  3 mm is worth about 3 K. That is a CFD run I would do next.

## Geometry V1

| Parameter | Value |
|---|---|
| Base | copper, 50 x 50 x 3 mm |
| Fins | 11 x 1.0 mm thick, 3.0 mm gap, 22 mm tall, 50 mm long |
| Headers | isosceles, 20 mm long, 22 mm tall |
| Ports | 20 mm, top-centre inlet and outlet |
| TIM | PG150A-00-30GY, 0.3 mm, 15 W/mK |
| Blade | 4 parallel x 2 series, 9 LPM, 29.4 C supply |
| Worst chip | 71.78 C (CFD), limit 73 C |
| Pressure drop | 27.9 Pa per plate, 323.6 Pa per blade |
| Pumping | 75.4 mW per blade |
