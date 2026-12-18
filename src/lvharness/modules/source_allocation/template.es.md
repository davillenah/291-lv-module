# Introducción

La presente memoria asigna cada tablero a la fuente que lo alimenta (blindobarra, tablero existente o transformador) y verifica que cada fuente soporte los tableros asignados junto con la carga que ya tiene conectada. Se estudian @@COUNT@@ fuentes.

# Datos de diseño

La corriente de proyecto de cada tablero proviene de la memoria de cargas; la corriente asignada de su protección general, de la memoria de protecciones. La capacidad de cada fuente y su carga existente son datos declarados por el proyecto, tomados de la documentación de la instalación existente o de mediciones.

# Metodología general de cálculo

- Carga de una fuente: carga existente más la suma de las corrientes de proyecto Ib de los tableros asignados. Debe ser menor o igual que la capacidad de la fuente.
- Uso de la fuente: carga sobre capacidad, en porcentaje.
- Suma de corrientes asignadas: corriente asignada de las protecciones existentes más la de la protección general de cada tablero asignado. Se informa contra la capacidad como verificación conservadora, que no considera la simultaneidad entre tableros; un asterisco indica que falta la protección de algún tablero.

# Desarrollo del cálculo

@@SOURCE_TABLE@@

# Resultados

Fuentes cuya carga supera su capacidad: @@FAILING@@.

Tableros de la memoria de cargas sin fuente asignada (alimentados desde otro tablero, o pendientes de asignar): @@UNALLOCATED@@.

# Conclusiones

Una fuente sobrecargada impide emitir los documentos hasta que se reasignen tableros, se aumente su capacidad o se confirme una carga existente menor. La verificación por suma de corrientes asignadas es un aviso para revisar con el responsable de la instalación existente.

# Referencias

- Memoria de cargas y memoria de protecciones del proyecto.
- Documentación de la instalación existente que declara la capacidad y la carga de cada fuente.

# Anexos

## Anexo A - Datos de entrada

Fuentes con su tipo, capacidad, carga existente y corriente asignada de las protecciones existentes, y la fuente de cada tablero.
