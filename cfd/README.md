# CFD case

`case.yaml` records the Fluent setup we ran in the project (models, materials, boundary conditions,
methods, convergence, mesh). It is the reference for anyone re-running the final cold plate.

`pyfluent/setup_and_run.py` rebuilds that setup with PyFluent from a meshed case.
**Status: written for this portfolio after the project, not executed.** The original runs were set up
in the Fluent GUI through Workbench parameter sets (the three design-of-experiments tables in `data/`).
Treat the script as a documented, reviewable version of the setup, and check it against `case.yaml`
before the first run.

Licence note: the adopted 1.35 M-cell mesh is above the 1.05 M cell limit of the current Ansys Student
licence. The script therefore defaults to the 0.85 M-cell mesh level (0.99 K warmer than 1.35 M in the
mesh study) and prints that offset.
