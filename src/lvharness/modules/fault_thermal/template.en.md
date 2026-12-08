# Introduction

This report determines, at the origin of the installation, the exact peak factor, the peak current and the thermally equivalent current that the equipment must withstand during the fault.

# Design data

Initial short-circuit current at the origin: @@IK@@ kA. Fault duration: @@DURATION@@ s. Frequency: @@FREQUENCY@@ Hz. The impedance used is that of the short-circuit report.

# General calculation methodology

The peak factor κ is the maximum, in the first cycle, of sin(ωt − γ) + e^(−(R/X)·ωt) · sin γ, with γ = atan(X/R). The peak current is i_p = κ · √2 · I_k''. The factor m for the heat of the d.c. component is m = [e^(4f·T·ln(κ−1)) − 1] / (2f·T·ln(κ−1)); far from generators the factor n is 1 (the a.c. component does not decay) and the thermally equivalent current is I_th = I_k'' · √(m + n).

# Calculation

Exact κ = @@KAPPA_EXACT@@ (approximate one of the short-circuit report: @@KAPPA_APPROX@@). m = @@M@@.

# Results

Peak current: @@PEAK@@ kA. Thermally equivalent current: @@THERMAL@@ kA for @@DURATION@@ s (Joule integral @@JOULE@@ MA²·s).

# Conclusions

The equipment at the origin must have a dynamic withstand not below the peak current and a thermal withstand not below the equivalent thermal current for that duration. The norm values remain pending review.

# References

- Short-circuit report of the project.

# Annexes

## Annex A - Input data

The only input is the fault duration.
