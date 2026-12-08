# Introducción

La presente memoria dimensiona el respaldo de energía de las cargas esenciales: el grupo electrógeno, la UPS con la energía de su batería y la corriente del interruptor de transferencia.

# Datos de diseño

| Dato | Valor |
|---|---|
| Circuitos esenciales (grupo) | @@ESSENTIAL@@ |
| Circuitos con UPS | @@UPS_CIRCUITS@@ |
| Autonomía de la UPS | @@AUTONOMY@@ min |

Los valores típicos de carga máxima del grupo, múltiplo transitorio, reserva y rendimiento de la UPS y margen de transferencia provienen de: @@NORM_TABLE@@.

# Metodología general de cálculo

El grupo debe cubrir la potencia en marcha dividida por la carga continua máxima admitida (@@MAX_LOAD@@) y la potencia con el arranque del motor más exigente dividida por el múltiplo transitorio (@@STARTING_MULTIPLE@@); se adopta el menor valor comercial. La UPS cubre la potencia de sus cargas más una reserva de @@SPARE@@, y la energía de la batería es E = P · t / (η · DoD), con η = @@EFFICIENCY@@ y DoD = @@DEPTH@@. El interruptor de transferencia se dimensiona para la corriente de las cargas multiplicada por @@MARGIN@@.

# Desarrollo del cálculo

Potencia en marcha de las cargas esenciales: @@RUNNING@@ kVA. Potencia con el peor arranque: @@STARTING@@ kVA (motor: @@MOTOR@@).

# Resultados

| Resultado | Valor |
|---|---|
| Grupo electrógeno | @@GENERATOR@@ kVA |
| Corriente asignada del grupo | @@GENERATOR_CURRENT@@ A |
| UPS | @@UPS@@ kVA |
| Energía de la batería | @@BATTERY@@ kWh |
| Corriente de transferencia | @@TRANSFER@@ A |

# Conclusiones

Los valores son típicos y se confirman con el fabricante del grupo y de la UPS; no se calcula el combustible ni el sincronismo. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memoria de cargas del proyecto.
- Datos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los circuitos esenciales y la autonomía declarados por el proyecto.
