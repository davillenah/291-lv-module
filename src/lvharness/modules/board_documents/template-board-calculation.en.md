---
title: "Electrical Calculation Report – Board @@PANEL_TAG@@"
subtitle: "@@PROJECT_IDENTIFICATION@@"
documento: "@@CALCULATION_DOCUMENT_CODE@@"
revision: "@@DOCUMENT_REVISION@@"
fecha: "@@DOCUMENT_DATE@@"
---
<!-- ELECTRICAL CALCULATION REPORT OF ONE BOARD (MC) -->

# Purpose

This electrical calculation report covers board **@@PANEL_TAG@@** of project **@@PROJECT_IDENTIFICATION@@**.

It sets out the theoretical basis, the calculation methods and the technical criteria used to determine the electrical demand, size the conductors and select the protective devices of the incomer and of the outgoing circuits of the board.

The calculations take into account the characteristics of the loads, the installation conditions, the current-carrying capacity of the conductors, the voltage drop, the short-circuit currents and the coordination of the electrical protections.

The results are presented together in the section **Calculation Results**, which identifies the electrical and construction characteristics of the selected components.

# Applicable Regulations

The sizing and the electrical checks follow the regulations, technical standards and specifications applicable to the project:

- @@STANDARD_LOOP_START@@@@REGULATORY_STANDARD@@@@STANDARD_LOOP_END@@

The selection of conductors, protective devices and board components also takes into account the technical characteristics declared by their manufacturers.

The admissible values and the check conditions follow the applicable regulations, taking into account the characteristics of the installation and the particular requirements of the equipment supplied.

# Theoretical Basis and Calculation Method

## General Characteristics of the Electrical Installation

Sizing an electrical installation requires knowing its supply, the nature of the connected loads and the ambient and construction conditions in which the components will operate.

For every board at least the following are considered:

- Nominal supply voltage.
- System frequency.
- Number of phases and live conductors.
- Earthing arrangement.
- Installed power and expected demand.
- Operating characteristics of the loads.
- Installation conditions of the conductors.
- Electrical characteristics of the upstream supply.
- Available short-circuit currents.
- Regulatory voltage-drop limits.

The method starts from these conditions to determine the design currents and to select the corresponding conductors and protections.

The selection must ensure that the components withstand the normal operating conditions and that the protective devices operate correctly under the expected fault conditions.

Apparent powers are expressed in **kVA**, active powers in kW and reactive powers in kvar. Currents are expressed in amperes and voltages in volts.

When an expression needs different units, the corresponding conversion is stated to keep the dimensions consistent.

## Maximum Simultaneous Demand

The installed power is the sum of the rated powers of the loads connected to a board.

The installed power does not necessarily equal the maximum demanded power, because the loads may run partly loaded or not at the same time.

These conditions are represented by the utilisation and simultaneity factors.

The utilisation factor $(k_u)$ is the ratio between the power demanded in the operation considered and the rated power of the load.

The simultaneity factor $(k_s)$ represents how far the loads of the group considered run at the same time.

When the operating characteristics allow individual factors without reducing the demand twice, the simultaneous active demand is:

$$
P_{DMS}=\sum_{i=1}^{m}(P_i\cdot k_{u,i}\cdot k_{s,i})
$$

Where:

- $P_{DMS}$: Maximum simultaneous active demand, in kW.
- $P_i$: Installed active power of load $i$, in kW.
- $k_{u,i}$: Utilisation factor of the load.
- $k_{s,i}$: Simultaneity factor of the load.
- $m$: Total number of loads considered.

For loads that can be represented by their fundamental active and reactive components, the reactive demand is:

$$
Q_{DMS}=\sum_{i=1}^{m}(P_i\cdot k_{u,i}\cdot k_{s,i}\cdot\tan\varphi_i)
$$

Where:

- $Q_{DMS}$: Simultaneous reactive demand, in kvar.
- $\varphi_i$: Phase angle between voltage and current of the load.

The apparent power demanded by the group is:

$$
S_{DMS}=\sqrt{P_{DMS}^{2}+Q_{DMS}^{2}}
$$

Where:

- $S_{DMS}$: Maximum simultaneous apparent demand, in kVA.
- $P_{DMS}$: Simultaneous active demand, in kW.
- $Q_{DMS}$: Simultaneous reactive demand, in kvar.

The equivalent power factor is:

$$
\cos\varphi_{eq}=\frac{P_{DMS}}{S_{DMS}}
$$

This expression applies when the apparent power is found from the fundamental active and reactive components, without significant harmonic distortion.

When loads operate interdependently, follow defined operating cycles or have simultaneity constraints, the demand is found from the real operating scenarios.

In that case the apparent power of every scenario is calculated and the largest value is adopted as the maximum simultaneous demand:

$$
S_{DMS}=\max(S_1,S_2,\ldots,S_n)
$$

Where $S_j$ is the apparent power demanded in operating scenario $j$.

Simultaneity factors are not applied again when their effect is already included in the scenarios considered.

When there are significant harmonic components, a model that accounts for the corresponding RMS powers and currents is used.

