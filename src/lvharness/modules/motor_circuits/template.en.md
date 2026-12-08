# Introduction

This report checks, for every motor, the starting current, the voltage drop in its cable while starting and the settings of its own protection.

# Design data

The rated current of every motor is the design current of its circuit; the section and the length are those of the feeder sizing; the starter is the one the project declares. The voltage-drop limit at starting is @@LIMIT@@ %. Norm data: @@NORM_TABLES@@.

# General calculation methodology

The starting current is Istart = k · In, with k according to the starter. The drop at starting is dU = GDC · Istart · L / S, with the starting GDC coefficient (cos φ = 0.3) of the standard, defined up to 70 mm². The thermal relay is set to In times the service factor, within the commercial range that holds it; the minimum magnetic trip is the multiple of the standard times the starting current, so that it does not trip when starting. The drop considers only the cable of the motor.

# Calculation

@@MOTOR_TABLE@@

# Results

The table gives for every motor the starting current, the drop and the protection settings.

# Conclusions

A motor whose starting drop exceeds the limit prevents the documents from being issued until a larger section or a starter with a lower current is adopted. The norm values remain pending review.

# References

- Load schedule and feeder sizing of the project.
- Data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are the starters declared by the project.
