<!-- ELECTRICAL PROJECT SUMMARY OF ONE BOARD (SP) -->

# Purpose and Scope

## Purpose

This electrical project summary covers board **@@PANEL_TAG@@** of project **@@PROJECT_IDENTIFICATION@@**.

It presents the general supply characteristics, the electrical demand, the protective devices and the conductors selected for the incomer and the outgoing circuits of the board.

## Scope

The summary covers:

- General electrical characteristics of the board.
- Identification of the upstream supply board.
- Installed power and maximum simultaneous demand.
- Characteristics of the incomer and its main protection.
- Identification and destination of the outgoing circuits.
- Apparent power demanded by every circuit.
- Selected protective devices.
- Configuration and section of the conductors.
- Installation methods and lengths.
- Accumulated voltage drops.

The results are those of the calculations and checks of the electrical engineering documentation of the project.

# General Data of the Board

The following table summarises the main electrical and construction characteristics of the board.

| **Parameter** | **Result** |
| :--- | :--- |
| Project | @@PROJECT_IDENTIFICATION@@ |
| Board | **@@PANEL_TAG@@** |
| Source board | @@UPSTREAM_PANEL_ID@@ |
| Nominal voltage | @@PANEL_NOMINAL_VOLTAGE@@ |
| Nominal frequency | @@PANEL_FREQUENCY@@ |
| Supply system | @@PANEL_SYSTEM_TYPE@@ |
| Earthing arrangement | @@EARTHING_SYSTEM@@ |
| Installed power | @@PANEL_TOTAL_INSTALLED_POWER@@ kVA |
| Maximum simultaneous demand | @@PANEL_APPARENT_DEMAND@@ kVA |
| Equivalent power factor | @@PANEL_POWER_FACTOR@@ |
| Design current of the incomer | @@FEEDER_DESIGN_CURRENT_IB@@ A |
| Main protection | @@MAIN_PROTECTION_FINAL_SELECTION@@ |
| Incomer conductors | @@FEEDER_CONDUCTOR_SPEC@@ |
| Incomer length | @@FEEDER_LENGTH@@ m |
| Incomer installation method | @@FEEDER_INSTALLATION_METHOD@@ |
| Maximum short-circuit current at the busbar | @@PANEL_MAX_3PH_SC_RESULT@@ kA |
| Minimum short-circuit current at the busbar | @@PANEL_MIN_SC_RESULT@@ kA |
| Accumulated voltage drop at the busbar | @@PANEL_BUSBAR_ACCUMULATED_VD_PERCENT@@ % |
| Busbar system | @@BUSBAR_SYSTEM_SPECIFICATION@@ |
| Number of outgoing circuits | @@CIRCUIT_COUNT@@ |

# Results of the Outgoing Circuits

The following table gives the electrical characteristics of the outgoing circuits of board **@@PANEL_TAG@@**, identifying their destination, demanded power, protective devices, conductors and installation conditions.

The voltage drop shown is the value accumulated from the origin of the installation to the supply point of every load.

| **Circuit** | **Destination / Description** | **Power (kVA)** | **Protection** | **Electrical Data** | **Conductors** | **Installation** | **Acc. Voltage Drop (%)** |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| @@CIRCUIT_ROW_LOOP_START@@ @@CIRCUIT_ID@@ | @@CIRCUIT_LOAD_DESC@@ | @@CIRCUIT_APPARENT_POWER_KVA@@ | @@CIRCUIT_PROTECTION_DEVICE@@; @@CIRCUIT_PROTECTION_RATING@@; @@CIRCUIT_PROTECTION_CURVE@@; @@CIRCUIT_BREAKING_CAPACITY@@; @@CIRCUIT_DIFFERENTIAL_PROTECTION@@ | @@CIRCUIT_NOMINAL_VOLTAGE@@; @@CIRCUIT_SUPPLY_TYPE@@; @@CIRCUIT_IB@@; PF @@CIRCUIT_POWER_FACTOR@@ | @@CIRCUIT_SECTION_AND_PE@@; @@CIRCUIT_CONDUCTOR_MATERIAL@@; @@CIRCUIT_INSULATION_TYPE@@; @@CIRCUIT_CABLE_RATED_VOLTAGE@@ | @@CIRCUIT_INSTALLATION_METHOD@@; @@CIRCUIT_LENGTH@@ | **@@CIRCUIT_ACCUMULATED_VD_PERCENT@@** @@CIRCUIT_ROW_LOOP_END@@ |

# Technical Observations

@@PANEL_TECHNICAL_OBSERVATIONS@@

# Engineering References

| **Document** | **Reference** |
| :--- | :--- |
| Electrical Calculation Report of the Board | @@PANEL_CALCULATION_REFERENCE@@ |
| Single-Line Diagram | @@PANEL_SINGLE_LINE_DIAGRAM_REFERENCE@@ |
| Protection Documentation | @@PROTECTION_CALCULATION_REFERENCE@@ |
| Additional Technical Documentation | @@ADDITIONAL_ENGINEERING_REFERENCE@@ |