The maximum simultaneous apparent demand, in kVA, is the reference quantity for the design current of the board incomer.

## Design Currents

The design current $(I_B)$ is the expected operating current of a circuit under the demand conditions considered.

It depends on the apparent power demanded, the nominal voltage and the type of supply.

For a balanced three-phase circuit:

$$
I_B=\frac{1000\cdot S}{\sqrt{3}\cdot U_{LL}}
$$

For a single-phase circuit:

$$
I_B=\frac{1000\cdot S}{U_{LN}}
$$

Where:

- $I_B$: Design current, in A.
- $S$: Apparent power demanded, in kVA.
- $U_{LL}$: Nominal line-to-line voltage, in V.
- $U_{LN}$: Nominal line-to-neutral voltage, in V.

The factor 1000 converts the apparent power from kVA to VA.

When the available power is an active power, the apparent power is:

$$
S=\frac{P}{PF}
$$

Where:

- $P$: Active power demanded, in kW.
- $PF$: Total power factor of the load.

For sinusoidal loads without significant distortion, the power factor equals $\cos\varphi$.

For the balanced three-phase incomer of the board:

$$
I_{B,\text{inc}}=\frac{1000\cdot S_{DMS}}{\sqrt{3}\cdot U_{LL}}
$$

When the incomer is single-phase:

$$
I_{B,\text{inc}}=\frac{1000\cdot S_{DMS}}{U_{LN}}
$$

In unbalanced three-phase circuits the currents of every phase and of the neutral conductor are determined from the real distribution of the loads.

The design current used to size the conductors must represent the most unfavourable operating condition expected for each conductor.

Loads with significant harmonic components require their real RMS values and the particular conditions of current flow in the conductors, especially in the neutral, to be considered.

For motors, transformers and electronic equipment the rated characteristics, efficiencies and applicable duty cycles are taken into account.

The design current is the starting reference for sizing the conductors and selecting the protective devices.

## Conductor Sizing

Conductor sizing selects a cross-section able to carry the design current without exceeding the admissible operating thermal conditions.

The adopted section must also meet the requirements of voltage drop, thermal withstand under short circuit and mechanical strength set for the installation.

The selection considers:

- Conductor material.
- Nominal cross-section.
- Type and material of insulation.
- Rated voltage of the cable.
- Maximum admissible temperature.
- Installation method.
- Ambient conditions.
- Number of loaded conductors.
- Arrangement of the phase and neutral conductors.
- Arrangement of parallel conductors, where applicable.

The section is first selected from the design current and then checked against the remaining calculation criteria.

The neutral conductor is sized for the currents expected in normal and particular operating conditions, including the imbalances and harmonic components that may flow in it.

Its section may be smaller than that of the phase conductors only when the corresponding regulatory conditions are met.

When there are parallel conductors, their electrical and construction characteristics must be considered, checking that the installation conditions allow an adequate sharing of current.

The final section is the one that meets all applicable sizing criteria together.

## Current-Carrying Capacity and Correction Factors

The admissible current $(I_z)$ is the maximum current a conductor can carry, under the installation conditions considered, without exceeding the thermal limits of its insulation.

The admissible currents are taken from standard tables or the manufacturer's technical documentation, considering the material, nominal section, insulation, number of loaded conductors and installation method.

Since tabulated currents refer to reference conditions, the correction factors needed to represent the real operating conditions must be applied.

The corrected admissible current is:

$$
I_z=I_{z,\text{base}}\cdot\prod_{j=1}^{r}k_j
$$

Where:

- $I_z$: Corrected admissible current, in A.
- $I_{z,\text{base}}$: Tabulated admissible current, in A.
- $k_j$: Applicable correction factors.
- $r$: Number of factors considered.

The correction factors may cover:

- **Ambient temperature:** the influence of the air or soil temperature on the heat dissipation of the conductor.
- **Grouping:** the thermal interaction between cables and circuits installed close to one another.
- **Thermal resistivity of the soil:** the ability of the soil to dissipate the heat produced by buried cables.
- **Depth of laying:** the thermal conditions of the position of buried conductors.
- **Particular installation conditions:** the additional corrections of certain laying methods and conductor arrangements.

The factors used must be compatible with the reference conditions of the tables used, without applying again corrections already included in the admissible currents.

### Grouping Factor

The grouping factor $(k_A)$ is the reduction of current-carrying capacity caused by the thermal interaction between cables or circuits installed close to one another.

It is determined from the physical arrangement of the cables along their routes and the operating conditions of the circuits sharing one installation.

For installations on cable trays the following are considered:

- Type of tray: perforated, unperforated or ladder.
- Horizontal or vertical arrangement.
- Number of trays and spacing between them.
- Number of loaded circuits sharing the route.
- Number of parallel cables or sets per circuit.
- Arrangement of single-core or multicore cables.
- Arrangement in one or several layers.
- Spacing between cables or sets.
- Ventilation and heat-dissipation conditions.

The factor is taken from the standard tables for the arrangement considered.

