# LinkedIn post (draft)

How do you cool 13.44 MW of GPUs? You start with one 50 mm cold plate.

For my MEng course project at the University of Toronto (MIE1242), our team designed the liquid cooling of a
GPU supercomputer from chip to chiller. I led the chip- and blade-level design: the cold plate on each 350 W GPU
and how the eight plates on a blade are plumbed. I have turned that work into a public repository.

A few things I learned:

- Design to the constraint, not the record. Our limit was 73 C. A fin pitch that ran 15 K cooler needed 4.8x the
  pressure drop, on 38,400 plates. We took the warmer one.
- Uniform flow is not the goal. Guide vanes gave the most even flow of eight manifold designs, and ran 4.7 K
  hotter, because the chip sits in the middle and half the water went past it.
- One ratio explains the manifold. Fin pressure drop over the jet's dynamic pressure. Going from 10 mm to 20 mm
  ports moved it from 0.08 to 1.27 and cut the plate's pressure drop by 91 %.
- Hand calcs first. A 1-D network removed the whole package from the CFD with under 1 % error, and fin efficiency
  predicted the height optimum before the sweep found it.

Result: 4 parallel x 2 series per blade, 9 LPM of 29.4 C water, worst chip 71.8 C, 75.4 mW of pumping per blade.

Repository (CFD results, hand calcs, an open optimizer, renders and an interactive 3D viewer):
https://github.com/Angad-The-Thermal-Guy/datacenter-thermal-architecture-chip-heatsink-cfd

#CFD #ThermalEngineering #DataCenter #LiquidCooling #ANSYS #Fluent #HeatTransfer #UofT
