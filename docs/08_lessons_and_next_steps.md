# 08. What I would do differently, and what comes next

Code: [`analysis/superposition.py`](../analysis/superposition.py), [`analysis/sensitivity.py`](../analysis/sensitivity.py).

## 1. Looking back at the data: about three quarters of the runs were redundant

After the project was finished, going back over the three sweep tables, I noticed that every line of
chip temperature against inlet temperature has a slope of exactly one. At a fixed flow,
$\theta = T_{\max} - T_{\text{in}}$ is the same at every inlet temperature: the spread is 0.001 K in the
60-run sweep, 0.18 K in the 81-run sweep and 0.37 K in the final 46-run sweep.

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/superposition-dark.png"><img src="../figures/charts/superposition-light.png" alt="Max chip temperature vs inlet temperature: parallel lines of slope one"></picture>

It is not a coincidence, it follows from the model. With constant fluid properties, the velocity field does
not depend on temperature, and the energy equation

$$
\rho c_p\, \mathbf{u}\cdot\nabla T = \nabla\cdot(k\nabla T)
$$

is linear in $T$. Shift the inlet temperature by $c$ and $T(\mathbf{x}) + c$ satisfies the same equation and
the same boundary conditions (fixed heat flux, adiabatic walls). So the whole temperature field just shifts.
Pressure drop does not depend on $T_{\text{in}}$ at all.

| Sweep | Runs | Independent operating points |
|---|---|---|
| Fin geometry | 82 | 27 |
| Flow x inlet temperature | 60 | 10 |
| Final module | 46 | 10 |
| **Total** | **188** | **47** |

**What I would do next time:** run one inlet temperature per flow, and spend the saved three quarters of the
compute on what the parametric sweeps could not afford: finer flow steps around the operating point, a proper
mesh study with refinement ratios above 1.3, and temperature-dependent water properties (below). The blade
optimizer already accepts this form of surrogate (`kind="physics"` in `blade_optimizer.py`).

## 2. Temperature-dependent properties

The flip side of point 1: the superposition only holds because the properties were constant. Real water's
viscosity drops by about 40 % between 20 and 45 C, which would lower the pressure drop of a warm string and
slightly change the film coefficient. For a warm-water design that runs at 29 to 34 C this is a small
correction, but it is the first physics I would add, and it would make a handful of runs at different
inlet temperatures worth doing again.

## 3. Hand calcs first

The resistance network removed the package from the model in ten minutes. The fin-efficiency knee
predicted the height optimum. The jet-to-fin pressure ratio $N$ would have flagged the 10 mm ports as
jet-dominated before the first manifold run. In each case a one-page calculation told me where to point the
expensive tool. I now write the hand calc before I open the mesher.

## 4. Narrow-gap pressure drop

The hand calc and the CFD agree on pressure drop within 7 % for 3 mm gaps but differ by 2.6 times for 1 mm
gaps ([03](03_heat_sink_sizing.md)). I would re-mesh one 1 mm case with at least six cells across the gap
before trusting any narrow-gap number. It does not change this design.

## 5. Next CFD runs

| Run | Why | Expected |
|---|---|---|
| Base 4.5 mm instead of 3 mm | hand calc says spreading resistance is a lever | about -3 K |
| Next-generation TIM at 0.003 K/W | the cheapest kelvins left | about -10 K, then trade for lower flow |
| Second-order upwind on the final case | check the first-order schemes used for the sweeps | small shift, confirms the margin |
| Rack manifold, 20 blades | maldistribution between blades eats the 1.2 K margin | sets the rack header size |
| Transient load step, 0 to 350 W | GPUs do not run at constant power | thermal time constant of the plate |
| 1 K colder or warmer supply water | the largest lever on pumping power (-28 % / +53 %) | tells the facility team what a kelvin is worth |
