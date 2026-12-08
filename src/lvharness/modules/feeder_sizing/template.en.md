# Introduction

This report determines the conductor section of every circuit of the installation: the smallest that carries the design current under the installation conditions and meets the minimum sections of the standard and of the project. It covers @@COUNT@@ circuits; the circuits without a sized feeder are: @@UNSIZED@@.

# Design data

Conductor material: @@MATERIAL@@. Insulation: @@INSULATION@@. The design current of every circuit comes from the load schedule; the temperatures, the soil thermal resistivity and the minimum sections come from the design basis.

# General calculation methodology

The section is the smallest that meets three criteria: current capacity, minimum section and a voltage drop within the limit of the circuit. The current capacity is Iz = N · Iz0 · f_class · f_temperature · f_grouping · f_soil, with Iz0 the admissible current of the table of the installation method and N the number of parallel sets. The smallest tabulated section that keeps the voltage drop within the limit and meets Iz ≥ Ib (and Iz ≥ In where the project declares the protection) is adopted, not smaller than the minimum section of the standard, that of the project and, for aluminium, the aluminium minimum. The protective conductor and the neutral follow the steps of the standard. The norm values come from: @@NORM_TABLES@@.

# Calculation

## Adopted sections

@@FEEDER_TABLE@@

Third harmonics (neutral current I_N = 3 · I · h3 / 100 and factor of the table of the standard):

@@HARMONICS@@

## Overload protection check

@@OVERLOAD_CHECKS@@

# Results

The sections of the table above are published for the voltage-drop and short-circuit checks.

# Conclusions

Every circuit has a section that meets the current capacity and the minimum sections. Every norm value remains pending review until a licensed professional approves it.

# References

- Load schedule and design basis of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are the installation method of every circuit, declared by the project.
