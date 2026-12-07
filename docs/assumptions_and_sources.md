# Assumptions and sources

## Where the numbers come from

| Source | Used for |
|---|---|
| MIE1242 final report, University of Toronto, Nov 2025 (our team) | every CFD result, all design parameters, the optimizer algorithm |
| [`analysis/assumptions.yaml`](../analysis/assumptions.yaml) | every number not stated in the report, each marked ASSUMED with its effect |
| `data/*_digitized.csv` | values read off report plots where no table exists (height sweep, mesh element counts) |

The report itself is not included in this repository (it carries student numbers and the names of the
whole team). The tables used here are reproduced in [`data/`](../data) exactly as exported from Ansys
Workbench, including two repeated rows (sweep 1 DP0/DP1, sweep 3 DP26) that are an artefact of copying the
parameter tables out of Workbench. They are noted in the CSV `note` column.

## Correlations and methods

- Shah, R.K., London, A.L. (1978). *Laminar Flow Forced Convection in Ducts.* Academic Press. (rectangular-duct friction, apparent friction in the entry region)
- Stephan, K. (1959), via *VDI Heat Atlas*. (mean Nusselt number, simultaneously developing laminar flow between plates)
- Lee, S., Song, S., Au, V., Moran, K.P. (1995). Constriction/spreading resistance model for electronics packaging. *ASME/JSME Thermal Engineering Conference.*
- Bejan, A. (2013). *Convection Heat Transfer*, 4th ed. Wiley. (optimal plate spacing at fixed pressure drop)
- Haaland, S.E. (1983). Simple and explicit formulas for the friction factor in turbulent pipe flow. *J. Fluids Eng.* 105(1).
- Incropera, F.P. et al. *Fundamentals of Heat and Mass Transfer.* Wiley. (fin efficiency)
- Celik, I.B. et al. (2008). Procedure for estimation and reporting of uncertainty due to discretization in CFD applications. *J. Fluids Eng.* 130(7).
- Tariq et al. (validation case; full reference in the report).
- Quick-disconnect pressure-drop curves and TIM data sheets: vendor data cited in the report (refs 7 and 8).

## Disclaimer

This is an independent academic study. Product names (NVIDIA Tesla V100, Ansys Fluent, the TIM and
quick-disconnect part numbers) are used only to identify the parts and tools referenced; no endorsement is
implied. Renders show my own CAD rebuild, not any manufacturer's product.
