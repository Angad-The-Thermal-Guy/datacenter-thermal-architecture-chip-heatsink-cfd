# 05. Inlet/outlet manifold design: getting the water to the right fins

_Report sections 4.1.7 and 4.1.8. Code: [`analysis/manifold.py`](../analysis/manifold.py).
Data: [`data/manifold_architectures.csv`](../data/manifold_architectures.csv),
[`data/pipe_diameter_study.csv`](../data/pipe_diameter_study.csv)._

This was the part of the project where the simplified model stopped being enough, and where I learned
the most.

## 1. Why the problem appeared

Up to this point every run fed the fins through an idealised inlet face: the whole 50 x 22 mm cross-section
received perfectly uniform water. Real hardware does not work like that. Water arrives through a round
pipe, has to turn, spread across a header, and pick a channel. Two questions follow:

1. **Does the water reach the fins over the chip,** or does it take the easiest path somewhere else?
2. **How much pressure does the header itself eat,** now that the fins only cost about 1.3 Pa?

I designed the manifold at the flow the first optimizer pass pointed to, **0.856 LPM per plate**
([04](04_operating_map_and_blade_optimizer.md)), so the study was done in the right regime rather than at a guess.

## 2. Eight candidates

I varied two things independently: the **header shape** (isosceles, trapezoidal, rectangular) and the
**port layout** (top-centre, single side, face-on, diagonal corners), plus one attempt to fix a bad layout
with guide vanes. Same fins, same flow, 10 mm pipes.

<p align="center"><img src="../figures/diagrams/manifold_architectures.svg" width="820" alt="Top-view schematics of the eight manifold options"></p>

| Case | Header | Ports | Max chip temp (C) | Pressure drop (Pa) |
|---|---|---|---|---|
| **(a)** | **isosceles** | **top-centre (TCIO)** | **64.27** | **45.45** |
| (b) | trapezoidal | single side (SISO) | 76.57 | 39.50 |
| (c) | rectangular | single side (SISO) | 74.64 | 46.60 |
| (d) | isosceles | face-on (FIFO) | 73.96 | 36.84 |
| (e) | trapezoidal | diagonal (TRILO) | 66.66 | 49.79 |
| (f) | rectangular | diagonal (TRILO) | 69.43 | 50.00 |
| (g) | rectangular | top-centre (TCIO) | 63.43 | 49.80 |
| (h) | rectangular + vanes | single side (SISO) | 69.00 | 18.54 |

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/manifold-dark.png"><img src="../figures/charts/manifold-light.png" alt="Temperature vs pressure drop for the eight manifolds"></picture>

## 3. Reading each design through three lenses

A single number (max temperature) could not tell me *why* a design was good or bad, and without the why
I could not improve it. So I read every case three ways: the **base-plate temperature map** (is the
whole plate working?), the **streamlines** (where does the water actually go?) and the **pressure field**
(where are the losses?).

<p align="center"><img src="../figures/cfd/manifold_streamlines.jpg" width="760" alt="Streamlines for the eight manifold options"></p>
<p align="center"><sub>Streamlines, cases (a) to (h). Velocity scale 0 to about 0.25 m/s.</sub></p>

**Side entry, (b) and (c): the jet decides.** Water enters along the header axis at 0.18 m/s. Its
momentum carries it to the far end of the header, so the far channels get most of the flow and the
channels near the inlet starve. The base-plate map shows a hot region skewed diagonally across the chip.
Both exceed 73 C. The rectangular header adds a recirculation zone in its corner, which is why (c) also
costs more pressure than (b).

**Face-on entry, (d): too much of a good thing.** The jet points straight down the channels in front of it.
The middle fins over the chip are over-fed and the side fins barely see flow, so the plate's outer
copper does little. 73.96 C, just over the limit, despite the lowest pressure drop of the plain designs.

**Diagonal corners, (e) and (f): the water takes the short cut.** Flow hugs the diagonal between the two
ports; the fins directly over the chip get less than their share. A swirl forms in the inlet header and
costs pressure (about 50 Pa, the highest of the set).

**Top-centre entry, (a) and (g): the geometry does the distributing.** The jet comes down vertically onto
the header floor, turns 90 degrees, and has to spread before it can enter the fins. The momentum that ruined
(b) and (c) is spent on the turn instead of on picking a channel. Both are the coolest designs, and both
have the hot spot centred on the chip.

<p align="center"><img src="../figures/cfd/manifold_baseplate_temperature.jpg" width="760" alt="Base-plate temperature for the eight manifold options"></p>
<p align="center"><sub>Base-plate temperature. A good design uses the whole plate; a skewed hot spot means uneven chip cooling.</sub></p>

## 4. The vanes paradox

Case (c) was the worst-distributed rectangular design, so I tried to fix it directly: curved horizontal
guide vanes in the inlet header to split the jet into equal parts. It worked hydraulically better than
anything else: **the most uniform flow of all eight and the lowest pressure drop, 18.5 Pa** (down from 46.6 Pa).

And it ran at **69.0 C, 4.7 K hotter than (a).**

