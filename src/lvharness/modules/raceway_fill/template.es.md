# Introducción

La presente memoria verifica la ocupación de cada canalización con los cables que aloja: la sección de los cables respecto de la sección libre de la canalización, y el diámetro interno mínimo de los caños.

# Datos de diseño

Las dimensiones de cada canalización y los diámetros exteriores de los cables son datos del proyecto, tomados del catálogo del fabricante; los circuitos provienen del dimensionamiento de conductores. El límite de ocupación es el de las bases de diseño y, en caños, no mayor que el de la norma (@@NORM_FILL@@ %). Datos normativos: @@NORM_TABLE@@.

# Metodología general de cálculo

La ocupación es la suma de las áreas de las secciones circulares de los cables, π · d² / 4, dividida por la sección libre de la canalización (circular en caños, rectangular en canales y bandejas). Se verifica que no supere el límite y, en caños, que el diámetro interno no sea menor que el mínimo de la norma para circuitos principales y seccionales o terminales.

# Desarrollo del cálculo

@@FILL_TABLE@@

# Resultados

Recorridos que no cumplen: @@FAILING@@.

# Conclusiones

Un recorrido que no cumple impide emitir los documentos hasta que se adopte una canalización mayor o se redistribuyan los cables. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Dimensionamiento de conductores y bases de diseño del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son las canalizaciones y los cables declarados por el proyecto.
