# Introduction

This schedule counts the equipment the installation needs: the transformer, the boards and the protective devices by type and rating.

# Design data

The equipment comes from the transformer sizing, the load schedule and the protection report. The spare devices are @@SPARE@@ %.

# General calculation methodology

Nothing is calculated: devices with the same type, curve, rated current, breaking capacity and residual-current sensitivity are grouped, and the spare is the percentage given, rounded up.

# Calculation

Transformer: @@TRANSFORMER@@.

@@BOARD_TABLE@@

# Results

Protective devices (@@DEVICE_COUNT@@ in total):

@@DEVICE_TABLE@@

# Conclusions

The schedule is the basis of the bill of quantities and purchase; makes and models are defined in the specification. The norm values remain pending review.

# References

- Transformer, load and protection reports of the project.

# Annexes

## Annex A - Input data

The only input is the percentage of spare devices.
