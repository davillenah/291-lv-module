# Introduction

This report determines the three-phase short-circuit current that the standby generator gives: the initial one, for the breaking capacity, and the sustained one, for the operation of the protection.

# Design data

Generator of @@RATED_KVA@@ kVA (rated current @@RATED_A@@ A), rated voltage @@VOLTAGE@@ V, subtransient reactance @@X2@@ p.u., synchronous reactance @@XD@@ p.u., resistance @@R@@ p.u. and power factor @@PF@@. Voltage factor c = @@C@@. Norm data: @@NORM_TABLES@@.

# General calculation methodology

K_G = (U_n / U_rG) · c / (1 + x''d · sin φ). The initial current is I_k'' = c · U_n / (√3 · |Z_G| · K_G), with Z_G = R + j x''d on the generator base. The sustained current is taken as I_rG / x_d, without the λ curves of the standard and without voltage regulation.

# Calculation

K_G = @@KG@@.

# Results

Initial current: @@INITIAL@@ kA. Sustained current: @@SUSTAINED@@ kA.

# Conclusions

With the generator in service the breaking capacity is checked against the greater of the initial currents of the network and the generator; the sustained current must exceed the magnetic trip of the main protection. The norm values remain pending review.

# References

- Standby supply report of the project.
- Data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are the nameplate data of the generator.