That result changed how I thought about the problem. **Uniform flow is not the goal; flow where the heat is
is the goal.** The chip is a 25 x 25 mm square in the middle of a 50 x 50 mm plate. Spreading the water
perfectly evenly across all 11 channels sends half of it through channels that sit beside the chip,
not over it. The top-centre designs slightly favour the middle channels, which is exactly where the heat
is. The vanes also meant thin curved parts inside a sealed plate, multiplied by 38,400. Rejected.

## 5. The verdict: trading 0.84 K for 4.35 Pa

The coolest design was (g), rectangular header with top-centre ports. I chose **(a), the isosceles header,
instead**:

| | (a) isosceles TCIO | (g) rectangular TCIO | (a) - (g) |
|---|---|---|---|
| Max chip temperature | 64.27 C | 63.43 C | +0.84 K |
| Pressure drop | 45.45 Pa | 49.80 Pa | -4.35 Pa (-9 %) |

Both sit far below 73 C, so by the rule in [01](01_problem_and_constraints.md) the lower pressure drop wins.
The reason (a) is cheaper is visible in the pressure contours: the square corners of the rectangular header
are dead zones where the water recirculates, and that recirculation is pure loss. The chamfered (isosceles)
walls remove those corners and guide the turning flow into the fins. 0.84 K of headroom bought 9 % less
pressure drop on every plate.

<p align="center"><img src="../figures/cfd/manifold_pressure_contours.jpg" width="760" alt="Pressure contours for the eight manifold options"></p>

## 6. Sizing the ports: who decides where the water goes?

With the architecture fixed, the 10 mm pipes were still costing 55.5 Pa, forty times the 1.3 Pa the fins
themselves need. The streamlines showed why: a strong recirculation zone in the inlet header.

The way I think about it now is a ratio. A header distributes evenly only if the resistance of the fin
array is large compared with the dynamic pressure of the jet arriving from the pipe:

$$
N = \frac{\Delta p_{\text{fins}}}{\tfrac{1}{2}\rho v_{\text{pipe}}^2}, \qquad v_{\text{pipe}} = \frac{\dot V}{\pi d^2/4}
$$

When $N \ll 1$ the jet's momentum decides where the water goes (skew, recirculation, extra loss). When
$N \gtrsim 1$ the fins decide, and every channel gets a similar share. At 0.856 LPM, with the bare fin array
at 1.30 Pa (from the flow sweep):

| Pipe | Jet velocity | Jet dynamic pressure | N | CFD pressure drop | CFD max chip temp |
|---|---|---|---|---|---|
| 10 mm | 0.182 m/s | 16.5 Pa | 0.08 | 55.46 Pa | 75.45 C |
| 15 mm | 0.081 m/s | 3.3 Pa | 0.40 | 42.74 Pa | 75.91 C |
| **20 mm** | **0.045 m/s** | **1.0 Pa** | **1.27** | **5.00 Pa** | **76.54 C** |

<p align="center"><img src="../figures/diagrams/jet_vs_core.svg" width="820" alt="Jet-dominated vs fin-dominated distribution"></p>

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/pipe_diameter-dark.png"><img src="../figures/charts/pipe_diameter-light.png" alt="Jet dynamic pressure and CFD pressure drop for 10, 15 and 20 mm pipes"></picture>

The dynamic pressure scales as $d^{-4}$: doubling the pipe diameter cuts it 16 times. The headers grew with
the pipes (10, 15, 20 mm long) so the bigger port fits. At 20 mm the recirculation zone disappears in the
CFD and the cold-plate pressure drop falls **from 55.5 to 5.0 Pa (-91 %)**.

The price is **+1.1 K** (75.45 to 76.54 C). These runs sit about 11 K above the manifold study, which matches
the 11.2 K of the TIM pad that was in the model by this stage ([06](06_tim_material_and_final_design.md)). A fast narrow jet scrubs the fins over the chip harder; a slow wide inflow does
not. Paying 1.1 K for a 91 % cut in pressure drop is the same trade as everywhere else in this project,
and the temperature was recovered later by choosing the blade flow ([04](04_operating_map_and_blade_optimizer.md)).

<p align="center"><img src="../figures/cfd/pipe_diameter_streamlines.jpg" width="430" alt="Streamlines for 20, 15 and 10 mm ports"></p>

## 7. What I would carry into the next design

- **Read the flow field, not just the maximum temperature.** Three of the eight designs failed for three
  different reasons, and only the streamlines told them apart.
- **Point the water at the heat.** For a centred chip, a mild bias towards the centre channels beats perfect uniformity.
- **Check $N$ before meshing a manifold.** A one-line calculation would have flagged the 10 mm ports as
  jet-dominated before the first run.
- **Kill corners.** Square header corners are recirculation zones; chamfers are cheap to machine.

**Final cold plate (Geometry V1):** isosceles headers 20 mm long, 20 mm top-centre ports, 50 x 50 mm copper base,
11 fins of 1 mm with 3 mm gaps, 22 mm tall.

<p align="center"><img src="../figures/renders/exploded.png" width="520" alt="Exploded view of Geometry V1"></p>
