# Introduction

This report calculates the maximum three-phase short-circuit current at the secondary of the supply transformer, from its impedance and the short-circuit power of the upstream network, and compares it with the level declared in the design basis.

# Design data

Short-circuit voltage of the transformer: @@UK@@ %. Upstream short-circuit power: @@SK@@ MVA. The rating is the one of the transformer sizing (rated current @@RATED_CURRENT@@ A). Voltage factor c: @@C@@. Norm data: @@NORM_TABLES@@.

# General calculation methodology

Z_T = (u_k / 100) · U² / S_r, with the resistance of the copper losses if declared. The correction factor K_T = 0.95 · c / (1 + 0.6 · x_T) is applied to the transformer. The upstream network is referred to the secondary as Z_Q = c · U² / S_k. The current is I_k'' = c · U / (√3 · |Z_Q + K_T · Z_T|).

# Calculation

K_T = @@KT@@. Transformer impedance: R = @@ZT_R@@ mΩ, X = @@ZT_X@@ mΩ.

# Results

Short-circuit current at the secondary: @@IK@@ kA (without K_T: @@IK_UNCORRECTED@@ kA). Declared level: @@DECLARED@@ kA; @@VERDICT@@.

# Conclusions

The result is a reference to contrast the supplier's figure, which prevails for the project. The norm values remain pending review.

# References

- Transformer sizing and design basis of the project.
- Data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are the nameplate data of the transformer and the short-circuit power of the network.
