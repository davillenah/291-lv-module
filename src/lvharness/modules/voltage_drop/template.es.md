# Introducción

La presente memoria verifica la caída de tensión de cada circuito con la sección adoptada en el dimensionamiento de conductores y, donde no cumple, indica la sección necesaria.

# Datos de diseño

Las corrientes de proyecto, las longitudes y las secciones provienen de las memorias de cargas y de dimensionamiento. Los límites de caída de tensión provienen de las bases de diseño: líneas seccionales, iluminación y tomacorrientes, y motores. Los datos normativos provienen de: @@NORM_TABLE@@.

# Metodología general de cálculo

La caída de tensión es ΔU = k · Ib · L · (R · cos φ + X · sen φ), con k = √3 en circuitos trifásicos (referida a la tensión de línea) y k = 2 en monofásicos (referida a la tensión de fase). La resistencia se toma a la temperatura de servicio de la aislación. Toda la corriente se considera al final del circuito, lo que es conservador para la iluminación distribuida. Un circuito terminal se verifica con la caída acumulada desde el origen: la de su circuito más la acumulada en las barras de su tablero por las acometidas que lo alimentan; una línea seccional se verifica sola contra su límite.

# Desarrollo del cálculo

@@DROP_TABLE@@

# Resultados

La mayor caída de tensión de la instalación es de @@WORST@@ %. Circuitos que no cumplen: @@FAILING@@.

# Conclusiones

Los circuitos que no cumplen impiden emitir los documentos hasta que se adopte una sección mayor o se acorte el recorrido. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Bases de diseño, memoria de cargas y dimensionamiento de conductores del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Esta memoria no tiene datos de entrada propios.
