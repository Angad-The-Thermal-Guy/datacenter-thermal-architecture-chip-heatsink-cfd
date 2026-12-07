# 04. From one cold plate to one blade: operating map and plumbing optimizer

_Report sections 4.1.5, 4.1.6 and the re-optimisation in 4.1.10. Code:
[`analysis/blade_optimizer.py`](../analysis/blade_optimizer.py) (Python port of the report's MATLAB),
[`analysis/sensitivity.py`](../analysis/sensitivity.py)._

## Catching a hidden assumption in the first sweep

The 81-run fin sweep used flows of 0.5 to 1 LPM and inlet temperatures of 25 to 35 C. That range is only
right if all eight GPUs on a blade are cooled **in parallel**. Put plates in series and two things change:
every plate in a string sees the full branch flow (much more than 1 LPM), and each plate's inlet is
warmer than the one before it by

$$
\Delta T_{\text{chip}} = \frac{Q_{\text{chip}}}{\rho \dot V_{\text{chip}} c_p}
= \frac{350}{997 \times (2.25/60000) \times 4180} = 2.24\ \text{K at 2.25 LPM}
$$

So the first sweep became what it really was, a **fin-selection** study, and a second sweep mapped the
chosen fins over the range any plumbing layout could ask for: 10 flows (0.25 to 10 LPM) x 6 inlet
temperatures (20 to 45 C) = 60 runs. The result is a performance map: for parallel layouts the operating
point sits in one column of it; for series layouts it walks across the map as the water warms.

## The optimizer

For each of four topologies and each blade flow from 2 to 16 LPM in 0.5 LPM steps:

1. **Split the flow:** $\dot V_{\text{chip}} = \dot V_{\text{blade}}/m_{\text{par}}$.
2. **Find the worst chip,** the last one in a series string:
   $T_{\text{in,last}} = T_{\text{in,blade}} + (n_{\text{ser}} - 1)\,\Delta T_{\text{chip}}$, with $T_{\text{in,blade}} = 29.4$ C from the cooling-tower loop.
3. **Look up its temperature** on the CFD surrogate $T_{\max} = f(T_{\text{in,last}}, \dot V_{\text{chip}})$. No extrapolation: points outside the CFD data are dropped.
4. **Reject** anything above 73 C.
5. **Add up the pressure drop:**

$$
\Delta p_{\text{blade}} = \underbrace{2\,\Delta p_{QD}}_{\text{vendor curves}} + \underbrace{n_{\text{ser}}\,\Delta p_{\text{plate}}}_{\text{CFD surrogate}} + \underbrace{\sum K_i \tfrac{1}{2}\rho v_i^2}_{\text{tees, bends, expansions}} + \underbrace{\sum f_i \tfrac{L_i}{D_i} \tfrac{1}{2}\rho v_i^2}_{\text{Haaland } f}
$$

6. **Pumping power:** $P = \Delta p_{\text{blade}}\,\dot V_{\text{blade}} / (\eta_{\text{pump}}\eta_{\text{motor}})$ with 0.70 x 0.92. Keep the minimum.

Headers are sized so their velocity matches the branches (header area = sum of branch areas), which
keeps the dynamic pressure similar at every take-off and the branches evenly fed. The quick-disconnects
come in size families; the optimizer switches to the next size when the flow crosses its range, which is
why the pumping curves have small steps.

<p align="center"><img src="../figures/diagrams/blade_topologies.svg" width="900" alt="Four ways to plumb eight cold plates"></p>

## First pass: 8 parallel at 6.85 LPM, and why it was not the end

On the bare-plate map (no TIM, idealised ports), the minimum was **8 parallel at 6.85 LPM**: 0.856 LPM per
plate, 72.2 C, 132.0 Pa, 23.4 mW per blade. It was not final, and it was never meant to be. Its job was to
tell the manifold study ([05](05_manifold_design.md)) **which flow to design the ports at**. Designing the
manifold at a guessed flow risked optimising the wrong regime; embedding all eight manifold options inside
the flow search would have turned 60 runs into 480.

## Closing the loop

Adding the real manifold and the TIM pad added resistance, exactly as expected, and the 8-parallel point
went over 73 C. So the 60-point sweep was repeated on the finished cold plate (manifold + TIM + 20 mm ports)
and the optimizer was run again, unchanged, on the new surrogate.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/blade_topologies-dark.png"><img src="../figures/charts/blade_topologies-light.png" alt="Worst-chip temperature and pumping power for the four topologies"></picture>

| Topology | First flow under 73 C | Pumping power there |
|---|---|---|
| 8 parallel | 12.5 LPM | 142 mW |
| **4 parallel x 2 series** | **9.0 LPM** | **75.4 mW** |
| 2 parallel x 4 series | 7.5 LPM | 117 mW |
| 8 series | 7.0 LPM | 453 mW |

**Why 4P x 2S wins.** Eight in parallel gives each plate only 1/8 of the flow, so it needs a lot of total
flow to cool the worst chip. Eight in series gives each plate all the flow, but stacks eight plates'
pressure drops. Two in series doubles the per-plate flow compared with eight parallel while adding only one
extra plate's pressure drop per path: the 2.24 K the water picks up in the first plate is a small price.

**Final blade:** 4P x 2S, **9 LPM** (2.25 LPM per plate), worst chip 72.8 C (surrogate),
**323.6 Pa, 75.4 mW per blade.**

## Why 9 LPM and not 8.5

My Python port of the optimizer reproduces the report exactly: 4P x 2S, 9.0 LPM, 323.6 Pa
(213.4 + 53.8 + 36.5 + 19.9), 75.4 mW, 72.77 C ([`results/RESULTS.md`](../results/RESULTS.md)). Two
variations sit right on the edge:

| Surrogate used | 8.5 LPM worst chip | Margin to 73 C |
|---|---|---|
| Report data, linear interpolation (as run) | 73.15 C | fails |
| Report data, physics surrogate $T_{\max} = T_{\text{in}} + \theta(Q)$ | 73.004 C | fails by 0.004 K |
| All 49 rows incl. the 3 later verification runs | 72.70 to 72.80 C | 0.2 to 0.3 K |

Is 8.5 LPM (64.6 mW, 14 % less pumping) a better answer? No. Its margin is smaller than the uncertainty
of the numbers it is computed from:

- two CFD runs at the same 2.25 LPM give $\theta$ = 40.98 K and 40.30 K, a 0.68 K spread;
- the mesh study moves the answer by 0.45 K between the adopted 1.35 M mesh and 2.4 M cells.

At 9 LPM, the direct CFD run of the worst plate (DP48) gives **71.78 C, 1.2 K under the limit.**
9 LPM is the operating point I can defend.

## Sensitivity: what would change the answer?

I varied every assumed input in the hydraulic model by plus or minus 50 % and the blade inlet temperature
by plus or minus 1 K, and re-ran the full optimizer each time.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/sensitivity-dark.png"><img src="../figures/charts/sensitivity-light.png" alt="Sensitivity of pumping power to each assumption"></picture>

- **4P x 2S won in every single case.** The topology decision is robust.
- **The quick-disconnects are 66 % of the blade pressure drop**, so their vendor curves matter more
  than anything inside the cold plate.
- **The supply water temperature is the real lever:** 1 K colder water drops the optimum to 8 LPM and
  54 mW (-28 %); 1 K warmer pushes it to 10.5 LPM and 115 mW (+53 %). For a facility-level designer, that
  is the most useful number in this project.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/budgets-dark.png"><img src="../figures/charts/budgets-light.png" alt="Pressure and temperature budgets of the final blade"></picture>

Scaled to the machine: 4,800 blades x 75.4 mW = **0.36 kW of blade-level pumping to move 13.44 MW of
heat** (rack and facility piping come on top of that).
