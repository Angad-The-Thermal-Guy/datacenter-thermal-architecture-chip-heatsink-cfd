# Decision log

Decisions in the order they were made. **Bold** = my call during the project. Items marked
_post-project_ come from the re-analysis done while building this repository ([09](09_ai_workflow.md)).

| # | Stage | Decision | Alternatives considered | Deciding evidence |
|---|---|---|---|---|
| 1 | Problem | **73 C as an inequality constraint, minimise pumping power** | minimise chip temperature | below 73 C, cooler chips buy nothing; pumping is the running cost left once towers replace the chiller |
| 2 | Model | **Drop package, PCB and air; full 350 W into the die footprint** | full package model | network: R_down / R_up = 96, under 1 % of the heat goes down |
| 3 | Model | **TIM out of the geometry sweeps, back in for the final design** | TIM in every run | identical for all candidates, shifts all by 11.2 K, would need very thin cells |
| 4 | Sizing | **Fin height 22 mm** | 10 to 30 mm | CFD minimum 55.03 C; fin efficiency knee at 2/m = 18 mm |
| 5 | Sizing | **Width 50 mm** | 75 mm | base contours showed idle outer bands; +0.15 K for 33 % less copper |
| 6 | Sizing | **Length 50 mm** | 25 to 150 mm | dp linear in length, temperature flat past 50 mm; -48 % dp vs 100 mm for +1.1 K |
| 7 | Fins | **1 mm fin, 3 mm gap (4 mm pitch)** | 0.5/0.7/1.0 mm x 1/2/3 mm gaps | 71.9 C at 0.73 Pa vs 56.9 C at 3.49 Pa; both pass, take the lower dp |
| 8 | Operating map | **Widen the flow/temperature sweep to 0.25-10 LPM, 20-45 C** | keep the 0.5-1 LPM range | series strings need far more flow and warmer inlets than the first sweep covered |
| 9 | Blade | **Use the bare-plate optimum (8P, 6.85 LPM) only to set the manifold design flow** | design the manifold at a guessed flow; nest manifolds in the flow search | guessed flow risks the wrong regime; nesting would cost 480 runs instead of 60 |
| 10 | Manifold | **Read every case by base-plate map, streamlines and pressure, not just Tmax** | rank by Tmax only | three designs failed for three different reasons |
| 11 | Manifold | **Reject the guide vanes** | keep (h), lowest dp 18.5 Pa | 4.7 K hotter: uniform flow is not flow over the chip; hard to make |
| 12 | Manifold | **Isosceles TCIO (a) over rectangular TCIO (g)** | (g), coolest at 63.43 C | +0.84 K buys -4.35 Pa (-9 %); both far below 73 C |
| 13 | Ports | **20 mm ports, 20 mm headers** | 10 and 15 mm | recirculation gone, 55.5 to 5.0 Pa (-91 %) for +1.1 K |
| 14 | TIM | **PG150A-00-30GY pad** | 13 other pads, greases, liquid metal | lowest R (0.032 K/W) among pads; pick-and-place at 38,400 interfaces |
| 15 | Material | **Copper** | aluminium | aluminium +19.6 K (CFD) |
| 16 | Blade | **Re-run the 60-point sweep and the optimizer on the finished plate** | accept 8P at 6.85 LPM | manifold + TIM pushed 8P over 73 C |
| 17 | Blade | **4 parallel x 2 series at 9 LPM** | 8P, 2Px4S, 8S | lowest pumping power under 73 C: 75.4 mW |
| 18 | Verification | **Simulate both plates of one branch directly** | trust the surrogate | worst chip 71.78 C vs 72.8 C predicted |
| 19 | _post-project_ | Keep 9 LPM rather than 8.5 LPM | 8.5 LPM, 14 % less pumping | 8.5 LPM margin (0 to 0.3 K) is inside CFD scatter (0.68 K) and mesh uncertainty (0.45 K) |
| 20 | _post-project_ | State the remaining resistance as plate 74 %, TIM 26 % | | 0.092 vs 0.032 K/W; the TIM is the cheaper one to improve, not the larger |
| 21 | _post-project_ | Add the jet-to-fin ratio N as a manifold design check | | explains the 10/15/20 mm port results in one line |
| 22 | _post-project_ | Note that theta is independent of T_in (188 runs, 47 needed) | | constant-property energy equation is linear in T |
