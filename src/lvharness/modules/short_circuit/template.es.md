# Introducción

La presente memoria calcula las corrientes de cortocircuito trifásicas máxima y mínima en el origen de la instalación y al final de cada circuito. Son los datos con que se verifican el poder de corte, la solicitación térmica de los cables y el disparo magnético de las protecciones.

# Datos de diseño

| Dato | Valor | Origen |
|---|---|---|
| Corriente de cortocircuito de la red, máxima | @@IK_NETWORK@@ kA | @@MAX_ORIGIN@@ |
| Corriente de cortocircuito de la red, mínima | @@IK_MIN@@ kA | @@MIN_ORIGIN@@ |
| Tolerancia de tensión | @@TOLERANCE@@ % | proyecto |
| Relación X/R de la red | @@XR@@ | @@XR_ORIGIN@@ |

Los factores y las constantes normativas provienen de: @@NORM_TABLES@@.

# Metodología general de cálculo

La corriente inicial simétrica trifásica es Ik'' = c · Un / (√3 · |Z|), con Z la suma de la impedancia de la red, referida a la tensión nominal, y la del cable. Para la corriente máxima, c = @@C_MAX@@ y la resistencia del cobre a 20 °C; para la mínima, c = @@C_MIN@@ y la resistencia del conductor a @@MIN_TEMPERATURE@@ °C. La corriente de pico es ip = κ · √2 · Ik'', con κ = 1,02 + 0,98 · exp(−3 · R/X). El aporte de motores se suma aritméticamente. La corriente mínima es la trifásica con resistencia en caliente: el lazo fase-tierra se verifica en la memoria de puesta a tierra.

# Desarrollo del cálculo

## Origen de la instalación

La corriente máxima en el origen es de @@IK_MAX@@ kA, con un aporte de motores de @@IK_MOTORS@@ kA (κ = @@KAPPA@@, corriente de pico de @@PEAK@@ kA). @@MOTORS_NOTE@@

## Final de cada circuito

@@CIRCUIT_TABLE@@

# Resultados

La corriente máxima en el origen es de @@IK_MAX@@ kA y la mínima de @@IK_MIN@@ kA. Los valores al final de cada circuito están en la tabla.

# Conclusiones

Los dispositivos de protección deben tener un poder de corte no menor que la corriente máxima en su ubicación, y su disparo magnético debe actuar con la corriente mínima. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Bases de diseño y dimensionamiento de conductores del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño y los motores declarados por el proyecto.
