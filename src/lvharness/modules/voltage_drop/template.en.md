# Introduction

This report checks the voltage drop of every circuit with the section adopted in the feeder sizing and, where it does not comply, states the section needed.

# Design data

The design currents, lengths and sections come from the load schedule and the feeder sizing. The voltage-drop limits come from the design basis: sectional lines, lighting and sockets, and motors. The norm data come from: @@NORM_TABLE@@.

# General calculation methodology

The voltage drop is dU = k · Ib · L · (R · cos φ + X · sin φ), with k = √3 on three-phase circuits (referred to the line voltage) and k = 2 on single-phase ones (referred to the phase voltage). The resistance is taken at the service temperature of the insulation. The whole current is taken at the end of the circuit, which is conservative for distributed lighting. A final circuit is checked with the drop accumulated from the origin: its own plus the drop accumulated at the busbar of its board by the incomers that feed it; a sectional line is checked on its own against its limit.

# Calculation

@@DROP_TABLE@@

# Results

The largest voltage drop of the installation is @@WORST@@ %. Circuits that do not comply: @@FAILING@@.

# Conclusions

Circuits that do not comply prevent the documents from being issued until a larger section is adopted or the route is shortened. The norm values remain pending review.

# References

- Design basis, load schedule and feeder sizing of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

This report has no input data of its own.
