# Introduction

This report checks the automatic disconnection of the supply in the event of an insulation fault, according to the earthing scheme of the installation, and determines the main equipotential bonding conductor.

# Design data

| Data | Value |
|---|---|
| Earthing scheme | @@SCHEME@@ |
| Phase-to-earth voltage U0 | @@U0@@ V |
| Declared earth resistance | @@RA@@ Ω |
| Maximum disconnection time in final circuits | @@MAX_TIME@@ s |

The operating currents of the devices come from the protection report; the sections from the conductors report; the minimum short-circuit current from the short-circuit report. The norm data come from: @@NORM_TABLES@@.

# General calculation methodology

@@METHOD@@ The loop impedance is calculated with the source at the minimum short-circuit current and the phase and protective conductors at their service temperature. The main equipotential bonding conductor is not less than half of the largest protective conductor, with a minimum of 6 mm² and a maximum of 25 mm² (copper).

# Calculation

@@CHECK_TABLE@@

# Results

Circuits that do not meet automatic disconnection: @@FAILING@@. The main equipotential bonding conductor is @@BONDING@@ mm².

# Conclusions

A circuit that does not comply prevents the documents from being issued until another device or section is adopted or the earth resistance is reduced. The norm values remain pending review.

# References

- Conductors, short-circuit and protection reports of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are those declared by the project for the earthing scheme.
