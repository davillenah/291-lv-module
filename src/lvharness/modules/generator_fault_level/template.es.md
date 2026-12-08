# Introducción

La presente memoria determina la corriente de cortocircuito trifásica que aporta el grupo electrógeno de respaldo: la inicial, para el poder de corte, y la sostenida, para la actuación de las protecciones.

# Datos de diseño

Grupo de @@RATED_KVA@@ kVA (corriente asignada @@RATED_A@@ A), tensión asignada @@VOLTAGE@@ V, reactancia subtransitoria @@X2@@ p.u., reactancia síncrona @@XD@@ p.u., resistencia @@R@@ p.u. y factor de potencia @@PF@@. Factor de tensión c = @@C@@. Datos normativos: @@NORM_TABLES@@.

# Metodología general de cálculo

K_G = (U_n / U_rG) · c / (1 + x''d · sen φ). La corriente inicial es I_k'' = c · U_n / (√3 · |Z_G| · K_G), con Z_G = R + j x''d sobre la base del generador. La corriente sostenida se toma como I_rG / x_d, sin las curvas λ de la norma y sin regulación de tensión.

# Desarrollo del cálculo

K_G = @@KG@@.

# Resultados

Corriente inicial: @@INITIAL@@ kA. Corriente sostenida: @@SUSTAINED@@ kA.

# Conclusiones

Con el grupo en servicio el poder de corte se verifica con la mayor de las corrientes iniciales de la red y del grupo; la sostenida debe superar el disparo magnético de las protecciones principales. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memoria de respaldo de energía del proyecto.
- Datos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de placa del generador.
