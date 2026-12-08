# Introduction

This report checks the occupancy of every raceway with the cables it holds: the cross-section of the cables against the free cross-section of the raceway, and the minimum internal diameter of conduits.

# Design data

The dimensions of every raceway and the outer diameters of the cables are project data, taken from the manufacturer catalogue; the circuits come from the feeder sizing. The occupancy limit is the one of the design basis and, in conduits, not greater than that of the standard (@@NORM_FILL@@ %). Norm data: @@NORM_TABLE@@.

# General calculation methodology

The occupancy is the sum of the circular cross-sections of the cables, π · d² / 4, divided by the free cross-section of the raceway (circular for conduits, rectangular for trunking and trays). It is checked that it does not exceed the limit and, for conduits, that the internal diameter is not less than the minimum of the standard for main and sectional or final circuits.

# Calculation

@@FILL_TABLE@@

# Results

Routes that do not comply: @@FAILING@@.

# Conclusions

A route that does not comply prevents the documents from being issued until a larger raceway is adopted or the cables are redistributed. The norm values remain pending review.

# References

- Feeder sizing and design basis of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

The input data are the raceways and cables declared by the project.
