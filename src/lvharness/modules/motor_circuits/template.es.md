# Introducción

La presente memoria verifica, para cada motor, la corriente de arranque, la caída de tensión en su cable durante el arranque y los ajustes de su protección propia.

# Datos de diseño

La corriente asignada de cada motor es la corriente de proyecto de su circuito; la sección y la longitud, las del dimensionamiento de conductores; el arrancador, el declarado por el proyecto. El límite de caída de tensión en el arranque es de @@LIMIT@@ %. Datos normativos: @@NORM_TABLES@@.

# Metodología general de cálculo

La corriente de arranque es Iarr = k · In, con k según el arrancador. La caída en el arranque es ΔU = GDC · Iarr · L / S, con el coeficiente GDC de arranque (cos φ = 0,3) de la norma, definido hasta 70 mm². El relé térmico se ajusta a In multiplicada por el factor de servicio, dentro del rango comercial que lo contiene; el disparo magnético mínimo es el múltiplo de la norma por la corriente de arranque, para que no dispare en el arranque. La caída solo considera el cable del motor.

# Desarrollo del cálculo

@@MOTOR_TABLE@@

# Resultados

La tabla indica por motor la corriente de arranque, la caída y los ajustes de protección.

# Conclusiones

Un motor cuya caída de arranque supera el límite impide emitir los documentos hasta que se adopte una sección mayor o un arrancador de menor corriente. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memoria de cargas y dimensionamiento de conductores del proyecto.
- Datos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los arrancadores declarados por el proyecto.