When the real arrangement is not covered by the applicable tables, a suitable thermal calculation or justified technical information is used.

A factor for cables in a single layer is not adopted when overlaps change the heat-dissipation conditions.

### Shared Route Sections

To determine the grouping, the sections of trays and raceways each circuit runs through are identified.

Every section has a unique identifier and its installation conditions, so that it is known which circuits physically share the route.

The analysis considers every cable present in the section that takes part in the thermal assessment, whatever board it belongs to.

The number of grouped circuits is therefore not the number of outgoing circuits of one board, but follows from the real set of cables installed in every shared section.

When a circuit runs through trays with different grouping conditions, the factor of every section is determined.

### Number of Grouped Circuits

The number of circuits taken into the calculation follows the loading conditions and the application criteria of the selected standard table.

The cables of one circuit are not counted indiscriminately as independent circuits.

In particular, for three-phase circuits made of single-core cables, the formation of the phases and its physical arrangement are considered.

When there are several parallel conductors per phase, every set may need to be considered individually for grouping, according to the installation method and the table used.

The particular loading conditions of the neutral conductor are also considered, especially when there are imbalances or significant harmonic components.

Protective conductors that carry no current in normal operation are not loaded conductors merely because they share the installation.

### Admissible Current per Section

Once the grouping factor is known, the corrected admissible current of every section is:

$$
I_{z,j}=I_{z,\text{base},j}\cdot k_{T,j}\cdot k_{A,j}\cdot\prod k_{other,j}
$$

Where:

- $I_{z,j}$: Corrected admissible current of section $j$, in A.
- $I_{z,\text{base},j}$: Tabulated admissible current for the installation method of the section.
- $k_{T,j}$: Temperature correction factor.
- $k_{A,j}$: Grouping correction factor.
- $k_{other,j}$: Other factors applicable to the section.

The expression assesses the thermal conditions of every section of the route on its own.

When a circuit runs through different trays, raceways or environments, the admissible current of every installation condition is calculated.

The admissible capacity of the circuit is:

$$
I_{z,\text{circuit}}=\min(I_{z,1},I_{z,2},\ldots,I_{z,p})
$$

Where:

- $I_{z,\text{circuit}}$: Admissible current adopted for the circuit, in A.
- $I_{z,j}$: Corrected admissible current of section $j$.
- $p$: Number of sections assessed.

This criterion applies when the conditions of every section must be treated as an independent steady state. For short sections or local changes of installation, the exceptions and particular conditions of the regulations are assessed.

### Parallel Conductors

When a phase is made of several conductors connected in parallel, the total capacity depends on the admissible current of every conductor and on the sharing of current.

If the conductors are equivalent and the installation conditions allow a uniform sharing, the total capacity may be:

$$
I_{z,total}=n\cdot I_{z,individual}
$$

Where:

- $I_{z,total}$: Total admissible current of the set, in A.
- $n$: Number of conductors in parallel per phase.
- $I_{z,individual}$: Corrected admissible current of every conductor, in A.

This simplification requires the electrical equivalence and physical arrangement of the conductors to be checked.

In particular:

- Same material and nominal section.
- Equivalent lengths.
- Insulation characteristics.
- Electrical impedances.
- Physical arrangement of the sets.
- Connection conditions.
- Thermal effects of grouping.

The individual admissible current must include the grouping factor of the real set of cables installed.

When the sharing of current is not uniform, it is checked that no conductor exceeds its individual admissible capacity.

The number of parallel conductors and their arrangement must be compatible with the current-carrying capacity as well as with the short-circuit and voltage-drop checks.

### Check of the Current-Carrying Capacity

The adopted section must ensure that the design current does not exceed the corrected admissible current.

The general sizing condition is:

$$
I_B\leq I_z
$$

For circuits made of parallel conductors, $I_z$ is the total admissible capacity found for the real installation and current-sharing conditions.

When the circuit runs through different sections, the most unfavourable admissible capacity found by the previous procedure is used, unless a specific regulatory criterion applies.

The final selection must also meet the coordination conditions between conductor and protection set out in **Sizing and Selection of Protections**.

The results of the grouping analysis are kept as part of the supporting calculations, identifying the sections assessed, the installation arrangements, the factors applied and the standard references used.

In this way the report of every board includes the real grouping conditions of its circuits without repeating the analyses of trays shared by several boards.

## Voltage Drop

Current flowing through the conductors produces a potential difference between the ends of the line because of its electrical impedance.

This difference is the voltage drop, and it depends mainly on:

- Current carried.
- Route length.
- Electrical resistance of the conductor.
- Electrical reactance of the conductor.
- Power factor of the load.
- Operating temperature.

The voltage drop must be limited to keep adequate supply conditions at the connected equipment.

For balanced three-phase circuits:

$$
\Delta U_{section}=\sqrt{3}\cdot I_B\cdot L\cdot(R\cos\varphi+X\sin\varphi)
$$

For single-phase two-conductor circuits with equivalent impedances:

$$
\Delta U_{section}=2\cdot I_B\cdot L\cdot(R\cos\varphi+X\sin\varphi)
$$

