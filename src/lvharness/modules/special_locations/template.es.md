# Introducción

La presente memoria verifica los criterios numéricos de los locales especiales del proyecto: la inducción magnética de los conductores próximos a los baños y los circuitos de los puntos de carga de vehículos eléctricos.

# Datos de diseño

Las corrientes, distancias, tomas y dispositivos son datos del proyecto. Datos normativos: @@NORM_TABLES@@.

# Metodología general de cálculo

Baños: B = μ0 · I / (2π · R) no debe superar el límite de la norma, y el radio de la zona 2 con tabique es el de la norma menos el ancho del tabique. Puntos de carga con carga múltiple: no más de @@MAX_SOCKETS@@ tomas, circuito no menor que la mitad de las bocas a corriente máxima y no menor que @@MIN_CURRENT@@ A; diferencial de no más de @@RESIDUAL@@ mA con detección de corriente continua de no más de @@DC@@ mA, o de clase B.

# Desarrollo del cálculo

Baños:

@@BATHROOM_TABLE@@

Puntos de carga:

@@CHARGING_TABLE@@

# Resultados

Un local que no cumple impide emitir los documentos.

# Conclusiones

El grado de protección IP, las normas de los tomacorrientes y el modo de carga son decisiones de proyecto que no se verifican aquí. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Datos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los baños y los puntos de carga declarados por el proyecto.
