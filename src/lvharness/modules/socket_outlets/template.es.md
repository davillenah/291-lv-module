# Introducción

La presente memoria determina la cantidad de tomacorrientes que necesita cada local según su uso, la carga que suman, los circuitos mínimos y la verificación de la altura de montaje.

# Datos de diseño

Los locales, sus dimensiones y la altura de montaje (@@HEIGHT@@ m) son datos del proyecto. La altura se verifica con los límites de la sección @@SECTION@@ de la norma: @@HEIGHT_LIMITS@@. Datos normativos: @@NORM_TABLE@@.

# Metodología general de cálculo

Según el uso, se adopta una boca por cada tantos metros cuadrados de superficie, por cada tantos metros de perímetro o de largo, o un número fijo, y nunca menos que el mínimo del uso; el proyectista puede fijar el número. Un dormitorio chico y un pasillo angosto siguen su regla propia, y el pasillo es angosto solo si el proyecto lo declara. La carga es la cantidad de bocas por la potencia de cada una y los circuitos mínimos son la cantidad de bocas dividida por el máximo de la familia (TUG o TUE).

# Desarrollo del cálculo

@@OUTLET_TABLE@@

# Resultados

Total: @@TOTAL_OUTLETS@@ bocas, @@TOTAL_LOAD@@ kVA.

## Ubicación de las bocas

@@PLACEMENT@@

# Conclusiones

Las cantidades por uso son valores típicos de práctica salvo donde la tabla cita la norma; los tomacorrientes concretos los define el proyecto. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Datos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los locales, su uso y dimensiones, y la altura de montaje.
