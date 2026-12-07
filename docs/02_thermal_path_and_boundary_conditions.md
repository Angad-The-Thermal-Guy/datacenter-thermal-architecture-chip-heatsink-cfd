# 02. Where the heat goes, and what the CFD model must include

_Report sections 3.2 and 3.3. Code: [`analysis/resistance_network.py`](../analysis/resistance_network.py)._

## The question before meshing anything

A full 3-D model of the package (C4 bumps, substrate, ball-grid array, PCB, air around the board) would
have multiplied the mesh for every one of the roughly 190 design runs. Before paying that, I asked a
cheaper question: **how much of the 350 W can actually leave downwards?**

## 1-D resistance network

Each layer is a conduction resistance $R = L/(kA)$; the films are $R = 1/(hA)$.

| Path | Layer | L (mm) | A (m²) | k (W/mK) or h (W/m²K) | R (K/W) |
|---|---|---|---|---|---|
| Down | C4 bumps | 0.1 | 6.25e-4 | k = 100 | 0.0016 |
| Down | Package substrate | 0.8 | 6.25e-4 | k = 1 | 1.280 |
| Down | BGA | 0.8 | 6.25e-4 | k = 100 | 0.0128 |
| Down | PCB | 1.2 | 2.025e-3 | k = 1 | 0.593 |
| Down | Natural convection | - | 0.01 | h = 10 | 10.0 |
| **Down** | **Total** | | | | **11.887** |
| Up | TIM pad PG150A | 0.3 | 6.25e-4 | k = 15 | 0.032 |
| Up | Cold plate (from the final CFD) | - | - | - | 0.092 |
| **Up** | **Total** | | | | **0.124** |

<p align="center"><img src="../figures/diagrams/resistance_network.svg" width="900" alt="Two-branch resistance network from the GPU junction"></p>

## How the 350 W actually splits

The two paths are in parallel from the junction, but they end at different temperatures (water at
29.4 C, blade air at about 35 C, ASSUMED), so the split is not just the resistance ratio. An energy
balance on the junction node:

$$
\frac{T_j - T_{\text{water}}}{R_{\text{up}}} + \frac{T_j - T_{\text{air}}}{R_{\text{down}}} = 350\ \text{W}
\quad\Rightarrow\quad
T_j = \frac{350 + T_{\text{water}}/R_{\text{up}} + T_{\text{air}}/R_{\text{down}}}{1/R_{\text{up}} + 1/R_{\text{down}}} = 72.4\ ^\circ\text{C}
$$

$$
Q_{\text{down}} = \frac{72.4 - 35}{11.887} = 3.2\ \text{W}\ (0.9\ \%), \qquad Q_{\text{up}} = 346.9\ \text{W}\ (99.1\ \%)
$$

The downward path is **96 times** more resistive. Even if the blade air were anywhere between 25 and 45 C,
the downward share stays between 0.7 % and 1.1 %.

### Modelling simplifications this justifies

1. **Drop the package, PCB and air from the CFD.** Apply the full 350 W as a uniform heat flux under the die.
   The error is under 1 % of the heat and slightly conservative (the model sees 350 W instead of 347 W).
2. **Ignore natural convection and radiation** from the cold plate's outer walls. They sit on the same
   high-resistance side.
3. **Leave the 0.3 mm TIM out of the geometry sweeps and add it at the end.** Its thickness and material
   are identical for every candidate geometry, so it shifts all designs by the same $Q\,R_{\text{TIM}} = 350 \times 0.032 = 11.2$ K
   and cannot change their ranking. Resolving a 0.3 mm layer would also have needed very thin cells across
   the whole footprint. It came back in for the final design ([06](06_tim_material_and_final_design.md)).

## Boundary conditions

<p align="center"><img src="../figures/diagrams/boundary_conditions.svg" width="820" alt="Boundary conditions of the conjugate model"></p>

| Boundary | Condition | Reason |
|---|---|---|
| Inlet (face, later the pipe) | fixed volume flow, fixed inlet temperature | flow per plate is a design variable; inlet temperature comes from the cooling-tower loop |
| Outlet | 0 Pa gauge | reference pressure of the loop; the cold-plate pressure drop is then simply the inlet pressure |
| Die footprint | uniform 560 kW/m² (350 W) | the network above: essentially all heat goes up |
| Other outer walls | adiabatic | same reason: the side and bottom paths carry under 1 % |
| Wetted walls | no slip | viscous flow |
| Solid-fluid faces | coupled | conjugate heat transfer: conduction in copper and silicon solved together with convection in the water |

### Is laminar flow the right choice?

The fin channels are 3 mm wide and 22 mm tall, hydraulic diameter

$$
D_h = \frac{4 A}{P} = \frac{4 (3 \times 22)}{2(3 + 22)} = 5.28\ \text{mm}
$$

At the final 2.25 LPM per plate, the open flow area is $(50 - 11 \times 1)\times 22 = 858\ \text{mm}^2$, so
$u = 0.044$ m/s and

$$
Re = \frac{\rho u D_h}{\mu} = \frac{998 \times 0.044 \times 0.00528}{1.0\times10^{-3}} \approx 230 \ll 2300
$$

Even at the highest flow we simulated (10 LPM), $Re \approx 1{,}020$. Laminar is not a simplification
here, it is the physics. (The pipes and quick-disconnects outside the plate are turbulent, $Re \sim 10^3$ to $10^4$,
and the blade-level model treats them with a turbulent friction factor: see [04](04_operating_map_and_blade_optimizer.md).)
