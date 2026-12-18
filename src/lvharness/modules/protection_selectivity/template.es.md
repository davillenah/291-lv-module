# Introducción

La presente memoria verifica cada dispositivo de protección: su poder de corte frente a la corriente máxima de cortocircuito, la protección del cable contra la sobrecarga y contra la solicitación térmica, el disparo magnético con la corriente mínima y la selectividad con el dispositivo aguas arriba.

# Datos de diseño

Las corrientes de proyecto, las capacidades de corriente y las secciones provienen del dimensionamiento de conductores; las corrientes de cortocircuito, de la memoria de cortocircuito. Las corrientes asignadas, los poderes de corte y la energía pasante de cada dispositivo son datos del fabricante declarados por el proyecto. Los datos normativos provienen de: @@NORM_TABLES@@.

# Metodología general de cálculo

- Poder de corte: Icu no menor que la corriente máxima de cortocircuito en el origen (conservador para tableros aguas abajo).
- Sobrecarga: Ib ≤ In ≤ Iz e I2 = k2 · In ≤ 1,45 · Iz.
- Disparo magnético: la corriente mínima al final del circuito no es menor que el múltiplo superior de la curva por In.
- Solicitación térmica: k² · S² ≥ I²t, con la energía pasante del dispositivo.
- Selectividad diferencial: un diferencial aguas arriba de otro tiene una corriente diferencial asignada al menos @@RCD_RATIO@@ veces mayor y espera más antes de disparar (tipo S, con el tiempo mínimo de no actuación de @@RCD_S_MS@@ ms, o un retardo regulable), de modo que solo dispara el más cercano a la falla.
- Selectividad: In aguas arriba / In aguas abajo no menor que @@RATIO@@ (parte térmica); la parte magnética es selectiva hasta la corriente que el dispositivo aguas arriba no debe disparar, y es total si esa corriente alcanza el máximo de cortocircuito.

# Desarrollo del cálculo

@@DEVICE_TABLE@@

# Resultados

Dispositivos que no cumplen alguna verificación: @@FAILING@@.

Protección contra cortocircuito de cada acometida en su origen: el dispositivo propio de la acometida o, si en el origen hay una derivación sin protección, el general del tablero del que sale. La mínima corriente de falla en el extremo debe hacerlo disparar y el cable debe soportar la energía que deja pasar.

@@ORIGIN_TABLE@@

# Conclusiones

Un dispositivo que no cumple impide emitir los documentos hasta que se adopte otra corriente asignada, otra curva u otro poder de corte. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Dimensionamiento de conductores y cortocircuito del proyecto.
- Datos normativos de `knowledge/standards`: @@NORM_TABLES@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los dispositivos declarados por el proyecto.