Where:

- $\Delta U_{section}$: Voltage drop of the section, in V.
- $I_B$: Design current, in A.
- $L$: One-way route length, in m.
- $R$: Resistance per unit length, in $\Omega/\text{m}$.
- $X$: Reactance per unit length, in $\Omega/\text{m}$.
- $\cos\varphi$: Displacement power factor of the load.

The resistance and reactance must correspond to the conductor and the operating conditions considered.

The electrical resistance depends on the conductor temperature and may be corrected with:

$$
R_{\theta}=R_{20}\left[1+\alpha_{20}(\theta-20)\right]
$$

Where:

- $R_{\theta}$: Resistance at the temperature considered.
- $R_{20}$: Resistance at $20\,^\circ\text{C}$.
- $\alpha_{20}$: Temperature coefficient of resistance.
- $\theta$: Conductor temperature, in °C.

The temperature used for the resistance must correspond to the calculation conditions adopted.

When no well-founded thermal estimate is available, a conservative temperature compatible with the conductor and its insulation may be used.

### Percentage Voltage Drop

The percentage drop of every section is:

$$
\%\Delta U_{section}=\frac{\Delta U_{section}}{U_{ref}}\cdot100
$$

Where $U_{ref}$ is the nominal voltage used as reference for the calculated drop.

To avoid inconsistencies, the reference must match the voltage assessed:

- Line-to-line voltage for three-phase drops between lines.
- Line-to-neutral voltage for single-phase line-to-neutral circuits.

### Accumulated Voltage Drop

The accumulated drop follows the complete electrical route from the origin of the installation to the supply point of every load.

For balanced three-phase sections with one voltage reference:

$$
\Delta U_{acc}=\sum_{j=1}^{p}\Delta U_j
$$

Where:

- $\Delta U_{acc}$: Accumulated voltage drop, in V.
- $\Delta U_j$: Voltage drop of section $j$, in V.
- $p$: Number of sections of the route.

This expression is the sum of approximate longitudinal drops calculated under compatible assumptions.

When the route includes sections of different electrical configuration, the drops must be expressed as equivalent quantities before they are accumulated.

In particular, for single-phase circuits supplied from a three-phase distribution, the line-to-neutral voltages and the impedances of the phase used and of the neutral conductor are considered.

When there are significant imbalances, the calculation must consider the voltages and currents of every conductor with the corresponding electrical model.

Once the accumulated drop is known on a consistent basis, the final percentage is:

$$
\%\Delta U_{acc}=\frac{\Delta U_{acc}}{U_{ref}}\cdot100
$$

The sizing condition is:

$$
\%\Delta U_{acc}\leq\%\Delta U_{adm,total}
$$

Where $\%\Delta U_{adm,total}$ is the applicable regulatory or project limit.

Percentage drops calculated against different nominal voltages are not added directly.

The value given in **Results of the Outgoing Circuits** is the voltage drop accumulated up to the end of the circuit, expressed against its reference voltage.

## Short-Circuit Currents

A short circuit occurs when a connection of low impedance appears between points normally at different electrical potentials.

As a result, currents much larger than those of normal operation may flow.

Their magnitude depends on the characteristics of the supply sources and on the impedances up to the fault point.

The short-circuit calculation determines the electrical stresses that conductors, circuit breakers and board components must withstand.

In a simplified representation of a three-phase short circuit:

$$
I_{k3}=\frac{c\cdot U_{LL}}{\sqrt{3}\cdot|Z_k|}
$$

Where:

- $I_{k3}$: Three-phase short-circuit current, in A.
- $c$: Voltage factor of the method used.
- $U_{LL}$: Nominal line-to-line voltage, in V.
- $Z_k$: Equivalent short-circuit impedance, in $\Omega$.

The equivalent impedance takes into account the electrical characteristics of the supply network, transformers, lines and other sources that may feed the fault.

The maximum and minimum short-circuit conditions are considered at every calculation point.

### Maximum Short-Circuit Current

The maximum current is used to check:

- The breaking capacity of the devices.
- The thermal withstand of the conductors.
- The electrodynamic withstand of the components.
- The short-circuit withstand of the busbar system.

### Minimum Short-Circuit Current

The minimum current is used to check that the protective devices operate within the required times.

It is determined with the supply conditions and impedances of the most unfavourable scenario for the operation of the protections.

### Types of Fault

The analysis covers the short-circuit types relevant to the installation:

- Three-phase short circuit.
- Line-to-line short circuit.
- Line-to-neutral short circuit.
- Earth fault.

The simplified three-phase expression is not used directly for every type of fault.

The currents of other configurations are found with the impedance models and the specific applicable procedures.

The calculations are made at the busbar of the board and at the necessary points of the outgoing circuits, considering the impedances of every route.

The results are the inputs for checking the protections, the conductors and the busbars.

## Sizing and Selection of Protections

Protective devices limit the consequences of abnormal electrical conditions and disconnect the affected circuits.

They are selected from the characteristics of the loads, the design currents, the current-carrying capacity of the conductors and the expected short-circuit currents.

