# Introduction

This report checks that the power dissipated by the devices of every board does not exceed what its enclosure can shed.

# Design data

The admissible power of every enclosure and that of the auxiliary devices are manufacturer data; the devices and circuits come from the protection and load reports. Norm data: @@NORM_TABLE@@.

# General calculation methodology

P_dp = K_e² · P_d(incomer) + K² · Σ P_d(outgoers), with K_e = @@KE@@ and K by the number of circuits of the board. The total power is P_tot = P_dp + @@WIRING@@ · P_dp + P_au and must not exceed the admissible power of the enclosure. P_d is taken per pole from the rated current of each device; four poles are assumed on the incomer, four on three-phase circuits and two on single-phase ones.

# Calculation

@@THERMAL_TABLE@@

# Results

The table gives for every board the dissipated and the admissible power.

# Conclusions

It is a simplified check that does not replace the enclosure test. A board that does not comply prevents the documents from being issued. The norm values remain pending review.

# References

- Load and protection reports of the project.
- Data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

The input data are the enclosures declared by the project.
