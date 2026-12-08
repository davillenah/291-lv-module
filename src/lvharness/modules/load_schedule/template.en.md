# Introduction

This report determines the design current of every circuit, the demand of every board, the spread of loads between phases and the power the installation must be supplied with.

# Design data

## Summary by board

@@BOARD_SUMMARY@@

## Circuits

@@CIRCUIT_TABLES@@

# General calculation methodology

The design current of a one-phase circuit is Ib = P / (V · cos φ), with V the phase voltage; that of a three-phase circuit is Ib = P / (√3 · U · cos φ), with U the line voltage. The demand of a board adds the active and the reactive power of its circuits, each with its utilization factor, and multiplies them by the simultaneity of the board; the apparent power results from both and not from adding apparent powers. The design spare of the boards is the one of the design basis. The norm values come from: @@NORM_TABLE@@.

# Calculation

## Phase balance

A three-phase circuit loads a third of its demand on each phase. A one-phase circuit with an assigned phase keeps it; the others are assigned from the largest to the smallest to the least loaded phase. The unbalance is the difference between the most and the least loaded phase, referred to the largest, and must not exceed @@UNBALANCE_LIMIT@@ %.

@@PHASE_BALANCE@@

# Results

The total demand of the installation, with a simultaneity between boards of @@MAIN_SIMULTANEITY@@, is @@TOTAL_DEMAND@@ kVA. With the design spare, the power to be supplied is @@TOTAL_REQUIRED@@ kVA.

# Conclusions

The power to be supplied is the one stated in the results; the phase spread must meet the unbalance limit, and every norm value remains pending review until a licensed professional approves it.

# References

- Design basis of the project (supply and board spare).
- Norm data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

The input data are those of the circuit tables in the design data section.
