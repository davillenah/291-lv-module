# Introduction

This report calculates the maximum and minimum three-phase short-circuit currents at the origin of the installation and at the end of every circuit. They are the data used to check the breaking capacity, the thermal stress of the cables and the magnetic trip of the protection.

# Design data

| Data | Value | Origin |
|---|---|---|
| Network short-circuit current, maximum | @@IK_NETWORK@@ kA | @@MAX_ORIGIN@@ |
| Network short-circuit current, minimum | @@IK_MIN@@ kA | @@MIN_ORIGIN@@ |
| Voltage tolerance | @@TOLERANCE@@ % | project |
| Network X/R ratio | @@XR@@ | @@XR_ORIGIN@@ |

The norm factors and constants come from: @@NORM_TABLES@@.

# General calculation methodology

The initial symmetrical three-phase current is Ik'' = c · Un / (√3 · |Z|), with Z the sum of the impedance of the network, referred to the nominal voltage, and that of the cable. For the maximum current, c = @@C_MAX@@ and the copper resistance at 20 °C; for the minimum, c = @@C_MIN@@ and the conductor resistance at @@MIN_TEMPERATURE@@ °C. The peak current is ip = κ · √2 · Ik'', with κ = 1.02 + 0.98 · exp(−3 · R/X). The contribution of motors is added arithmetically. The minimum current is the three-phase one with hot resistance: the phase-to-earth loop is checked in the earthing report.

# Calculation

## Origin of the installation

The maximum current at the origin is @@IK_MAX@@ kA, with a motor contribution of @@IK_MOTORS@@ kA (κ = @@KAPPA@@, peak current of @@PEAK@@ kA). @@MOTORS_NOTE@@

## End of every circuit

@@CIRCUIT_TABLE@@

# Results

The maximum current at the origin is @@IK_MAX@@ kA and the minimum is @@IK_MIN@@ kA. The values at the end of every circuit are in the table.

# Conclusions

The protective devices must have a breaking capacity not less than the maximum current at their location, and their magnetic trip must operate with the minimum current. The norm values remain pending review.

# References

- Design basis and feeder sizing of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are those of the design data section and the motors declared by the project.
