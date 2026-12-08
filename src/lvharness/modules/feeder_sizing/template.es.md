# Introducción

La presente memoria determina la sección de los conductores de cada circuito de la instalación: la menor que conduce la corriente de proyecto en las condiciones de instalación y que cumple las secciones mínimas de la norma y del proyecto. Cubre @@COUNT@@ circuitos; los circuitos sin alimentador dimensionado son: @@UNSIZED@@.

# Datos de diseño

Material del conductor: @@MATERIAL@@. Aislación: @@INSULATION@@. La corriente de proyecto de cada circuito proviene de la memoria de cargas; las temperaturas, la resistividad térmica del suelo y las secciones mínimas, de las bases de diseño.

# Metodología general de cálculo

La sección es la menor que cumple tres criterios: capacidad de corriente, sección mínima y caída de tensión dentro del límite del circuito. La capacidad de corriente es Iz = N · Iz0 · f_clase · f_temperatura · f_agrupamiento · f_suelo, con Iz0 la corriente admisible de la tabla del método de instalación y N la cantidad de ternas en paralelo. Se adopta la menor sección tabulada que cumple la caída de tensión y que satisface Iz ≥ Ib (y Iz ≥ In cuando el proyecto declara la protección), no menor que la sección mínima de la norma, la del proyecto y, en aluminio, la mínima del aluminio. El conductor de protección y el neutro se determinan con los escalones de la norma. Los valores normativos provienen de: @@NORM_TABLES@@.

# Desarrollo del cálculo

## Secciones adoptadas

@@FEEDER_TABLE@@

Terceras armónicas (corriente de neutro I_N = 3 · I · h3 / 100 y factor de la tabla de la norma):

@@HARMONICS@@

## Verificación de la protección contra sobrecarga

@@OVERLOAD_CHECKS@@

# Resultados

Las secciones de la tabla anterior quedan publicadas para la verificación de la caída de tensión y de los cortocircuitos.

# Conclusiones

Cada circuito queda con una sección que cumple la capacidad de corriente y las secciones mínimas. Todo valor normativo permanece pendiente de revisión hasta su aprobación por un profesional habilitado.

# Referencias

- Memoria de cargas y bases de diseño del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son la forma de instalación de cada circuito, declarada por el proyecto.
