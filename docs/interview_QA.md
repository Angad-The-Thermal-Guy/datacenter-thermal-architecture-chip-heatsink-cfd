# Interview questions I should be ready for

**1. Why 73 C and not 83 C?**
83 C is the V100's throttle point. I kept 10 K for things the model cannot see: TIM voids, warped packages,
warm-water transients, uneven flow between blades. And I treated 73 C as a ceiling, not a target, because a
cooler chip below the limit earns nothing while more flow or a bigger sink costs on every one of 38,400 plates.

**2. Why could you ignore the PCB and package?**
A 1-D network: 11.9 K/W downwards against 0.124 K/W upwards. Solving the junction node with water at 29.4 C
and air at 35 C, 3.2 W of 350 W goes down. Under 1 %, and conservative because the model puts all 350 W into the plate.

**3. Is laminar flow justified?**
Yes. Re in the 3 mm x 22 mm channels is 230 at the design flow and about 1,020 at the highest flow simulated.
The pipes and quick-disconnects outside the plate are turbulent, and the blade model uses the Haaland friction factor there.

**4. Why does chip temperature stop improving above about 3 LPM?**
Three effects: laminar h only grows with the thermal entry length (about Q^(1/3)); fin efficiency falls as h
rises (0.61 to 0.43); and spreading through the base does not depend on flow. Net conductance goes as Q^0.15:
40 times the flow for 1.8 times the conductance. My hand calc predicted the shape; the CFD confirmed it.

**5. Why is there an optimum fin height?**
Fin efficiency. For 1 mm copper fins in those channels m = 109 1/m, so past about 2/m = 18 mm the extra
height is near water temperature and adds little. CFD found the minimum at 22 mm. The slight rise above 22 mm
comes from lower velocity near the fin root at fixed flow.

**6. You picked a design 15 K hotter than another. Why?**
4 mm pitch: 71.9 C at 0.73 Pa. 2 mm pitch: 56.9 C at 3.49 Pa. Both meet 73 C, so the 15 K buys nothing and
the 4.8 times higher pressure drop costs pumping power forever.

**7. Walk me through the manifold study.**
Eight layouts, same fins and flow. I read each through base-plate temperature, streamlines and pressure. Side
entry lets the jet's momentum pick the channels; face-on entry over-feeds the centre; diagonal ports short-cut
along the diagonal; top-centre ports spend the jet's momentum on a 90-degree turn, so the header distributes.
Isosceles top-centre was 0.84 K warmer than rectangular top-centre but 4.35 Pa cheaper, because chamfers remove
the recirculating corners.

**8. The vanes gave the most uniform flow and lowest pressure drop. Why reject it?**
Because it was 4.7 K hotter. The chip is a 25 mm square in the middle of a 50 mm plate; perfectly uniform flow
sends half the water past the chip. Flow where the heat is beats uniform flow. Also thin curved vanes inside
38,400 sealed plates are a manufacturing risk.

**9. How did you size the ports?**
Ratio of fin-array pressure drop to jet dynamic pressure, N. 10 mm: N = 0.08, jet-dominated, 55.5 Pa. 20 mm: N = 1.27,
fin-dominated, 5.0 Pa. Dynamic pressure scales as d^-4, so doubling the diameter cuts it 16 times.

**10. Why 4 parallel x 2 series?**
8 parallel gives each plate 1/8 of the flow and needs 12.5 LPM; 8 series stacks eight pressure drops. Two in
series doubles the per-plate flow for one extra plate's pressure drop and a 2.2 K warmer second inlet. Result:
9 LPM, 323.6 Pa, 75.4 mW per blade.

**11. Why not 8.5 LPM, which uses 14 % less pumping?**
Its margin is 0 to 0.3 K depending on how you interpolate. Two CFD runs at the same flow differ by 0.68 K, and
the mesh study shows about 0.45 K. A margin smaller than the uncertainty is not a margin. At 9 LPM the direct CFD run gives 71.78 C.

**12. Your optimizer used interpolated data. How do you know it was right?**
We simulated both plates of a branch at 9 LPM directly: 70.23 C and 71.78 C, against 72.8 C predicted. I also
ported the MATLAB to Python and reproduced every term of the report's pressure budget to 0.1 Pa.

**13. What dominates the blade pressure drop?**
The quick-disconnects, 66 %. The two cold plates are 17 %. If I wanted to cut pumping power further, I would
negotiate with the QD vendor before redesigning the fins.

**14. What would you change next?**
Run one inlet temperature per flow (theta is independent of T_in with constant properties, so 188 runs carried
47 independent points), add temperature-dependent viscosity, test a 4.5 mm base (hand calc says about 3 K) and
a better TIM (about 10 K).

**15. What is the biggest lever on running cost?**
Supply water temperature. 1 K colder: 8 LPM, 54 mW per blade (-28 %). 1 K warmer: 10.5 LPM, 115 mW (+53 %). Every
other assumption moved pumping power less and never changed the chosen topology.

**16. How confident are you in the mesh?**
1.35 M cells, 0.45 K from the 2.4 M mesh. GCI does not apply cleanly (refinement ratios 1.09 to 1.11), so I quote
about 0.5 K of mesh uncertainty and use it when judging margins. I would also re-mesh a 1 mm gap case, where the
hand-calc pressure drop is 2.6 times the CFD value.
