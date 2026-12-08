# Introduction

This report sizes the standby supply of the essential loads: the generator, the UPS with the energy of its battery and the current of the transfer switch.

# Design data

| Data | Value |
|---|---|
| Essential circuits (generator) | @@ESSENTIAL@@ |
| UPS circuits | @@UPS_CIRCUITS@@ |
| UPS autonomy | @@AUTONOMY@@ min |

The typical values of maximum generator load, transient multiple, UPS spare and efficiency and transfer margin come from: @@NORM_TABLE@@.

# General calculation methodology

The generator must cover the running power divided by the maximum continuous load it accepts (@@MAX_LOAD@@) and the power with the start of the most demanding motor divided by the transient multiple (@@STARTING_MULTIPLE@@); the smallest commercial value is adopted. The UPS covers the power of its loads plus a spare of @@SPARE@@, and the battery energy is E = P · t / (η · DoD), with η = @@EFFICIENCY@@ and DoD = @@DEPTH@@. The transfer switch is sized for the current of the loads times @@MARGIN@@.

# Calculation

Running power of the essential loads: @@RUNNING@@ kVA. Power with the worst start: @@STARTING@@ kVA (motor: @@MOTOR@@).

# Results

| Result | Value |
|---|---|
| Generator | @@GENERATOR@@ kVA |
| Rated generator current | @@GENERATOR_CURRENT@@ A |
| UPS | @@UPS@@ kVA |
| Battery energy | @@BATTERY@@ kWh |
| Transfer current | @@TRANSFER@@ A |

# Conclusions

The values are typical and are confirmed with the manufacturer of the generator and the UPS; fuel and synchronisation are not calculated. The norm values remain pending review.

# References

- Load schedule of the project.
- Data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

The input data are the essential circuits and the autonomy declared by the project.
