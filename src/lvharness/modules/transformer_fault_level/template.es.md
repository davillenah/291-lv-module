# Introducción

La presente memoria calcula la corriente de cortocircuito trifásica máxima en el secundario del transformador de suministro, a partir de su impedancia y de la potencia de cortocircuito de la red aguas arriba, y la contrasta con el nivel declarado en las bases de diseño.

# Datos de diseño

Tensión de cortocircuito del transformador: @@UK@@ %. Potencia de cortocircuito aguas arriba: @@SK@@ MVA. La potencia asignada es la del dimensionamiento del transformador (corriente asignada @@RATED_CURRENT@@ A). Factor de tensión c: @@C@@. Datos normativos: @@NORM_TABLES@@.

# Metodología general de cálculo

Z_T = (u_k / 100) · U² / S_r, con la resistencia de las pérdidas en el cobre si se declaran. Al transformador se le aplica el factor de corrección K_T = 0,95 · c / (1 + 0,6 · x_T). La red aguas arriba se refiere al secundario como Z_Q = c · U² / S_k. La corriente es I_k'' = c · U / (√3 · |Z_Q + K_T · Z_T|).

# Desarrollo del cálculo

K_T = @@KT@@. Impedancia del transformador: R = @@ZT_R@@ mΩ, X = @@ZT_X@@ mΩ.

# Resultados

Corriente de cortocircuito en el secundario: @@IK@@ kA (sin K_T: @@IK_UNCORRECTED@@ kA). Nivel declarado: @@DECLARED@@ kA; @@VERDICT@@.

# Conclusiones

El resultado es una referencia para contrastar el dato del suministrador, que prevalece para el proyecto. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Dimensionamiento del transformador y bases de diseño del proyecto.
- Datos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de placa del transformador y la potencia de cortocircuito de la red.