The selected protection must let the installation operate normally without nuisance tripping and provide the required disconnection under fault conditions.

### Overload Protection

An overload occurs when the current of a circuit exceeds its expected operating value without a short circuit necessarily being present.

Sustained currents above the admissible ones may heat the conductors excessively.

Overload protection must be coordinated with the section and the thermal characteristics of the conductor.

The conventional coordination conditions are:

$$
I_B\leq I_n\leq I_z
$$

$$
I_2\leq1.45\cdot I_z
$$

Where:

- $I_B$: Design current.
- $I_n$: Rated current or corresponding setting of the protection.
- $I_z$: Corrected admissible current of the conductor.
- $I_2$: Conventional operating current of the device.

These relations are applied taking into account the characteristics of the device and the corresponding regulatory conditions.

For adjustable devices, coordination uses the effective protection settings.

In installations with parallel conductors, coordination must consider the total capacity of the set and the particular protection conditions of its conductors.

The operating characteristics are checked against the manufacturer's technical documentation and the corresponding product standard.

### Short-Circuit Protection

Short-circuit protection must clear the expected faults before their thermal or electrodynamic effects exceed the withstand of the protected components.

For this the following are considered:

- Maximum short-circuit current.
- Minimum short-circuit current.
- Operating time of the protection.
- Energy let through during the fault.
- Current-limiting characteristics of the device.

The protection must have enough breaking capacity and operate within the time needed to preserve the protected components.

Checking operation at the minimum short-circuit current is especially important in circuits of high impedance or considerable length.

### Breaking Capacity

The breaking capacity is the ability of a device to interrupt a short-circuit current under standard conditions.

The maximum short-circuit current expected at the point of installation must be compatible with the breaking capacity of the device.

For circuit breakers defined by their ultimate breaking capacity:

$$
I_{cu}\geq I_{k,max}
$$

Where:

- $I_{cu}$: Declared ultimate breaking capacity.
- $I_{k,max}$: Maximum expected short-circuit current.

Where applicable, the service breaking capacity $(I_{cs})$ and the required continuity of service are also considered.

For other types of device the breaking quantities of their product standards are used.

When back-up protection is used, the combination must be supported by the manufacturer's technical documentation.

### Tripping Curves and Settings

The tripping characteristics relate the current through a device to the time it needs to operate.

The selection depends on the characteristics of the load and the protection required.

For thermal-magnetic circuit breakers the thermal and magnetic characteristics are considered.

For adjustable electronic circuit breakers settings may be made for:

- Long-time protection.
- Long-time delay.
- Short-time protection.
- Short-time delay.
- Instantaneous protection.
- Earth-fault protection, where applicable.

The settings must allow the normal operation of the loads and ensure the protection of the conductors.

In circuits with motors, transformers or other loads with significant transient currents, starting or energising conditions are considered to avoid nuisance tripping.

The settings adopted are checked against the maximum and minimum short-circuit currents and the operating characteristics of the selected device.

### Residual-Current Protection

Residual-current protection detects certain residual currents and disconnects the circuit when the expected operating conditions are reached.

Its use depends on the earthing arrangement, the type of circuit and the applicable regulatory requirements.

The selection considers:

- Rated residual operating current.
- Type of residual-current device.
- Characteristics of the expected residual currents.
- Operating time.
- Coordination with the upstream protections.

Residual-current protection does not replace overload or short-circuit protection, unless the device also includes those functions.

Its selection must be compatible with the characteristics of the loads and with the conditions of protection against indirect contact.

Where applicable, the selected residual-current protection is identified together with the other protective devices of the circuit.

## Thermal Check of Conductors under Short Circuit

During a short circuit, large currents raise the temperature of the conductors quickly.

The thermal energy developed depends on the magnitude of the current and the time it flows.

The thermal capacity of the conductor must be enough to withstand that energy without exceeding the corresponding admissible temperatures.

When the assumptions of the adiabatic method apply, the check condition is:

$$
I^2t\leq k^2S^2
$$

Where:

- $I^2t$: Specific thermal energy of the fault and its interruption.
- $k$: Coefficient depending on the conductor material and the admissible initial and final temperatures.
- $S$: Conductor section, in $\text{mm}^2$.

The value of $k$ is selected from the conductor material, the insulation characteristics and the temperature range set.

When current-limiting devices are used, the let-through energy is taken from the manufacturer's data.

In circuits with parallel conductors the thermal energy withstood by the individual conductors is checked, considering the sharing of current.

The check must respect the validity conditions of the method used.

## Sizing of the Protective Conductor

The protective conductor $(PE)$ provides the electrical connection between the exposed conductive parts of the equipment and the corresponding protection system.

Its section must withstand the expected stresses during electrical faults and meet the applicable mechanical and construction requirements.

It may be sized by a simplified procedure based on the section of the phase conductor or by thermal calculation.

For protective conductors of the same material as the phase conductors, and when the conditions of the simplified method apply:

If $S\leq16\text{ mm}^2$:

$$
S_{PE}=S
$$

If $16\text{ mm}^2<S\leq35\text{ mm}^2$:

