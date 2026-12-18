# Introduction

This report allocates each board to the source that feeds it (busway, existing board or transformer) and checks that each source carries the boards allocated to it together with the load already connected. @@COUNT@@ sources are studied.

# Design data

The design current of each board comes from the load schedule; the rated current of its main protection, from the protection report. The capacity of each source and its existing load are data declared by the project, taken from the documents of the existing installation or from measurements.

# General calculation methodology

- Load of a source: the existing load plus the sum of the design currents Ib of the boards allocated to it. It must not exceed the capacity of the source.
- Use of the source: load over capacity, in percent.
- Sum of rated currents: the rated current of the existing protections plus that of the main protection of each board allocated. It is reported against the capacity as a conservative check that takes no diversity between boards; an asterisk means the protection of some board is missing.

# Calculation

@@SOURCE_TABLE@@

# Results

Sources whose load exceeds their capacity: @@FAILING@@.

Boards of the load schedule with no source allocated (fed from another board, or still to allocate): @@UNALLOCATED@@.

# Conclusions

An overloaded source prevents the documents from being issued until boards are reallocated, its capacity is increased or a lower existing load is confirmed. The check by the sum of rated currents is a warning to review with whoever is responsible for the existing installation.

# References

- Load schedule and protection report of the project.
- Documents of the existing installation that declare the capacity and the load of each source.

# Annexes

## Annex A - Input data

Sources with their kind, capacity, existing load and rated current of the existing protections, and the source of each board.
