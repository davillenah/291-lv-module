
# Introduction

This memo sets the design basis of the low-voltage electrical installation: the supply, the site conditions and the criteria that the following studies must meet. It calculates nothing: it validates the data declared by the project and makes them available to every memo.

# Design data

## Project

| Item | Value |
|---|---|
| Client | @@CLIENT@@ |
| Site | @@SITE@@ |
| Locality | @@LOCALITY@@ |

## Supply

| Parameter | Value |
|---|---|
| Nominal voltage | @@NOMINAL_VOLTAGE@@ V |
| Phase voltage | @@PHASE_VOLTAGE@@ V |
| Frequency | @@FREQUENCY@@ Hz |
| Phases | @@PHASES@@ |
| Earthing arrangement | @@EARTHING_SYSTEM@@ |
| Available short-circuit current | @@SHORT_CIRCUIT@@ kA |
| Origin of the short-circuit data | @@SHORT_CIRCUIT_ORIGIN@@ |

## Design conditions

| Parameter | Value |
|---|---|
| Ambient temperature | @@AMBIENT_TEMP@@ °C |
| Soil temperature | @@SOIL_TEMP@@ °C |
| Soil thermal resistivity | @@SOIL_RESISTIVITY@@ K·m/W |

## Design criteria

| Criterion | Value |
|---|---|
| Maximum voltage drop in sectional lines | @@VD_SECTIONAL@@ % |
| Maximum voltage drop in lighting and socket circuits | @@VD_LIGHTING_SOCKETS@@ % |
| Maximum voltage drop in motor circuits | @@VD_MOTORS@@ % |
| Conductor material | @@CONDUCTOR_MATERIAL@@ |
| Insulation | @@INSULATION@@ |
| Minimum section in lighting | @@MIN_SECTION_LIGHTING@@ mm² |
| Minimum section in sockets | @@MIN_SECTION_SOCKETS@@ mm² |
| Project minimum section of every circuit | @@MIN_SECTION_ANY@@ |
| Residual current device sensitivity | @@RCD_SENSITIVITY@@ mA |
| Residual current device per load kind | @@RCD_BY_KIND@@ |
| Spare capacity in boards | @@BOARD_SPARE@@ % |
| Maximum raceway fill | @@RACEWAY_FILL@@ % |

# General calculation methodology

This memo applies no calculation method. Each datum is validated against its type and physical range and published unchanged; the studies of loads, conductors, short circuit and protection read it from here and do not repeat it.

# Calculation

There is no calculation: the only check is that the phase voltage agrees with the line voltage in a three-phase supply.

# Results

The supply, the design conditions and the design criteria are published as common bases of the project. They are project data, not results: every later study takes them from here and does not redefine them.

# Conclusions

A change in these data requires recalculating the memos that read them, in the order of their dependencies.

# References

- Data supplied by the project.

# Annexes

## Annex A - Input data

The input data are those of the design data section.