$$
S_{PE}=16\text{ mm}^2
$$

If $S>35\text{ mm}^2$:

$$
S_{PE}\geq\frac{S}{2}
$$

When the adiabatic method is to be used:

$$
S_{PE}\geq\frac{\sqrt{I^2t}}{k}
$$

Where:

- $S_{PE}$: Minimum calculated section of the protective conductor, in $\text{mm}^2$.
- $I^2t$: Specific thermal energy of the fault and its interruption.
- $k$: Thermal coefficient of the material and installation conditions of the PE.

When the phase and protective conductors are of different materials, the equivalence criteria or the corresponding calculation procedure are used.

For installations with parallel conductors, the PE sizing must consider the real configuration of the circuit and the expected flow of fault current.

The PE section is not reduced automatically from the phase section without checking the applicable regulatory conditions.

The adopted section must also meet the minimum requirements of mechanical strength and electrical continuity.

## Protection against Indirect Contact

Protection against indirect contact reduces the risks of dangerous voltages appearing on the accessible exposed conductive parts of electrical equipment.

The check procedure depends on the earthing arrangement of the installation.

### TN Systems

In TN systems, a general condition for automatic disconnection is:

$$
Z_s\cdot I_a\leq U_0
$$

Where:

- $Z_s$: Impedance of the fault loop.
- $I_a$: Current that ensures the operation of the device within the required time.
- $U_0$: Nominal line-to-earth voltage.

The loop impedance must follow the real path of the fault current.

### TT Systems

In TT systems, when residual-current protection is used and the corresponding conditions apply:

$$
R_A\cdot I_{\Delta n}\leq U_L
$$

Where:

- $R_A$: Resistance of the earthing of the exposed conductive parts and protective conductors considered.
- $I_{\Delta n}$: Rated residual operating current.
- $U_L$: Applicable conventional touch-voltage limit.

This condition is completed by checking the disconnection times and the other regulatory requirements.

### IT Systems

In IT systems the particular conditions of the first and second fault are considered.

The protection procedure is selected from the configuration of the system, the earthing conditions and the devices used.

### General Check

In every case the following are checked:

- Earthing arrangement.
- Characteristics of the fault circuit.
- Expected fault current.
- Device responsible for disconnection.
- Required disconnection time.
- Operating conditions of the device.

The section and continuity of the protective conductors are necessary conditions for the protection system to work properly.

## Selectivity and Coordination of Protections

Selectivity coordinates the protective devices so that, under given fault conditions, the device nearest to the affected circuit operates first.

The aim is to limit the interruption of supply to the part of the installation where the fault occurs.

Coordination is assessed considering:

- Protection of the outgoing circuit.
- Main protection of the board.
- Protection of the upstream board.

The following conditions are analysed:

- Selectivity under overload.
- Selectivity under short circuit.
- Residual-current selectivity.
- Coordination of time-delayed settings.
- Back-up protection, where applicable.

The checks use time-current curves, selectivity tables and the manufacturer's technical documentation.

Selectivity may be total or partial depending on the current range considered.

When there is not enough information, selectivity is not considered demonstrated.

Coordination conditions that cannot be justified by calculation or manufacturer documentation must remain identified as pending verification.

The results of these studies form part of the supporting technical documentation of the selected devices.

## Electrical Check of the Busbars

The distribution busbars are the conductors that distribute the electrical energy between the main supply and the outgoing circuits of the board.

Their electrical and thermal characteristics must be compatible with the expected operating conditions.

The check considers:

- Rated current of the busbar system.
- Maximum expected operating current.
- Short-time withstand current.
- Peak withstand current.
- Coordination with the main protection.
- Thermal conditions of the assembly.

The adopted characteristics must correspond to the construction of the busbar system and the conditions declared by its manufacturer.

The check considers the requirements applicable to the switchgear assembly and the particular conditions of the project.

Identifying the selected busbar system does not replace the design verifications of the board assembly.

# Calculation Results

The results of the procedures described are presented together for board **@@PANEL_TAG@@**.

They identify the general supply characteristics, the calculated demand and the components selected for the incomer and the outgoing circuits.

The sections and protections stated are the solutions resulting from the electrical checks carried out.

The individual calculations, the assumptions adopted and the manufacturers' technical documentation support the results presented.

## General Characteristics of the Board

