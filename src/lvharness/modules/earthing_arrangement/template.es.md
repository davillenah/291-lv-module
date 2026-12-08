# Introducción

La presente memoria verifica la desconexión automática de la alimentación ante una falla de aislación, según el esquema de puesta a tierra de la instalación, y determina el conductor de equipotencialidad principal.

# Datos de diseño

| Dato | Valor |
|---|---|
| Esquema de puesta a tierra | @@SCHEME@@ |
| Tensión fase-tierra U0 | @@U0@@ V |
| Resistencia de puesta a tierra declarada | @@RA@@ Ω |
| Tiempo máximo de desconexión en circuitos terminales | @@MAX_TIME@@ s |

Las corrientes de actuación de los dispositivos provienen de la memoria de protecciones; las secciones, de la de conductores; la corriente de cortocircuito mínima, de la de cortocircuito. Los datos normativos provienen de: @@NORM_TABLES@@.

# Metodología general de cálculo

@@METHOD@@ La impedancia del lazo se calcula con la fuente a la corriente mínima de cortocircuito y los conductores de fase y de protección a su temperatura de servicio. El conductor de equipotencialidad principal no es menor que la mitad del mayor conductor de protección, con un mínimo de 6 mm² y un máximo de 25 mm² (cobre).

# Desarrollo del cálculo

@@CHECK_TABLE@@

# Resultados

Circuitos que no cumplen la desconexión automática: @@FAILING@@. El conductor de equipotencialidad principal es de @@BONDING@@ mm².

# Conclusiones

Un circuito que no cumple impide emitir los documentos hasta que se adopte otro dispositivo, otra sección o se reduzca la resistencia de puesta a tierra. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memorias de conductores, cortocircuito y protecciones del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los declarados por el proyecto para el esquema de puesta a tierra.
