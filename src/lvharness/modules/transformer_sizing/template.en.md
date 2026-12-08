# Introduction

This report selects the rated power of the transformer that supplies the installation from the calculated demand and the growth the project declares.

# Design data

| Data | Value |
|---|---|
| Installation demand | @@DEMAND@@ kVA |
| Expected growth | @@GROWTH@@ % |
| Series of ratings considered | @@SERIES@@ kVA |
| Origin of the series | @@SERIES_ORIGIN@@ |

# General calculation methodology

The required power is the demand times one plus the expected growth. The smallest rating of the series that is equal to or greater than the required one is adopted. The rated secondary current is In = Sn / (√3 · U). Impedance, losses and paralleling are not modelled.

# Calculation

The required power is @@REQUIRED@@ kVA. The smallest rating of the series that covers it is @@RATING@@ kVA.

# Results

| Result | Value |
|---|---|
| Adopted rated power | @@RATING@@ kVA |
| Loading at the present demand | @@LOADING@@ % |
| Rated secondary current | @@RATED_CURRENT@@ A |

# Conclusions

A transformer of @@RATING@@ kVA is adopted. The series and its origin remain pending review until a licensed professional approves them.

# References

- Demand of the load schedule.
- Series of ratings: @@SERIES_ORIGIN@@.

# Annexes

## Annex A - Input data

The input data are those of the design data section.
