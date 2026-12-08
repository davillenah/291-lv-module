# Introducción

La presente memoria selecciona la potencia asignada del transformador que alimenta la instalación a partir de la demanda calculada y del crecimiento declarado por el proyecto.

# Datos de diseño

| Dato | Valor |
|---|---|
| Demanda de la instalación | @@DEMAND@@ kVA |
| Crecimiento previsto | @@GROWTH@@ % |
| Serie de potencias consideradas | @@SERIES@@ kVA |
| Origen de la serie | @@SERIES_ORIGIN@@ |

# Metodología general de cálculo

La potencia requerida es la demanda multiplicada por uno más el crecimiento previsto. Se adopta la menor potencia de la serie igual o mayor que la requerida. La corriente asignada del secundario es In = Sn / (√3 · U). No se modelan la impedancia, las pérdidas ni el funcionamiento en paralelo.

# Desarrollo del cálculo

La potencia requerida es de @@REQUIRED@@ kVA. La menor potencia de la serie que la cubre es de @@RATING@@ kVA.

# Resultados

| Resultado | Valor |
|---|---|
| Potencia asignada adoptada | @@RATING@@ kVA |
| Carga con la demanda actual | @@LOADING@@ % |
| Corriente asignada del secundario | @@RATED_CURRENT@@ A |

# Conclusiones

Se adopta un transformador de @@RATING@@ kVA. La serie y su origen permanecen pendientes de revisión hasta su aprobación por un profesional habilitado.

# Referencias

- Demanda de la memoria de cargas.
- Serie de potencias: @@SERIES_ORIGIN@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño.
