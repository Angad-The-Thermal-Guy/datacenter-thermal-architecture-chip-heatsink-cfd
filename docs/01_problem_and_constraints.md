# 01. The problem and the constraint I designed to

_Report sections 2.1 and 2.2._

## The problem in one paragraph

A GPU supercomputer turns almost every watt it draws into heat. In the machine we designed for, each
blade carries **8 GPUs at 350 W**, each rack holds 20 blades, each row 30 racks, and there are 8 rows:

$$
Q_{\text{machine}} = 350\ \text{W} \times 8 \times 20 \times 30 \times 8 = 13.44\ \text{MW}
$$

That is 38,400 chips, each needing its own cold plate. Whatever I decide for **one 50 mm cold plate** is
copied 38,400 times, so a 1 Pa or 1 K decision at the chip becomes a facility-scale cost. The job was to
design the single-phase liquid-cooled cold plate and the blade plumbing so that every GPU stays below
its temperature limit, at the lowest running cost.

<p align="center"><img src="../figures/diagrams/hierarchy.svg" width="900" alt="Heat flows from chip to blade to rack to row to machine"></p>

## How hard is 350 W on 25 x 25 mm?

$$
q'' = \frac{350\ \text{W}}{(0.025\ \text{m})^2} = 5.6\times10^{5}\ \text{W/m}^2 = 56\ \text{W/cm}^2
$$

For scale, a 2 kW kitchen stove ring spreads its heat over roughly 250 cm², about 8 W/cm². The GPU puts out
seven times that flux, on a part the size of a postage stamp.
Air cooling cannot carry this away with a reasonable fin volume, which is why the design is liquid-cooled.

## Turning "keep it cool" into a number

The NVIDIA Tesla V100 throttles and then shuts down above **83 C**. We took that as the absolute maximum
over a seven-year service life and set the design limit **10 K lower, at 73 C**. The margin covers
things the model does not see:

| Source of extra temperature | Why it is real |
|---|---|
| TIM voids and uneven bond line | the pad is never perfectly flat on a warped package |
| Warm-water transients | the cooling tower supply drifts with the weather |
| Flow maldistribution between blades | a rack manifold is never perfectly balanced |
| Board coupling to neighbouring chips | adjacent GPUs heat the PCB |

## The engineering decision that shapes everything else

> **73 C is a ceiling, not a target to beat.**

Once every chip is below 73 C, a cooler chip buys nothing the operator pays for, but a bigger heat sink,
more flow or colder water all cost money. So the design problem is an inequality-constrained minimisation:

$$
\min_{\text{geometry},\ \dot V,\ \text{topology}} \; P_{\text{pump}} = \frac{\Delta p\,\dot V}{\eta_{\text{pump}}\,\eta_{\text{motor}}}
\qquad \text{subject to} \qquad T_{\text{chip,max}} \le 73\ ^\circ\text{C}
$$

Why pumping power and not chiller power? The facility uses evaporative cooling towers that deliver
**29.4 C** water without a chiller in normal operation (a small chiller is backup only). With the water
temperature fixed by the weather, the one running cost left that the blade design controls is the
pressure drop times the flow.

This single framing explains several later choices that look odd if you only chase low temperatures:

- I chose the 4 mm fin pitch that runs at 71.9 C over a 2 mm pitch that runs at 56.9 C ([03](03_heat_sink_sizing.md)),
  because the cooler design needs 4.8 times the pressure drop.
- I chose a manifold that is 0.84 K warmer than the coolest one because it saves 4.35 Pa ([05](05_manifold_design.md)).
- I chose the blade flow at which the worst chip sits just below 73 C, not the flow that minimises temperature ([04](04_operating_map_and_blade_optimizer.md)).
