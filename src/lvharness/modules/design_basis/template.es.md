
# Introducción

La presente memoria fija las bases de diseño de la instalación eléctrica de baja tensión: el suministro, las condiciones del sitio y los criterios que los estudios siguientes deben cumplir. No calcula nada: valida los datos declarados por el proyecto y los pone a disposición de cada memoria.

# Datos de diseño

## Proyecto

| Dato | Valor |
|---|---|
| Cliente | @@CLIENT@@ |
| Sitio | @@SITE@@ |
| Localidad | @@LOCALITY@@ |

## Suministro

| Parámetro | Valor |
|---|---|
| Tensión nominal | @@NOMINAL_VOLTAGE@@ V |
| Tensión de fase | @@PHASE_VOLTAGE@@ V |
| Frecuencia | @@FREQUENCY@@ Hz |
| Fases | @@PHASES@@ |
| Esquema de puesta a tierra | @@EARTHING_SYSTEM@@ |
| Corriente de cortocircuito disponible | @@SHORT_CIRCUIT@@ kA |
| Origen del dato de cortocircuito | @@SHORT_CIRCUIT_ORIGIN@@ |

## Condiciones de diseño

| Parámetro | Valor |
|---|---|
| Temperatura ambiente | @@AMBIENT_TEMP@@ °C |
| Temperatura del suelo | @@SOIL_TEMP@@ °C |
| Resistividad térmica del suelo | @@SOIL_RESISTIVITY@@ K·m/W |

## Criterios de diseño

| Criterio | Valor |
|---|---|
| Caída de tensión máxima en líneas seccionales | @@VD_SECTIONAL@@ % |
| Caída de tensión máxima en iluminación y tomacorrientes | @@VD_LIGHTING_SOCKETS@@ % |
| Caída de tensión máxima en motores | @@VD_MOTORS@@ % |
| Material del conductor | @@CONDUCTOR_MATERIAL@@ |
| Aislación | @@INSULATION@@ |
| Sección mínima en iluminación | @@MIN_SECTION_LIGHTING@@ mm² |
| Sección mínima en tomacorrientes | @@MIN_SECTION_SOCKETS@@ mm² |
| Sección mínima de proyecto en todo circuito | @@MIN_SECTION_ANY@@ |
| Sensibilidad del diferencial | @@RCD_SENSITIVITY@@ mA |
| Diferencial por clase de carga | @@RCD_BY_KIND@@ |
| Reserva en tableros | @@BOARD_SPARE@@ % |
| Ocupación máxima de canalizaciones | @@RACEWAY_FILL@@ % |

# Metodología general de cálculo

Esta memoria no aplica un método de cálculo. Cada dato se valida contra su tipo y su rango físico y se publica sin modificar; los estudios de cargas, conductores, cortocircuito y protecciones lo leen de aquí y no lo repiten.

# Desarrollo del cálculo

No hay cálculo: la única verificación es que la tensión de fase concuerde con la tensión de línea en un suministro trifásico.

# Resultados

El suministro, las condiciones de diseño y los criterios de diseño quedan publicados como bases comunes del proyecto. Son datos del proyecto, no resultados: cada estudio posterior los toma de aquí y no los redefine.

# Conclusiones

Una modificación de estos datos obliga a recalcular las memorias que los leen, en el orden de sus dependencias.

# Referencias

- Datos suministrados por el proyecto.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño.
