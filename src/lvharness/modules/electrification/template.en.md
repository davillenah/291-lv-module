# Introduction

This report determines the degree of electrification of the premises from their type and area, and compares the simultaneity declared for every board with the coefficients of the standard.

# Design data

Premises type: @@PREMISES@@. Area: @@AREA@@ m². Declared demand of the whole: @@DEMAND@@ kVA. Norm data: @@NORM_TABLE@@.

# General calculation methodology

The degree is read from the table of the standard by premises type and area, and from it the reference maximum simultaneous power and the simultaneity coefficient by degree are taken. For every board the coefficient by number of circuits is also read. Three-phase supply is recommended from a demand of @@THREE_PHASE@@ kVA.

# Calculation

Degree of electrification: @@DEGREE@@. Reference maximum simultaneous power: @@REFERENCE@@. Coefficient by degree: @@DEGREE_COEFFICIENT@@.

@@BOARD_TABLE@@

# Results

The table compares the simultaneity declared for every board with the coefficient of the standard; a greater declared simultaneity raises a warning.

# Conclusions

The degree and the coefficients are a reference for the designer's decision. The norm values remain pending review.

# References

- Load schedule of the project.
- Data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

The input data are the premises type and its area.
