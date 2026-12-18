# Introduction

This report checks every protective device: its breaking capacity against the maximum short-circuit current, the protection of the cable against overload and thermal stress, the magnetic trip with the minimum current and the selectivity with the device upstream.

# Design data

The design currents, current capacities and sections come from the feeder sizing; the short-circuit currents come from the short-circuit report. The rated currents, breaking capacities and let-through energy of every device are manufacturer data declared by the project. The norm data come from: @@NORM_TABLES@@.

# General calculation methodology

- Breaking capacity: Icu not less than the maximum short-circuit current at the origin (conservative for downstream boards).
- Overload: Ib ≤ In ≤ Iz and I2 = k2 · In ≤ 1.45 · Iz.
- Magnetic trip: the minimum current at the end of the circuit is not less than the upper multiple of the curve times In.
- Thermal stress: k² · S² ≥ I²t, with the let-through energy of the device.
- Residual current selectivity: a residual-current device above another is at least @@RCD_RATIO@@ times less sensitive and waits longer before it trips (type S, with the minimum non-actuating time of @@RCD_S_MS@@ ms, or an adjustable delay), so that only the one nearest the fault trips.
- Selectivity: In upstream / In downstream not less than @@RATIO@@ (thermal part); the magnetic part is selective up to the current the upstream device must not trip below, and is total if that current reaches the maximum short-circuit current.

# Calculation

@@DEVICE_TABLE@@

# Results

Devices that fail some check: @@FAILING@@.

Short-circuit protection of each incomer at its origin: the incomer's own device or, when the origin is a plug-in unit without protection, the main device of the board it leaves from. The least fault current at the far end must trip it and the cable must withstand the energy it lets through.

@@ORIGIN_TABLE@@

# Conclusions

A device that does not comply prevents the documents from being issued until another rated current, curve or breaking capacity is adopted. The norm values remain pending review.

# References

- Feeder sizing and short circuit of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLES@@.

# Annexes

## Annex A - Input data

The input data are the devices declared by the project.
