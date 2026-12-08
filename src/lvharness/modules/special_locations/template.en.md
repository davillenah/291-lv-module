# Introduction

This report checks the numerical criteria of the special locations of the project: the magnetic induction of the conductors close to bathrooms and the circuits of the electric-vehicle charging points.

# Design data

Currents, distances, sockets and devices are project data. Norm data: @@NORM_TABLES@@.

# General calculation methodology

Bathrooms: B = μ0 · I / (2π · R) must not exceed the limit of the standard, and the radius of zone 2 with a partition is that of the standard minus the width of the partition. Charging points with a multiple-outlet circuit: no more than @@MAX_SOCKETS@@ sockets, a circuit not below half of the outlets at maximum current and not below @@MIN_CURRENT@@ A; a residual-current device of no more than @@RESIDUAL@@ mA with d.c. detection of no more than @@DC@@ mA, or class B.

# Calculation

Bathrooms:

@@BATHROOM_TABLE@@

Charging points:

@@CHARGING_TABLE@@

# Results

A location that does not comply prevents the documents from being issued.

# Conclusions

The IP degree, the socket standards and the charging mode are project decisions that are not checked here. The norm values remain pending review.

# References

- Data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are the bathrooms and charging points declared by the project.