| **Parameter** | **Result** |
| :--- | :--- |
| Board | **@@PANEL_TAG@@** |
| Source board | @@UPSTREAM_PANEL_ID@@ |
| Nominal voltage | @@PANEL_NOMINAL_VOLTAGE@@ |
| Supply system | @@PANEL_SYSTEM_TYPE@@ |
| Earthing arrangement | @@EARTHING_SYSTEM@@ |
| Installed power | @@PANEL_TOTAL_INSTALLED_POWER@@ kVA |
| Maximum simultaneous demand | @@PANEL_APPARENT_DEMAND@@ kVA |
| Equivalent power factor | @@PANEL_POWER_FACTOR@@ |
| Design current of the incomer | @@FEEDER_DESIGN_CURRENT_IB@@ A |
| Maximum short circuit at the busbar | @@PANEL_MAX_3PH_SC_RESULT@@ kA |
| Minimum short circuit at the busbar | @@PANEL_MIN_SC_RESULT@@ kA |
| Accumulated voltage drop at the busbar | @@PANEL_BUSBAR_ACCUMULATED_VD_PERCENT@@ % |
| Main protection | @@MAIN_PROTECTION_FINAL_SELECTION@@ |
| Incomer conductor | @@FEEDER_CONDUCTOR_SPEC@@ |
| Incomer length | @@FEEDER_LENGTH@@ m |
| Busbar system | @@BUSBAR_SYSTEM_SPECIFICATION@@ |
| Reference of calculations and checks | @@PANEL_CALCULATION_REFERENCE@@ |

## Results of the Outgoing Circuits

The following table gives the results of the electrical sizing of the outgoing circuits of board **@@PANEL_TAG@@**, including the characteristics of the loads, the protections and the selected conductors.

The voltage drop shown is the value accumulated from the origin of the installation to the supply point of every load.

| **Circuit** | **Destination / Description** | **Power (kVA)** | **Protection** | **Conductors** | **Installation** | **Acc. Voltage Drop (%)** |
| :---: | :--- | :---: | :--- | :--- | :---: | :---: |
| @@CIRCUIT_ROW_LOOP_START@@ @@CIRCUIT_ID@@ | @@CIRCUIT_LOAD_DESC@@ | @@CIRCUIT_APPARENT_POWER_KVA@@ | @@CIRCUIT_PROTECTION_SUMMARY@@ | @@CIRCUIT_CABLE_ID@@: `@@CIRCUIT_SECTION_AND_PE@@`; @@CIRCUIT_CONDUCTOR_MATERIAL@@; @@CIRCUIT_INSULATION_TYPE@@ insulation; @@CIRCUIT_CABLE_RATED_VOLTAGE@@ | @@CIRCUIT_INSTALLATION_SUMMARY@@ | **@@CIRCUIT_ACCUMULATED_VD_PERCENT@@** @@CIRCUIT_ROW_LOOP_END@@ |

Abbreviations of the table: designation of the circuit and of the cable that feeds it, as in the single-line diagram; MCB miniature circuit breaker (IEC 60898-1) and MCCB moulded-case circuit breaker (IEC 60947-2), with curve, rated current and breaking capacity; residual-current protection with its sensitivity and type (IEC 61008-1 / IEC 62423); under Installation, installation method of IEC 60364-5-52 and length of the circuit.

### Conductor Nomenclature

The cabling is identified by the number of conductors, their nominal section and the arrangement of the phase, neutral $(N)$ and protective $(PE)$ conductors.

The following nomenclature sets how the cabling configurations used in the project are read.

