# 07. Solver setup, validation and mesh

_Report sections 3.1 and 3.4. This is the shared team method that all the results rest on; it is included
here so the CFD can be judged. Full settings: [`cfd/case.yaml`](../cfd/case.yaml)._

## Governing equations (steady, incompressible, constant properties)

Fluid:

$$
\frac{\partial (\rho u_i)}{\partial x_i} = 0, \qquad
\frac{\partial (\rho u_i u_j)}{\partial x_i} = -\frac{\partial p}{\partial x_j} + \frac{\partial}{\partial x_i}\left[\mu\left(\frac{\partial u_j}{\partial x_i} + \frac{\partial u_i}{\partial x_j}\right)\right]
$$

$$
\frac{\partial (\rho u_i c_p T)}{\partial x_i} = \frac{\partial}{\partial x_i}\left(k_f \frac{\partial T}{\partial x_i}\right) + \mu\,\Phi
$$

Solids (copper, silicon, TIM): $\dfrac{\partial}{\partial x_i}\left(k_s \dfrac{\partial T}{\partial x_i}\right) = 0$,
coupled to the fluid at every wetted face.

## Settings

| Item | Setting | Why |
|---|---|---|
| Solver | pressure-based, steady | incompressible liquid, steady duty |
| Flow model | laminar | $Re \le 1{,}020$ in the fins at the highest flow tested; 230 at the design point |
| Coupling | SIMPLE | robust for steady conjugate problems |
| Pressure | PRESTO! | handles the strong pressure gradients at the header turns |
| Momentum, energy | first-order upwind | stable across 190 automated design points |
| Under-relaxation | p 0.2, rho 1, body force 1, momentum 0.6, energy 1 | |
| Convergence | continuity and momentum 1e-3, energy 1e-6 | energy is what the design limit is about |
| Mesh | 1.35 M cells, tetrahedral fluid, layered solids | from the mesh study below |

## Validation against published data

The method was first used to reproduce the liquid-cooled heat sink of Tariq et al. at 8e-6, 1e-5 and
2e-5 m³/s. Maximum base temperatures matched within **0.49 %**. Tariq et al. used a turbulence model; our
cold plate runs laminar, so the benchmark validates the geometry handling, boundary conditions and
conjugate set-up rather than the flow regime.

## Mesh study (final geometry)

<picture><source media="(prefers-color-scheme: dark)" srcset="../figures/charts/mesh-dark.png"><img src="../figures/charts/mesh-light.png" alt="Mesh study"></picture>

| Step | Change in max chip temperature |
|---|---|
| 0.85 M to 1.35 M | -0.99 K (-1.29 %) |
| 1.35 M to 1.85 M | -0.21 K (-0.28 %) |
| 1.85 M to 2.40 M | -0.24 K (-0.32 %) |

The 1.35 M mesh was adopted: within 0.45 K of the finest mesh at a fraction of the cost, which mattered with
about 190 runs to do. I also tried the Grid Convergence Index (Celik et al., 2008; my implementation reproduces
their worked example in [`tests/`](../tests/test_models_vs_cfd.py)). It does not apply to these three finest meshes:
the refinement ratios are 1.09 and 1.11, below the 1.3 Celik recommends, and the differences do not shrink
with refinement. So the honest statement is "about 0.5 K of mesh uncertainty", and that number is the
reason I treat any margin under 0.5 K as no margin ([04](04_operating_map_and_blade_optimizer.md)).

<p align="center"><img src="../figures/cfd/mesh.jpg" width="640" alt="Mesh of the final geometry"></p>
