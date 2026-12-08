# Introduction

This report determines, for every board, the reactive power to compensate to reach the target power factor, the capacitor bank in commercial steps and its current.

# Design data

The target power factor is @@TARGET@@. The active and reactive power of every board come from the load schedule. Norm data: @@NORM_TABLE@@.

# General calculation methodology

Qc = P · (tan φ1 − tan φ2), with φ1 the present angle and φ2 the target one; if the power factor already meets it no compensation is needed. The step is the largest commercial one that allows regulating with at least the minimum number of steps; the count is the next integer above Qc / step. The bank current is Ic = Q / (√3 · U) and the design current of cable and protection is @@CURRENT_FACTOR@@ · Ic. Central compensation at the busbars, a balanced three-phase load and no significant harmonics are assumed.

# Calculation

@@BANK_TABLE@@

# Results

The table gives for every board the reactive power to compensate and the bank adopted.

# Conclusions

Resonance with the network and the contactor and regulator of the bank are not verified. With significant non-linear loads the bank needs detuning reactors. The norm values remain pending review.

# References

- Load schedule of the project.
- Data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

The only input is the target power factor, which is optional.