| **Cable type** | **Nomenclature** | **Meaning** |
| :--- | :--- | :--- |
| **Single-core** | `1×6` | One single-core cable of 6 mm². |
| Single-core, three phases | `3×(1×6)` | Three single-core cables of 6 mm², one per phase. |
| Single-core, three phases and PE | `3×(1×6) + PE(1×6)` | Three phases and a separate PE of 6 mm². |
| Single-core, three phases and neutral | `3×(1×6) + N(1×6)` | Three phases and neutral of 6 mm². |
| Single-core, three phases, neutral and PE | `3×(1×6) + N(1×6) + PE(1×6)` | Three phases, neutral and PE of 6 mm². |
| Single-core, reduced neutral | `3×(1×50) + N(1×25)` | Three phases of 50 mm² and neutral of 25 mm². |
| Single-core, reduced PE | `3×(1×50) + PE(1×25)` | Three phases of 50 mm² and PE of 25 mm². |
| Single-core, reduced neutral and PE | `3×(1×50) + N(1×25) + PE(1×25)` | Three phases of 50 mm², neutral and PE of 25 mm². |
| **Two-core** | `2×6` | One two-core cable of 6 mm² per conductor, with phase and neutral, without PE. |
| Two-core with separate PE | `2×6 + PE(1×6)` | One two-core cable of 6 mm² and a separate single-core PE of 6 mm². |
| **Three-core** | `3×6` | One three-core cable with three phases of 6 mm², without neutral or PE. |
| Three-core with PE inside | `2×6/PE6` | One three-core cable with phase, neutral and PE inside, of 6 mm². |
| Three-core with separate PE | `3×6 + PE(1×6)` | One three-core cable with three phases of 6 mm² and a separate PE of 6 mm². |
| **Four-core** | `4×6` | One four-core cable with three phases and neutral of 6 mm², without PE. |
| Four-core with PE inside | `3×6/PE6` | One four-core cable with three phases of 6 mm² and PE inside of 6 mm², without neutral. |
| Four-core with separate PE | `4×6 + PE(1×6)` | One four-core cable with three phases and neutral of 6 mm², and a separate PE of 6 mm². |
| Four-core with reduced neutral | `3×50+N25` | One four-core cable with three phases of 50 mm² and neutral of 25 mm², without PE. |
| Four-core with reduced PE | `3×50/PE25` | One four-core cable with three phases of 50 mm² and PE inside of 25 mm², without neutral. |
| Four-core with reduced neutral and separate PE | `3×50+N25 + PE(1×25)` | One four-core cable with three phases of 50 mm², neutral of 25 mm² and a separate PE of 25 mm². |
| **Five-core** | `4×6/PE6` | One five-core cable with three phases, neutral and PE inside, all of 6 mm². |
| Five-core with reduced PE | `4×50/PE25` | One five-core cable with three phases and neutral of 50 mm², and PE inside of 25 mm². |
| Five-core with reduced neutral | `3×50+N25/PE50` | One five-core cable with three phases of 50 mm², neutral of 25 mm² and PE inside of 50 mm². |
| Five-core with reduced neutral and PE | `3×50+N25/PE25` | One five-core cable with three phases of 50 mm², neutral and PE inside of 25 mm². |
| **Single-core, two sets** | `2×[3×(1×95)]` | Two sets in parallel, each of three single-core cables of 95 mm². |
| Single-core, three sets | `3×[3×(1×95)]` | Three sets in parallel, each of three single-core cables of 95 mm². |
| Single-core, two sets with PE | `2×[3×(1×95) + PE(1×50)]` | Two sets in parallel, each with three phases of 95 mm² and a separate PE of 50 mm². |
| Single-core, three sets with PE | `3×[3×(1×95) + PE(1×50)]` | Three sets in parallel, each with three phases of 95 mm² and a separate PE of 50 mm². |
| Single-core, two sets with neutral and PE | `2×[3×(1×150) + N(1×150) + PE(1×95)]` | Two sets in parallel, each with three phases and neutral of 150 mm² and PE of 95 mm². |
| Single-core, two sets with reduced neutral and PE | `2×[3×(1×150) + N(1×95) + PE(1×95)]` | Two sets in parallel, each with three phases of 150 mm², neutral and PE of 95 mm². |
| **Three-core, two cables in parallel** | `2×[3×95]` | Two three-core cables of 95 mm² connected in parallel. |
| Three-core, three cables in parallel | `3×[3×95]` | Three three-core cables of 95 mm² connected in parallel. |
| **Four-core, two cables in parallel** | `2×[4×95]` | Two four-core cables of 95 mm² connected in parallel. |
| Four-core, three cables in parallel | `3×[4×95]` | Three four-core cables of 95 mm² connected in parallel. |
| Four-core, two cables with PE inside | `2×[3×95/PE50]` | Two four-core cables in parallel, each with three phases of 95 mm² and PE inside of 50 mm², without neutral. |
| **Five-core, two cables in parallel** | `2×[4×95/PE50]` | Two five-core cables in parallel, each with three phases and neutral of 95 mm² and PE inside of 50 mm². |
| Five-core, three cables in parallel | `3×[4×95/PE50]` | Three five-core cables in parallel, each with three phases and neutral of 95 mm² and PE inside of 50 mm². |
| Five-core, two cables with reduced neutral and PE | `2×[3×150+N95/PE95]` | Two five-core cables in parallel, each with three phases of 150 mm², neutral and PE inside of 95 mm². |

### Conventions

- **Single-core:** cable made of one insulated conductor.
- **Two-core:** cable holding two insulated conductors.
- **Three-core:** cable holding three insulated conductors.
- **Four-core:** cable holding four insulated conductors.
- **Five-core:** cable holding five insulated conductors.
- `×`: number of conductors and nominal section.
- `(1×S)`: a single-core cable of section $S$.
- `N`: the neutral conductor.
- `/PES`: a PE conductor of section $S$ inside the cable.
- `+ PE(1×S)`: a single-core PE conductor separate from the main cable.
- `n×[...]`: the number of complete sets connected in parallel.
- `[ ]`: groups the conductors of every set.
- `mm²`: unit of the nominal section of the conductors.

### Reading Criteria

The single-core, two-core, three-core, four-core and five-core classification is the total number of insulated conductors in one cable, the protective conductor included when it is inside.

In expressions using `/PE`, the protective conductor is part of the cable and is added to the number of conductors written before the slash.

For example, `4×6/PE6` stands for five conductors: three phases, neutral and PE, all of 6 mm².

When the PE is written as `+ PE`, it is separate from the main cable and does not change the classification of that cable.

When the neutral or the PE has a section different from that of the phases, that section is stated explicitly.

In installations with parallel conductors, the number outside the brackets is the number of complete sets. The conductors inside the brackets are repeated in every set.

The nomenclature identifies the electrical composition, but does not on its own fix the physical arrangement of the conductors.

A reduced section of the neutral or the PE must be justified by the sizing criteria and the corresponding regulatory checks.

The use of parallel conductors requires the sharing of current, the electrical and construction characteristics of the cables, their physical arrangement and the applicable correction factors to be checked.

The nomenclature adopted identifies the cabling configurations used in the project. The final selection of every cable must match the technical characteristics and documentation of its manufacturer.
